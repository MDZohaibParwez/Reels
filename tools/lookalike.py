#!/usr/bin/env python3
"""lookalike.py - does this reel LOOK like one we just posted? (LESSONS M108, 2026-12-16)

    python3 tools/lookalike.py clips/<file>.mp4 [--queue queue.json]      -> similarity to every IG reel of the last 7 days

Signature = 4 frames (4.0 s, 35 %, 60 %, 80 %; the hook/first seconds are skipped because the text layout is always ours), each
shrunk to 18x32 RGB, mean removed, normalised. Similarity = median over our frames of the best cosine match in the other reel
(1.0 = same shot, same crop; different scene/person/framing = 0.2-0.6).

Why (Measured, 44 reels posted since 2 Dec): similarity >= 0.70 to a reel posted in the 7 days before -> 7/9 got ZERO reach;
< 0.70 -> 9/35 (Fisher p = 0.007, threshold picked after seeing the data). Counter-evidence: Nov BOXABL reels >= 0.70 were never
zero. So this is a hypothesis under test, not a proven cause - see the M108 verdict rule in LESSONS.
The fix for a FAIL is REAL variety (another scene, person, framing, b-roll-led cut) - never mirroring, filters or noise.
"""
import argparse, json, os, re, subprocess, sys
from datetime import datetime, timedelta

import numpy as np

W, H = 18, 32
_cache = {}


def signature(f):
    f = os.path.abspath(f)
    if f in _cache:
        return _cache[f]
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                             capture_output=True, text=True, check=True).stdout)
    out = []
    for t in (4.0, d * .35, d * .6, d * .8):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", f, "-frames:v", "1", "-vf",
                              f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(raw) == W * H * 3:
            g = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(float)
            g = g - g.mean((0, 1))
            out.append(g.ravel() / (np.linalg.norm(g) + 1e-6))
    if not out:
        raise RuntimeError(f"no frames read from {f}")
    _cache[f] = out
    return out


def similarity(a, b):
    return float(np.median([max(float(u @ v) for v in b) for u in a]))


def ist(r):
    """When the reel is/was on IG, in IST: real post time, else its slot, else None."""
    if r.get("posted_at"):
        from queue_io import parse_ts      # M128: tolerant of "2026-12-22 17:58 IST"
        d = parse_ts(r["posted_at"])
        if d:
            return d.replace(tzinfo=None) + timedelta(minutes=330)
    m = re.match(r"(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})", r.get("slot") or "")
    return datetime.strptime(" ".join(m.groups()), "%Y-%m-%d %H:%M") if m else None


def on_ig(r):
    return "instagram" in [p.lower() for p in r.get("platforms", ["instagram"])]


def neighbours(f, own, others, root, days=7):
    """[(similarity, id)] vs IG reels posted (or approved for a slot) in the `days` before this reel goes out, most similar first."""
    when = ist(own or {}) or datetime.utcnow() + timedelta(minutes=330)
    res, sig = [], signature(f)
    for r in others:
        t = ist(r)
        p = os.path.join(root, r.get("file") or "")
        if not (r.get("posted") or r.get("approved")) or not on_ig(r) or t is None or not os.path.isfile(p):
            continue
        if timedelta(0) < when - t <= timedelta(days=days):
            res.append((round(similarity(sig, signature(p)), 2), r.get("id")))
    return sorted(res, reverse=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file"); ap.add_argument("--queue", default="queue.json"); ap.add_argument("--days", type=int, default=7)
    a = ap.parse_args()
    reels = json.load(open(a.queue))["reels"]
    me = os.path.basename(a.file)
    own = next((r for r in reels if os.path.basename(r.get("file", "")) == me), None)
    for s, i in neighbours(a.file, own, [r for r in reels if r is not own], os.path.dirname(os.path.abspath(a.queue)), a.days):
        print(f"{s:.2f}  {i}")


if __name__ == "__main__":
    sys.exit(main())
