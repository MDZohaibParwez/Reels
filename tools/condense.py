#!/usr/bin/env python3
"""Keep only the seconds a reel needs, before the slow upright step (a 5-minute part takes minutes, 40 s takes seconds).
python3 tools/condense.py IN.mp4 NAME OUT  "36.8-56.2,91.8-99.6,..."  [mute "49.64-49.86,..."]
needs NAME.words.json (podcast.py words); writes OUT.mp4, OUT.words.json, OUT.f32 and prints where each part starts now. mute = seconds of IN made silent (a swear word).
A part written as 111.95-129.65x5.5 runs 5.5 times faster and silent (music and a timer go over it); such parts can be joined with +, e.g. 204.6-215.8+221-223.9x4.8"""
import json, subprocess, sys
import numpy as np
src, name, out = sys.argv[1:4]; RAW = [r.partition("x") for r in sys.argv[4].split(",")]; M = [r.split("-") for r in sys.argv[5].split(",")] if len(sys.argv) > 5 else []
W = json.load(open(name + ".words.json")); fps = eval(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().strip(",")); R = []
for r, _, sp in RAW:
    for q in r.split("+"): a, b = (round(float(x) * fps) / fps for x in q.split("-")); R.append((a, b, float(sp or 1)))
cmd = ["ffmpeg", "-v", "error", "-y"]; g = []
for k, (a, b, sp) in enumerate(R):
    cmd += ["-ss", f"{a:.4f}", "-t", f"{b - a:.4f}", "-i", src]
    if sp != 1: n = round((b - a) / sp * fps); R[k] = (a, b, sp, n / fps); g.append(f"[{k}:v]setpts=(PTS-STARTPTS)/{sp},fps={fps:.6f},trim=end_frame={n},setpts=PTS-STARTPTS[v{k}];aevalsrc=0|0:s=48000:d={n / fps:.4f}[a{k}]"); continue
    R[k] = (a, b, 1, b - a); q = [(float(x) - a, float(y) - a) for x, y in M if a < float(x) < b]
    g.append(f"[{k}:v]setpts=PTS-STARTPTS[v{k}];[{k}:a]" + "".join(f"volume=0:enable='between(t,{x:.3f},{y:.3f})'," for x, y in q) + f"aresample=48000,apad,atrim=0:{b - a:.4f},asetpts=PTS-STARTPTS[a{k}]")
g.append("".join(f"[v{k}][a{k}]" for k in range(len(R))) + f"concat=n={len(R)}:v=1:a=1[v][a]")
subprocess.run(cmd + ["-filter_complex", ";".join(g), "-map", "[v]", "-map", "[a]", "-r", f"{fps:.6f}", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-c:a", "aac", "-b:a", "256k", out + ".mp4"], check=True)
t = 0.0; N = []
for a, b, sp, d in R:
    print("%7.2f - %7.2f  now %6.2f - %6.2f  %s" % (a, b, t, t + d, "(add %+.2f)" % (t - a) if sp == 1 else "x%s, silent" % sp))
    if sp == 1: N += [dict(w=w["w"], s=round(w["s"] - a + t, 2), e=round(min(w["e"], b) - a + t, 2)) for w in W if a - .02 <= w["s"] < b - .05]
    t += d
json.dump(N, open(out + ".words.json", "w")); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + ".mp4", "-vn", "-ar", "16000", "-ac", "1", "-f", "f32le", out + ".f32"], check=True)
