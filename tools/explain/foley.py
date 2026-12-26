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


def _sample(path, sr=SR):
    if path not in _C:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, "sfx_pack", path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout; x = np.frombuffer(r, np.float32).copy(); a = np.abs(x); k = np.nonzero(a > .02 * a.max())[0]; _C[path] = nz(x[k[0]:k[-1]]) if len(k) else x
    return _C[path]


def hall(x, d=1.6, wet=.30, seed=15, dark=4200):
    """a big empty hall"""
    n = int(d * SR); r = np.random.default_rng(seed); ir = r.normal(0, 1, (n, 2)); f = np.fft.rfftfreq(n, 1 / SR); ir = np.stack([np.fft.irfft(np.fft.rfft(ir[:, c]) / (1 + (f / dark) ** 2), n) for c in (0, 1)], 1) * np.exp(-T(d) * 5.2 / d)[:, None]; ir[: int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); L = len(x) + n; y = np.stack([np.fft.irfft(np.fft.rfft(x[:, c], L) * np.fft.rfft(ir[:, c], L), L) for c in (0, 1)], 1) * wet; y[: len(x)] += x * (1 - wet); return y.astype(np.float32)


def _pings(d, n, seed, early=.22, lo=2300, hi=9800, k0=26, k1=150):
    """single small pieces of glass: high tones that fit to no scale, each with its own place"""
    r = np.random.default_rng(int(seed)); out = np.zeros((int((d + .35) * SR), 2)); t = T(.30)
    for _ in range(int(n)):
        s = min(d, r.exponential(d * early)); f = lo * (hi / lo) ** r.random(); x = sum(a * np.sin(2 * np.pi * f * m * t + r.random() * 6) * np.exp(-t * r.uniform(k0, k1) * q) for m, a, q in ((1, 1, 1), (1.53, .55, 1.3), (2.31, .28, 1.8)) if f * m < 20000); x[:24] *= np.linspace(0, 1, 24); p = r.uniform(-.8, .8); i = int(s * SR); y = st(x * r.uniform(.15, 1) ** 1.7 * (1 - .55 * s / max(d, .01)), p); m = min(len(y), len(out) - i); out[i:i + m] += y[:m]
    return out


def glass():
    """a light bulb that bursts on a hard floor: pop, breaking, pieces that jump away"""
    d = 1.5; t = T(d); pop = np.sin(2 * np.pi * (150 * t + 90 * (1 - np.exp(-t * 60)) / 60)) * np.exp(-t * 46) * .75; crack = noise(d, 2600, 12000, 41) * np.exp(-t * 34) * .85 + noise(d, 900, 4200, 42) * np.exp(-t * 60) * .55; k = int(.018 * SR); crack[k:] += (noise(d, 3000, 14000, 43) * np.exp(-t * 20))[: len(t) - k] * .42; y = st(pop + crack)
    for f, g, o in (("action_sound/ImpactGlassBottle_S08IM.299.mp3", .9, 0), ("action_sound/ImpactGlassBottle_S011IM.187.mp3", .45, .012)): x = _sample(f); i = int(o * SR); m = min(len(x), len(y) - i); y[i:i + m] += st(x[:m] * g, -.15 if o else .1)
    p = _pings(1.1, 120, 7); y[: min(len(p), len(y))] += (p[: len(y)] / np.abs(p).max() * .55); y = nz(hall(nz(y), 1.1, .22, 16, 7000)); return nz(np.tanh(y * 5.5)).astype(np.float32)      # pressed together: loud on a phone too


def tinkle(d=1.2, seed=3, n=34): p = _pings(d, n, seed, .45); return nz(hall(p, .9, .25, 17, 8000))


def clunk(p=1.0):
    """a big switch in a hall: a whole bank of lights comes on"""
    t = T(.5); x = np.sin(2 * np.pi * (58 * p * t + 70 * p * (1 - np.exp(-t * 45)) / 45)) * np.exp(-t * 15) + noise(.5, 180, 1100, 51) * np.exp(-t * 48) * .7 + sum(a * np.sin(2 * np.pi * f * p * t) * np.exp(-t * k) for f, a, k in ((742, .22, 38), (1310, .16, 52), (2270, .10, 70))) + noise(.5, 2500, 7000, 52) * np.exp(-t * 190) * .4; return nz(hall(st(nz(x)), 1.7, .34, 18, 2600))


def boom():
    t = T(1.6); x = np.sin(2 * np.pi * (41 * t + 52 * (1 - np.exp(-t * 26)) / 26)) * np.exp(-t * 3.4) + noise(1.6, 60, 420, 53) * np.exp(-t * 9) * .5; return nz(hall(st(nz(x)), 2.0, .30, 19, 1500))


def hum(d=3.0, fade=.4, f=120.0):
    """electric light: 120 Hz and what sings along"""
    t = T(d); x = sum(a * np.sin(2 * np.pi * f * m * t * (1 + .0004 * np.sin(2 * np.pi * .7 * t)) + m) for m, a in ((.5, .30), (1, 1), (2, .55), (3, .22), (4, .20), (6, .09), (8, .05))) * (1 + .06 * np.sin(2 * np.pi * 7.3 * t)); x += noise(d, 3000, 8000, 54) * .05; e = np.minimum(1, np.minimum(t / fade, (d - t) / fade)).clip(0); return st(nz(x) * e)


def zap(seed=1):
    """a lamp that flickers"""
    r = np.random.default_rng(int(seed)); d = .16; t = T(d); g = (np.convolve((r.random(len(t)) < .004).astype(float), np.exp(-np.arange(500) / 90), "same") > .25) * 1.0; return room(st(nz((noise(d, 1800, 9000, 55 + int(seed)) * .8 + np.sign(np.sin(2 * np.pi * 120 * t)) * .25) * (g * .8 + .2) * np.exp(-t * 14))), .12, .15)


def off(p=1.0):
    """one light goes out"""
    t = T(.12); x = np.sin(2 * np.pi * (310 * p * t - 620 * p * t * t)) * np.exp(-t * 46) + noise(.12, 1400, 5200, 56) * np.exp(-t * 210) * .55; return nz(hall(st(nz(x)), .7, .30, 20, 3500))


def pops(d=1.4, rate=30, seed=5, grow=1.0):
    """many bulbs break far below in the hall; rate = how many a second, grow > 1 = more and more"""
    r = np.random.default_rng(int(seed)); g = glass()[: int(.55 * SR)] * np.linspace(1, 0, int(.55 * SR))[:, None] ** 1.5; out = np.zeros((int((d + .7) * SR), 2)); n = int(d * rate)
    for _ in range(n):
        s = d * r.random() ** (1 / grow); i = int(s * SR); q = r.uniform(.72, 1.5); m0 = int(len(g) / q); x = np.interp(np.arange(m0) * q, np.arange(len(g)), g[:, 0]); y = st(x * r.uniform(.12, 1) ** 1.6, r.uniform(-.85, .85)); m = min(len(y), len(out) - i); out[i:i + m] += y[:m]
    return nz(hall(nz(out), 1.8, .42, 23, 3800))


def pop(p=1.0):
    """something small jumps out (a word out of a phone): a short tone that shoots up"""
    t = T(.11); f = 260 * p * (1 + 3.2 * (t / .11) ** 1.4); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 26) + noise(.11, 1200, 5200, 61) * np.exp(-t * 240) * .4; x[:60] *= np.linspace(0, 1, 60); return room(st(nz(x)), .12, .12)


def boing(p=1.0):
    """a rubber letter that jumps on the floor"""
    t = T(.34); f = 190 * p * (1 + .55 * np.exp(-t * 9) * np.cos(2 * np.pi * 13 * t)); x = np.sin(2 * np.pi * np.cumsum(f) / SR) + .45 * np.sin(4 * np.pi * np.cumsum(f) / SR) + .2 * np.sin(6 * np.pi * np.cumsum(f) / SR); x *= np.exp(-t * 11); x[:80] *= np.linspace(0, 1, 80); return room(st(nz(x)), .14, .12)


def squeak(p=1.0):
    """a rubber duck that falls: in and out"""
    d = .36; t = T(d); k = t / d; f = p * (1150 + 900 * np.sin(np.pi * k) ** .7 + 60 * np.sin(2 * np.pi * 31 * t)); e = np.where(k < .46, np.sin(np.pi * k / .46), .7 * np.sin(np.pi * (k - .46) / .54)).clip(0) ** .6; q = 2 * np.pi * np.cumsum(f) / SR; x = (np.sin(q) + .5 * np.sin(2 * q) + .25 * np.sin(3 * q)) * e + noise(d, 2000, 7000, 62) * e * .12; return room(st(nz(x)), .14, .12)


def buzz(d=.32):
    """a phone that vibrates"""
    t = T(d); e = np.minimum(1, np.minimum(t / .02, (d - t) / .03)).clip(0); x = np.tanh(2.2 * np.sin(2 * np.pi * 172 * t)) * (.8 + .2 * np.sin(2 * np.pi * 27 * t)) + noise(d, 700, 2600, 63) * .22; return room(st(nz(x * e)), .10, .10)


MADE = dict(wood=wood, slide=slide, thud=thud, tick=tick, note=note, bell=bell, coins=coins, air=air, shine=shine, rise=rise, glass=glass, tinkle=tinkle, clunk=clunk, boom=boom, hum=hum, zap=zap, off=off, pops=pops, pop=pop, boing=boing, squeak=squeak, buzz=buzz)
def sound(q):
    f, _, a = q.partition(":"); a = [float(x) for x in a.split(",")] if a else []; return MADE[f](*a) if f in MADE else None
