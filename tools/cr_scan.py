#!/usr/bin/env python3
"""cr_scan.py - EVERY live Content Rewards campaign in ~1 min, no login (LESSONS M111, 2026-12-16).

    python3 tools/cr_scan.py [--min-left 300] [--all]     # IG campaigns; FB+IG first; '*' = talk / video-footage words

Discover's card list only showed ~100 of 787 campaigns (609 of them accepting + paying on Instagram) -> batches said "no
usable campaign". This reads sitemap-campaigns.xml and each public page (status, platforms, $/1K, budget left, blurb).
Hidden rules / footage links still need login + Join.
"""
import argparse, concurrent.futures as cf, html, re, subprocess
ap = argparse.ArgumentParser(); ap.add_argument("--min-left", type=float, default=300); ap.add_argument("--all", action="store_true")
a = ap.parse_args()
get = lambda u: subprocess.run(["curl", "-s", "--max-time", "40", u], capture_output=True, text=True, errors="ignore").stdout
urls = sorted(set(re.findall(r"https://contentrewards\.com/c/campaigns/[0-9a-f-]+", get("https://contentrewards.com/sitemap-campaigns.xml"))))
TALK = r"podcast|interview|episode|stand-?up|comed|documentar|movie|film|stream|keynote|founder|speech|boxing|vlog|show|tour|clip"
def one(u):
    t = get(u); t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    t = re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", t)))
    if "Status: Accepting" not in t: return None
    p = re.search(r"Platforms: ([^.]*)\.", t); p = p.group(1) if p else ""
    b = re.search(r"\$([\d,.]+) of \$[\d,.]+ budget left", t); left = float(b.group(1).replace(",", "")) if b else -1
    rate = re.search(r"pays creators (.{0,40}?) per", t); blurb = t.split("Status: Accepting clips.")[-1][:170].strip()
    if "Instagram" not in p or 0 <= left < a.min_left: return None
    return ("Facebook" in p, bool(re.search(TALK, blurb, re.I)), left, rate.group(1) if rate else "?", p, u, blurb)
with cf.ThreadPoolExecutor(4) as ex: rows = [r for r in ex.map(one, urls) if r]
rows.sort(key=lambda r: (-r[0], -r[1], -r[2])); print(len(urls), "campaigns,", len(rows), "accepting + Instagram")
for fb, talk, left, rate, p, u, blurb in rows:
    if a.all or fb or talk: print(f"{'IG+FB' if fb else 'IG   '} {'*' if talk else ' '} ${left:>7.0f} {rate:<14} {u.split('/')[-1]} {blurb}")
