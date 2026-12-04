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
import argparse, json, os, re, statistics, sys
from datetime import datetime, timezone

COLS = ["ts", "url", "views", "reach", "avg_watch_s", "skip_rate"]


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def camp_key(campaign):
    """'Carvana Radiovana (Clipping Culture...)' -> 'carvana'; 'Cal.com Bailey...' -> 'cal.com'."""
    m = re.match(r"\s*([\w.]+)", campaign or "")
    return m.group(1).lower() if m else "?"


def auto_pause(low_reach, status_file, now, dry):
    """M44 (2026-12-04): a campaign whose reels IG does not distribute (>= 2 reels AND >= half of its reels with reach < 50 after >= 12 h)
    is paused in campaign_status.json, so precheck.py blocks new reels for it. Owner must find the cause first."""
    try:
        st = json.load(open(status_file))
    except Exception:
        st = {"campaigns": {}}
    msgs = []
    for key, reels in low_reach.items():
        old = [x for x in reels if x[2] >= 12]
        bad = [x for x in old if x[1] < 50]
        c = st["campaigns"].get(key, {})
        # share test: BOXABL has 2 low-reach reels out of 29 (high skip, normal) - that is not a distribution block
        if len(bad) >= 2 and len(bad) >= 0.5 * len(old) and c.get("status") != "paused" and not c.get("keep_active"):
            st["campaigns"][key] = dict(c, status="paused", since=now.strftime("%Y-%m-%d"),
                                        match=c.get("match") or [key],
                                        reason="auto (metrics.py): low reach " + ", ".join(f"{i} reach {r} @{h}h" for i, r, h in bad))
            msgs.append(f"CAMPAIGN PAUSED: {key} ({len(bad)} reels reach < 50 after 12 h) -> campaign_status.json; tell the owner")
    if msgs and not dry:
        open(status_file, "w").write(json.dumps(st, indent=2, ensure_ascii=False) + "\n")
    return msgs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rows"); ap.add_argument("--queue", default="queue.json"); ap.add_argument("--dry", action="store_true")
    ap.add_argument("--campaign-status", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "campaign_status.json"))
    a = ap.parse_args()
    data = json.load(open(a.rows))
    rows = data["rows"] if isinstance(data, dict) else data
    q = json.load(open(a.queue))
    by = {r.get("post_url", "").rstrip("/"): r for r in q["reels"] if r.get("post_url")}
    now = datetime.now(timezone.utc)
    out, alerts, low_reach = [], [], {}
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
        low_reach.setdefault(camp_key(r.get("campaign", "")), []).append((r["id"], reach, round(age)))
    print(f"{'reel':45} views reach skip%  watch  age_h  edit")
    for o in sorted(out, key=lambda o: (o[3] is None, o[3] or 0)):
        print(f"{o[0]:45} {o[1]:5} {o[2]:5} {o[3] if o[3] is not None else '-':>5} {o[4] or 0:6.1f} {o[5]:5}  {o[6]}")
    mature = [o for o in out if o[5] >= 48 and o[3] is not None]
    if mature:
        print(f"\nmature (>=48h) n={len(mature)}: median views {statistics.median(o[1] for o in mature)}, "
              f"median skip {statistics.median(o[3] for o in mature)}%")
    alerts += auto_pause(low_reach, a.campaign_status, now, a.dry)
    for al in alerts:
        print(al)
    if not a.dry:
        open(a.queue, "w").write(json.dumps(q, indent=1, ensure_ascii=False) + "\n")
        print("queue.json updated")


if __name__ == "__main__":
    main()
