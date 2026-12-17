"""autokf.py - face-tracked crop for assemble.py straight from the 4K / 1080p source (2026-12-18, M123). facetrack.py needs a 1920x1080 intermediate and then
enlarges a 607 px window; on 4K footage that throws the sharpness away. autokf finds the speaker's face in the source every 0.1 s and returns a keyframed crop string.

    from autokf import track
    {"a": src, "s": 10, "e": 12, "crop": track(src, 10, 12, w=1080, h=1920, side="left", face_y=.30)}

side: "left" | "right" | "big" (which face when 2 people are in the shot) · w x h = window in source pixels (smaller = tighter) · face_y = where the face centre
sits in the window (0-1) · ymax = last source row that may be shown (cut burned subtitles off)."""
import os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cropkf import kf
MODEL = [f for r, _, fs in os.walk(os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")) for f in [os.path.join(r, x) for x in fs] if "yunet" in f.lower()][0]
_wh = {}


def size(src):
    if src not in _wh:
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", src], capture_output=True, text=True).stdout
        _wh[src] = tuple(int(x) for x in o.strip().strip(",").split(",")[:2])
    return _wh[src]


def faces(src, s, e, fps=10, dw=960):
    W, H = size(src); dh = int(round(H * dw / W / 2) * 2)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(s), "-t", str(e - s + .15), "-i", src, "-vf", f"fps={fps},scale={dw}:{dh}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, dh, dw, 3); det = cv2.FaceDetectorYN.create(MODEL, "", (dw, dh), .55); k = W / dw
    return [[(f[0] * k + f[2] * k / 2, f[1] * k + f[3] * k / 2, f[2] * k) for f in (det.detect(x.copy())[1] if det.detect(x.copy())[1] is not None else [])] for x in fr]


def scene_cuts(src, s, e):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(s), "-t", str(e - s), "-i", src, "-vf", "fps=30,scale=64:36,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, 36 * 64).astype(np.float32)
    if len(f) < 6: return []
    d = np.abs(np.diff(f, axis=0)).mean(1); m = np.median(d) + 1
    return [round((i + 1) / 30, 3) for i in range(1, len(d) - 1) if d[i] > 14 and d[i] > 4 * m and d[i] > 2 * max(d[i - 1], d[i + 1])]


def track(src, s, e, w=1080, h=1920, side="big", face_y=.30, ymax=None, dx=0.0, verbose=True):
    W, H = size(src); ymax = ymax or H; pts = []
    for i, fs in enumerate(faces(src, s, e)):
        if not fs: continue
        f = min(fs, key=lambda q: q[0]) if side == "left" else max(fs, key=lambda q: q[0]) if side == "right" else max(fs, key=lambda q: q[2])
        pts.append((i / 10, f[0], f[1], f[2]))
    cuts = scene_cuts(src, s, e)   # M128: a camera cut inside the piece -> the window must JUMP with it, not glide (face slid out of frame for 3 frames)
    if cuts:
        out = []; b = [0.0] + cuts + [e - s]
        for a0, a1 in zip(b, b[1:]):
            q = [p for p in pts if a0 - .001 <= p[0] < a1] or [min(pts, key=lambda p: min(abs(p[0] - a0), abs(p[0] - a1)))]
            X = lambda v: int(np.clip(v - w / 2 + dx * w, 0, W - w)); sm = [np.median([p[1] for p in q[max(0, i - 1):i + 2]]) for i in range(len(q))]
            out += [(round(a0, 3), X(sm[0]))] + [(round(q[i][0], 3), X(sm[i])) for i in range(1, len(q) - 1, 2) if a0 + .05 < q[i][0] < a1 - .05] + [(round(max(a1 - .012, a0 + .01), 3), X(sm[-1]))]
        y = int(np.clip(np.median([p[2] for p in pts]) - face_y * h, 0, ymax - h))
        if verbose: print(f"autokf {s:.2f}-{e:.2f}: camera cuts at {cuts} -> window jumps")
        return kf(out, w, h, y)
    if not pts: raise SystemExit(f"autokf: no face {s}-{e} in {os.path.basename(src)} -> set the crop by hand")
    t = np.array([p[0] for p in pts]); x = np.array([p[1] for p in pts]); med = np.array([np.median(x[max(0, i - 1):i + 2]) for i in range(len(x))])
    tt = np.arange(0, e - s + .05, .1); xi = np.interp(tt, t, med); k = np.ones(3) / 3; xs = np.convolve(np.pad(xi, 1, mode="edge"), k, "valid")
    X = np.clip(xs - w / 2 + dx * w, 0, W - w).round().astype(int); y = int(np.clip(np.median([p[2] for p in pts]) - face_y * h, 0, ymax - h))
    keep = [0] + [i for i in range(2, len(tt) - 1, 2)] + [len(tt) - 1]; keep = sorted(set(keep))
    if verbose: print(f"autokf {s:.2f}-{e:.2f}: {len(pts)}/{len(tt)} frames with a face, x {X.min()}-{X.max()}, y {y}, face {np.median([p[3] for p in pts]) / w:.2f} of the window")
    return kf([(round(float(tt[i]), 2), int(X[i])) for i in keep], w, h, y)
