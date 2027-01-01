#!/usr/bin/env python3
"""queue_io.py - load/save queue.json WITHOUT reformatting it (LESSONS M86, 2026-12-11).

Writers disagreed on the indent (metrics.py note said 1, the file was 2) -> one approval flip became a 3,500-line diff.
save() keeps whatever indent the file on disk already uses, so a diff only shows the fields that changed.

    from queue_io import load, save
    q = load(); ...; save(q)
"""
import json, os, re
from datetime import datetime, timedelta, timezone

QUEUE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "queue.json")


def _indent(path):
    try:
        with open(path) as f:
            f.readline(); m = re.match(r"^( +)\"", f.readline() or "")
        return len(m.group(1)) if m else 2
    except OSError:
        return 2


def parse_ts(s):
    """Any time string a writer has put into queue.json -> aware UTC datetime (None if unreadable).
    M128 (2026-12-23): the poster wrote posted_at "2026-12-22 17:58 IST" (FB post) and metrics.py crashed on it, so the daily
    review wrote NO views into queue.json and printed none of its alarms (STARVATION, SUBMIT MISSED...). Accepts:
    2026-12-22T12:28:00Z / +05:30 / .123Z, "2026-12-22 17:58 IST", "2026-12-22 17:58[:SS] [UTC|Z]", 20261222122800."""
    if not s or not isinstance(s, str):
        return None
    t = s.strip()
    m = re.match(r"^(\d{4}-\d{2}-\d{2})[ T](\d{2}):(\d{2})(?::(\d{2}))?(?:\.\d+)?\s*(IST|UTC|GMT|Z|[+-]\d{2}:?\d{2})?", t)
    if m:
        d = datetime.strptime(f"{m.group(1)} {m.group(2)}:{m.group(3)}:{m.group(4) or '00'}", "%Y-%m-%d %H:%M:%S")
        tz = m.group(5) or "Z"
        if tz == "IST":
            return (d - timedelta(hours=5, minutes=30)).replace(tzinfo=timezone.utc)
        if tz in ("UTC", "GMT", "Z"):
            return d.replace(tzinfo=timezone.utc)
        sign = 1 if tz[0] == "+" else -1
        hh, mm = int(tz[1:3]), int(tz[-2:])
        return (d - sign * timedelta(hours=hh, minutes=mm)).replace(tzinfo=timezone.utc)
    m = re.match(r"^(\d{14})$", t)
    if m:
        return datetime.strptime(t, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
    return None


TS_FIELDS = ("posted_at", "submitted_at", "fb_submitted_at", "draft_submitted_at")


def normalize(q):
    """Rewrite every TS_FIELDS value to canonical UTC 'YYYY-MM-DDTHH:MM:SSZ' (M128). Returns a list of fixes made."""
    fixes = []
    for r in q.get("reels", []):
        for k in TS_FIELDS:
            v = r.get(k)
            if not v or not isinstance(v, str) or re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$", v):
                continue
            d = parse_ts(v)
            if d:
                r[k] = d.strftime("%Y-%m-%dT%H:%M:%SZ")
                fixes.append(f"{r.get('id')}.{k}: {v!r} -> {r[k]}")
    return fixes


def load(path=QUEUE):
    return json.load(open(path))


def episode(r):
    """The podcast episode a reel was cut from (RULE 54): FO541, a YouTube id, or the source itself. None = our own film or a paid campaign."""
    if r.get("own") or r.get("campaign"): return None
    t = "%s %s" % (r.get("episode") or "", r.get("source") or ""); m = re.search(r"\bFO\s?(\d{2,4})\b", t) or re.search(r"(?:youtube|youtu\.be/|v=)\s?([A-Za-z0-9_-]{11})\b", t, re.I)
    return m.group(1) if m else (t.strip()[:45].lower() or None)


def person(r):
    """Who is on screen (for "same person never twice in a row", M155). r["person"] if set, else the name after "with" in the source
    ("FO584 with Mel Robbins (", "Ministries with Lysa TerKeurst, Why ..."), else "<Name Name> Talks/says/on", else the episode. None = own film."""
    if r.get("person"): return str(r["person"]).strip().lower()
    if r.get("own"): return None
    s = str(r.get("source") or "")
    m = re.search(r"\bwith ((?:Dr\.?|Mr\.?|Mrs\.?|Ms\.?) ?)?([A-Z][\w'-]*\.?(?: (?:van |de |der )?[A-Z][\w'-]*\.?){0,3})", s) or \
        re.search(r"(?:^|, )()([A-Z][\w'-]+(?: [A-Z][\w'-]+){1,2}) (?:Talks|talks|says|Says|on|On)\b", s)
    if m: return ((m.group(1) or "") + m.group(2)).strip().lower()
    return episode(r)


IST_SLOTS = ["00:52", "02:52", "05:52", "07:52", "20:52", "22:52"]       # = own_reel.SLOTS (kept here: own_reel imports this module)


def _when(r):
    from datetime import datetime, timedelta, timezone
    m = re.match(r"(\d{4}-\d\d-\d\d \d\d:\d\d)", str(r.get("slot") or ""))
    return datetime.strptime(m.group(1), "%Y-%m-%d %H:%M").replace(tzinfo=timezone(timedelta(hours=5, minutes=30))) if m else None


def line_seq(q, n=60, now=None):
    """The posting order the poster will follow (same logic as own_reel.line): [(time, reel)], empty runs left out."""
    from datetime import datetime, timedelta, timezone
    IST = timezone(timedelta(hours=5, minutes=30)); now = now or datetime.now(IST)
    W = sorted([r for r in q.get("reels", []) if r.get("approved") and "facebook" in (r.get("platforms") or []) and not r.get("fb_done")], key=lambda r: r.get("order", 999))
    out, d = [], now.date()
    while W and len(out) < n and d < now.date() + timedelta(days=30):
        for s in IST_SLOTS:
            t = datetime.combine(d, datetime.strptime(s, "%H:%M").time(), IST)
            if t <= now + timedelta(minutes=1): continue
            r = next((r for r in W if not _when(r) or _when(r) <= t + timedelta(minutes=20)), None)
            if r: out.append((t, r)); W.remove(r)
        d += timedelta(days=1)
    return out


def apart(q, now=None):
    """M155 (1 Jan 2027, CODE). "TWO REELS OF THE SAME PERSON never go out back to back" was a written rule since 25 Dec (LESSONS, fixed by
    hand on 26 Dec) and was broken on 31 Dec: mel_kids_marriage 20:52 + mel_resent 22:52, and lysa_truth (1 Jan 22:52) -> lysa_dinner
    (2 Jan 20:52) stood next in line the same way. Runs on every save: swaps slot + order between two waiting clips until no two neighbours
    on the page (the last posted reel included) are the same person. Own films and slots the owner set ("owner" in slot_rule) never move.
    If no swap helps, it says so loudly (= make a clip of somebody else for the run in between). -> list of report lines"""
    last = max([r for r in q.get("reels", []) + q.get("archive", []) if r.get("fb_done") and r.get("posted_at")], key=lambda r: str(parse_ts(r.get("posted_at")) or ""), default=None)
    def bad(seq):
        prev, k = person(last) if last else None, []
        for t, r in seq:
            p = person(r)
            if p and p == prev: k.append((t, r))
            prev = p
        return k
    move = lambda r: not r.get("own") and "owner" not in str(r.get("slot_rule", "")).lower()
    F = ("slot", "slot_rule", "order"); out = []
    for _ in range(12):
        seq = line_seq(q, now=now); k = bad(seq)
        if not k: break
        M = [r for _, r in seq if move(r)]; best = None
        for i in range(len(M)):
            for j in range(i + 1, len(M)):
                a, b = M[i], M[j]
                if person(a) == person(b): continue
                sa, sb = {f: a.get(f) for f in F}, {f: b.get(f) for f in F}
                for f in F: a[f], b[f] = sb[f], sa[f]
                score = (len(bad(line_seq(q, now=now))), j - i)
                for f in F: a[f], b[f] = sa[f], sb[f]
                if score[0] < len(k) and (best is None or score < best[0]): best = (score, a, b)
        if not best: break
        _, a, b = best; sa = {f: a.get(f) for f in F}
        for f in F: a[f] = b.get(f); b[f] = sa[f]
        for f in F:
            for r in (a, b):
                if r.get(f) is None: r.pop(f, None)
        out.append("M155 same person apart: swapped %s <-> %s" % (a["id"], b["id"]))
    for t, r in bad(line_seq(q, now=now)):
        out.append("M155 SAME PERSON BACK TO BACK: %s (%s) at %s follows the same person - no other clip to put between: make a clip of somebody else for a run before it" % (r["id"], person(r), t.strftime("%d %b %H:%M")))
    return out


WIN = 5000                                                      # app views that allow ONE more reel from the same episode


def one_per_podcast(q):
    """RULE 54 (owner, 26 Dec 2026): never all clips from one podcast, only the one that has "dum". Holds every waiting Facebook reel that is the second
    of its episode (exception: the first one passed WIN views, then exactly one more), and every podcast reel without the written dum test. Returns the ids it held."""
    R = q.get("reels", []); fb = lambda r: "facebook" in (r.get("platforms") or []); done, kept, held = {}, {}, []
    for r in R + q.get("archive", []):
        if r.get("fb_done") and episode(r): done.setdefault(episode(r), []).append(r)
    for r in sorted([r for r in R if r.get("approved") and fb(r) and not r.get("fb_done") and not r.get("posted")], key=lambda r: r.get("order", 999)):
        k = episode(r)
        if not k: continue
        n = len(done.get(k, [])) + len(kept.get(k, [])); best = max([x.get("fb_views") or 0 for x in done.get(k, [])] + [0]); d = r.get("dum") or {}
        why = "no dum test in the entry (dum: line, feel, retell, person)" if not all(d.get(x) for x in ("line", "feel", "retell", "person")) else "" if n == 0 or (n == 1 and best >= WIN) else "%d reel(s) of the same episode already, best %d views" % (n, best)
        if r.get("owner_second") and "same episode" in why and n == 1: why = ""     # he allowed a SECOND clip of this one episode himself (his words stand in the field)
        if "same episode" in why and n >= 2 and person(r) and person(r) in str(r.get("owner_more", "")).lower(): why = ""
        # M155 (1 Jan 2027): on 31 Dec a general order for the night ("reel skip nahi honi chahiye") was written into owner_second and let the 3rd AND
        # 4th clip of FO584 (Mel Robbins) through, after its 2nd clip had been a KILL (mel_regret 432). owner_second now opens only the 2nd clip;
        # a 3rd+ needs owner_more = his words that NAME this person.
        if why: r["approved"] = False; r["reserve"] = True; r["hold_note"] = "RESERVE (RULE 54, one podcast = one clip): " + why; held.append(r["id"])
        else: kept.setdefault(k, []).append(r)
    return held


def save(q, path=QUEUE):
    normalize(q)
    h = one_per_podcast(q)
    if h: print("RULE 54, held back:", ", ".join(h))
    try:
        for x in apart(q): print(x)                          # M155: same person never twice in a row
    except Exception as e: print("M155 apart check failed:", e)
    try:                                                     # RULE 55: music under CC BY 4.0 needs its credit line in the caption
        import bgm
        for r in q.get("reels", []):
            if r.get("bgm") in bgm.LIB and not r.get("posted") and not r.get("fb_done") and "incompetech" not in (r.get("caption") or ""):
                c = r["caption"].rstrip().split("\n"); i = next((i for i in range(len(c) - 1, -1, -1) if not c[i].startswith("#")), len(c) - 1) + 1; r["caption"] = "\n".join(c[:i] + [bgm.credit(r["bgm"])] + c[i:])
    except ImportError: pass
    ind = _indent(path)
    with open(path, "w") as f:
        json.dump(q, f, indent=ind, ensure_ascii=False)
    return ind


if __name__ == "__main__":
    import sys
    if "--fix" in sys.argv:          # python3 tools/queue_io.py --fix  = normalize every timestamp in queue.json
        q = load(); f = normalize(q)
        if f:
            save(q)
        print("\n".join(f) or "all timestamps canonical")
    else:
        print("queue.json indent:", _indent(QUEUE))
