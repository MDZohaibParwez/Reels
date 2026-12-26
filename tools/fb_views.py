#!/usr/bin/env python3
"""Views of our own Facebook reels, read from their public page (closes M139: Metricool has no Facebook page, Zapier gives no insights).

    python3 tools/fb_views.py [--write]      prints id, age in hours, views, views an hour. --write saves fb_views + fb_views_at in queue.json (kill/double of RULE 49)
"""
import json, subprocess, sys, time

Q = "queue.json"


def read(vid):
    r = subprocess.run(["yt-dlp", "-J", "--no-warnings", f"https://www.facebook.com/reel/{vid}"], capture_output=True, text=True, timeout=90)
    try: d = json.loads(r.stdout); return d.get("view_count"), d.get("timestamp")
    except Exception: return None, None


def fill(q):
    """For metrics.py: puts fb_views into the queue that is open in memory. Returns how many were read; never stops the caller."""
    n = 0
    for r in q["reels"] + q.get("archive", []):
        if not r.get("fb_video_id"): continue
        try: v = read(r["fb_video_id"])[0]
        except Exception: v = None
        if v is not None: r["fb_views"], r["fb_views_at"] = v, time.strftime("%Y-%m-%d %H:%M"); n += 1
    return n


def ab(q):
    """--ab: views of every A/B group (queue field ab_test) at the same age, from the last reading (M141, 26 Dec 2026).
    Views an hour is only fair between reels of similar age; judge after 24 h, verdict after 48 h (RULE 50.8)."""
    import statistics; from queue_io import parse_ts; from datetime import datetime, timezone
    G = {}
    for r in q["reels"]:
        g, t, v = r.get("ab_test"), parse_ts(r.get("posted_at")), r.get("fb_views")
        if not g or not t or v is None: continue
        h = (datetime.now(timezone.utc) - t).total_seconds() / 3600; G.setdefault(g, []).append((r["id"], round(h), v))
    for g, L in sorted(G.items()):
        ok = [v for i, h, v in L if h >= 24]
        print(f"{g:6} n={len(L)} | >= 24 h: n={len(ok)} median {statistics.median(ok) if ok else '-'} | " + " · ".join(f"{i[11:]} {v} @{h}h" for i, h, v in L))


if __name__ == "__main__" and "--ab" in sys.argv:
    sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__))); ab(json.load(open(Q))); sys.exit(0)

if __name__ == "__main__":
    q = json.load(open(Q)); now = time.time(); rows = []; got = {}
    for r in q["reels"] + q.get("archive", []):
        v = r.get("fb_video_id")
        if not v or v in got: continue
        n, t = read(v); got[v] = (n, t); rows.append((t or 0, r["id"], v, n, (now - t) / 3600 if t else None)); time.sleep(1.5)
    for t, i, v, n, h in sorted(rows): print(f"{i[:46]:46} {v:18} {'?' if h is None else round(h):>5} h  {'?' if n is None else n:>7} views")
    if "--write" in sys.argv:
        q = json.load(open(Q)); at = time.strftime("%Y-%m-%d %H:%M")
        for r in q["reels"] + q.get("archive", []):
            n = got.get(r.get("fb_video_id"), (None, None))[0]
            if n is not None: r["fb_views"], r["fb_views_at"] = n, at
        import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from queue_io import save; save(q)      # keeps the indent of the file (M86): indent=1 here made a 9,396-line diff on 26 Dec
