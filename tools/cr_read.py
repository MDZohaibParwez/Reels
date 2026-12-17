#!/usr/bin/env python3
"""cr_read.py - ALL our Content Rewards submissions as JSON (LESSONS M122, 2026-12-18).

    python3 tools/cr_read.py <cdp_url> cr.json      # browser already logged in (code login)
    python3 tools/metrics.py rows.json --page page.json --cr cr.json

The submissions page only draws part of the list (19 of 76 tiles), so this reads the JSON the page itself loads: post url, live
views, status, review state, views needed before a clip pays. Read-only: it only opens the submissions page.
"""
import json, os, sys
from playwright.sync_api import sync_playwright

API = "https://contentrewards.com/api/submission/submissions?limit=50&creatorView=true&retainer=false&status="


def main():
    cdp, out = sys.argv[1], sys.argv[2]
    p = sync_playwright().start()
    pg = p.chromium.connect_over_cdp(cdp).contexts[0].pages[0]
    pg.goto("https://contentrewards.com/c/submissions"); pg.wait_for_timeout(5000)
    if "/login" in pg.url:
        print("NOT LOGGED IN"); sys.stdout.flush(); os._exit(2)
    subs, n = {}, {}
    for st in ("pending", "approved", "rejected"):
        cur = None
        for _ in range(20):
            u = API + st + (f"&cursor={cur}" if cur else "")
            j = pg.evaluate("u => fetch(u, {credentials: 'include'}).then(r => r.json())", u)
            for s in j.get("data") or []:
                subs[s["id"]] = s; n[st] = n.get(st, 0) + 1
            cur = (j.get("pagination") or {}).get("nextCursor")
            if not cur:
                break
    json.dump(list(subs.values()), open(out, "w"))
    print(len(subs), "submissions", n); sys.stdout.flush()
    os._exit(0)      # never close the shared remote browser


if __name__ == "__main__":
    main()
