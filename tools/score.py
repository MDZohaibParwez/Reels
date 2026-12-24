#!/usr/bin/env python3
"""Composes the background music FOR one reel, so that the music follows the story (RULE 47). Our own notes, real sampled instruments
(FluidR3 GM, free licence), nothing copied, no credits needed.
python3 tools/score.py OUT.wav DUR MOOD LIFT [--build T] [--stop T D] [--end T]
MOOD: build (tense pulse -> heroic)  rise (lonely piano -> proud, claps)  tender (piano, cello, warm strings)  drive (dark piano + 808 -> brass)
      playful (pizzicato, stops -> guitar and claps)  steady (guitar + piano -> hopeful strings)
LIFT = second at which the story turns good: the big downbeat lands exactly there. STOP = silence of D seconds before a key line. END = last chord.
Setup once: apt-get install -y fluidsynth fluid-soundfont-gm ; pip install --break-system-packages mido pedalboard pyloudnorm"""
import os, random, subprocess, sys, tempfile
import numpy as np

SF = "/usr/share/sounds/sf2/FluidR3_GM.sf2"; SR = 48000
C = lambda s: [int(x) for x in s.split()]
# chord = (bass note, [chord tones in the middle])
CH = {"Am": (33, C("57 60 64")), "F": (29, C("57 60 65")), "C": (36, C("55 60 64")), "G": (31, C("55 59 62")), "Dm": (38, C("57 62 65")), "Em": (28, C("55 59 64")), "Bb": (34, C("58 62 65")),
      "Gm": (31, C("55 58 62")), "D": (38, C("57 62 66")), "Bm": (35, C("59 62 66")), "A": (33, C("57 61 64")), "Fmaj": (29, C("57 60 64 65")), "Cadd": (36, C("55 60 62 64")), "Gsus": (31, C("55 60 62"))}
MOODS = {
    "build": dict(bpm=100, dark="Am Am F Dm".split(), light="C G Am F".split(), last="C", mel=C("76 74 72 79  79 76 74 71  76 72 74 76  81 79 76 74")),
    "rise": dict(bpm=86, dark="Dm Bb Gm A".split(), light="F C Dm Bb".split(), last="F", mel=C("81 79 77 76  79 76 72 76  77 76 74 77  82 81 77 74")),
    "tender": dict(bpm=72, dark="Am F Cadd Gsus".split(), light="C G Am F".split(), last="Cadd", mel=C("76 79 76 74  74 71 74 79  76 72 76 81  79 76 74 72")),
    "drive": dict(bpm=92, dark="Em Em C D".split(), light="C D Em G".split(), last="Em", mel=C("76 79 83 79  81 78 74 78  79 76 79 83  86 83 79 74")),
    "playful": dict(bpm=112, dark="C Am Dm G".split(), light="C G Am F".split(), last="C", mel=C("79 76 79 84  83 79 74 79  81 76 81 84  81 77 81 79")),
    "steady": dict(bpm=90, dark="G Em C D".split(), light="G D Em C".split(), last="G", mel=C("74 79 78 74  74 78 81 78  79 76 79 83  79 76 74 71")),
}


class Band:
    def __init__(self): self.n, self.cc, self.prog = {}, {}, {}
    def play(self, stem, prog, t, d, p, v, hum=.008):
        self.prog[stem] = prog; self.n.setdefault(stem, []).append((max(0, t + random.gauss(0, hum)), max(.03, d), int(p), int(np.clip(v + random.gauss(0, 3), 12, 122))))
    def swell(self, stem, t, v): self.cc.setdefault(stem, []).append((max(0, t), int(np.clip(v, 1, 127))))

    def render(self, dur, tmp):
        import mido
        out = {}
        for stem, notes in self.n.items():
            m = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); m.tracks.append(tr); ch = 9 if stem.startswith("drum") else 0; ev = []
            tr.append(mido.Message("program_change", channel=ch, program=self.prog[stem], time=0))
            for t, d, p, v in notes: ev += [(t, 1, mido.Message("note_on", channel=ch, note=p, velocity=v)), (t + d, 0, mido.Message("note_off", channel=ch, note=p))]
            cc = sorted(self.cc.get(stem, []))
            for (t0, a), (t1, b) in zip(cc, cc[1:]):
                for k in range(max(1, int((t1 - t0) / .06))):
                    f = k / max(1, int((t1 - t0) / .06)); ev.append((t0 + (t1 - t0) * f, -1, mido.Message("control_change", channel=ch, control=11, value=int(a + (b - a) * f))))
            last = 0
            for t, _, msg in sorted(ev, key=lambda e: (e[0], e[1])):
                k = int(t * 960); msg.time = k - last; last = k; tr.append(msg)
            mid, wav = os.path.join(tmp, stem + ".mid"), os.path.join(tmp, stem + ".wav"); m.save(mid)
            subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.7", "-r", str(SR), "-F", wav, SF, mid], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
            x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy(); n = int((dur + 3) * SR); out[stem] = np.vstack([x[:n], np.zeros((max(0, n - len(x)), 2), np.float32)])
        return out


def setup():
    """Fresh machine: get the free sampled orchestra and the two helpers by itself."""
    import importlib.util, shutil
    miss = [m for m in ("mido", "pedalboard", "pyloudnorm") if not importlib.util.find_spec(m)]
    if miss: subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", *miss], check=True)
    if not shutil.which("fluidsynth") or not os.path.exists(SF):
        for c in (["apt-get", "update"], ["apt-get", "install", "-y", "fluidsynth", "fluid-soundfont-gm"]): subprocess.run(c, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not shutil.which("fluidsynth") or not os.path.exists(SF): sys.exit("STOP: no orchestra on this machine (apt-get install fluidsynth fluid-soundfont-gm failed). Do not post a reel with the old flat loop.")


def compose(dur, mood, lift, build=None, stop=None, end=None, seed=7):
    """Returns stereo float32 [dur*SR, 2]."""
    setup()
    from pedalboard import Pedalboard, Reverb, HighpassFilter, LowpassFilter, Compressor, PeakFilter, Chorus
    random.seed(seed); M = MOODS[mood]; end = end if end is not None else dur - 1.7
    lift = min(max(lift, 2.0), max(end - 2, 2.0)); beats = max(4, round(lift * M["bpm"] / 60)); b = lift / beats; bar = 4 * b      # the lift is always a downbeat
    build = build if build is not None else lift * .5; B = Band(); stop = stop or (None, 0)
    dead = lambda t: stop[0] is not None and stop[0] - .02 <= t < stop[0] + stop[1]
    first = lift - int(np.ceil(lift / bar - 1e-6)) * bar; k = 0; t = first; bars = []
    while t < end - .25 * bar:
        bars.append((t, "light" if t >= lift - 1e-3 else "dark")); t += bar
    nd = sum(1 for x in bars if x[1] == "dark")

    def P(stem, prog, t, d, p, v, **k):
        if t < -.01 or dead(t) or t >= end - .02: return
        if stop[0] is not None and t < stop[0]: d = min(d, stop[0] - t)
        B.play(stem, prog, t, min(d, end - t + .05), p, v, **k)
    for i, (t, part) in enumerate(bars):
        dk = part == "dark"; j = i if dk else i - nd; name = M[part][j % 4]; bass, mid = CH[name]; hot = dk and t >= build - .3 * bar; pre = dk and i == nd - 1
        mel = M["mel"][(j % 4) * 4:(j % 4) * 4 + 4]; q = [t + n * b for n in range(4)]; e8 = [t + n * b / 2 for n in range(8)]; s16 = [t + n * b / 4 for n in range(16)]
        g = 1 if not dk else (.72 + .28 * i / max(1, nd - 1))                       # the dark part grows bar by bar
        if mood in ("build", "drive", "rise"):
            if mood == "build":
                for n, x in enumerate(e8): P("pulse", 38, x, b * .42, bass + 12 * (n % 4 == 3), (74 if n % 2 == 0 else 58) * g)
                if dk:
                    for n, x in enumerate(e8): P("drum_tick", 0, x, .05, 42, (34 if n % 2 else 46) * g)
                    P("piano", 0, q[0], b * 3.6, mid[-1] + 12, 62 * g); P("piano", 0, q[1] + b / 2, b * 2, mid[1] + 12, 50 * g); P("piano", 0, q[3], b, mid[0] + 12, 46 * g)
            if mood == "drive":
                for n in (0, 3, 6, 10, 12): P("piano", 0, s16[n], b * .8, bass + 24, 74 * g); P("piano", 0, s16[n], b * .8, mid[1 + n % 2], 66 * g)
                P("sub", 38, q[0], b * 1.6, bass, 92 * g); P("sub", 38, q[2] + b / 2, b * 1.2, bass, 84 * g)
                for x in (q[1], q[3]): P("drum_clap", 0, x, .1, 39, 74 * g)
            if mood == "rise" and dk:
                for n, (x, p) in enumerate(zip(e8, [mid[0], mid[1], mid[2], mid[1] + 12, mid[2], mid[1], mid[0], mid[1]])): P("piano", 0, x, b * 1.8, p + (0 if n else 0), (62 if n in (0, 4) else 46) * g)
                P("piano", 0, q[0], b * 3.8, bass + 12, 58 * g); P("piano", 0, q[0] + b, b * 2.5, mel[0] - 12, 60 * g)
            if hot:
                for n, x in enumerate(s16 if mood != "rise" else e8): P("spic", 48, x, b * .2, mid[n % 3] + (12 if n % 4 == 0 else 0), (60 if n % 4 == 0 else 44) * g)
                P("drum_low", 48, q[0], .5, 36, 88 * g); P("drum_low", 48, q[2] + (b / 2 if mood == "drive" else 0), .5, 36, 72 * g)
                P("timp", 47, q[0], b, bass + 12 if bass < 34 else bass, 74 * g)
            if pre:
                for n in range(16): P("timp", 47, t + bar / 2 + n * bar / 32, .1, 45 if mood != "rise" else 41, 38 + 4.6 * n)
            if dk:
                for p in mid: P("low", 44 if mood != "rise" else 49, t, bar * .98, p - 12, 56)
        elif mood in ("tender", "steady"):
            arp = [bass + 12, mid[0], mid[1], mid[2], mid[1] + 12 if mood == "tender" else mid[2], mid[2], mid[1], mid[0]]
            for n, (x, p) in enumerate(zip(e8, arp)): P("piano" if mood == "tender" else "gtr", 0 if mood == "tender" else 25, x, b * 2.2, p, (60 if n == 0 else 46) * g)
            for n, p in ((0, mel[0]), (2, mel[1]), (3, mel[2])) if j % 2 == 0 else ((0, mel[0]), (1.5, mel[2])): P("mel", 0, t + n * b, b * 2.4, p, 66 * g)
            if mood == "steady": P("bass", 32, q[0], b * 1.8, bass + (12 if bass < 31 else 0), 70); P("bass", 32, q[2], b * 1.8, bass + (12 if bass < 31 else 0), 58)
            if mood == "steady" and (hot or not dk):
                for n, x in enumerate(e8): P("drum_soft", 40, x, .1, 42 if n % 2 else 36 if n in (0, 4) else 40, 52 if n % 2 == 0 else 34)
            if hot or not dk: P("cello", 42, t, bar * .98, mid[0] - 12 if mid[0] > 55 else mid[1] - 12, 72); P("cello", 42, t + 2 * b, b * 1.9, mid[2] - 12, 60)
        else:   # playful
            for n, x in enumerate(q): P("ubass", 32, x, b * .7, [bass, bass + 7, bass + 12, bass + 7][n] + (12 if bass < 31 else 0), 82 if n % 2 == 0 else 66)
            if dk:
                for n in (1, 3, 5, 7): [P("pizz", 45, e8[n], .15, p + 12, 74) for p in mid[:3]]
                for n in (0, 3, 4, 6): P("marimba", 12, e8[n], .2, mel[n % 4] - (0 if n else 12), 66)
                P("drum_brush", 40, q[1], .1, 40, 50); P("drum_brush", 40, q[3], .1, 40, 56)
        if not dk:                                                                   # ---------------- the lift
            for p in mid: P("strings", 48, t, bar * 1.02, p, 84); P("strings", 48, t, bar * 1.02, p + 12, 66)
            if mood != "playful": [P("lead", 48, q[n], b * 1.05, mel[n], 88) for n in range(4)]
            if mood in ("build", "rise", "drive"):
                P("horn", 60, t, bar, mid[0], 78); P("horn", 60, t, bar, mid[2], 72)
                if mood == "drive": [P("brass", 61, s16[n], b * .4, p, 86) for n in (0, 6, 12) for p in mid]
                for n, x in enumerate(e8): P("piano", 0, x, b, [mid[0], mid[1], mid[2], mid[0] + 12][n % 4] + 12, 72 if n % 4 == 0 else 58)
                P("bassl", 43, t, bar, bass, 88); P("drum_kit", 16, q[0], .3, 36, 104); P("drum_kit", 16, q[2], .3, 36, 92); P("drum_kit", 16, q[2] + b / 2, .3, 36, 74)
                for x in (q[1], q[3]): P("drum_kit", 16, x, .3, 38, 84); P("drum_clap", 0, x, .2, 39, 84)
                for n, x in enumerate(e8): P("drum_kit", 16, x, .1, 42, 50 if n % 2 == 0 else 38)
                P("taiko", 116, q[0], 1, 48, 96); P("taiko", 116, q[3] + b / 2, 1, 50, 70); P("choir", 52, t, bar, mid[1], 58); P("choir", 52, t, bar, mid[2], 58)
                if j % 4 == 0: P("drum_crash", 0, t, 3, 49, 84)
            if mood == "playful":
                for n in (0, 2, 3, 4, 6, 7): [P("gtr", 25, e8[n] + z * .012, b * .5, p, 74 if n % 4 == 0 else 58) for z, p in enumerate(mid)]
                for x in (q[1], q[3]): P("drum_clap", 0, x, .1, 39, 78)
                P("drum_brush", 0, q[0], .1, 36, 80); P("drum_brush", 0, q[2], .1, 36, 74); [P("glock", 9, q[n], b, mel[n] + 0, 62) for n in range(4)]
    bass, mid = CH[M["last"]]                                                         # ---------------- real ending
    B.play("piano", 0, end, 3, bass + 12, 74); [B.play("piano", 0, end + n * .05, 3, p + 12 * (n > 2), 66) for n, p in enumerate(mid + [mid[0] + 12])]
    [B.play("strings", 48, end, dur - end + .4, p, 74) for p in mid]
    if mood in ("build", "rise", "drive"): B.play("taiko", 116, end, 2, 48, 100); B.play("bassl", 43, end, 2.5, bass, 90)
    if mood == "playful": B.play("glock", 9, end + .1, 2, 84, 70); B.play("pizz", 45, end, .2, 60, 90)
    for s in ("low",): B.swell(s, 0, 40), B.swell(s, build, 62), B.swell(s, lift - .1, 118), B.swell(s, lift + .3, 60)
    for s in ("spic",): B.swell(s, build, 58), B.swell(s, lift - .05, 116)
    for s in ("strings", "lead", "horn", "choir"): B.swell(s, max(0, lift - .5), 96), B.swell(s, lift + bar, 104), B.swell(s, end, 116), B.swell(s, end + .8, 92), B.swell(s, dur, 40)
    for s in ("cello",): B.swell(s, 0, 60), B.swell(s, build + bar, 86), B.swell(s, lift, 104), B.swell(s, end, 90), B.swell(s, dur, 40)
    with tempfile.TemporaryDirectory() as tmp: S = B.render(dur, tmp)
    G = dict(pulse=-7, drum_tick=-15, piano=-3, low=-11, spic=-9, drum_low=-5, timp=-9, sub=-5, drum_clap=-9, strings=-7, lead=-8, horn=-11, brass=-10, bassl=-7, drum_kit=-7, taiko=-6, choir=-14, drum_crash=-15,
             mel=-3, cello=-7, gtr=-5, bass=-7, drum_soft=-14, ubass=-5, pizz=-5, marimba=-8, drum_brush=-11, glock=-15)
    wet = {"piano": .22, "mel": .3, "strings": .34, "lead": .34, "horn": .36, "choir": .5, "cello": .3, "low": .4, "spic": .2, "timp": .3, "taiko": .3, "glock": .3, "drum_low": .28, "brass": .25}
    mix = np.zeros((int((dur + 3) * SR), 2), np.float32)
    for s, x in S.items():
        fx = [HighpassFilter(28 if s in ("pulse", "sub", "bassl", "bass", "ubass", "drum_kit", "drum_low", "taiko", "timp") else 110)]
        if s in ("pulse", "sub"): fx += [LowpassFilter(420 if s == "sub" else 900)]
        if s in ("strings", "lead", "low", "choir"): fx += [Chorus(rate_hz=.35, depth=.12, mix=.25), PeakFilter(2800, -3, .8)]
        w = wet.get(s, .08); fx += [Reverb(room_size=.72 if w > .2 else .35, damping=.45, wet_level=w, dry_level=1 - w * .5, width=1.0)]
        y = Pedalboard(fx)(x.T, SR).T; mix += y[:len(mix)] * 10 ** (G.get(s, -8) / 20)
    if stop[0] is not None:                                                            # real silence: the reverb dies too
        i0, i1 = int(stop[0] * SR), int((stop[0] + stop[1]) * SR); r = int(.18 * SR); env = np.ones(len(mix), np.float32); env[i0:i0 + r] = np.linspace(1, 0, r); env[i0 + r:i1] = 0
        n = int(.004 * SR); env[i1 - n:i1] = np.linspace(0, 1, n); mix *= env[:, None]
    mix = Pedalboard([Compressor(threshold_db=-20, ratio=2.2, attack_ms=25, release_ms=220)])(mix.T, SR).T
    mix = mix[: int(dur * SR)]; f = int(.5 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; mix[: int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR))[:, None]
    return mix / max(1e-6, np.abs(mix).max()) * .7


if __name__ == "__main__":
    a = sys.argv; import argparse
    p = argparse.ArgumentParser(); p.add_argument("out"); p.add_argument("dur", type=float); p.add_argument("mood"); p.add_argument("lift", type=float); p.add_argument("--build", type=float); p.add_argument("--stop", type=float, nargs=2); p.add_argument("--end", type=float); z = p.parse_args()
    x = compose(z.dur, z.mood, z.lift, z.build, z.stop, z.end)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", z.out], input=x.astype(np.float32).tobytes(), check=True); print(z.out, z.mood, "%.1f s" % z.dur)
