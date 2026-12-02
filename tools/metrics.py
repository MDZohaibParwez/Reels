#!/usr/bin/env python3
"""Ingest Instagram reel metrics (Metricool) into queue.json and print the daily-review table.

Step 1 (MCP, not callable from here): Metricool getAnalyticsDataByMetrics
    brandId 8249015 (mictalkclips), from = first post date, to = now,
    metrics ["IGRE02","IGRE06","IGRE23","IGRE11","IGRE24","IGRE30"]
    (date-time, reel url, views, reach, avg watch time s, skip rate % = swiped away in the first 3 s)
    -> save the "rows" list (or the whole response) as rows.json
Step 2: python3 tools/metrics.py rows.json [--queue queue.json] [--dry]
    writes views / reach / skip_rate / avg_watch_s / views_checked_at into every queue reel matched by post_url,
    prints reels sorted by skip rate + medians per group, and flags reels with reach 0 after 3 h (= not distributed).

Why (LESSONS M37, 2026-12-03): Content Rewards view counts == Instagram views, but Metricool also gives the skip
rate, which explains views (r = -0.84 over 27 reels). Judge every reel and every experiment on skip rate first.
"""
import argparse, json, statistics, sys
from datetime import datetime, timezone

COLS = ["ts", "url", "views", "reach", "avg_watch_s", "skip_rate"]


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rows"); ap.add_argument("--queue", default="queue.json"); ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    data = json.load(open(a.rows))
    rows = data["rows"] if isinstance(data, dict) else data
    q = json.load(open(a.queue))
    by = {r.get("post_url", "").rstrip("/"): r for r in q["reels"] if r.get("post_url")}
    now = datetime.now(timezone.utc)
    out, alerts = [], []
    for row in rows:
        d = dict(zip(COLS, row))
        r = by.get(str(d["url"]).rstrip("/"))
        if not r:
            print("not in queue:", d["url"]); continue
        posted = datetime.strptime(d["ts"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        age = (now - posted).total_seconds() / 3600
        views, reach = int(num(d["views"]) or 0), int(num(d["reach"]) or 0)
        r.update(views=views, reach=reach, skip_rate=num(d["skip_rate"]), avg_watch_s=num(d["avg_watch_s"]),
                 views_checked_at=now.strftime("%Y-%m-%dT%H:%M:%SZ"))
        if reach == 0 and age >= 3:
            alerts.append(f"ZERO REACH after {age:.0f}h: {r['id']} {d['url']} -> check the reel in the IG app "
                          f"(Account Status / not eligible for recommendation / branded content)")
        out.append((r["id"], views, reach, r["skip_rate"], r["avg_watch_s"], round(age), r.get("edit", "")))
    print(f"{'reel':45} views reach skip%  watch  age_h  edit")
    for o in sorted(out, key=lambda o: (o[3] is None, o[3] or 0)):
        print(f"{o[0]:45} {o[1]:5} {o[2]:5} {o[3] if o[3] is not None else '-':>5} {o[4] or 0:6.1f} {o[5]:5}  {o[6]}")
    mature = [o for o in out if o[5] >= 48 and o[3] is not None]
    if mature:
        print(f"\nmature (>=48h) n={len(mature)}: median views {statistics.median(o[1] for o in mature)}, "
              f"median skip {statistics.median(o[3] for o in mature)}%")
    for al in alerts:
        print(al)
    if not a.dry:
        open(a.queue, "w").write(json.dumps(q, indent=2, ensure_ascii=False) + "\n")
        print("queue.json updated")


if __name__ == "__main__":
    main()
