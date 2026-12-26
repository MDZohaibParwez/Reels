#!/usr/bin/env python3
"""NAKLI AUDIENCE (owner, 25 Dec 2026): before a reel goes out, let 10,000 make-believe viewers scroll past it.
They are not invented: their taste is learned from the REAL skip rate Instagram reported for our own reels (tools/audience_data.json).

python3 tools/audience.py FILE.mp4 "hook text"      -> how many of 100 would skip in the first 3 seconds, and what costs the most
python3 tools/audience.py --check                    -> how often the make-believe viewers were right about reels they had not seen
Real life still decides: add every new measured reel to audience_data.json, then the viewers learn from it."""
import json, os, re, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "audience_data.json")
KEYS = ["cuts", "motion", "conflict", "two", "color"]        # "name" taken out on 26 Dec 2026 (RULE 53: it does not matter WHO is in the reel). Test on 52 real reels: without the name the guess is almost as good (0.47 instead of 0.51), without the conflict it breaks down (0.38)
SAY = {"cuts": "pehle 3 second mein picture badalti nahi (kam se kam 2-3 cut)", "motion": "pehle 3 second mein hulchul kam hai", "conflict": "hook mein takraav ya jhatka nahi hai", "two": "frame mein ek hi banda hai, saamne wale ka reaction nahi", "color": "rang pheeke hain"}
OWN_WARN = ("NOT VALID for our own 3D films (M144, 27 Dec 2026): these viewers learned from live-action clips. sorry_wrong got 31.5 here (our best) "
            "and last_week 33.0, but on Facebook own films keep 0.07-0.18 of the plays vs 0.49 for clips. Judge own films by fb_views.py --hold, never by this number.")
PASS = 33.7          # percent: about one point worse than our best reel (mel_husband 32.5). Was 32.0 with the old scale; without the name every guess moved up by 1.7. Nobody gets 0 - our best ever is 22.7


def row(f):
    return [np.log1p(min(f["cuts"], 8)), min(f["motion"], 20) / 10, f["conflict"], float(f["people"] >= 1.5), min(f["color"], .6)]


def load():
    D = json.load(open(DATA)); X = np.array([row(d) for d in D]); s = np.clip(np.array([d["skip"] for d in D]) / 100, .02, .98); w = np.array([min(d["reach"], 200) for d in D], float)
    return D, X, np.log(s / (1 - s)), w


def fit(X, y, w, lam=6.0):
    m, sd = np.average(X, axis=0, weights=w), X.std(0) + 1e-9; Z = (X - m) / sd; mu = np.average(y, weights=w); W = w / w.mean()
    b = np.linalg.solve((Z * W[:, None]).T @ Z + lam * np.eye(Z.shape[1]), (Z * W[:, None]).T @ (y - mu)); return m, sd, mu, b


def world(n=10000, seed=7):
    """Every viewer gets his own taste: learned from a random draw of our real reels, plus his own mood."""
    D, X, y, w = load(); r = np.random.default_rng(seed); T = []
    for _ in range(200):
        i = r.integers(0, len(y), len(y)); T.append(fit(X[i], y[i], w[i]))
    return T, r


def ask(f, n=10000):
    T, r = world(n); x = np.array(row(f)); p = np.array([mu + ((x - m) / sd) @ b for m, sd, mu, b in T]); mood = r.normal(0, .35, n)
    # share of viewers who leave: each has one of the 200 learned tastes and today's mood
    leave = r.random(n) < 1 / (1 + np.exp(-(p[r.integers(0, len(p), n)] + mood))); q = 100 / (1 + np.exp(-p))
    D, X, y, w = load(); m, sd, mu, b = fit(X, y, w); best = np.percentile(X, 85, axis=0); cost = {k: float(b[j] / sd[j] * (x[j] - best[j])) for j, k in enumerate(KEYS)}
    return dict(skip=round(leave.mean() * 100, 1), low=round(float(np.percentile(q, 10)), 1), high=round(float(np.percentile(q, 90)), 1), fix=[SAY[k] for k, v in sorted(cost.items(), key=lambda z: -z[1]) if v > .06][:3])


def check():
    D, X, y, w = load(); P = []
    for i in range(len(y)):
        k = np.arange(len(y)) != i; m, sd, mu, b = fit(X[k], y[k], w[k]); P.append(100 / (1 + np.exp(-(mu + ((X[i] - m) / sd) @ b))))
    P = np.array(P); s = np.array([d["skip"] for d in D]); a = np.abs(P - s); z = np.abs(np.average(s, weights=w) - s)
    pairs = [(P[i] < P[j]) == (s[i] < s[j]) for i in range(len(s)) for j in range(i) if abs(s[i] - s[j]) > 8]; lo = np.argsort(P)[: len(P) // 4]
    print("%d real reels | link between guess and truth %.2f | average miss %.1f points (just saying the average: %.1f) | of two reels the better one is picked %.0f%% of the time | reels the viewers liked most really had %.1f%% skip, all together %.1f%%" % (
        len(s), np.corrcoef(P, s)[0, 1], a.mean(), z.mean(), np.mean(pairs) * 100, s[lo].mean(), s.mean()))
    m, sd, mu, b = fit(X, y, w); print("what holds people (minus = fewer skips):", {k: round(float(v), 2) for k, v in zip(KEYS, b)})


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]: check()
    else:
        from first3 import measure
        f = measure(sys.argv[1], " ".join(sys.argv[2:])); f = {k: round(float(v), 2) for k, v in f.items()}; a = ask(f); a.update(warning=OWN_WARN) if re.search(r"(^|/)own/|_own_|/out/", sys.argv[1]) else None; print(json.dumps(dict(a, verdict="PASS" if a["skip"] <= PASS else "PHIR SE", first3=f), indent=1, ensure_ascii=False))
