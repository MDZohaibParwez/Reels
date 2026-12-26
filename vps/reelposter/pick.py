"""Which reel goes out next. Pure functions, easy to test."""
import datetime as dt
import re

from .util import parse_time

CR_LINK = re.compile(r"https://contentrewards\.com/c/campaigns/[0-9a-f-]{36}")


def campaign_url(e):
    for k in ("campaign_link", "campaign"):
        m = CR_LINK.search(str(e.get(k) or ""))
        if m:
            return m.group(0)
    return None


def paused_matches(campaign_status):
    out = []
    for name, c in (campaign_status or {}).get("campaigns", {}).items():
        if c.get("status") == "paused":
            out.append((name, [m.lower() for m in c.get("match", [])]))
    return out


def owner_released(e, words):
    who = (str(e.get("approved_by") or "") + " " + str(e.get("owner_approved") or "")).lower()
    return any(w in who for w in words) or e.get("owner_approved") is True


def block_reason(e, qcfg, cfg, paused, now, zone):
    """None if the entry may be posted now, else a short reason."""
    if e.get("approved") is not True:
        return "not approved"
    if e.get("posted") is True:
        return "already posted"
    if e.get("hold") or e.get("parked"):
        return "hold/parked"
    if e.get("requires_draft_approval") and not e.get("owner_approved"):
        return "needs campaign draft approval"
    nb = parse_time(e.get("not_before"), zone)
    if nb and now < nb:
        return f"not before {e.get('not_before')}"
    if not e.get("url", "").startswith("https://"):
        return "no public video url"
    text = (str(e.get("caption", "")) + " " + str(e.get("campaign", ""))).lower()
    for name, matches in paused:
        if any(m and m in text for m in matches):
            return f"campaign paused ({name})"
    if qcfg.get("respect_min_score", True):
        ms = cfg.get("_min_score") or cfg.get("min_score_default", 78)
        sc = e.get("score")
        if isinstance(sc, (int, float)) and sc < ms and not owner_released(e, cfg.get("owner_release_words", [])):
            return f"score {sc} < {ms} and not released by owner"
    return None


def posted_today(entries, now, zone, platform=None, qcfg=None):
    today = now.astimezone(zone).date()
    n = 0
    for e in entries:
        t = parse_time(e.get("posted_at"), zone)
        if e.get("posted") is True and t and t.astimezone(zone).date() == today:
            if platform is None or platform in platforms(e, qcfg or {}):
                n += 1
    return n


def caps(qcfg):
    """Per-platform daily caps. Old configs with one max_per_day apply it to every platform."""
    c = dict(qcfg.get("caps") or {})
    for p in qcfg.get("platforms", []):
        c.setdefault(p, qcfg.get("max_per_day", 2))
    return c


def choose(entries, qcfg, cfg, campaign_status, now, zone):
    """Return (entry or None, why). Oldest eligible entry first (list order).
    A reel is skipped while ANY of its platforms has hit today's cap (IG max 2 = RULE 28; FB-only reels have
    their own cap so Facebook never stops, RULE 38.2)."""
    cap = caps(qcfg)
    full = {p for p, n in cap.items() if posted_today(entries, now, zone, p, qcfg) >= n}
    paused = paused_matches(campaign_status)
    skipped = []
    for e in entries:
        if e.get("approved") is not True or e.get("posted") is True:
            continue
        hit = [p for p in platforms(e, qcfg) if p in full]
        r = f"daily cap reached ({', '.join(hit)})" if hit else block_reason(e, qcfg, cfg, paused, now, zone)
        if r is None:
            return e, "ok"
        skipped.append(f"{e.get('id')}: {r}")
    return None, "nothing ready" + (" (" + "; ".join(skipped) + ")" if skipped else "")


def platforms(e, qcfg):
    f = qcfg.get("platforms_field", "platforms")
    p = e.get(f) if (f and e) else None
    return [x.lower() for x in p] if p else list(qcfg.get("platforms", []))


def pays_on(e, qcfg):
    if "pays_on" in e:  # [] = pays nowhere (e.g. FB quality post, RULE 38.2) - never fall back to the default
        return [x.lower() for x in (e.get("pays_on") or [])]
    return list(qcfg.get("default_pays_on", []))


# ---- RULE 42 lanes (24 Dec 2026): no score, Facebook line by "order", Instagram line by "ig_order" ----------------
CEO_CHAT_NOTES = ("FACEBOOK ONLY", "INSTAGRAM ONLY")  # reels the CEO chat posts by hand - never touch them


def lane_block(e, lane, lcfg, qcfg, now, zone):
    """None if entry `e` may go out in `lane` now (no score, no campaign gate - RULE 42)."""
    if e.get("approved") is not True:
        return "not approved"
    if lane not in platforms(e, qcfg):
        return f"not a {lane} reel"
    if e.get(lcfg["done_field"]) is True:
        return "already done"
    if lane == "facebook" and e.get("posted") is True:
        return "already posted"
    if e.get("hold") or e.get("parked") or e.get("reserve"):
        return "hold/parked/reserve"
    if str(e.get("hold_note") or "").upper().startswith(CEO_CHAT_NOTES):
        return "handled by the CEO chat"
    if e.get("requires_draft_approval") and not e.get("owner_approved"):
        return "needs campaign draft approval"
    nb = parse_time(e.get("not_before"), zone)
    if nb and now < nb:
        return f"not before {e.get('not_before')}"
    slot = fixed_slot(e, lane, zone)
    if slot and now < slot - SLOT_EARLY:
        return f"waits for its slot {e.get('slot')}"
    if not str(e.get("url", "")).startswith("https://"):
        return "no public video url"
    return None


SLOT_EARLY = dt.timedelta(minutes=15)  # the timer fires at :52; a reel fixed to 23:52 may go from 23:37 on


def fixed_slot(e, lane, zone):
    """Own films keep their posting time (RULE 52/54): "slot": "YYYY-MM-DD HH:MM IST" on a Facebook reel."""
    if lane != "facebook":
        return None
    s = e.get("slot")
    if not isinstance(s, str) or not re.match(r"\d{4}-\d{2}-\d{2}[ T]\d{1,2}:\d{2}", s.strip()):
        return None
    return parse_time(s, zone)


def lane_done_today(entries, lane, lcfg, now, zone):
    today = now.astimezone(zone).date()
    n = 0
    for e in entries:
        t = parse_time(e.get(lcfg["time_field"]), zone)
        if lane == "instagram" and t and "instagram.com" not in str(e.get("post_url") or ""):
            t = None
        if t and t.astimezone(zone).date() == today:
            n += 1
    return n


def lane_queue(entries, lane, qcfg, now, zone):
    """(candidates in order, why). Smallest order first; entries without one keep list order after the numbered ones."""
    lcfg = qcfg["lanes"][lane]
    cap = lcfg.get("cap", 99)
    done = lane_done_today(entries, lane, lcfg, now, zone)
    if done >= cap:
        return [], f"{lane} cap reached ({done}/{cap})"
    rows = []
    for i, e in enumerate(entries):
        if lane_block(e, lane, lcfg, qcfg, now, zone) is None:
            o = e.get(lcfg["order_field"])
            due = 0 if fixed_slot(e, lane, zone) else 1  # a reel whose own slot has come goes first
            rows.append((due, (o if isinstance(o, (int, float)) else 10 ** 6), i, e))
    rows.sort(key=lambda r: r[:3])
    return [r[3] for r in rows], (f"{len(rows)} in the {lane} line" if rows else f"{lane} line is empty")
