#!/usr/bin/env python3
"""What a viewer gets in the first 3 seconds of a reel, as numbers. Used by tools/audience.py.
python3 tools/first3.py FILE.mp4 ["hook text"]"""
import json, os, re, subprocess, sys
import cv2, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); SR = 16000
NAMES = r"speed|elon|musk|rogan|airrack|faze rug|post malone|lori|corcoran|barbara|daymond|logan paul|mrbeast|oprah|obama|kai cenat|jake paul|gurudev|shark tank|yankee|nike|zendaya|serena|rihanna|taylor swift|kim kardashian|mel robbins|president bush|george bush"
CONFLICT = r"can't|cannot|didn't|don't|never|no chance|wrong|cut by|fight|fought|bet|told|beat|out because|joke|crammed|only|even|lost|fired|broke|swapped|expected|thinks|against|refus|reject|too|wasn't|stowed|\blie\b|\blies\b|liar|lying|caught|blame|thief|stole|steal|hid\b|\bhat(?:e|es|ed|ing|red)\b|\bleave\b|\bleaving\b|divorc|regret|\bangry\b|cheat|\bresent|\bcontrolling\b|\bcontrols?\b|jealous|betray|ashamed|toxic|\bdie[ds]?\b|\bdying\b|\bdeath\b|\bdead\b|narcissist"      # 26 Dec: 'hating her husband' (26,090 views, our best clip) did not count as conflict. Same day: the other words of a fight between two people (resent, controlling, jealous, betray, ashamed, toxic). Evening: death ('lost' was already in the list, 'His dad died before he could say this' was not) and narcissist; no measured reel has these words yet, bryson_father and manson_no are the first proof
OUTCOME = r"\$|\d|then|now|million|got|homered|sold|from"
PROMO = r"boxabl|casita|tiny home|home|house|factory"


def pitch(a):
    """median voice pitch in Hz of the voiced parts, by autocorrelation"""
    P = []
    for i in range(0, len(a) - 1024, 512):
        x = a[i:i + 1024] * np.hanning(1024)
        if np.sqrt((x ** 2).mean()) < .015: continue
        r = np.fft.irfft(np.abs(np.fft.rfft(x, 4096)) ** 2)[:400]
        if r[0] <= 0: continue
        r = r / r[0]; lo, hi = SR // 320, SR // 75; k = lo + int(np.argmax(r[lo:hi]))
        if r[k] > .42: P.append(SR / k)
    return float(np.median(P)) if len(P) > 4 else 0.


def measure(path, hook=""):
    c = cv2.VideoCapture(path); fps = c.get(5) or 30; F = []
    while len(F) < fps * 3:
        ok, f = c.read()
        if not ok: break
        F.append(cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA))
    cv2.setLogLevel(2) if hasattr(cv2, "setLogLevel") else None; det = cv2.FaceDetectorYN_create(os.path.join(HERE, "models", "face_detection_yunet_2023mar.onnx"), "", (270, 480), .6, .3, 20)
    H, N, X = [], [], []
    for f in F[::max(1, int(fps // 6))]:
        r = det.detect(f)[1]; r = r if r is not None else []
        N.append(len(r)); H.append(max([b[3] for b in r], default=0) / 480)
    g = [cv2.GaussianBlur(cv2.cvtColor(f, 6), (0, 0), 2).astype(np.int16) for f in F[::3]]
    d = [np.abs(a - b).mean() for a, b in zip(g, g[1:])]; hsv = cv2.cvtColor(F[0], cv2.COLOR_BGR2HSV)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-t", "4", "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32); e = np.array([np.sqrt((a[i:i + 800] ** 2).mean()) for i in range(0, max(len(a) - 800, 1), 800)]) if len(a) > 900 else np.zeros(2)
    on = np.flatnonzero(e > .02); t = hook.lower()
    return dict(face0=H[0] if H else 0, face=float(np.mean(H)) if H else 0, people=float(np.mean(N)) if N else 0, motion=float(np.mean(d)) if d else 0, cuts=int(sum(x > 22 for x in d)),
                light=float(hsv[..., 2].mean() / 255), color=float(hsv[..., 1].mean() / 255), sound_at=float(on[0] * .05) if len(on) else 4., punch=float(np.std(20 * np.log10(e[:60] + 1e-4))), pitch=pitch(a[:SR * 4]),
                name=int(bool(re.search(NAMES, t))), conflict=int(bool(re.search(CONFLICT, t))), outcome=int(bool(re.search(OUTCOME, t))), promo=int(bool(re.search(PROMO, t))), words=len(t.split()))


if __name__ == "__main__": print(json.dumps(measure(sys.argv[1], " ".join(sys.argv[2:])), indent=1))
