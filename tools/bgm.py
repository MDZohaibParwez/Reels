"""Background music that is HEARD and FELT (RULE 55, owner 26 Dec 2026: "BGM use karo, maza nahi aa raha, feel nahi hai").
Real recorded pieces from music/ (Kevin MacLeod, incompetech.com, CC BY 4.0: may be used for money, the credit line must stand in the caption).
Every piece has calm places (a) and strong places (b), all on a clean beat. A reel gets: calm part -> the planned silence -> strong part exactly on the lift.
python3 tools/bgm.py list            pieces, moods, how often used in queue.json
python3 tools/bgm.py OUT.wav DUR MOOD LIFT [--stop T D] [--track KEY]
In a plan: "music": {"mood": "tender", "lift": 14.2, "stop": [13.4, .8], "track": "rains"}   (without "track" the least used piece of the mood is taken)"""
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DIR = os.path.join(os.path.dirname(HERE), "music"); SR = 48000
LIB = {  # key: title, calm starts, strong starts, moods
    "rains": ("Rains Will Fall", [2.17, 33.94], [84.04, 148.28], "tender rise steady"),
    "immersed": ("Immersed", [31.39, 1.44], [97.12, 151.48], "tender"),
    "wounded": ("Wounded", [36.52, 12.90], [86.12, 109.12], "tender"),
    "bittersweet": ("Bittersweet", [1.20, 90.98], [31.68, 148.47], "tender"),
    "heartbreaking": ("Heartbreaking", [1.40], [41.58], "tender"),
    "vale": ("Ascending the Vale", [90.99, 0.06], [146.56, 116.24], "rise build"),
    "windswept": ("Windswept", [0.19], [91.37], "rise steady"),
    "descent": ("The Descent", [19.28, 0.63], [85.09, 117.13], "build"),
    "constance": ("Constance", [57.86, 0.06], [92.53], "build"),
    "undaunted": ("Undaunted", [2.57], [126.36, 58.15], "build drive"),
    "hitman": ("Hitman", [62.35], [90.19], "drive"),
    "unity": ("Unity", [13.34], [150.91, 38.61], "drive"),
    "pyro": ("Pyro Flow", [20.04], [67.76, 148.61], "drive steady"),
    "andreas": ("Andreas Theme", [30.06], [60.05, 130.05], "steady"),
    "carefree": ("Carefree", [0.0], [40.0], "playful"),
}
path = lambda k: os.path.join(DIR, k + ".opus")
credit = lambda k: 'Music: "%s" Kevin MacLeod (incompetech.com), CC BY 4.0' % LIB[k][0]


def load(k, ss, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % max(0, ss), "-i", path(k), "-t", "%.3f" % t, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    x = np.frombuffer(r, np.float32).reshape(-1, 2).copy(); n = int(t * SR); return np.vstack([x[:n], np.zeros((max(0, n - len(x)), 2), np.float32)])


def used():
    try: q = json.load(open(os.path.join(os.path.dirname(HERE), "queue.json")))["reels"]
    except Exception: return {}
    n = {}
    for i, r in enumerate(q):
        if r.get("bgm"): n[r["bgm"]] = i + 1                              # the later in the list, the more recently used
    return n


def pick(mood):
    u = used(); c = [k for k, v in LIB.items() if mood in v[3].split() and os.path.exists(path(k))] or [k for k in LIB if os.path.exists(path(k))]
    return min(c, key=lambda k: (u.get(k, 0), c.index(k))) if c else None


def piece(dur, mood, lift, stop=None, end=None, track=None, a=None, b=None):
    """-> stereo float32 [dur], key of the piece. a / b = own starting seconds instead of the listed ones."""
    k = track or pick(mood)
    if not k or not os.path.exists(path(k)): return None, None
    A, B = LIB[k][1], LIB[k][2]; n = int(dur * SR); out = np.zeros((n + SR, 2), np.float32); cut = stop[0] if stop else lift - .02; ring = .16 if stop else .05
    x = load(k, (a if a is not None else A[0]) - .012, min(cut + ring, dur)); f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; r = min(len(x), int(ring * SR)); x[-r:] *= (np.linspace(1, 0, r) ** 1.5)[:, None]; out[:len(x)] += x
    if lift < dur:
        y = load(k, (b if b is not None else B[0]) - .012, dur - lift + .05); y[:f] *= np.linspace(0, 1, f)[:, None]; i = max(0, int((lift - .012) * SR)); y = y[: len(out) - i]; out[i:i + len(y)] += y
        # the strong part must really be stronger: at least 3 dB over the calm one
        lv = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-7); d = lv(y[: 8 * SR]) - lv(x[max(0, len(x) - 8 * SR):]); 
        if d < 3: out[i:] *= 10 ** ((3 - d) / 20)
    z = int(.9 * SR); out = out[:n]; out[-z:] *= (np.cos(np.linspace(0, np.pi / 2, z)) ** 1.2)[:, None]; return out, k


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["list"]:
        u = used(); [print("%-14s %-20s %-20s %s" % (k, v[0], v[3], "used" if k in u else "")) for k, v in LIB.items()]
    else:
        import soundfile as sf; g = lambda o, i=1: a[a.index(o) + i] if o in a else None
        x, k = piece(float(a[1]), a[2], float(a[3]), [float(g("--stop")), float(g("--stop", 2))] if "--stop" in a else None, track=g("--track")); sf.write(a[0], x, SR); print(k, credit(k))
