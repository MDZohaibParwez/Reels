#!/usr/bin/env python3
"""Ingest Instagram reel metrics (Metricool) into queue.json and print the daily-review table.

Step 1 (MCP, not callable from here): Metricool getAnalyticsDataByMetrics
    brandId 8249015 (mictalkclips), from = first post date, to = now,
    metrics ["IGRE02","IGRE06","IGRE23","IGRE11","IGRE24","IGRE30"]
    (date-time, reel url, views, reach, avg watch time s, skip rate % = swiped away in the first 3 s)
    -> save the "rows" list (or the whole response) as rows.json
         2nd call, metrics ["IGEV06"] -> rows [reach, evdate] = whole-page reach per day -> page.json (M114)
         tools/cr_read.py -> cr.json = every Content Rewards submission with live views (M122)
Step 2: python3 tools/metrics.py rows.json --page page.json --cr cr.json [--queue queue.json] [--dry]
    writes views / reach / skip_rate / avg_watch_s / views_checked_at into every queue reel matched by post_url,
    prints reels sorted by skip rate + medians per group, and flags reels with reach 0 after 3 h (= not distributed).

Why (LESSONS M37, 2026-12-03): Content Rewards view counts == Instagram views, but Metricool also gives the skip
rate, which explains views (r = -0.84 over 27 reels). Judge every reel and every experiment on skip rate first.
"""
import argparse, json, os, re, statistics, subprocess, sys
from datetime import datetime, timedelta, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from queue_io import parse_ts, normalize   # M128: one tolerant parser for every queue timestamp


def pat(r):
    """posted_at of a queue reel as aware UTC datetime; never raises (M128)."""
    return parse_ts(r.get("posted_at")) or datetime(1970, 1, 1, tzinfo=timezone.utc)

COLS = ["ts", "url", "views", "reach", "avg_watch_s", "skip_rate"]
LOW_AGE = 48   # h: M67 (2026-12-09) - IG's first batch can arrive 1-2 days late; never call a reel "not distributed" before 48 h
ZERO_AGE = 6   # h: M87 (2026-12-12) - but a reel with reach 0 (not even followers) at >= 6 h has NEVER recovered (8/8: carvana x2,
               # speed x2, father_absence 0 @7->55h, daymond_zoo 0 @8->31h, rat_training 0 @12h): zero at 6 h = final.
ZERO_MAX = 2   # M99 (2026-12-14): "zero" = reach <= 2. vulcan_stop_selling had reach 1 / 1 view @7 h (= the page itself) and was
               # filed as "young, not judged" instead of zero, so it fed neither the campaign pause nor the zero share.


SECOND_BATCH = 200  # reach: M104 (2026-12-15) - IG's first test batch tops out at ~100-130 reach; >= 200 = it earned a 2nd batch


def duration_s(r, root):
    """Reel length in s (cached in queue.json as duration_s). Needed for watch_pct = avg watch / length (M104)."""
    if r.get("duration_s"):
        return r["duration_s"]
    f = os.path.join(root, r.get("file") or "")
    if not r.get("file") or not os.path.exists(f):
        return None
    try:
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                 capture_output=True, text=True, timeout=30).stdout.strip())
    except Exception:
        return None
    r["duration_s"] = round(d, 2)
    return r["duration_s"]


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def camp_key(campaign):
    """'Carvana Radiovana (Clipping Culture...)' -> 'carvana'; 'Cal.com Bailey...' -> 'cal.com'."""
    m = re.match(r"\s*([\w.]+)", campaign or "")
    return m.group(1).lower() if m else "?"


def save_status(st, path):
    """Keep the file's own indent (repeat of M86 on campaign_status.json: indent 1 -> 2 = a 228-line diff for a 2-line change)."""
    try:
        ind = len(re.match(r"\{\n( *)", open(path).read()).group(1)) or 2
    except (OSError, AttributeError):
        ind = 2
    open(path, "w").write(json.dumps(st, indent=ind, ensure_ascii=False) + "\n")


def auto_pause(low_reach, status_file, now, dry):
    """M44 (2026-12-04): a campaign whose reels IG does not distribute (>= 2 reels AND >= half of its reels with reach < 50 after >= 12 h)
    is paused in campaign_status.json, so precheck.py blocks new reels for it. Owner must find the cause first.
    (M67, 2026-12-09: "after 12 h" -> after LOW_AGE = 48 h; reach often arrives 1-2 days late.)"""
    try:
        st = json.load(open(status_file))
    except Exception:
        st = {"campaigns": {}}
    msgs = []
    for key, reels in low_reach.items():
        # M67: low reach is only final after 48 h. M93 (2026-12-13): but reach 0 at >= ZERO_AGE h is final too (11/11 never
        # recovered), and a reel with reach >= 50 at >= 3 h is a known OK - otherwise a campaign with 3/3 zero-reach reels
        # (Demond NAACP 11-12 Dec) stayed active for 2 more days and burned 3 slots.
        old = [x for x in reels if x[2] >= LOW_AGE or (x[1] <= ZERO_MAX and x[2] >= ZERO_AGE) or (x[1] >= 50 and x[2] >= 3)]
        bad = [x for x in old if x[1] < 50]
        c = st["campaigns"].get(key, {})
        # share test: BOXABL has 2 low-reach reels out of 29 (high skip, normal) - that is not a distribution block
        if len(bad) >= 2 and len(bad) >= 0.5 * len(old) and c.get("status") != "paused" and not c.get("keep_active"):
            st["campaigns"][key] = dict(c, status="paused", pause_kind="distribution", since=now.strftime("%Y-%m-%d"),
                                        match=c.get("match") or [key],
                                        reason="auto (metrics.py): low reach " + ", ".join(f"{i} reach {r} @{h}h" for i, r, h in bad))
            msgs.append(f"CAMPAIGN PAUSED: {key} ({len(bad)} of {len(old)} judged reels not distributed: reach 0 @>= {ZERO_AGE} h "
                        f"or < 50 @>= {LOW_AGE} h) -> campaign_status.json; tell the owner")
    if msgs and not dry:
        save_status(st, status_file)
    return msgs


def account_alarm(rows_by_reel, status_file, now, dry, last=8, low=50, min_age=12, trigger=3):
    """M59 (2026-12-08): the ACCOUNT stops being distributed, not one campaign. Reach < 50 on 5 of the 7 mature reels
    posted 4-6 Dec across BOXABL + Aspire (before: every non-Carvana reel 55-131). Per-campaign auto_pause never fires
    for that (BOXABL 3 low of 33). Rule: >= `trigger` of the last `last` reels that are >= `min_age` h old have reach < `low`
    -> 'account' block in campaign_status.json (status 'check'); precheck.py prints it on every reel; owner must look at
    IG app -> Settings -> Account status -> 'What can't be recommended' and each low reel's insights."""
    try:
        st = json.load(open(status_file))
    except Exception:
        st = {"campaigns": {}}
    # Already explained (Carvana, Demond) = left out. M109 (2026-12-16): only DISTRIBUTION pauses explain a zero. Samham was paused for
    # budget, so its zero-reach huarache was silently missing from the alarm list.
    paused = {k for k, c in st.get("campaigns", {}).items()
              if c.get("status") == "paused" and c.get("pause_kind", "distribution") == "distribution"}
    # M67 (2026-12-09): reach only grows, and IG often sends the first test batch 1-2 days late (fifteen_min reach 20 @28h
    # -> 107 @51h, hinge_move 17 -> 51). So a reel counts as LOW only once it is >= LOW_AGE h old; a reel with reach
    # >= low counts as OK at any age >= 3 h; young low-reach reels are UNKNOWN and skipped (they fired a false alarm).
    known = [x for x in rows_by_reel if x[3] not in paused and ((x[1] >= low and x[2] >= 3) or x[2] >= max(min_age, LOW_AGE)
                                                             or (x[1] <= ZERO_MAX and x[2] >= ZERO_AGE))]   # M87
    recent = sorted([x[:3] for x in known], key=lambda x: x[2])[:last]
    bad = [x for x in recent if x[1] < low]
    msgs = []
    if len(bad) >= trigger:
        st["account"] = {"daily_reach": st.get("account", {}).get("daily_reach", {}), "status": "check", "since": (st.get("account", {}).get("since") if st.get("account", {}).get("status") == "check"
                                   else None) or now.strftime("%Y-%m-%d"),
                         "checked": now.strftime("%Y-%m-%dT%H:%MZ"),
                         "reason": f"{len(bad)} of the last {len(recent)} mature reels have reach < {low}: " +
                                   ", ".join(f"{i} {r}" for i, r, h in bad)}
        msgs.append("ACCOUNT DISTRIBUTION ALARM: " + st["account"]["reason"] +
                    " -> owner checks IG Account status (recommendations) before more reels are posted")
    elif st.get("account", {}).get("status") == "check":
        # M145 (27 Dec 2026): the alarm was "cleared" on a run with NO Instagram rows and no IG post for 60 h - only old reels were left to count.
        # Clear only when at least one reel posted AFTER the alarm started is in the count.
        try: since_h = (now - datetime.strptime(st["account"].get("since") or "", "%Y-%m-%d").replace(tzinfo=timezone.utc)).total_seconds() / 3600
        except Exception: since_h = 0
        if any(h < since_h for _, _, h in recent):
            st["account"].update(status="ok", cleared=now.strftime("%Y-%m-%dT%H:%MZ"))
            msgs.append("account distribution back to normal (alarm cleared)")
        else:
            msgs.append(f"account alarm KEPT: no reel posted since {st['account'].get('since')} is in the count yet (M145)")
    if msgs and not dry:
        save_status(st, status_file)
    return msgs


def page_reach(path, status_file, now, dry):
    """M114 (2026-12-17): reach of the WHOLE PAGE per day. Per-reel zeros kept pointing at slots, looks and campaigns; the page total
    (334 on 13 Dec, 127 on 14 Dec, then 1 and 1) says at once that the account is not being shown at all."""
    data = json.load(open(path)); data = data["rows"] if isinstance(data, dict) else data
    days = sorted((str(d), int(num(v) or 0)) for v, d in data if d)
    today = (now + timedelta(hours=5, minutes=30)).strftime("%Y%m%d")   # Metricool days = IST; today is still running
    full = [x for x in days if x[0] < today][-10:] or days[-10:]
    out = ["PAGE REACH PER DAY (all content): " + " · ".join(f"{d[6:]}/{d[4:6]} {v}" for d, v in full)]
    last = full[-2:]
    # M122 (2026-12-18): Metricool had no row for yesterday, so "the last 2 full days" were 15 + 16 Dec and this alarm would have called the
    # page dead on the day it came back (140 + 119 views on CR). Judge only when yesterday's row exists.
    yday = (now + timedelta(hours=5, minutes=30) - timedelta(days=1)).strftime("%Y%m%d")
    if not full or full[-1][0] != yday:
        out.append(f"PAGE REACH DATA IS STALE: newest full day {full[-1][0] if full else '-'}, yesterday = {yday} missing -> no page verdict today; "
                   "use the Content Rewards views (--cr) of the newest reels instead (M122)")
    elif len(last) == 2 and max(v for _, v in last) < 20:
        out.append(f"PAGE NOT SHOWN AT ALL: total page reach {last[0][1]} + {last[1][1]} on the last 2 full days -> account-level, not a reel "
                   "problem: do not start another hook / slot / look test; owner checks Account Status (M114)")
    try:
        st = json.load(open(status_file))
        st.setdefault("account", {})["daily_reach"] = {d: v for d, v in full}
        if not dry: save_status(st, status_file)
    except Exception as e:
        out.append(f"page reach not stored: {e}")
    return out


def short(url):
    """Post id from a reel url, so /reel/X/ and /p/X match."""
    return str(url or "").rstrip("/").split("/")[-1]


def ingest_cr(path, q, seen, now):
    """M122 (2026-12-18): Content Rewards submissions (tools/cr_read.py) -> queue.json. Two blind spots closed:
    (a) Metricool lists a reel up to a day late - both 17 Dec reels were missing while CR already showed 140 + 119 views;
    (b) "73 Pending" was read for weeks as "waiting for the brand". reviewStatus is "tracking": a clip is only reviewed / paid once it
    reaches the campaign's minimum views (cr_views_to_min). Returns (alerts, [(id, views, age_h, campaign key)] of reels Metricool lacks)."""
    subs = json.load(open(path))
    by = {short(r.get("post_url")): r for r in q["reels"] if r.get("post_url")}
    out, fresh, prog, done = [], [], [], []
    count = {}
    for s in subs:
        post, terms = s.get("socialMediaPost") or {}, s.get("cpmTerms") or {}
        st = s.get("reviewStatus") if s.get("status") == "pending" else s.get("status")
        count[st] = count.get(st, 0) + 1
        views, need = int(num(post.get("views")) or 0), num(terms.get("viewsToMinimum"))
        r = by.get(short(post.get("postUrl"))) if post.get("platform") == "instagram" else None
        name = r["id"] if r else f"{post.get('platform')} {post.get('postId')} ({(s.get('campaignName') or '')[:24]})"
        if need and s.get("status") == "pending":
            prog.append((views / need, name, views, int(need)))
            if views >= need:
                done.append(name)
        if not r:
            continue
        status = {"pending": "Pending", "approved": "Approved", "rejected": "Rejected"}.get(s.get("status"), s.get("status"))
        if status != r.get("status") and status in ("Approved", "Rejected"):
            out.append(f"CR STATUS CHANGED: {r['id']} {r.get('status')} -> {status} {s.get('rejectionNote') or ''}")
        r.update(status=status, cr_status=status, cr_views=views, cr_checked_at=now.strftime("%Y-%m-%dT%H:%M:%SZ"))
        if need:
            r["cr_views_to_min"] = int(need)
        pa = datetime.strptime(post["postedAt"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc) if re.match(r"\d{4}-\d\d-\d\dT", post["postedAt"] or "") else (parse_ts(post["postedAt"]) or now)
        if r["id"] not in seen and (now - pa).total_seconds() < 72 * 3600:      # older = outside the Metricool date range asked for
            r.update(views=views, views_checked_at=r["cr_checked_at"], views_source="content rewards (Metricool not listed yet)")
            fresh.append((r["id"], views, (now - pa).total_seconds() / 3600, camp_key(r.get("campaign", ""))))
        else:
            r.pop("views_source", None)
    out.append("CR SUBMISSIONS: " + " · ".join(f"{k} {v}" for k, v in sorted(count.items())) + " ('tracking' = still below the minimum views, "
               "NOT waiting for a person)")
    if prog:
        prog.sort(reverse=True)
        out.append("PAYOUT PROGRESS (views / views needed): " + " · ".join(f"{n} {v}/{m} = {100 * f:.0f}%" for f, n, v, m in prog[:3]) +
                   f" | at or over the minimum: {len(done)} of {len(prog)}")
    for i, v, h, _ in fresh:
        out.append(f"NOT IN METRICOOL YET: {i} {v} views @{h:.0f}h (Content Rewards)")
    return out, fresh


def context_table(q, root, since="2026-12-14T04:00"):
    """RULE 26 test (M114 / M122): distributed or not, by whether the mp4 carries >= 3 sourced context notes. Starts after the last
    distributed reel of the old format (401k_loan, 14 Dec 09:00 IST). Distributed = reach (or CR views) >= 50."""
    from grade import read_report
    t = {True: [], False: []}
    now = datetime.now(timezone.utc)
    for r in q["reels"]:
        v = r.get("reach") if r.get("reach") is not None else r.get("views")
        if not r.get("posted_at") or r["posted_at"] < since or v is None:
            continue
        pa = pat(r)
        if v < 50 and (now - pa).total_seconds() / 3600 < ZERO_AGE:
            continue
        try:
            n = len((read_report(os.path.join(root, r["file"])) or {}).get("context") or [])
        except Exception:
            continue
        t[n >= 3].append(v >= 50)
    return [f"RULE 26 TEST (posted since 14 Dec): distributed WITH our context notes {sum(t[True])}/{len(t[True])} · without {sum(t[False])}/{len(t[False])}"]


def slot_table(q, now, days=7):
    """M98 (2026-12-14): zero-reach rate by IST posting slot over the last `days` days (reels >= ZERO_AGE h old).
    Since 8 Dec the 18:00 + 21:00 IST posts were 6/8 zero-reach at >= 6 h (+ daymond_work 0 @4 h) vs 09:00 + 13:00 2/12
    (Fisher p = 0.02). Printed every
    review so the slot experiment (campaign_status.json "ig_slots", precheck slot gate) is judged on fresh numbers."""
    by = {}
    for r in q["reels"]:
        if not r.get("posted_at") or r.get("reach") is None:
            continue
        pa = pat(r)
        age = (now - pa).total_seconds() / 3600
        if age < ZERO_AGE or age > days * 24 + 12:
            continue
        ist = (pa.hour * 60 + pa.minute + 330) % 1440
        slot = min(["09:00", "13:00", "18:00", "21:00"], key=lambda s: abs(int(s[:2]) * 60 + int(s[3:]) - ist))
        by.setdefault(slot, []).append(r["reach"] <= ZERO_MAX)
    if not by:
        return []
    return ["ZERO-REACH BY SLOT (last %d days, IST): " % days +
            " · ".join(f"{s} {sum(v)}/{len(v)}" for s, v in sorted(by.items()))]


def look_table(q, root, since="2026-12-02"):
    """M108 (2026-12-16): store look_sim (similarity to the closest IG reel of the 7 days before) per reel and print zero-reach rate by
    look, so the look-repeat gate is judged on fresh numbers."""
    from lookalike import neighbours
    hi, lo = [], []
    for r in q["reels"]:
        if not r.get("posted_at") or r["posted_at"][:10] < since or r.get("reach") is None:
            continue
        if r.get("look_sim") is None:
            try:
                near = neighbours(os.path.join(root, r["file"]), r, [x for x in q["reels"] if x is not r], root)
            except Exception as e:
                print("look_sim failed:", r["id"], str(e)[:80]); continue
            r["look_sim"], r["look_like"] = near[0] if near else (0.0, None)
        (hi if r["look_sim"] >= 0.70 else lo).append(r["reach"] <= ZERO_MAX)
    return [f"ZERO-REACH BY LOOK (posted since {since}): similar to a reel of the last 7 days (>= 0.70) {sum(hi)}/{len(hi)} · "
            f"different look {sum(lo)}/{len(lo)}"]


def process_misses(q, now):
    """M60 (2026-12-08): posted-but-not-submitted (Content Rewards only accepts posts < 30 min old -> lost for good)
    and posts > 2 h after their slot. Printed every daily review so a miss is seen the next day, not weeks later."""
    out = []
    for r in q["reels"]:
        if not r.get("posted") or not r.get("posted_at"):
            continue
        pa = pat(r)
        no_campaign = str(r.get("campaign") or "none").lower().startswith("none")   # M128: FB quality posts have nothing to submit
        # M138: a campaign reel posted only where the campaign does not pay (jre_catacombs: FB post, pays IG) has nothing to submit
        posted_on = {p.lower() for p in (r.get("platforms") or ["instagram"])}
        pays = {p.lower() for p in (r.get("pays_on") or [])}
        if pays and not (posted_on & pays):
            no_campaign = True
        if not no_campaign and not r.get("submitted") and (now - pa).total_seconds() > 1800 and (now - pa).days < 10:
            out.append(f"SUBMIT MISSED: {r['id']} posted {r['posted_at']} - not submitted within 30 min (payout lost)")
        m = re.match(r"(\d{4}-\d{2}-\d{2}) (\d{2}):(\d{2}) IST", r.get("slot") or "")
        if m:
            slot = datetime.strptime(f"{m.group(1)} {m.group(2)}:{m.group(3)}", "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
            late = (pa - slot).total_seconds() / 3600 + 5.5
            if late > 2 and (now - pa).days < 10:
                out.append(f"LATE POST: {r['id']} posted {late:.1f} h after its slot {r['slot']}")
    # M69 (2026-12-09): 2 finished Demond Martin reels sat in drafts_preapproval.json for a day and were never sent to the
    # brand (CR Drafts page: only the old Timothy White draft). Nobody owned the step. Flag every draft not yet submitted.
    dp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "drafts_preapproval.json")
    try:
        drafts = json.load(open(dp))
    except Exception:
        drafts = []
    for d in drafts:
        if d.get("draft_submitted") or d.get("posted") or d.get("dropped"):
            continue
        m = re.match(r"(\d{4}-\d{2}-\d{2})", d.get("id", ""))
        made = datetime.strptime(m.group(1), "%Y-%m-%d").replace(tzinfo=timezone.utc) if m else now
        if (now - made).total_seconds() > 12 * 3600:
            out.append(f"DRAFT NOT SUBMITTED: {d['id']} - submit {d.get('file')} as a Content Rewards draft for brand "
                       f"pre-approval (CR > Drafts), then set \"draft_submitted\": <UTC time> in drafts_preapproval.json")
    out += starvation(q, now)
    return out


def starvation(q, now, max_gap_h=36, unscored_h=12):
    """M123 (2026-12-22, repeat of M33 "machine starved"): 0 posts 19-21 Dec. The 18 Dec batch stopped after rendering
    (4 reels queued with score_by "blind reviewer" but no score), so the CEO run could never approve them, and the
    19-21 Dec batch runs died on the usage limit. Nothing flagged it for 3 days. This prints, every review:
      STARVATION  - no Instagram post for > 36 h, with every waiting reel and WHY it is not approved;
      UNSCORED    - a queued reel > 12 h old with no score (nobody can approve it: run the blind review, RULE M121);
      BAR BLOCKS  - every waiting reel is below queue min_score -> only an owner release or a new batch fills the slots."""
    out, min_score = [], q.get("min_score") or 0
    noscore = q.get("min_score") is None   # RULE 42 (24 Dec 2026): score system OFF -> never ask for a score, never block on one
    posted = [r for r in q["reels"] if r.get("posted") and r.get("posted_at")]
    # M128 (2026-12-23): ONE "last post" for all platforms let a Facebook-only post (22 Dec) hide 4+ days without any
    # Instagram post (last IG 18 Dec). Judge each platform on its own.
    def is_ig(r):
        return "instagram.com" in (r.get("post_url") or "") or bool(r.get("ig_media_id") or r.get("media_id"))
    def is_fb(r):
        return bool(r.get("fb_video_id") or r.get("fb_post_url") or r.get("fb_post_id"))
    last_by = {}
    for name, test in (("Instagram", is_ig), ("Facebook", is_fb)):
        ps = [r for r in posted if test(r)]
        last_by[name] = max(ps, key=pat) if ps else None
    waiting, passing = [], []
    for r in q["reels"]:
        if r.get("posted") or r.get("dropped") or r.get("parked"):
            continue
        m = re.match(r"(\d{4}-\d{2}-\d{2})", r["id"])
        if not m:
            continue
        made = datetime.strptime(m.group(1), "%Y-%m-%d").replace(tzinfo=timezone.utc)
        age_d = (now - made).total_seconds() / 86400
        if age_d > 7:
            continue                        # old holds (look gate, budget) are decided already
        if noscore:
            why = "approved, waiting for its turn" if r.get("approved") else f"NOT approved ({str(r.get('hold_note') or 'no reason written')[:80]})"
            if not r.get("approved") and not r.get("hold_note") and age_d * 24 > unscored_h:
                out.append(f"NOT APPROVED, NO REASON: {r['id']} - RULE 42: a finished reel is approved, or its hold_note names a real blocker (never a score)")
            waiting.append((r["id"], why, None)); continue
        if r.get("precheck") == "FAIL":
            why = "precheck FAIL"
        elif r.get("score") is None:
            why = "NO SCORE"
            if age_d * 24 > unscored_h:
                out.append(f"UNSCORED: {r['id']} queued {age_d:.1f} d ago without a score - nobody can approve it. "
                           f"Run the blind review (M121) and write score + hold_note")
        elif r.get("approved"):
            why = f"approved, waiting for a slot"
        elif r["score"] < min_score:
            why = f"score {r['score']} < {min_score}"
        else:
            why = f"PASSES THE BAR (score {r['score']} >= {min_score}) but not approved"
            if str(r.get("precheck") or "").upper().startswith("PASS") and age_d * 24 > 6:
                passing.append((r["id"], r["score"], ",".join(r.get("platforms") or ["instagram", "facebook"])))
        waiting.append((r["id"], why, r.get("score")))
    for name, last in last_by.items():
        if not last:
            continue
        gap = (now - pat(last)).total_seconds() / 3600
        if gap > max_gap_h:
            w = "; ".join(f"{i} ({why})" for i, why, _ in waiting) or "queue EMPTY - the batch run made nothing"
            out.append(f"STARVATION {name.upper()}: no {name} post for {gap:.0f} h (last {last['id']} {last['posted_at'][:16]}Z). Waiting: {w}")
            # M128: an alarm alone did not refill the slots (M123 -> still 0 IG posts 4 days later). Name the one job that does.
            # M133 (2026-12-24): with 2 reels ALREADY over the bar (73 / 73) this still sent the batch to re-edit a 70 reel -
            # the block was the approval step, not the edit. Re-edit only when nothing passing is waiting.
            near = sorted([x for x in waiting if x[2] is not None and x[2] < min_score], key=lambda x: -x[2])
            if near and not passing and not any(why.startswith("approved") for _, why, _ in waiting):
                out.append(f"FIRST JOB OF THE NEXT BATCH (RULE 38.1 + M128): re-edit {near[0][0]} (score {near[0][2]}, {near[0][1]}) "
                           f"until a blind score >= {min_score} BEFORE making new reels; its hold_note / fail_check lists the faults")
    # M133 (2026-12-24, 3rd starvation in a row: M123 -> M128 -> M133): reels that pass queue min_score + precheck sat
    # unapproved for 20+ h because the STORED task prompts ("CEO - 4-hourly run", "Clip machine - roz ki reels") still say
    # ">= 78" / "only campaign reels" while RULE 38 (owner, 22 Dec) = 72 + Facebook quality posts. Auto mode refuses an
    # approval the task prompt forbids, so no agent can fix it - only the owner (release or edit those 2 prompts).
    if passing:
        ids = ", ".join(f"{i} ({s}, {p})" for i, s, p in passing)
        out.append(f"APPROVAL BLOCKED (M133): {len(passing)} reel(s) pass min_score {min_score} + precheck but are NOT approved: {ids}. "
                   f"No batch re-edit needed. OWNER ACTION: reply 'post <id>' for each, OR change '78' -> '{min_score}' and drop "
                   f"'only campaign reels' in the stored prompts of 'CEO - 4-hourly run' + 'Clip machine - roz ki reels' (RULE 38). "
                   f"Daily review must message him the same day.")
    scored = [s for _, _, s in waiting if s is not None]
    if waiting and scored and all(s < min_score for s in scored) and not any(why.startswith("approved") for _, why, _ in waiting):
        out.append(f"BAR BLOCKS ALL: {len(scored)} waiting reel(s) score {sorted(scored, reverse=True)} - all below min_score "
                   f"{min_score}. Slots stay empty until the owner releases one ('post <id>') or a batch makes a >= {min_score} reel")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rows"); ap.add_argument("--queue", default="queue.json"); ap.add_argument("--dry", action="store_true")
    ap.add_argument("--campaign-status", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "campaign_status.json"))
    ap.add_argument("--page", help="Metricool rows of [IGEV06, evdate] (same call, separate metrics list) = whole-page reach per day (M114)")
    ap.add_argument("--cr", help="Content Rewards submissions JSON from tools/cr_read.py (M122)")
    a = ap.parse_args()
    data = json.load(open(a.rows))
    rows = data["rows"] if isinstance(data, dict) else data
    q = json.load(open(a.queue))
    ts_fixes = normalize(q)          # M128: "2026-12-22 17:58 IST" etc. -> canonical UTC before anything reads it
    by = {r.get("post_url", "").rstrip("/"): r for r in q["reels"] if r.get("post_url")}
    now = datetime.now(timezone.utc)
    out, alerts, low_reach, all_rows, seen = [], [], {}, [], set()
    alerts += [f"TIMESTAMP FIXED (M128, writer used a non-ISO time): {f}" for f in ts_fixes]
    for row in rows:
        d = dict(zip(COLS, row))
        r = by.get(str(d["url"]).rstrip("/"))
        if not r:
            print("not in queue:", d["url"]); continue
        posted = datetime.strptime(d["ts"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        age = (now - posted).total_seconds() / 3600
        views, reach = int(num(d["views"]) or 0), int(num(d["reach"]) or 0)
        seen.add(r["id"])
        r.update(views=views, reach=reach, skip_rate=num(d["skip_rate"]), avg_watch_s=num(d["avg_watch_s"]),
                 views_checked_at=now.strftime("%Y-%m-%dT%H:%M:%SZ"))
        # M104: watch-through = avg watch / reel length. The only 3 reels with views > 180 are the top 3 on this number.
        dur = duration_s(r, os.path.dirname(os.path.abspath(a.queue)))
        if dur and r["avg_watch_s"] and reach >= 50:
            r["watch_pct"] = round(100 * r["avg_watch_s"] / dur, 1)
        if reach >= SECOND_BATCH:
            alerts.append(f"2ND BATCH: {r['id']} reach {reach} @{age:.0f}h (first test batch tops out ~130) - watch-through "
                          f"{r.get('watch_pct', '-')} % - study it: what made people watch to the end?")
        if reach <= ZERO_MAX and ZERO_AGE <= age < LOW_AGE:
            alerts.append(f"ZERO REACH @{age:.0f}h (final - M87: 0 at >= {ZERO_AGE} h never recovered): {r['id']} {d['url']} "
                          f"-> owner: open it in the IG app (Account Status / 'not eligible for recommendation' / copyright)")
        elif reach < 50 and age < LOW_AGE:
            alerts.append(f"young: {r['id']} reach {reach} @{age:.0f}h - not judged until {LOW_AGE} h (M67: late first batch is normal)")
        elif reach <= ZERO_MAX:
            alerts.append(f"ZERO REACH after {age:.0f}h: {r['id']} {d['url']} -> check the reel in the IG app "
                          f"(Account Status / not eligible for recommendation / branded content)")
        out.append((r["id"], views, reach, r["skip_rate"], r["avg_watch_s"], round(age), r.get("edit", ""), r.get("watch_pct")))
        low_reach.setdefault(camp_key(r.get("campaign", "")), []).append((r["id"], reach, round(age)))
        all_rows.append((r["id"], reach, age, camp_key(r.get("campaign", ""))))
    if a.cr:
        msgs, fresh = ingest_cr(a.cr, q, seen, now)
        alerts += msgs
        # views stand in for reach ONLY as "shown / not shown" evidence; r["reach"] itself is never invented
        for i, v, h, key in fresh:
            all_rows.append((i, v, h, key)); low_reach.setdefault(key, []).append((i, v, round(h)))
    print(f"{'reel':45} views reach skip%  watch watch%  age_h  edit")
    for o in sorted(out, key=lambda o: (o[3] is None, o[3] or 0)):
        print(f"{o[0]:45} {o[1]:5} {o[2]:5} {o[3] if o[3] is not None else '-':>5} {o[4] or 0:6.1f} "
              f"{o[7] if o[7] is not None else '-':>6} {o[5]:5}  {o[6]}")
    wp = sorted([o for o in out if o[7] is not None], key=lambda o: -o[7])
    if wp:
        print(f"\nWATCH-THROUGH (avg watch / length, reach >= 50; M104 - top of this list = the reels IG pushes further): "
              f"median {statistics.median(o[7] for o in wp)} % (n={len(wp)})")
        for o in wp[:5]:
            print(f"  {o[7]:5.1f} %  {o[0]}  views {o[1]} reach {o[2]} skip {o[3]}")
    mature = [o for o in out if o[5] >= 48 and o[3] is not None]
    if mature:
        print(f"\nmature (>=48h) n={len(mature)}: median views {statistics.median(o[1] for o in mature)}, "
              f"median skip {statistics.median(o[3] for o in mature)}%")
    # M87: share of zero-reach reels among the last 12 posts (a reel at 0 is a lost payout - watch the trend)
    last12 = sorted(all_rows, key=lambda x: x[2])[:12]
    z = [x[0] for x in last12 if x[1] <= ZERO_MAX and x[2] >= ZERO_AGE]
    if z:
        alerts.append(f"ZERO-REACH SHARE: {len(z)} of the last {len(last12)} posts never got distributed: {', '.join(z)}")
    alerts += auto_pause(low_reach, a.campaign_status, now, a.dry)
    alerts += account_alarm(all_rows, a.campaign_status, now, a.dry)
    if a.page: alerts += page_reach(a.page, a.campaign_status, now, a.dry)
    alerts += slot_table(q, now)
    alerts += context_table(q, os.path.dirname(os.path.abspath(a.queue)))
    alerts += look_table(q, os.path.dirname(os.path.abspath(a.queue)))
    alerts += process_misses(q, now)
    # M139 (2026-12-25): RULE 49's kill/double decision needs Facebook views 24 h after each FB post, but Metricool only has
    # Instagram connected (FBRE rows = 0) and the public reel page shows reactions only. Say it every day until fixed.
    try:
        import fb_views; print("Facebook views read for", fb_views.fill(q), "reels")      # 25 Dec: the public reel page gives them (needs: pip install yt-dlp)
        print("\n".join(fb_views.hold_report(q)))                                       # M144: own films lose viewers in the first seconds
        for x in fb_views.verdicts(q, datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")): print(x)   # M146: RULE 49 kill / double, by machine
    except Exception as e: print("fb_views:", str(e)[:80])
    for r in q["reels"]:
        fpa = parse_ts(r.get("fb_posted_at"))
        if r.get("fb_done") and fpa and 24 <= (now - fpa).total_seconds() / 3600 < 96 and r.get("fb_views") is None and not r.get("fb_verdict"):
            alerts.append(f"FB VIEWS UNKNOWN (M139): {r['id']} posted on FB {r['fb_posted_at']} - RULE 49 kill/double cannot run "
                          f"(reactions {r.get('fb_reactions', '?')}). Fix: owner connects the Facebook page in Metricool "
                          f"(app.metricool.com/brands/connections?blogId=8249015), then read FBRE10 views here.")
    for al in alerts:
        print(al)
    if not a.dry:
        # keep the file's current indent (poster writes 2) so the diff is only the changed numbers
        raw = open(a.queue).read()
        ind = len(re.match(r'\{\n( *)', raw).group(1)) if re.match(r'\{\n( *)', raw) else 2
        open(a.queue, "w").write(json.dumps(q, indent=ind, ensure_ascii=False) + "\n")
        print("queue.json updated")
        # M138 (2026-12-25): approved reels that FAIL precheck (Instagram mode) leave the Instagram lane; Facebook untouched.
        if os.path.abspath(a.queue) == os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "queue.json")):
            subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lane_gate.py")])


if __name__ == "__main__":
    main()
