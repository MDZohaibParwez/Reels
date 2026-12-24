#!/usr/bin/env python3
"""LANE GATE (M138, 2026-12-25, CODE): an approved reel only stays in the INSTAGRAM lane if it PASSES precheck.py without --fb.

Why: RULE 42 says "after the render: technical check only (precheck.py)". On 24 Dec two clean.py reels were approved for both lanes
without that check: elon_10_percent went to Instagram with 4 FAILs (0-3 s action 5.1, no grade report, no slot, 0 context notes)
and got reach 0 @12 h; michelle_too_high was next in the Instagram lane with the same FAILs. Since 14 Dec Instagram reels WITHOUT our
context notes were distributed 0 of 7 times, WITH notes 3 of 3 (RULE 26). The posters are scheduled-task prompts (no code here),
so the gate works on the data they read: a failing reel loses "instagram" from "platforms" (Facebook is untouched - RULE 42:
an Instagram number may never stop Facebook) and gets "ig_blocked" = the FAIL lines + time. Re-render, run this again, and it
comes back only by hand ("platforms" += instagram) after a PASS.

    python3 tools/lane_gate.py            # check + write queue.json
    python3 tools/lane_gate.py --dry      # only print
Runs automatically at the end of tools/metrics.py (daily review). Batch runs: run it right after approving reels.
"""
import json, os, re, subprocess, sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from queue_io import load, save, parse_ts

# Gates that do not apply to the RULE 42 Instagram lane: "ig_order" + the 08:52 / 12:52 poster runs ARE the slot.
LANE_IGNORE = ("queue slot set",)


def ig_fails(r):
    """FAIL lines of precheck.py (Instagram mode) for one queue reel; None if the file is missing."""
    f = os.path.join(ROOT, r.get("file") or f"clips/{r['id']}.mp4")
    if not os.path.exists(f):
        return None
    cmd = [sys.executable, os.path.join(HERE, "precheck.py"), f, "--queue", os.path.join(ROOT, "queue.json")]
    if r.get("caption"):
        cmd += ["--caption", r["caption"]]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=600, cwd=ROOT).stdout
    fails = [l[5:].strip() for l in out.splitlines() if l.startswith("FAIL ")]
    if r.get("ig_order") is not None:
        fails = [x for x in fails if not x.lower().startswith(LANE_IGNORE)]
    return fails


def main():
    dry = "--dry" in sys.argv
    q = load(os.path.join(ROOT, "queue.json"))
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    changed = []
    for r in q["reels"]:
        plats = [p.lower() for p in r.get("platforms") or []]
        if not r.get("approved") or r.get("hold") or "instagram" not in plats or r.get("ig_done") or r.get("ig_media_id"):
            continue
        fails = ig_fails(r)
        if fails is None:
            print(f"LANE GATE: {r['id']} file missing - left alone"); continue
        if not fails:
            print(f"LANE GATE PASS: {r['id']} stays in the Instagram lane"); continue
        print(f"LANE GATE BLOCK (M138): {r['id']} out of the Instagram lane - " + " | ".join(fails))
        r["platforms"] = [p for p in r["platforms"] if p.lower() != "instagram"]
        r["ig_blocked"] = {"at": now, "fails": fails, "by": "tools/lane_gate.py (M138)"}
        if r["platforms"] and all(r.get({"facebook": "fb_done", "youtube": "yt_done"}.get(p.lower(), p.lower() + "_done")) for p in r["platforms"]) and not r.get("posted"):
            r["posted"] = True            # Facebook already done -> nothing left to post
            r.setdefault("posted_at", (parse_ts(r.get("fb_posted_at")) or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ"))
        changed.append(r["id"])
    if changed and not dry:
        save(q, os.path.join(ROOT, "queue.json"))
    print(f"LANE GATE: {len(changed)} reel(s) moved out of the Instagram lane" + (" (dry)" if dry else ""))


if __name__ == "__main__":
    main()
