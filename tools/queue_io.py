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
        if r.get("owner_second") and "same episode" in why: why = ""        # he allowed a second clip of this one episode himself (his words stand in the field)
        if why: r["approved"] = False; r["reserve"] = True; r["hold_note"] = "RESERVE (RULE 54, one podcast = one clip): " + why; held.append(r["id"])
        else: kept.setdefault(k, []).append(r)
    return held


def save(q, path=QUEUE):
    normalize(q)
    h = one_per_podcast(q)
    if h: print("RULE 54, held back:", ", ".join(h))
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
