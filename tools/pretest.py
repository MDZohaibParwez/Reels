#!/usr/bin/env python3
"""Asks the test audience BEFORE the film is made: only the first 3 seconds as 30 stills, about half a minute instead of two.
python3 tools/pretest.py PLAN.json SOUND_FROM.mp4 "hook text" ["shots json" ...]
SOUND_FROM = an earlier version of the same reel (its sound is used), each further argument replaces the shots of that stretch: '[[29.9,30.98,"wide"],[30.98,31.93,780]]'
Prints the measured values and the skip number of every variant."""
import glob, json, os, subprocess, sys, tempfile
import cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)


def one(plan, sound, hook, shots=None):
    import audience; from first3 import measure
    P = json.load(open(plan)); d = os.path.dirname(os.path.abspath(plan)); t = tempfile.mkdtemp(dir=d, prefix="pre_")
    if shots: u, v = min(x[0] for x in shots), max(x[1] for x in shots); P["shots"] = shots + [x for x in P["shots"] if x[1] <= u + .01 or x[0] >= v - .01]          # the new shots replace everything in their stretch
    t0 = 0.0; keep = []
    for r in P["ranges"]: keep.append(r); t0 += r[1] - r[0]; 
    n_ = 0; t0 = 0.0
    while n_ < len(keep) and t0 < 3.4: t0 += keep[n_][1] - keep[n_][0]; n_ += 1
    P["ranges"] = keep[:n_]; look = lambda s: any(max(s[0], (r[3] if len(r) > 3 else r[0])) < min(s[1], (r[3] if len(r) > 3 else r[0]) + r[1] - r[0]) for r in P["ranges"]); P["shots"] = [s for s in P["shots"] if look(s)]      # only what the first 3 seconds need
    P["pretest"] = True; f = os.path.join(t, "p.json"); json.dump(P, open(f, "w")); o = os.path.join(t, "x.mp4")
    r = subprocess.run([sys.executable, os.path.join(HERE, "podcast.py"), "make", f, o, "--frames", ",".join("%.1f" % (k / 10) for k in range(30))], cwd=d, capture_output=True, text=True)
    F = sorted(glob.glob(os.path.join(t, "x_*.png")))
    if len(F) < 25: print(r.stdout[-800:], r.stderr[-800:]); sys.exit("no stills")
    w = cv2.VideoWriter(os.path.join(t, "v.avi"), cv2.VideoWriter_fourcc(*"MJPG"), 30, (540, 960))
    for q in F: i = cv2.resize(cv2.imread(q), (540, 960), interpolation=cv2.INTER_AREA); [w.write(i) for _ in range(3)]
    w.release(); m = os.path.join(t, "m.mp4"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(t, "v.avi"), "-i", sound, "-map", "0:v", "-map", "1:a", "-t", "3.2", "-c:v", "libx264", "-crf", "16", "-c:a", "aac", m], check=True)
    v = {k: float(x) for k, x in measure(m, hook).items()}; a = audience.ask(v); subprocess.run(["rm", "-r", t]); return a["skip"], {k: round(v[k], 2) for k in ("face0", "face", "motion", "cuts", "light", "color")}


if __name__ == "__main__":
    if len(sys.argv) < 4: print(__doc__); sys.exit(2)
    for s in [None] + sys.argv[4:]: k, v = one(sys.argv[1], sys.argv[2], sys.argv[3], json.loads(s) if s else None); print("%.1f" % k, v, s or "as planned", flush=True)
