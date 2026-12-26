#!/usr/bin/env python3
"""Views of our own Facebook reels, read from their public page (closes M139: Metricool has no Facebook page, Zapier gives no insights).

    python3 tools/fb_views.py [--write]      prints id, age in hours, views AS THE APP SHOWS THEM (plays), and Facebook's smaller counter. --write saves fb_views (app number), fb_views_small and fb_views_at in queue.json (kill/double of RULE 49)
    python3 tools/fb_views.py --hold         HOLD = small counter / app number, the Facebook stand-in for "did not swipe away" (M144, 27 Dec 2026), per lane, from the saved numbers

M144: the small counter grows late (evy_phone_rang 3 of 37 = 0.08 @1 h, 116 of 257 = 0.45 @7 h), so HOLD is only read at >= 12 h.
Clips at >= 12 h: 0.42-0.64; our two lowest clips 0.21 / 0.27; own films 0.07 / 0.18 at the same number of plays (~250).
"""
import glob, json, re, subprocess, sys, tempfile, time

Q = "queue.json"


def read(vid):
    """-> (the number the Facebook app shows = plays, time of the post, the smaller number = "video_view_count").
    26 Dec 2026: the owner saw 52,000 on mel_husband while we reported 26,402. Facebook keeps two counters and the app shows the bigger one ("play_count").
    The page also carries the counters of OTHER reels, so the number is only taken when it stands behind the id of this video."""
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run(["yt-dlp", "-J", "--write-pages", "--no-warnings", f"https://www.facebook.com/reel/{vid}"], capture_output=True, text=True, timeout=90, cwd=d)
        page = "".join(open(f, errors="ignore").read() for f in glob.glob(d + "/*.dump"))
    m = re.search(r'"id":"%s"\},"video_view_count":(\d+)(?:(?!"associated_video").){0,600}?"play_count":(\d+)' % vid, page, re.S)
    try: j = json.loads(r.stdout); t, small = j.get("timestamp"), j.get("view_count")
    except Exception: t, small = None, None
    if m: return int(m.group(2)), t, int(m.group(1))
    return None, t, small


def put(r, got, at):
    """app number if the page shows it; otherwise only the small counter (it is about half of the app number), never mixed up"""
    n, _, small = got
    if n is not None: r["fb_views"], r["fb_views_at"] = n, at
    if small is not None: r["fb_views_small"] = small
    if n and small is not None: r["fb_hold"] = round(small / n, 2)
    return n is not None


HOLD_LOW, HOLD_AGE, HOLD_MIN_PLAYS = 0.25, 12, 100      # M144


def age_h(r):
    from queue_io import parse_ts; from datetime import datetime, timezone
    t = parse_ts(r.get("posted_at")); return (datetime.now(timezone.utc) - t).total_seconds() / 3600 if t else None


def measured_hold(r):
    """HOLD of a reel only when it can be trusted: >= 12 h old, >= 100 plays. Otherwise None."""
    h, n, s = age_h(r), r.get("fb_views"), r.get("fb_views_small")
    if h is None or h < HOLD_AGE or not n or n < HOLD_MIN_PLAYS or s is None: return None
    return round(s / n, 2)


def hold_report(q):
    """lines: median HOLD of own films vs clips, and every measured reel under HOLD_LOW (M144). metrics.py prints them."""
    import statistics; G = {"own film": [], "clip": []}; low = []
    for r in q["reels"] + q.get("archive", []):
        x = measured_hold(r)
        if x is None: continue
        G["own film" if r.get("own") else "clip"].append(x)
        if x < HOLD_LOW: low.append(f"{r['id']} {x:.2f} ({r['fb_views_small']} of {r['fb_views']} @{age_h(r):.0f}h)")
    out = ["FB HOLD (small / app counter, >= 12 h, >= 100 plays; M144): " + " · ".join(f"{g} median {statistics.median(L):.2f} (n={len(L)})" for g, L in G.items() if L)]
    if low: out.append(f"LOW HOLD < {HOLD_LOW} (viewers swipe away in the first seconds): " + " · ".join(low))
    return out


def fill(q):
    """For metrics.py: puts fb_views into the queue that is open in memory. Returns how many were read; never stops the caller."""
    n = 0
    for r in q["reels"] + q.get("archive", []):
        if not r.get("fb_video_id"): continue
        try: n += put(r, read(r["fb_video_id"]), time.strftime("%Y-%m-%d %H:%M"))
        except Exception: pass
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


if __name__ == "__main__" and "--hold" in sys.argv:
    sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__))); print("\n".join(hold_report(json.load(open(Q))))); sys.exit(0)

if __name__ == "__main__" and "--ab" in sys.argv:
    sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__))); ab(json.load(open(Q))); sys.exit(0)

if __name__ == "__main__":
    q = json.load(open(Q)); now = time.time(); rows = []; got = {}; last = int(sys.argv[sys.argv.index("--last") + 1]) if "--last" in sys.argv else 10 ** 6
    L = sorted([r for r in q["reels"] + q.get("archive", []) if r.get("fb_video_id")], key=lambda r: str(r.get("fb_posted_at") or r.get("posted_at") or ""), reverse=True)[:last]
    for r in L:
        v = r["fb_video_id"]
        if v in got: continue
        got[v] = read(v); n, t, small = got[v]; rows.append((t or 0, r["id"], v, n, small, (now - t) / 3600 if t else None)); time.sleep(1.5)
    for t, i, v, n, small, h in sorted(rows): print(f"{i[:46]:46} {v:18} {'?' if h is None else round(h):>5} h  {'?' if n is None else n:>7} views in the app  (small counter {'?' if small is None else small}{'' if not (n and small is not None) else f', hold {small / n:.2f}' + ('' if h and h >= HOLD_AGE else ' young')})")
    print("together:", f"{sum(x[3] or 0 for x in rows):,}", "views in the app")
    if "--write" in sys.argv:
        q = json.load(open(Q)); at = time.strftime("%Y-%m-%d %H:%M")
        for r in q["reels"] + q.get("archive", []):
            if r.get("fb_video_id") in got: put(r, got[r["fb_video_id"]], at)
        import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from queue_io import save; save(q)      # keeps the indent of the file (M86): indent=1 here made a 9,396-line diff on 26 Dec
