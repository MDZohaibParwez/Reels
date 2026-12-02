#!/usr/bin/env python3
"""Generate original (copyright-free) audio assets: whoosh, soft impact, cinematic pad bed."""
import numpy as np, wave, sys, os

SR = 44100


def save(path, x):
    x = np.clip(x, -1, 1)
    x = np.stack([x, x], 1) if x.ndim == 1 else x
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def lowpass(x, cutoff):
    # one-pole lowpass, cutoff may be array
    a = np.exp(-2 * np.pi * np.asarray(cutoff) / SR) * np.ones_like(x)
    y = np.zeros_like(x); p = 0.0
    for i in range(len(x)):
        p = (1 - a[i]) * x[i] + a[i] * p; y[i] = p
    return y


def whoosh(d=0.7):
    n = int(SR * d); t = np.arange(n) / SR
    noise = np.random.default_rng(1).standard_normal(n)
    sweep = 300 + 5000 * np.sin(np.pi * t / d) ** 2
    x = lowpass(noise, sweep) - lowpass(noise, sweep * 0.25)
    env = np.sin(np.pi * t / d) ** 1.5
    return 0.9 * x * env / (np.abs(x * env).max() + 1e-9)


def impact(d=1.2):
    n = int(SR * d); t = np.arange(n) / SR
    f = 55 + 70 * np.exp(-t * 18)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5)
    click = np.random.default_rng(2).standard_normal(n) * np.exp(-t * 60) * 0.3
    tail = lowpass(np.random.default_rng(3).standard_normal(n), 600) * np.exp(-t * 3) * 0.6
    x = body + click + tail
    return 0.9 * x / np.abs(x).max()


def pad(dur=60, bpm=70):
    # slow emotional progression Am - F - C - G with soft piano-ish plucks + string pad
    chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    bar = 4 * 60 / bpm
    n = int(SR * dur); t = np.arange(n) / SR
    out = np.zeros(n)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    k = 0; start = 0.0
    while start < dur:
        ch = chords[k % 4]
        s0 = int(start * SR); s1 = min(n, int((start + bar + 1.5) * SR))
        tt = np.arange(s1 - s0) / SR
        env = np.minimum(tt / 1.2, 1) * np.exp(-np.maximum(tt - bar, 0) * 3)
        for m in ch + [ch[0] - 12]:
            f = hz(m)
            v = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt + 0.3)
                 + 0.15 * np.sin(2 * np.pi * f * 1.003 * tt))
            out[s0:s1] += 0.12 * v * env
        # piano-ish arpeggio notes on each beat
        for b in range(4):
            m = ch[b % 3] + 12; f = hz(m)
            p0 = int((start + b * bar / 4) * SR); p1 = min(n, p0 + int(1.5 * SR))
            if p0 >= n: break
            tp = np.arange(p1 - p0) / SR
            out[p0:p1] += 0.10 * (np.sin(2 * np.pi * f * tp) + 0.4 * np.sin(4 * np.pi * f * tp)) * np.exp(-tp * 3)
        start += bar; k += 1
    out = lowpass(out, 2500)
    fade = np.minimum(t / 2, 1) * np.minimum((dur - t) / 2, 1)
    out *= fade
    return 0.8 * out / np.abs(out).max()


def beat(dur=60, bpm=150):
    """Energetic original gaming beat: kick on beats, snare on 2&4, 16th hats, driving bass (copyright-free)."""
    n = int(SR * dur); out = np.zeros(n); step = 60 / bpm / 4
    rng = np.random.default_rng(7)
    def add(x, t0, g):
        s0 = int(t0 * SR); s1 = min(n, s0 + len(x))
        if s0 < n: out[s0:s1] += g * x[:s1 - s0]
    tk = np.arange(int(0.35 * SR)) / SR
    kick = np.sin(2 * np.pi * np.cumsum(45 + 110 * np.exp(-tk * 30)) / SR) * np.exp(-tk * 9)
    ts = np.arange(int(0.22 * SR)) / SR
    snare = rng.standard_normal(len(ts)) * np.exp(-ts * 18) * 0.7 + np.sin(2 * np.pi * 190 * ts) * np.exp(-ts * 25) * 0.4
    th = np.arange(int(0.05 * SR)) / SR
    hat = np.diff(np.concatenate([[0], rng.standard_normal(len(th))])) * np.exp(-th * 80)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    roots = [45, 45, 41, 43]  # A A F G
    i = 0; t = 0.0
    while t < dur:
        b = i % 16
        if b % 4 == 0 or b in (10,): add(kick, t, 1.0)
        if b in (4, 12): add(snare, t, 0.8)
        add(hat, t, 0.25 if b % 2 else 0.4)
        if b % 2 == 0:
            r = roots[(i // 16) % 4]; tb = np.arange(int(step * 2 * SR)) / SR
            add(np.sign(np.sin(2 * np.pi * hz(r) * tb)) * 0.5 * np.exp(-tb * 6), t, 0.35)
        t += step; i += 1
    out = lowpass(out, 6000)
    tt = np.arange(n) / SR
    out *= np.minimum(tt / 0.3, 1) * np.minimum((dur - tt) / 1.5, 1)
    return 0.85 * out / np.abs(out).max()


# ---- 2026-12-03 v2 sound kit (owner: "sound effects fast, energetic vibe, phir suspense") ----
def swish(d=0.28):
    """Fast, bright transition swish - short rising band-passed noise, peak near the end (lands ON the cut)."""
    n = int(SR * d); t = np.arange(n) / SR
    noise = np.random.default_rng(11).standard_normal(n)
    sweep = 800 + 9000 * (t / d) ** 2
    x = lowpass(noise, sweep) - lowpass(noise, sweep * 0.3)
    env = (t / d) ** 2.2 * np.exp(-np.maximum(t - d * 0.85, 0) * 60)
    return 0.95 * x * env / (np.abs(x * env).max() + 1e-9)


def hit(d=0.6):
    """Punchy cinematic hit: fast sub drop + crack + short noise burst."""
    n = int(SR * d); t = np.arange(n) / SR
    f = 48 + 160 * np.exp(-t * 40)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    crack = np.random.default_rng(12).standard_normal(n) * np.exp(-t * 90)
    body = lowpass(np.random.default_rng(13).standard_normal(n), 2500) * np.exp(-t * 14) * 0.7
    x = sub * 1.1 + crack * 0.55 + body
    return 0.95 * np.tanh(1.6 * x / np.abs(x).max())


def pop(d=0.09):
    """Tiny UI pop for a special word appearing."""
    n = int(SR * d); t = np.arange(n) / SR
    f = 1400 - 900 * t / d
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 45)
    return 0.8 * x / np.abs(x).max()


def riser(d=1.1):
    """Suspense riser: pitch-up tone + noise swell that stops dead (the hit lands after it)."""
    n = int(SR * d); t = np.arange(n) / SR
    f = 180 * 2 ** (2.5 * t / d)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)
    nz = lowpass(np.random.default_rng(14).standard_normal(n), 1500 + 7000 * t / d)
    env = (t / d) ** 2
    x = (0.6 * tone + 0.8 * nz) * env
    return 0.9 * x / np.abs(x).max()


if __name__ == "__main__":
    d = sys.argv[1] if len(sys.argv) > 1 else "assets"
    os.makedirs(d, exist_ok=True)
    save(f"{d}/whoosh.wav", whoosh())
    save(f"{d}/impact.wav", impact())
    save(f"{d}/pad.wav", pad(90))
    save(f"{d}/beat.wav", beat(90))
    save(f"{d}/energy.wav", beat(90, bpm=132))   # podcast reels: energetic bed under the voice
    save(f"{d}/swish.wav", swish()); save(f"{d}/hit.wav", hit()); save(f"{d}/pop.wav", pop()); save(f"{d}/riser.wav", riser())
    print("assets ok")
