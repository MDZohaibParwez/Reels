"""Small real sounds for our own explainers (RULE 52): made here from our own noise and from single coin hits of his sound pack. sound("wood") -> stereo float32 at 48 kHz, peak 1."""
import os, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); SR = 48000
_C = {}
T = lambda d: np.arange(int(d * SR)) / SR
nz = lambda x: x / max(1e-6, np.abs(x).max())


def noise(d, lo, hi, seed=1):
    n = int(d * SR); f = np.fft.rfft(np.random.default_rng(seed).normal(0, 1, n)); q = np.fft.rfftfreq(n, 1 / SR); f *= np.exp(-np.maximum(0, np.log2(np.maximum(q, 1) / hi)) ** 2 * 3) * np.exp(-np.maximum(0, np.log2(lo / np.maximum(q, 1))) ** 2 * 3); return nz(np.fft.irfft(f, n))


def st(x, pan=0.0): return np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1).astype(np.float32) * 1.414


def room(x, d=.22, wet=.16, seed=5):
    """a small room, so that nothing sounds like a computer"""
    n = int(d * SR); r = np.random.default_rng(seed); ir = r.normal(0, 1, (n, 2)) * np.exp(-T(d) * 5 / d)[:, None]; ir[: int(.004 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); L = len(x) + n; y = np.stack([np.fft.irfft(np.fft.rfft(x[:, c], L) * np.fft.rfft(ir[:, c], L), L) for c in (0, 1)], 1); y[: len(x)] += x / max(wet, 1e-3) * 1.0; return (y * wet).astype(np.float32)


def wood(v=1.0):
    """a drawer that shuts: body, wood, small rattle"""
    t = T(.34); x = np.sin(2 * np.pi * (72 * t + 46 * (1 - np.exp(-t * 34)) / 34 * 2.2)) * np.exp(-t * 17) * 1.0; x += noise(.34, 260, 1500, 2) * np.exp(-t * 52) * .75; x += noise(.34, 1800, 5200, 3) * np.exp(-t * 120) * .30
    k = int(.052 * SR); x[k:] += (noise(.34, 300, 2200, 4) * np.exp(-t * 80))[: len(x) - k] * .22; return room(st(nz(x)), .20, .18)


def slide(d=.34):
    t = T(d); e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7; x = noise(d, 300, 2600, 6) * e * (1 + .35 * np.sin(2 * np.pi * 47 * t)); y = st(nz(x) * .8); k = wood() * .5; n = len(y); z = np.zeros((n + len(k), 2), np.float32); z[:n] += y; z[n - int(.03 * SR): n - int(.03 * SR) + len(k)] += k; return room(z, .18, .14)


def thud(p=1.0):
    """a bundle of notes that lands"""
    t = T(.20); x = np.sin(2 * np.pi * (118 * p * t + 60 * p * (1 - np.exp(-t * 40)) / 40)) * np.exp(-t * 34); x += noise(.20, 900, 4800, 8) * np.exp(-t * 70) * .55; return room(st(nz(x)), .14, .12)


def tick(p=1.0):
    t = T(.06); x = (np.sin(2 * np.pi * 980 * p * t) + .4 * np.sin(2 * np.pi * 2350 * p * t)) * np.exp(-t * 105); x += noise(.06, 1500, 6000, 9) * np.exp(-t * 260) * .35; return room(st(nz(x)), .10, .12)


def note(m=72, d=.5):
    """a soft wooden bar (marimba): MIDI number"""
    f = 440 * 2 ** ((m - 69) / 12); t = T(d); x = np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .28 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 26) + .10 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60); x[: int(.002 * SR)] *= np.linspace(0, 1, int(.002 * SR)); return room(st(nz(x)), .28, .20)


def bell():
    """an old cash register: click and bell"""
    t = T(.95); x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((2093, 1, 5), (4186 * 1.006, .5, 8), (6270, .26, 12), (3140, .22, 9))); y = nz(x) * .8; c = noise(.95, 1200, 6000, 12) * np.exp(-t * 90) * .7; k = int(.055 * SR); z = c.copy(); z[k:] += y[: len(z) - k]; z[k:] += (noise(.95, 700, 3000, 13) * np.exp(-t * 70))[: len(z) - k] * .3; return room(st(nz(z)), .3, .16)


def _coin(i, pitch):
    if "c" not in _C:
        L = []
        for f in ("money/CoinCupInsert_S011FO.169.mp3", "money/ChangeTinShake_AP1.1075.mp3", "money/ChangeTinMove_AP1.1074.mp3"):
            r = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, "sfx_pack", f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout; x = np.frombuffer(r, np.float32).copy(); a = np.abs(x); k = np.nonzero(a > .02 * a.max())[0]; L.append(nz(x[k[0]:k[-1]]))
        _C["c"] = L
    x = _C["c"][i % 3]; n = int(len(x) / pitch); return np.interp(np.arange(n) * pitch, np.arange(len(x)), x)


def coins(d=2.0, rate=13, seed=4, fade=.25):
    """money that is poured: many single coin hits, none like the other"""
    r = np.random.default_rng(int(seed)); out = np.zeros((int((d + .7) * SR), 2)); t = 0
    while t < d:
        x = _coin(int(r.integers(0, 3)), r.uniform(.86, 1.42)) * r.uniform(.35, 1); i = int(t * SR); y = st(x, r.uniform(-.6, .6)); m = min(len(y), len(out) - i); out[i:i + m] += y[:m]; t += r.exponential(1 / rate)
    f = int(fade * SR); out[:f] *= np.linspace(.2, 1, f)[:, None]; k = int(d * SR); out[k:] *= np.linspace(1, 0, len(out) - k)[:, None]; return nz(out).astype(np.float32)


def air(d=.42, up=True):
    """a soft fly-by"""
    t = T(d); n = len(t); a, b = noise(d, 260, 900, 21), noise(d, 900, 3800, 22); k = t / d; m = np.exp(-((k - (.62 if up else .38)) / .20) ** 2); x = (a * (1 - k) + b * k if up else a * k + b * (1 - k)) * m; p = np.linspace(-.7, .7, n); return np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1).astype(np.float32) / max(1e-6, np.abs(x).max())


def rise(d=1.4):
    """tension that grows and ends exactly at its last moment"""
    t = T(d); k = t / d; x = noise(d, 400, 1600, 31) * (1 - k) + noise(d, 1600, 6500, 32) * k; f = 180 * 2 ** (k * 1.6); x = nz(x) * .7 + .35 * np.sin(2 * np.pi * np.cumsum(f) / SR); x *= k ** 2.2; x[-int(.012 * SR):] *= np.linspace(1, 0, int(.012 * SR)); return st(nz(x))


def shine():
    t = T(1.1); x = sum(np.sin(2 * np.pi * f * t + i) * np.exp(-((t - .09 * i) * 6).clip(0) ) * (t > .09 * i) for i, f in enumerate((1568, 1976, 2349, 3136))); return room(st(nz(x)), .4, .3)


def sound(q):
    f, _, a = q.partition(":"); a = [float(x) for x in a.split(",")] if a else []
    return {"wood": wood, "slide": slide, "thud": thud, "tick": tick, "note": note, "bell": bell, "coins": coins, "air": air, "shine": shine, "rise": rise}[f](*a) if f in ("wood", "slide", "thud", "tick", "note", "bell", "coins", "air", "shine", "rise") else None
