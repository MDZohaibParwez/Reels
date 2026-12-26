#!/usr/bin/env python3
"""Two people from ONE wide shot, one above the other; whoever speaks gets the bigger half (owner 25 Dec 2026: reaction must be seen).
python3 tools/duo.py PLAN.json OUT.mp4 [--timeline] [--frames 0.2,3,...]
PLAN = talk.py plan, but ranges are [start, end, "A" or "B"] and   "people": {"A": [x, y], "B": [x, y]}   = middle of each FACE in source pixels,
"zoom": 2.75 (source pixel -> screen pixel; under 3 or it looks soft), "big": 960, "small": 630, "eye": 0.36 (face height inside its half)."""
import json, os, subprocess, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import talk, value_gate, share_gate
P = json.load(open(sys.argv[1])); out = sys.argv[2]; base = os.path.splitext(out)[0]; value_gate.enforce(P); share_gate.enforce(P); W, H, FPS = 1080, 1920, 30
a = np.fromfile(P["audio"], np.float32); words_all = json.load(open(P["words"])); Z = P.get("zoom", 2.75); big, small = P.get("big", 960), P.get("small", 630); c = cv2.VideoCapture(P["src"]); SW, SH = int(c.get(3)), int(c.get(4)); xm = P.get("xmax", 1) * SW


def half(f, who, h):
    x, y = P["people"][who]; w0, h0 = W / Z, h / Z; x0 = min(max(x - w0 / 2, 0), xm - w0); y0 = min(max(y - h0 * P.get("eye", .4), 0), SH - h0)
    return cv2.warpAffine(f, np.float32([[Z, 0, -x0 * Z], [0, Z, -y0 * Z]]), (W, h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)


pieces, words = [], []
for s, e, who, *kp in P["ranges"]:
    f = f"{base}_d{s:.2f}{who}.mov"; t0 = round(max(s - .7, 0), 2)
    if not os.path.exists(f):
        r = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(e + .9 - t0), "-i", P["src"], "-an", "-vf", f"fps={FPS}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", str(t0), "-t", str(e + .9 - t0), "-i", P["src"], "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "13", "-c:a", "pcm_s16le", f], stdin=subprocess.PIPE)
        while True:
            b = r.stdout.read(SW * SH * 3)
            if len(b) < SW * SH * 3: break
            g = np.frombuffer(b, np.uint8).reshape(SH, SW, 3); ha, hb = (big, small) if who == "A" else (small, big); o = np.zeros((H, W, 3), np.uint8); o[:ha] = half(g, "A", ha); o[ha:ha + hb] = half(g, "B", hb); o[ha - 3:ha + 3] = 255; o[ha + hb:] = o[ha + hb - 1]; w.stdin.write(o.tobytes())
        w.stdin.close(); w.wait()
    q = [(s, e)] if kp else talk.tighten(a, s, e, max(P.get("pause", 1.0), .8)); near = [r[0] for r in P["ranges"]], [r[1] for r in P["ranges"]]     # a cut inside a sentence: no overlap, no gap
    if e in near[0]: q[-1] = (q[-1][0], e)
    if s in near[1]: q[0] = (s, q[0][1])
    pieces += [dict(src=f, t0=t0, s=u, e=v, crop="1080:1920:0:0", part=len(pieces)) for u, v in q]
    for x in words_all:
        if s - (.1 if s not in near[1] else 0) <= x["s"] < e: x = dict(x); x["s"] = max(x["s"], q[0][0]); words.append(x)
S = dict(hold=1.7, end_len=1.9, headroom=330); S.update({k: v for k, v in P.items() if k not in ("src", "audio", "words", "ranges", "people", "zoom", "big", "small", "eye", "pause", "xmax")}); S.update(pieces=pieces, words=words); json.dump(S, open(base + ".spec.json", "w"), indent=1)
print(len(pieces), "pieces", round(sum(p["e"] - p["s"] for p in pieces), 1), "s")
if "--timeline" in sys.argv:
    t = 0.0
    for q in pieces: print("%5.1f - %5.1f  %s" % (t, t + q["e"] - q["s"], " ".join("%s@%.1f" % (x["w"], t + x["s"] - q["s"]) for x in words if q["s"] - .06 <= x["s"] < q["e"] - .04))); t += q["e"] - q["s"]
else: subprocess.run([sys.executable, os.path.join(HERE, "clean.py"), base + ".spec.json", out] + sys.argv[3:], check=True)
