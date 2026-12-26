#!/usr/bin/env python3
"""The talking-reel editor (RULE 46 look, RULE 47 sound). Picture, music, effects and room sound are built as ONE timeline.
python3 tools/clean.py SPEC.json OUT.mp4 [--frames 0.1,3,...]       --frames = only preview pictures
python3 tools/clean.py SPEC.json OUT.mp4 --sound                    only make the sound again (picture of OUT.mp4 stays)
SPEC: { "pieces": [{"src","s","e","crop":"w:h:x:y","t0"}], "words": [{"w","s","e"}],
  "hook": "Elon Musk gave SpaceX a *10%\\\\hchance*", "hook_end": 2.6, "end": "question?", "end_len": 1.7, "hold": 1.7, "credit": "Video: NASA",
  TEXT  (never a plate, box, outline or shadow - the program refuses it): white letters on an EVEN part of the picture.
  "headroom": 320      so many pixels of clean background are added above the head (the wall / curtain simply goes on); the text stands there
  "y": 335             middle of the text; keep it between 280 and 420 (above = app buttons, below = hair)
  "gold": [words], "accent": "#FFD84A", "ink": "#FFFFFF", "size": 100, "chars": 17, "fix": {"wrong": "right"},
  "notes": [{"t": 21.0, "d": 3.0, "text": "Moms: *2.8 hours* a day\\nDads: 1.7", "src": "US Labor Dept, 2025"}]   our own fact (RULE 51); captions are off meanwhile
  "timer": [{"t": 9.0, "d": 3.2, "to": 17.72, "label": "One after the other"}]   a stopwatch; sound: "sfx" with "f": "tick:3.2", "db": -20
  MOVE  "punch": [t, ...]                 the picture jumps 12 % closer on a key sentence and stays there until the next cut (max 3 per reel)
        "push": 0.05                      every piece glides in by this much
        "broll": [{"t": 3.1, "d": 1.8, "src": file or https, "s": 559, "x": 0.5, "zoom": 1.0, "amb": -20, "fx": "whoosh"}]   real cutaways (allowed footage only)
  SOUND "music": {"mood": "build|rise|tender|drive|playful|steady", "lift": 21.4, "build": 9.0, "stop": [20.6, 0.8]}
              lift = the second where the story turns good (first word after it lands on the downbeat); stop = silence right before it
        "sfx": [{"t": 20.4, "f": "riser|hit|whoosh|deep|pop|heart" or a file, "db": -14}]
        "duck": -11, "swell": -5         music against the voice, while he speaks / in the pauses, measured like a phone speaker (RULE 55; leave both out: these are the defaults, anything below -16 is raised to -11)
}
"std": 56            the standard of 27 Dec 2026 (RULE 56, STANDARD.md, tools/std56.py): title at the top inside the safe zone, captions lower middle, words one by one, sounds of the recipe by themselves,
                     "whoosh": [t, ...] (story changes place or speaker), "numbers": [t, ...], "music": {..., "stops": [[t, d], ...]} more silences, "story": {...}, "frame": {...}, "cap_y": fixed caption height
Times in punch / broll / music / sfx are seconds of the finished reel. Without "music" a plan is made from the text (never one flat loop)."""
import json, os, re, subprocess, sys, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W, H, FPS, SR = 1080, 1920, 30, 48000
sys.path.insert(0, HERE)
run = lambda *a: subprocess.run([str(x) for x in a], check=True)
ts = lambda t: "%d:%02d:%05.2f" % (int(t // 3600), int(t % 3600 // 60), max(t, 0) % 60)
ass_c = lambda h: "&H00%s%s%s&" % (h[5:7], h[3:5], h[1:3])
SFX = {"riser": "sfx_pack/risers/Riser_2.mp3", "whoosh": "sfx_pack/whoosh/Cinematic_Whoosh.mp3", "deep": "sfx_pack/whoosh/Deep_Woosh.mp3", "hit": "tools/assets/impact.wav", "pop": "tools/assets/pop.wav", "swish": "tools/assets/swish.wav"}


def sound(path, ss=0, d=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(d)] if d else []) + ["-i", path, "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).copy()


def heart(d, bpm0=70, bpm1=150):
    """A heartbeat that gets faster (our own, two soft thumps)."""
    out = np.zeros((int(d * SR), 2), np.float32); t = 0.0
    while t < d - .35:
        for off, g in ((0, 1), (.16, .65)):
            n = int(.18 * SR); x = np.arange(n) / SR; y = np.sin(2 * np.pi * (58 * x + 24 * (1 - np.exp(-x * 30)) / 30)) * np.exp(-x * 22) * g; i = int((t + off) * SR); out[i:i + n] += y[: len(out) - i, None]
        t += 60 / (bpm0 + (bpm1 - bpm0) * t / d)
    return out


def ticks(d, gap=.25):
    """A soft clock (our own): tick, tock, four a second. For a "timer"."""
    out = np.zeros((int(d * SR), 2), np.float32); n = int(.045 * SR); x = np.arange(n) / SR; r = np.random.default_rng(3)
    for k in range(int(d / gap)):
        y = (np.sin(2 * np.pi * (2100 if k % 2 == 0 else 1650) * x) * .6 + r.normal(0, .25, n)) * np.exp(-x * 140); i = int(k * gap * SR); out[i:i + n] += y[: len(out) - i, None].astype(np.float32)
    return out / max(1e-6, np.abs(out).max()) * .7


def load_sfx(f):
    import std56
    if f in std56.OWN: return std56.OWN[f]()
    if f == "heart": return heart(3.2)
    if f.startswith("tick"): return ticks(float(f.partition(":")[2] or 3))
    p = os.path.join(ROOT, SFX.get(f, f)); 
    if not os.path.exists(p) and "assets" in p: run(sys.executable, os.path.join(HERE, "sfx.py"), os.path.join(HERE, "assets"))
    x = sound(p); a = np.abs(x).max(1); k = np.nonzero(a > .01 * a.max())[0]; x = x[k[0]:k[-1] + 1]; n = min(len(x), int(.006 * SR)); x[:n] *= np.linspace(0, 1, n)[:, None]; m = min(len(x), int(.12 * SR)); x[-m:] *= np.linspace(1, 0, m)[:, None]
    return x / max(1e-6, np.abs(x).max())


def limit(x, top):
    """Look-ahead limiter: nothing goes over `top`, nothing is made louder."""
    b = 48; n = len(x) // b + 1; p = np.abs(np.pad(x, ((0, n * b - len(x)), (0, 0)))).reshape(n, b, 2).max((1, 2)); need = np.minimum(1, top / np.maximum(p, 1e-6))
    need = np.minimum.reduce([np.concatenate([need[k:], np.ones(k)]) if k > 0 else np.concatenate([np.ones(-k), need[:k]]) if k < 0 else need for k in range(-1, 5)]); g = np.empty(n); c = 1.0
    for i, v in enumerate(need): c = v if v < c else c + (1 - c) * .012 if c + (1 - c) * .012 < v else v; g[i] = c
    g = np.convolve(np.pad(g, 1, mode="edge"), np.ones(3) / 3, "valid"); y = x * np.interp(np.arange(len(x)), np.arange(n) * b, g)[:, None]; return np.clip(y, -top, top)


def auto_music(S, sents, dur):
    """No plan given: the story turns at the sentence that starts nearest to 60 % of the reel, after a breath of silence."""
    c = [t for t in sents if dur * .4 < t < dur * .78] or [dur * .6]; l = min(c, key=lambda t: abs(t - dur * .6)); return {"mood": S.get("mood", "steady"), "lift": round(l, 2), "stop": [round(l - .45, 2), .45]}


def mix(voice, dur, S, cues):
    """voice: float32 stereo. Returns the finished sound and the measured report."""
    from score import compose, setup; setup(); import pyloudnorm as pl; from pedalboard import Pedalboard, HighpassFilter, Compressor, PeakFilter, HighShelfFilter
    n = int(dur * SR); v = np.zeros((n, 2), np.float32); v[: min(n, len(voice))] = voice[:n]; M = S["music"]
    fl = np.sqrt((v[: n // 4800 * 4800].reshape(-1, 4800, 2) ** 2).mean((1, 2))) + 1e-7; fl = 20 * np.log10(fl[fl > 2e-6]); hiss = float(np.percentile(fl, 4) - np.percentile(fl, 90)) if len(fl) else -99
    if S.get("std") and hiss > -40: v = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "afftdn=nr=9:nf=-42:tn=1", "-f", "f32le", "-"], input=v.tobytes(), capture_output=True).stdout, np.float32).reshape(-1, 2).copy()[:n]; v = np.vstack([v, np.zeros((n - len(v), 2), np.float32)])      # hiss out before the music comes (standard, stage 5)
    v = Pedalboard([HighpassFilter(75), PeakFilter(240, -1.5, 1), PeakFilter(3200, 2, .9), HighShelfFilter(9000, 1.5), Compressor(-24, 2.6, 6, 120)])(v.T, SR).T; met = pl.Meter(SR); v *= 10 ** ((-15.2 - met.integrated_loudness(v)) / 20)
    # where is he speaking? (100 blocks a second)
    b = SR // 100; e = np.sqrt((v[: n // b * b].reshape(-1, b, 2) ** 2).mean((1, 2))) + 1e-7; db = 20 * np.log10(e); sp = np.percentile(db, 90); talk = db > sp - 21; k = np.convolve(talk, np.ones(5), "same") >= 2; on = np.nonzero(k)[0]; act = np.zeros(len(k), bool)
    for i, j in zip(on, on[1:]):
        if j - i <= 34: act[i:j + 1] = True                                     # gaps under 0.34 s are not pauses
    duck, swell, free = S.get("duck"), S.get("swell"), S.get("free")
    duck = -11 if duck is None or duck < -16 else duck; swell = -5 if swell is None or swell < -7 else swell; free = -3 if free is None or free < -5 else free      # RULE 55 (owner, 26 Dec 2026): the music must be HEARD. Old plans with -20 and less get the new level by themselves
    tgt = np.where(act, duck, swell).astype(float); last = on[-1] if len(on) else 0; tgt[last + 12:] = free; first = on[0] if len(on) else 0; tgt[:first] = swell
    look = 14; tgt = np.minimum.reduce([np.roll(tgt, -s) for s in range(look)]) if len(tgt) > look else tgt; tgt[-look:] = free if last + 12 < len(tgt) - look else tgt[-look:]    # music goes down BEFORE the word
    g = np.empty_like(tgt); cur = tgt[0]
    for i, x in enumerate(tgt): cur += (x - cur) * (.22 if x < cur else .075); g[i] = cur
    import bgm; m, key = (None, None) if M.get("own_notes") else bgm.piece(dur, M["mood"], M["lift"], M.get("stop"), M.get("end"), M.get("track"), M.get("a"), M.get("b"))
    if m is None: m = compose(dur, M["mood"], M["lift"], M.get("build"), tuple(M["stop"]) if M.get("stop") else None, M.get("end"), M.get("seed", 7))[:n]
    m = m[:n]; m = np.vstack([m, np.zeros((n - len(m), 2), np.float32)])
    # even out: the dark part may be softer than the lift, but only by about 5 dB
    w = SR; L = np.array([20 * np.log10(np.sqrt((m[max(0, i - w):i + w] ** 2).mean()) + 1e-6) for i in range(0, n, SR // 4)]); ref = np.percentile(L, 85); want = np.clip(ref - (ref - L) * .42, ref - 6, ref + 1); gain = np.where(L < ref - 45, 0, np.clip(want - L, -6, 16)); gain = np.convolve(np.pad(gain, 4, mode="edge"), np.ones(9) / 9, "valid"); m *= 10 ** (np.interp(np.arange(n), np.arange(len(gain)) * (SR // 4), gain) / 20)[:, None]
    if M.get("stop"): i0, i1 = (int(x * SR) for x in (M["stop"][0], sum(M["stop"]))); r = int(.15 * SR); m[i0:i0 + r] *= np.linspace(1, 0, r)[:, None]; m[i0 + r:i1] = 0
    for a0, d0 in M.get("stops", []):                                          # more planned silences (a second key line)
        i0, i1 = int(a0 * SR), int((a0 + d0) * SR); r = int(.10 * SR); q = int(.03 * SR); m[i0:i0 + r] *= np.linspace(1, 0, r)[:, None][: len(m[i0:i0 + r])]; m[i0 + r:i1] = 0; m[i1:i1 + q] *= np.linspace(0, 1, q)[:, None][: len(m[i1:i1 + q])]
    from pedalboard import LowShelfFilter; from scipy.signal import butter, sosfilt
    lm = met.integrated_loudness(m); m = m * 10 ** ((-20 - lm) / 20) if np.isfinite(lm) else m
    m = Pedalboard([HighpassFilter(55), LowShelfFilter(180, -3), PeakFilter(2600, -2.5, .8), Compressor(-27, 3, 18, 240)])(m.astype(np.float32).T, SR).T.copy()      # room for the consonants of the voice, no mud
    hp = butter(2, 350, "hp", fs=SR, output="sos"); phone = lambda x: sosfilt(hp, x, axis=0).astype(np.float32)      # a phone speaker plays nothing below about 350 Hz: levels are measured the way a phone sounds
    A = np.repeat(act, b); A = np.pad(A, (0, n - len(A))); vs = met.integrated_loudness(v[A]); vp, ms = met.integrated_loudness(phone(v)[A]), met.integrated_loudness(phone(m)[A]); m *= 10 ** ((vp - ms) / 20)       # 0 dB = as loud as the voice; the curve does the rest
    m *= 10 ** (np.interp(np.arange(n), np.arange(len(g)) * b, g) / 20)[:, None]
    li = int(M["lift"] * SR); T = np.arange(n) < li
    for mask, want in ((T, duck - 1.2), (~T, duck + 1.3)):                            # both halves sit where they should under the voice: tension a bit lower, lift clearly higher
        q = A & mask
        if q.sum() > SR and np.abs(m[q]).max() > 1e-4: m[mask] *= 10 ** ((want - (met.integrated_loudness(phone(m)[q]) - vp)) / 20)
    fx = np.zeros((n + 4 * SR, 2), np.float32)
    for q in cues:
        x = q["x"] if "x" in q else load_sfx(q["f"])
        if "rel" in q: import std56; x = x[-int(q["len"] * SR):] if q.get("len") else x; q["db"] = round(float(20 * np.log10(np.percentile(np.sqrt((v[: n // 4800 * 4800].reshape(-1, 4800, 2) ** 2).mean((1, 2))), 88) + 1e-7)) + q["rel"] - std56.rms100(x), 1)      # as loud as the voice minus "rel"
        x = x * 10 ** (q.get("db", -14) / 20); i = int((q["t"] - (len(x) / SR if q.get("f") == "riser" else 0)) * SR)
        if i < 0: x, i = x[-i:], 0
        x = x[: len(fx) - i]; fx[i:i + len(x)] += x
    out = v + m + fx[:n]; f = int(.35 * SR); out[-f:] *= np.linspace(1, 0, f)[:, None]; pre = met.integrated_loudness(out); out *= 10 ** ((-14.3 - pre) / 20); out = limit(out, 10 ** (-1.4 / 20))
    def loud(x, mask): return float(met.integrated_loudness(x[mask])) if mask.sum() > SR * .5 else float("nan")
    # the planned silence (music stop) does not count as a weak pause
    pause = ~A & (np.arange(n) < (last + 12) * b); st = M.get("stop") or [0, 0]; 
    for a0, d0 in [st] + list(M.get("stops", [])): pause &= ~((np.arange(n) >= (a0 - .05) * SR) & (np.arange(n) < (a0 + d0 + .05) * SR))
    tail = np.arange(n) >= (last + 25) * b; half = np.arange(n) < M["lift"] * SR
    mp = phone(m); M = dict(M, track=key) if key else M
    R = {"voice_lufs": round(vs, 1), "music_under_voice_db": round(loud(mp, A) - vp, 1), "music_under_voice_before_lift_db": round(loud(mp, A & half) - vp, 1), "music_under_voice_after_lift_db": round(loud(mp, A & ~half) - vp, 1),
         "music_in_pauses_db": round(loud(mp, pause) - vp, 1), "music_at_end_db": round(loud(mp, tail) - vp, 1), "music_under_voice_full_band_db": round(loud(m, A) - vs, 1), "final_lufs": round(met.integrated_loudness(out), 1), "peak_db": round(20 * np.log10(np.abs(out).max()), 1), "music": M}
    R = {k: float(round(float(v), 1)) if k != "music" else v for k, v in R.items()}
    R["ok"] = bool(-14 <= R["music_under_voice_db"] <= -8 and R["peak_db"] <= -.8 and -16 <= R["final_lufs"] <= -12.5 and (np.isnan(R["music_in_pauses_db"]) or R["music_in_pauses_db"] - R["music_under_voice_db"] >= 2.5)); return out.astype(np.float32), R


def main():
    S = json.load(open(sys.argv[1])); out = sys.argv[2]; tmp = tempfile.mkdtemp(); import cv2
    if "--sound" not in sys.argv: import value_gate; value_gate.enforce(S)   # RULE 48: no value = no reel (RULE 51 share gate: talk.py, duo.py, podcast.py, on the plan)
    if S.get("ink") in ("box", "plate") or S.get("plate") or S.get("shadow") or S.get("outline"): sys.exit("STOP: a plate / box / outline / shadow behind text is forbidden (owner, 24 Dec 2026). Use headroom and an even background.")
    G = {"bright": 0.0, "contrast": 1.03, "gamma": 1.04, "sat": 1.05, **S.get("grade", {})}; eq = "eq=brightness=%(bright)s:contrast=%(contrast)s:gamma=%(gamma)s:saturation=%(sat)s" % G; std = S.get("std") == 56
    if std and G.get("black", .03): eq = "colorlevels=rimin={0}:gimin={0}:bimin={0},".format(G.get("black", .03)) + eq      # dark studio walls become really black, no seam to the title area
    if std: import std56; w_ = G.get("warm", .018); eq += f",colorbalance=rs={w_ * .6:.3f}:bs={-w_:.3f}:rm={w_:.3f}:bm={-w_:.3f}:rh={w_ * .5:.3f}:bh={-w_ * .6:.3f}"; S.setdefault("push", .035); S["credit_y"] = std56.CREDIT_Y      # warm and clean, skin natural
    # ---- timeline
    words, t0, cuts, voice = [], 0.0, [0.0], []
    for i, p in enumerate(S["pieces"]):
        p["n"] = round((p["e"] - p["s"]) * FPS); d = p["n"] / FPS; a = sound(p["src"], max(p["s"] - p.get("t0", 0), 0), d + .05)[: int(d * SR)]; a = np.vstack([a, np.zeros((int(d * SR) - len(a), 2), np.float32)]) if len(a) < int(d * SR) else a
        f = int(.008 * SR); z = S["pieces"]; same = lambda x, y: x["src"] == y["src"] and abs(x["s"] + round((x["e"] - x["s"]) * FPS) / FPS - y["s"]) < .0004      # the voice runs on under a new picture: no fade there
        if not (i and same(z[i - 1], p)): a[:f] *= np.linspace(0, 1, f)[:, None]
        if not (i + 1 < len(z) and same(p, z[i + 1])): a[-f:] *= np.linspace(1, 0, f)[:, None]
        voice.append(a)
        for q in S["words"]:
            if p["s"] - .06 <= q["s"] < p["e"] - .04: words.append({"w": q["w"], "s": t0 + max(q["s"] - p["s"], 0), "e": t0 + min(q["e"], p["e"]) - p["s"], "p": i})
        t0 += d; cuts.append(round(t0, 3))
    hold = float(S.get("hold", 1.7)); dur = t0 + hold; N = round(dur * FPS); voice = np.vstack(voice)
    sents = [w["s"] for k, w in enumerate(words) if k == 0 or re.search(r"[.?!]$", words[k - 1]["w"])]
    if not isinstance(S.get("music"), dict): S["music"] = auto_music(S, sents, dur)
    # ---- text
    from PIL import ImageFont
    fx, gold = {k.lower(): v for k, v in S.get("fix", {}).items()}, {g.lower() for g in S.get("gold", [])}; norm = lambda w: re.sub(r"[^\w$%']", "", w).lower()
    size = S.get("size", 100); font = "Poppins SemiBold" if std else "Poppins ExtraBold"; ff = ImageFont.truetype(os.path.join(HERE, "fonts", "Poppins-ExtraBold.ttf"), 100); KF = sum(ff.getmetrics()) / 100; base, hi = ass_c(S.get("ink", "#FFFFFF")), ass_c(S.get("accent", "#FFD84A"))
    st = "Style: %s," + font + ",%d," + base[:-1] + "," + base[:-1] + "," + base[:-1] + "," + base[:-1] + ",0,0,0,0,100,100,-1,0,1,0,0,5,60,60,0,1\n"
    ass = "[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n" + st % ("Cap", size * KF) + "Style: Small,Poppins,42,&H28FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,1,0,0,5,60,60,0,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    Y = std56.HOOK_Y if std else S.get("y", 335); plain = lambda t: t.replace("*", "").replace("\\h", " "); mark = lambda t: re.sub(r"\*([^*]+)\*", lambda m: ("{\\fnPoppins ExtraBold\\c%s}%s{\\fnPoppins SemiBold\\c%s}" if std else "{\\c%s}%s{\\c%s}") % (hi, m.group(1), base), t)
    def ev(a, b, t, sz, pop=True):
        L = t.split("\n"); s = ""; z = min([sz] + [sz * 950 / max(1, ff.getlength(plain(x)) * sz / 100) for x in L]); lh = z * 1.12       # z = real letter size in px; libass counts line height, so * KF
        for k, x in enumerate(L):
            s += "Dialogue: 1,%s,%s,Cap,,0,0,0,,{\\an5\\pos(540,%d)\\fs%d%s\\fad(0,60)}%s\n" % (ts(a), ts(b), Y - (18 if len(L) > 1 else 0) + (k - (len(L) - 1) / 2) * lh, round(z * KF), "\\fscx90\\fscy90\\t(0,90,\\fscx100\\fscy100)" if pop else "", mark(x))
        return s
    def two(t):                                          # hook / question: best break into two lines
        w = t.split(" "); 
        if ff.getlength(plain(t)) <= 900 or len(w) < 3: return t
        k = min(range(1, len(w)), key=lambda k: max(ff.getlength(plain(" ".join(w[:k]))), ff.getlength(plain(" ".join(w[k:]))))); a, b = " ".join(w[:k]), " ".join(w[k:])
        if a.count("*") % 2: a, b = a + "*", "*" + b
        return a + "\n" + b
    he = S.get("hook_end", 2.6) if S.get("hook") else 0; et = dur - S.get("end_len", 1.7) if S.get("end") else dur + 1
    if S.get("hook"): ass += ev(0, he, two(S["hook"]), S.get("hook_size", 100), False)
    if S.get("end"): ass += ev(et, dur + .1, two(S["end"]), S.get("hook_size", 100))
    if S.get("credit"): ass += "Dialogue: 0,%s,%s,Small,,0,0,0,,{\\an5\\pos(540,%d)\\fad(200,300)}%s\n" % (ts(he), ts(min(dur, he + S.get("credit_len", 3))), S.get("credit_y", 1500), S["credit"])
    WEAK = set("a an the i to of in on at and or but that my your his our is was were be if for with it we you they he she so as by not very".split()); ph, cur, j = [], [], []
    for w in words:
        if j and re.match(r"^(%|[-,.]\S)", w["w"]) and w["p"] == j[-1]["p"]: j[-1]["w"] += w["w"]; j[-1]["e"] = w["e"]
        else: j.append(dict(w))
    words = [w for w in j if fx.get(norm(w["w"]), "x") != ""]
    for k, w in enumerate(words):
        cur.append(w); nx = words[k + 1] if k + 1 < len(words) else None; n = sum(len(c["w"]) + 1 for c in cur)
        if not nx or nx["p"] != w["p"] or re.search(r"[.?!,]$", w["w"]) and len(cur) > 1 or re.search(r"[.?!]$", w["w"]) or n + len(nx["w"]) > S.get("chars", 17) or std and len(cur) >= 3 or nx["s"] - w["e"] > .45:
            keep = []
            if nx and nx["p"] == w["p"] and not re.search(r"[.?!,]$", w["w"]) and nx["s"] - w["e"] <= .45:
                while len(cur) > 2 and norm(cur[-1]["w"]) in WEAK: keep.insert(0, cur.pop())
            ph.append(cur); cur = keep
    j = []
    for c in ph:
        if j and len(j[-1]) == 1 and norm(j[-1][0]["w"]) in WEAK and c[0]["s"] - j[-1][0]["e"] < 3.2: j[-1] = j[-1] + c
        elif j and len(c) == 1 and c[0]["p"] == j[-1][-1]["p"] and (norm(c[0]["w"]) in WEAK or std and len(j[-1]) == 3 or sum(len(x["w"]) + 1 for x in j[-1] + c) <= S.get("chars", 17) + 6 and not (std and len(j[-1]) >= 3)) and not re.search(r"[.?!]$", j[-1][-1]["w"]) and c[0]["s"] - j[-1][-1]["e"] < .6: j[-1] = j[-1] + c
        else: j.append(c)
    if std: j = [q for c in j for q in ([c] if len(c) <= 3 else [c[:len(c) // 2], c[len(c) // 2:]] if len(c) <= 6 else [c[i:i + 3] for i in range(0, len(c), 3)])]          # never four words in one line
    NT = [dict(q, t=float(q["t"]), d=float(q.get("d", 3))) for q in S.get("notes", [])]
    ph = j; mute = [(b["t"], b["t"] + b["d"]) for b in S.get("broll", []) if b.get("notext")] + [(q["t"] - .05, q["t"] + q["d"]) for q in NT]
    for q in NT:                                         # RULE 51: a true fact that the clip does not say, with its source in small letters below
        L = re.split(r"\n|\\[nN]", q["text"]); z = min([q.get("size", 84)] + [q.get("size", 84) * 960 / max(1, ff.getlength(plain(x)) * q.get("size", 84) / 100) for x in L]); lh = z * 1.14; top = q.get("y", Y) - (len(L) - 1) / 2 * lh - 12; top = top if "y" in q else min(top, 334 - (len(L) - 1) * lh - z * .5)     # the source line stays above the hair
        for i, x in enumerate(L): ass += "Dialogue: 1,%s,%s,Cap,,0,0,0,,{\\an5\\pos(540,%d)\\fs%d\\fad(%d,120)}%s\n" % (ts(q["t"] + i * q.get("step", .0)), ts(q["t"] + q["d"]), top + i * lh, round(z * KF), 160, mark(x))
        ass += "Dialogue: 1,%s,%s,Small,,0,0,0,,{\\an5\\pos(540,%d)\\fad(220,120)}%s\n" % (ts(q["t"] + .1), ts(q["t"] + q["d"]), top + (len(L) - 1) * lh + z * .5 + 38, "Source: " + q["src"])
    for q in S.get("timer", []):                         # a stopwatch that runs to the time that was really measured, while the picture runs faster (say that in the caption of the post)
        z, y, hold, m = q.get("size", 170), q.get("y", 350), q.get("hold", .5), int(q["d"] * 12); mute.append((q["t"] - .05, q["t"] + q["d"] + hold)); dw = max(ff.getlength(c) for c in "0123456789") * z / 100; pw = ff.getlength(".") * z / 100
        for i in range(m + 1):
            a, b = q["t"] + q["d"] * i / m, q["t"] + q["d"] * (i + 1) / m if i < m else q["t"] + q["d"] + hold; t = "%05.2f" % (q["to"] * i / m); x = 540 - (4 * dw + pw) / 2
            for c in t: d = pw if c == "." else dw; ass += "Dialogue: 2,%s,%s,Cap,,0,0,0,,{\\an5\\pos(%d,%d)\\fs%d\\c%s}%s\n" % (ts(a), ts(b), x + d / 2, y, round(z * KF), hi if i == m else base, c); x += d
        if q.get("label"): ass += "Dialogue: 2,%s,%s,Cap,,0,0,0,,{\\an5\\pos(540,%d)\\fs%d}%s\n" % (ts(q["t"]), ts(q["t"] + q["d"] + hold), y - z * .5 - 58, round(62 * KF), mark(q["label"]))
    PH = []
    for k, c in enumerate(ph):
        a, b = c[0]["s"], (ph[k + 1][0]["s"] if k + 1 < len(ph) and ph[k + 1][0]["s"] - c[-1]["e"] < .6 else c[-1]["e"] + .3); a, b = max(a, he), min(b, et)
        b = min([b] + [x for x, y in mute if a < x < b])          # a caption leaves before a note or a text-free cutaway comes
        if b - a < (.45 if std and c[0]["s"] < he else .12) or any(x <= a < y for x, y in mute): continue          # the rest of a line that began under the title does not flash up
        PH.append((c, a, b)); ass += "" if std else ev(a, b, mark_words(c, fx, gold, norm), size)

    def cap(c, a, b, y):                                 # standard: one line, the words come one by one exactly when they are spoken, the keyword is bold and yellow
        W_ = [(fx.get(norm(x["w"]), x["w"]), norm(x["w"]) in gold, x["s"]) for x in c]; z = min(size, size * 960 / max(1, ff.getlength(" ".join(q[0] for q in W_)) * size / 100)); o = ""
        for k, (t, g_, t1) in enumerate(W_): i = max(0, int((t1 - a) * 1000)); o += ("{\\fnPoppins ExtraBold\\c%s" % hi if g_ else "{\\fnPoppins SemiBold\\c%s" % base) + ("\\alpha&HFF&\\t(%d,%d,\\alpha&H00&)}" % (i, i + 70) if i > 40 else "\\alpha&H00&}") + t + (" " if k < len(W_) - 1 else "")
        return "Dialogue: 1,%s,%s,Cap,,0,0,0,,{\\an5\\pos(540,%d)\\fs%d}%s\n" % (ts(a), ts(b), y, round(z * KF), o)
    af = os.path.join(tmp, "t.ass"); vf = f"ass={af}:fontsdir={os.path.join(HERE, chr(102) + "onts")},format=yuv420p"
    # ---- picture: read, add headroom, move, cut away
    B = S.get("broll", []); 
    for b in B:
        f = os.path.join(tmp, "b%.2f.mp4" % b["t"]); x = b.get("x", .5); z = b.get("zoom", 1.0)
        run("ffmpeg", "-v", "error", "-y", "-ss", b["s"], "-t", b["d"] * b.get("speed", 1) + .3, "-i", b["src"], "-an", "-vf", f"crop=ih*9/16/{z}:ih/{z}:(iw-ow)*{x}:(ih-oh)*{b.get('yy', .5)},scale={W}:{H}:flags=lanczos,setpts=PTS/{b.get('speed', 1)},fps={FPS},{eq}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", f); b["file"] = f
    head = int(S.get("headroom", 320)); det = cv2.FaceDetectorYN_create(os.path.join(HERE, "models", "face_detection_yunet_2023mar.onnx"), "", (270, 480), .5, .3, 20); punch = sorted(S.get("punch", [])); push = S.get("push", .05)

    def extend(f):
        if head <= 0: return f
        top = f[:10].mean(0, keepdims=True).astype(np.float32); med = np.median(top, 1, keepdims=True); top = np.where(top.mean(2, keepdims=True) > med.mean() + 45, med, top)     # a bright wall or lamp in a corner does not climb up
        top = top * 0 if S.get('black_top') else top; top = cv2.GaussianBlur(np.pad(top, ((0, 0), (300, 300), (0, 0)), mode="edge"), (0, 0), 95)[:, 300:-300]; o = np.empty_like(f); o[:head] = np.clip(top, 0, 255); o[head:] = f[: H - head]
        r = 90; a = (np.linspace(0, 1, r) ** .8)[:, None, None]; o[head:head + r] = (top * (1 - a) + o[head:head + r] * a).astype(np.uint8); return o

    def frames(want=None):
        k = 0; last = None; cy = head + 120
        for i, p in enumerate(S["pieces"]):
            pr = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(max(p.get("look", p["s"]) - p.get("t0", 0), 0)), "-i", p["src"], "-an", "-vf", f"crop={p['crop']},scale={W}:{H}:flags=lanczos,fps={FPS},{p.get('eq') or eq}", "-frames:v", str(p["n"]), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
            for q in range(p["n"]):
                raw = pr.stdout.read(W * H * 3)
                if len(raw) == W * H * 3: last = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
                t = k / FPS
                if q == 0:
                    r = det.detect(cv2.resize(last, (270, 480)))[1]
                    if r is not None: r = max(r, key=lambda d: d[2] * d[3] - 40 * abs(d[0] + d[2] / 2 - 135)); cy = head + (r[1] - r[3] * .3) * 4      # grow downwards from the hair line: the head never climbs into the text
                yield from shot(k, t, last, i, q / max(1, p["n"] - 1), cy, want); k += 1
            pr.stdout.close(); pr.wait()
        while k < N: yield from shot(k, k / FPS, last, len(S["pieces"]) - 1, 1 + (k / FPS - t0) / max(.1, cuts[-1] - cuts[-2]), cy, want); k += 1
    caps = {}

    def shot(k, t, f, i, rel, cy, want):
        if want is not None and k not in want: return
        for b in B:
            if b["t"] <= t < b["t"] + b["d"]:
                c = caps.setdefault(b["t"], cv2.VideoCapture(b["file"])); n = int(round((t - b["t"]) * FPS)); c.set(1, n) if want is not None else None; ok, x = c.read(); f = x if ok else caps.get(-b["t"] - 1, f); caps[-b["t"] - 1] = f; yield k, f; return
        rel = min(rel, 1.4) if not std else (min(rel, 1) ** 2 * (3 - 2 * min(rel, 1)) + .35 * max(0, min(rel, 1.4) - 1)); z = 1 + push * rel; pp = [x for x in punch if cuts[i] - .02 <= x <= t < et]
        if pp: q_ = min(1, (t - pp[-1]) / (.28 if std else .1)); z += (.10 if std else .13) * (q_ * q_ * (3 - 2 * q_) if std else q_)
        f = extend(f)
        if z > 1.001: f = cv2.warpAffine(f, np.float32([[z, 0, 540 * (1 - z)], [0, z, cy * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        if i < len(S["pieces"]) and S["pieces"][min(i, len(S["pieces"]) - 1)].get("fade"):                 # below this line lies something that must not be seen (mug, pop-up of the show): the picture runs softly into the dark
            y0 = int(S["pieces"][min(i, len(S["pieces"]) - 1)]["fade"]); f = f.copy(); r = np.clip(1 - (np.arange(H) - y0) / 130., 0, 1); r = (r * r * (3 - 2 * r)).astype(np.float32); f[y0:] = (f[y0:] * r[y0:, None, None]).astype(np.uint8)
        yield k, f

    def still(t):                                        # one finished picture without words, quickly
        i = max(0, min(len(S["pieces"]) - 1, int(np.searchsorted(cuts, t, "right")) - 1)); p = S["pieces"][i]; d = min(t - cuts[i], p["n"] / FPS - .04); raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % max(p.get("look", p["s"]) - p.get("t0", 0) + d, 0), "-i", p["src"], "-an", "-vf", f"crop={p['crop']},scale={W}:{H}:flags=lanczos,{p.get('eq') or eq}", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        return next(shot(0, t, np.frombuffer(raw, np.uint8).reshape(H, W, 3), i, d / max(.1, p["n"] / FPS), head + 400, None))[1] if len(raw) == W * H * 3 else None
    capy, dim = (std56.readable(still, PH, lambda c: ff.getlength(" ".join(fx.get(norm(x["w"]), x["w"]) for x in c)) * size / 100, size, S) if "--sound" not in sys.argv else (S.get("cap_y", 1330), [])) if std else (Y, [])
    if std: ass += "".join(cap(c, a, b, capy) for c, a, b in PH); print("captions at y", capy, "| too bright behind the words at:", dim or "nowhere")
    open(af, "w").write(ass)
    if "--frames" in sys.argv:
        T = [float(x) for x in sys.argv[sys.argv.index("--frames") + 1].split(",")]; want = {min(N - 1, int(x * FPS)): x for x in T}
        for k, f in frames(set(want)):
            g = os.path.join(tmp, "x.png"); cv2.imwrite(g, f); run("ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", "0.05", "-i", g, "-vf", f"setpts=PTS+{k / FPS}/TB,{vf},format=rgb24", "-frames:v", "1", out.rsplit(".", 1)[0] + "_%05.1f.png" % want[k])
        print("frames", round(dur, 2), "s", len(ph), "phrases | music", S["music"]); return
    # ---- sound
    cues = [dict(q) for q in S.get("sfx", [])]
    for b in B:
        if b.get("fx", "whoosh"): cues.append({"t": max(0, b["t"] - .12), "f": b.get("fx", "whoosh"), "db": b.get("fxdb", -17)})
        if b.get("amb") is not None:
            x = sound(b["src"], b["s"], b["d"] + .5); 
            if len(x): r = int(.12 * SR); x[:r] *= np.linspace(0, 1, r)[:, None]; m = int(.45 * SR); x[-m:] *= np.linspace(1, 0, m)[:, None]; cues.append({"t": b["t"], "x": x / max(1e-6, np.abs(x).max()), "db": b["amb"], "name": "own sound of the shot"})
    if std: cues += std56.recipe(S, dur, he, cuts, et)
    if not std and S["music"].get("stop") and not any(q.get("f") == "riser" for q in cues): cues.append({"t": S["music"]["stop"][0] + .05, "f": "riser", "db": -20})
    if not std and not any(abs(q["t"] - S["music"]["lift"]) < .1 and q.get("f") == "hit" for q in cues): cues.append({"t": S["music"]["lift"], "f": "hit", "db": -15})
    snd, R = mix(voice, dur, S, cues); wav = os.path.join(tmp, "a.wav"); run_in = lambda *a: subprocess.run(list(map(str, a)), input=snd.tobytes(), check=True); run_in("ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", SR, "-ac", 2, "-i", "-", wav)
    if "--sound" in sys.argv: run("ffmpeg", "-v", "error", "-y", "-i", out, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out + ".n.mp4"); os.replace(out + ".n.mp4", out)
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "17" if std else "19", "-maxrate", "%dk" % min(11000, 27.5 * 8000 / dur) if std else "6400k", "-bufsize", "16000k" if std else "12800k", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", str(dur), "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        cl = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-c:a", "aac", "-b:a", "192k", "-t", str(dur), "-movflags", "+faststart", out.rsplit(".", 1)[0] + ".clean.mp4"], stdin=subprocess.PIPE) if "--clean" in sys.argv else None      # the version without words, for other uses (standard, stage 10)
        for k, f in frames():
            b_ = f.tobytes(); p.stdin.write(b_)
            if cl: cl.stdin.write(b_)
        p.stdin.close()
        if cl: cl.stdin.close(); cl.wait()
        if p.wait(): sys.exit("encode failed")
    R.update(cap_y=int(capy), too_bright=dim, reveal=round(100 * S["music"]["lift"] / dur), shots=[round(b - a, 2) for a, b in zip(cuts, cuts[1:])], sfx=[[round(max(0, q["t"]), 2), q.get("f", q.get("name")), q.get("rel")] for q in cues], words_max=max([len(c) for c, a, b in PH] + [0])) if std else None
    if std: std56.sheet(S, out, R, cuts, dur, he, et, PH, cues)
    # ---- cue sheet: one timeline
    M = S["music"]; E = [(0, "hook text, first line of the story", f"{M['mood']}: quiet start, ducked {max(S.get('duck') or -11, -16)} dB", "-")] + [(c, "cut", "", "") for c in cuts[1:-1]] + [(x, "punch-in 13 %", "", "") for x in punch] + [(b["t"], f"cutaway {b['d']} s: {os.path.basename(str(b['src']))[:40]}", "", "") for b in B] + [(q["t"], "", "", f"{q.get('f', q.get('name'))} {q.get('db')} dB") for q in cues]
    if M.get("build"): E.append((M["build"], "", "strings / drums join, tension grows", ""))
    if M.get("stop"): E.append((M["stop"][0], "", "SILENCE %.2f s" % M["stop"][1], ""))
    E += [(M["lift"], "the story turns", "LIFT: full band on the downbeat", ""), (et, "end question", "last chord, music up to %d dB, fades out" % S.get("free", -7), "")]
    with open(out + ".cues.txt", "w") as fh: fh.write("time | visual | BGM | SFX\n" + "".join("%05.2f | %s | %s | %s\n" % e for e in sorted(E, key=lambda e: e[0])) + "MEASURED " + json.dumps({k: v for k, v in R.items() if k != "music"}) + "\n")
    print("done", out, round(dur, 2), "s | SOUND", "OK" if R["ok"] else "CHECK", {k: v for k, v in R.items() if k not in ("music", "ok", "sfx", "shots")})


def mark_words(c, fx, gold, norm):
    return " ".join("*%s*" % t if norm(t) in gold else t for t in (fx.get(norm(x["w"]), x["w"]) for x in c)).replace("* *", " ")


if __name__ == "__main__": main()
