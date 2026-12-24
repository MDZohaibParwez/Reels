#!/usr/bin/env python3
"""Vertical picture that follows ONE speaker in wide footage (stage, town hall, podcast wide shot).
python3 tools/follow.py IN.mp4 START END OUT.mp4 [--x 0.5] [--top 0] [--height 1.0]
--x = where the speaker's face is at the first frame (0..1 of the width); --top / --height = part of the picture height to use.
Writes 1080x1920, 29.97/30 fps as in the source, sound copied. The camera path is smoothed, so it glides and never shakes."""
import argparse, os, subprocess, sys
import cv2, numpy as np

A = argparse.ArgumentParser(); A.add_argument("src"); A.add_argument("s", type=float); A.add_argument("e", type=float); A.add_argument("out")
A.add_argument("--x", type=float, default=.5); A.add_argument("--xmax", type=float, default=1, help="right edge of the cut never goes beyond this share of the width (keeps a channel logo out)"); A.add_argument("--top", type=float, default=0); A.add_argument("--height", type=float, default=1); A.add_argument("--face", type=float, default=.2, help="face height as a share of the picture height; other sizes (crowd) are ignored"); a = A.parse_args()
tmp = a.out + ".src.mkv"
if not os.path.exists(tmp):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.s), "-t", str(a.e - a.s), "-i", a.src, "-map", "0:v:0", "-map", "0:a:0", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", "-c:a", "pcm_s16le", tmp], check=True)
c = cv2.VideoCapture(tmp); fps = c.get(5); F = []
while True:
    ok, f = c.read()
    if not ok: break
    F.append(f)
h, w = F[0].shape[:2]; top = int(a.top * h); ch = int(a.height * h); cw = ch * 9 / 16
det = cv2.FaceDetectorYN_create(os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "face_detection_yunet_2023mar.onnx"), "", (int(w * .4), h), .45, .3, 50)
H = lambda f: cv2.calcHist([f[::4, ::4]], [0, 1, 2], None, [6, 6, 6], [0, 256] * 3)
px, pw, T, X, C = a.x * w, a.face * h, [], [], []
for i in range(0, len(F), 4):
    x0 = int(np.clip(px - w * .2, 0, w * .6)); r = det.detect(F[i][:, x0:x0 + int(w * .4)])[1]; best = None
    for d in (r if r is not None else []):
        fx, fw = x0 + d[0] + d[2] / 2, d[3]                 # width of a face in profile changes, its height does not
        if not .72 < fw / pw < 1.4: continue
        cost = abs(fx - px) / w * 5 + abs(fw - pw) / pw
        if best is None or cost < best[0]: best = (cost, fx, fw)
    cut = i and cv2.compareHist(H(F[i]), H(F[max(i - 4, 0)]), 0) < .55
    if cut: C.append(i)
    if best and (abs(best[1] - px) < w * .07 or cut): px, pw = best[1], .8 * pw + .2 * best[2]; T.append(i); X.append(px)
if not X: sys.exit("no face found: give --x")
n = np.arange(len(F)); x = np.interp(n, T, X); out = np.empty_like(x)
for s, e in zip([0] + C, C + [len(F)]):                  # smooth inside one camera shot only
    k = min(int(fps * 1.2) | 1, max(e - s, 1) | 1); g = np.hanning(k + 2)[1:-1]; g /= g.sum(); p = np.pad(x[s:e], k // 2, mode="edge"); out[s:e] = np.convolve(p, g, "valid")[:e - s]
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(fps), "-i", "-", "-i", tmp, "-map", "0:v", "-map", "1:a", "-vf", "unsharp=5:5:0.55:3:3:0",
                      "-c:v", "libx264", "-preset", "veryfast", "-crf", "13", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-shortest", a.out], stdin=subprocess.PIPE)
z = 1920 / ch
for f, cx in zip(F, out):
    l = float(np.clip(cx - cw / 2, 0, min(w, a.xmax * w) - cw))
    p.stdin.write(cv2.warpAffine(f, np.float32([[z, 0, -l * z], [0, z, -top * z]]), (1080, 1920), flags=cv2.INTER_CUBIC).tobytes())
p.stdin.close(); p.wait(); print(a.out, len(F), "frames", "faces", len(X), "of", (len(F) + 3) // 4, "cuts", C, "x %.2f-%.2f" % (x.min() / w, x.max() / w), "face px", round(pw or 0))
