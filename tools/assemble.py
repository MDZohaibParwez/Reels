#!/usr/bin/env python3
"""Assemble a multi-cut source edit: list of pieces, each with audio from one source and
picture from the same or a b-roll source. Output: square/portrait intermediate for render2.

plan.json: {"size": [1080,1080], "pieces": [
  {"a": "elon.mp4", "s": 9.8, "e": 13.4, "v": "enes8.mp4", "vs": 33.0, "crop": "488:488:199:0"}, ...]}
"v"/"vs" optional (default: same as audio). "crop" optional per source (w:h:x:y before scaling).
"""
import json, subprocess, sys, os, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from footage_id import same, canon, fp

plan = json.load(open(sys.argv[1])); out = sys.argv[2]
# 2026-11-25 (LESSONS M14): footage memory. Every reel's audio ranges are logged in footage_used.json so a later
# run can't silently re-cut a moment that already went out. Pass the reel id as argv[3] to record it.
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "footage_used.json")
used = json.load(open(LOG)) if os.path.exists(LOG) else []
reel = sys.argv[3] if len(sys.argv) > 3 else None
for p in plan["pieces"]:
    src = os.path.basename(p["a"])
    for u in used:
        if same(u, p["a"]) and u["reel"] != reel and min(p["e"], u["e"]) - max(p["s"], u["s"]) > 1.0:
            print(f"OVERLAP: {src} {p['s']}-{p['e']} already used in {u['reel']} ({u['s']}-{u['e']}) -> pick a new moment",
                  file=sys.stderr)
W, H = plan["size"]
# 2026-12-17 (M120): every piece ended up to 1 frame + 1 AAC packet (~23 ms) longer than planned -> 0.19 s drift over 17 pieces, so captions, notes
# and SFX came early at the end of the reel. Pieces are now snapped to whole frames (plan.json is rewritten) and joined with PCM audio.
for p in plan["pieces"]: p["e"] = round(p["s"] + round((p["e"] - p["s"]) * 30) / 30, 4)
json.dump(plan, open(sys.argv[1], "w"))
tmp = tempfile.mkdtemp(); parts = []
for i, p in enumerate(plan["pieces"]):
    d = p["e"] - p["s"]
    vsrc = p.get("v", p["a"]); vs = p.get("vs", p["s"])
    crop = (f"crop={p['crop']}," if p.get("crop") else "")
    vf = f"{crop}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=30,format=yuv420p"
    f = os.path.join(tmp, f"p{i:02d}.mov"); parts.append(f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(vs), "-t", str(d + 0.3), "-i", vsrc,
                    "-ss", str(p["s"]), "-t", str(d + 0.3), "-i", p["a"],
                    "-map", "0:v", "-map", "1:a", "-vf", vf, "-af", "aresample=44100,aformat=channel_layouts=stereo",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-c:a", "pcm_s16le",
                    "-frames:v", str(round(d * 30)), "-t", f"{round(d * 30) / 30:.4f}", f], check=True)
# 2026-12-18 (M128): a piece that starts / ends 1-4 frames on the wrong side of a camera cut in the source shows a flash of the other shot (empty curtain,
# half a face). Find such cuts in the first / last 4 frames and hold the first / last good frame instead (sound untouched, so lip-sync stays).
import numpy as np
for i, f in enumerate(parts):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", "scale=36:64,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    g = np.frombuffer(raw, np.uint8).reshape(-1, 64 * 36).astype(np.float32); n = len(g)
    if n < 14: continue
    dd = np.abs(np.diff(g, axis=0)).mean(1); lim = max(16.0, 4 * (np.median(dd) + 1)); a0 = b0 = 0
    for k in range(0, 4):
        if dd[k] > lim: a0 = k + 1
        if dd[n - 2 - k] > lim: b0 = k + 1
    if a0 or b0:
        t = f[:-4] + "_x.mov"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf", f"trim=start_frame={a0}:end_frame={n - b0},setpts=PTS-STARTPTS,tpad=start={a0}:stop={b0}:start_mode=clone:stop_mode=clone",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-c:a", "copy", "-frames:v", str(n), t], check=True); parts[i] = t
        print(f"FLASH FRAMES fixed: piece {i} ({a0} at the start, {b0} at the end)", file=sys.stderr)
# 2026-12-03 (LESSONS M39): touring_elon 181.3 began on 4 black fade frames -> reel opened on black for 0.13 s and
# precheck still passed (hook text lifts YAVG, face check looks at the whole 0-1 s). Refuse any piece whose first
# frame is near-black; print where the picture really starts.
blk = []
for i, f in enumerate(parts):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-t", "1.0", "-vf", "scale=32:18,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    lum = [sum(raw[k:k + 576]) / 576 for k in range(0, len(raw) - 575, 576)]
    # 2026-12-08 (M65): dark studio footage (Founder Mindset, black backdrop) has a mean of ~20 on EVERY frame -> false
    # alarm on all pieces. Black = dark in absolute terms AND much darker than the rest of the piece's first second.
    if lum and lum[0] < 25 and (lum[0] < 8 or lum[0] < 0.5 * max(lum)):  # piece OPENS on black (a fade/transition)
        p = plan["pieces"][i]; first = next((k for k, v in enumerate(lum) if v >= 25), len(lum)); ok = first / 30
        blk.append(f"piece {i} starts on {first} black frames -> set s (and vs) to {p.get('vs', p['s']) + ok + 0.03:.2f}")
if blk and os.environ.get("ALLOW_BLACK") != "1":
    raise SystemExit("BLACK FRAMES: " + "; ".join(blk) + "  (fade-in from the source; ALLOW_BLACK=1 to override)")
lst = os.path.join(tmp, "l.txt")
open(lst, "w").write("".join(f"file '{x}'\n" for x in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out], check=True)
if reel:
    used = [u for u in used if u["reel"] != reel] + [{"reel": reel, "src": canon(p["a"]), "fp": fp(p["a"]), "s": p["s"], "e": p["e"]}
                                                    for p in plan["pieces"]]
    json.dump(used, open(LOG, "w"), indent=0)
print("assembled", out)
