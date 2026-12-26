#!/usr/bin/env python3
"""THE STANDARD for every mictalkclips video (RULE 56, owner 27 Dec 2026: "jab jo bhi video banegi iske according"). The full list is STANDARD.md.
Used by clean.py when a plan has "std": 56 (podcast.py sets it). This file holds: the place of the words, the sounds of the recipe, automatic crops, the readability test, the nine-part edit sheet.

LAYOUT (1080 x 1920, nothing important within 250 px of the top and the bottom)
  title and end question   y 250-440   two lines, normal words SemiBold, ONE keyword ExtraBold in yellow
  face                     y 455-1240  the chin stays above the captions
  captions                 y ~1330     lower middle, 2-3 words, one line, every word appears when it is spoken
  name of guest and show   y 1575      small, 3 s
  Owner's own older order that stays: never a box, plate, black outline or black shadow behind words (RULE 27, 39, 24 Dec). High contrast comes from WHERE the words stand; the readability test fails the reel if the picture there is too bright.
SOUND (voice : effects : music = -9 : -12.5 : -20 dB, so effects 3-9 dB and music about 11 dB under the voice)
  opening low hit + subtle riser | turn: reverse cymbal -> 0.5 s silence -> hit on the reveal at 70-80 % | question: soft pop + downlifter | whoosh only where the story really changes place or speaker"""
import json, os, re, subprocess, sys
import numpy as np
SR = 48000; HOOK_Y, CAP_Y, CREDIT_Y, HEAD = 359, 1330, 1575, 440; SAFE = (250, 1670)
REL = {"hit": -3.5, "riser": -8, "rcymbal": -6, "whoosh": -7, "swish": -7, "pop": -7, "down": -7, "tick": -6, "coin": -6}


def rcymbal(d=1.15):
    """A cymbal played backwards (our own): bright noise that swells and stops dead."""
    n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(5); out = []
    for ch in range(2):
        f = np.fft.rfft(r.normal(0, 1, n)); q = np.fft.rfftfreq(n, 1 / SR); w = np.clip((q - 1800) / 2600, 0, 1) * np.exp(-np.clip(q - 9000, 0, None) / 5000)
        for c, b, g in ((3400, 90, 5), (4700, 110, 4), (6300, 140, 4), (8200, 180, 3)): w = w + g * np.exp(-((q - c - 37 * ch) / b) ** 2)
        out.append(np.fft.irfft(f * w, n))
    x = np.stack(out, 1) * ((t / d) ** 3.4)[:, None]; m = int(.012 * SR); x[-m:] *= np.linspace(1, 0, m)[:, None]; return (x / np.abs(x).max()).astype(np.float32)


def down(d=1.7):
    """A soft downlifter (our own): air and a tone that fall and fade."""
    n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(9); y = np.zeros((n, 2)); p = np.zeros(2); w = r.normal(0, 1, (n, 2)); a = np.exp(-2 * np.pi * (260 + 5200 * np.exp(-t * 2.6)) / SR)
    for i in range(n): p = (1 - a[i]) * w[i] + a[i] * p; y[i] = p
    tone = np.sin(2 * np.pi * np.cumsum(90 + 420 * np.exp(-t * 2.1)) / SR) * .10; x = (y / np.abs(y).max() + tone[:, None]) * (np.minimum(1, t / .06) * np.exp(-t * 2.2))[:, None]; m = int(.2 * SR); x[-m:] *= np.linspace(1, 0, m)[:, None]; return (x / np.abs(x).max()).astype(np.float32)


OWN = {"rcymbal": rcymbal, "down": down}


def rms100(x):
    w = SR // 10; return 20 * np.log10(max(np.sqrt((x[i:i + w] ** 2).mean()) for i in range(0, max(1, len(x) - w), w // 2)) + 1e-7)


def recipe(S, dur, he, cuts, et):
    """The sounds of the recipe, unless the plan sets one of them itself. Only meaningful moments."""
    M = S["music"]; have = [q.get("f") for q in S.get("sfx", [])]; stop = M.get("stop"); lift = M["lift"]; first = next((c for c in cuts[1:] if c >= .6), 1.2); C = [dict(t=0, f="hit", why="opening"), dict(t=min(1.6, max(first, .8)), f="riser", why="opening, subtle", rel=-10, len=min(1.6, max(first, .8)))]
    C += [dict(t=(stop[0] if stop else lift) - 1.15 + .02, f="rcymbal", why="before the reveal"), dict(t=lift, f="hit", why="REVEAL")]
    for t in S.get("whoosh", []): C.append(dict(t=max(0, t - .12), f="whoosh", why="the story changes place or speaker"))
    for t in S.get("numbers", []): C.append(dict(t=t, f="tick:0.5", why="number appears", rel=REL["tick"]))
    if S.get("end"): C += [dict(t=et, f="pop", why="question appears"), dict(t=et, f="down", why="ending")]
    return [dict(q, rel=q.get("rel", REL.get(q["f"], -7))) for q in C if not (S.get("no_" + q["f"]))]


def faces(src, times, det=None):
    import cv2
    H = os.path.dirname(os.path.abspath(__file__)); det = det or cv2.FaceDetectorYN_create(os.path.join(H, "models", "face_detection_yunet_2023mar.onnx"), "", (640, 360), .6, .3, 20); R = []
    for t in times:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % t, "-i", src, "-frames:v", "1", "-vf", "scale=640:360", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        if len(raw) < 640 * 360 * 3: continue
        r = det.detect(np.frombuffer(raw, np.uint8).reshape(360, 640, 3))[1]
        if r is not None: R += [(t,) + tuple(float(v) * 3 for v in b[:4]) for b in r]
    return R


SIZE = {"wide": 450, "mid": 565, "close": 690}                        # height of the face box (forehead to chin) in the finished picture


def skin(src, f):
    """middle colour of the cheeks and how dark the wall is, at second f[0]"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % f[0], "-i", src, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout; im = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 3); t, x, y, w, h = f
    c = im[int(y + .45 * h):int(y + .7 * h), int(x + .25 * w):int(x + .75 * w)].reshape(-1, 3).astype(float); c = c[c.sum(1) > 90]; return np.median(c, 0) / 255, float(np.percentile(im[::8, ::8].mean(2), 40))


def look(rgb, wall, sat=1.03):
    """Same clean, slightly warm look for every guest and every camera (standard, stage 9): the skin is brought towards one natural tone and brightness, dark walls really black."""
    r, g, b = np.clip(rgb, .02, .98); kg = float(np.clip((.68 / (g / r)) ** .38, .88, 1.16)); kb = float(np.clip((.56 / (b / r)) ** .38, .85, 1.26)); gam = float(np.clip(np.log(r) / np.log(.64), 1.0, 1.5)); bl = min(.085, (wall + 3) / 255) if wall < 24 else 0      # careful: a strong correction makes grey shirts blue
    return (f"colorlevels=rimin={bl:.3f}:gimin={bl:.3f}:bimin={bl:.3f}," if bl else "") + f"colorchannelmixer=rr=1:gg={kg:.3f}:bb={kb:.3f},eq=contrast=1.05:gamma={gam:.3f}:saturation={sat}"


def auto_crops(P, src_size=(1920, 1080)):
    """"shots": [[from, to, "wide" | "mid" | "close", side], ...] in seconds of the source -> [[from, to, zoom, x0, y0, {...}], ...] from the real face. side: "L" / "R" when two people are in the picture, a number = pixels sideways, {"bottom": y} = hide what lies lower in the source, {"sat": .85} = this camera is too colourful next to the others,
    {"cy": 960} = face centre lower and with a size of up to 980 px really big: only in shots that run completely under the title, where no caption stands (the strong jump of the first 3 seconds).
    The face centre lands at y 850, so that head and chin stay between title and captions. The colour look of every shot comes from the real skin."""
    C, K = [], []
    for s in P["shots"]:
        a, b, k = s[:3]; side = next((v for v in s[3:] if isinstance(v, str)), None); dx = next((v for v in s[3:] if isinstance(v, (int, float))), 0); T = [a + (b - a) * q for q in (.08, .3, .5, .7, .92)]; F = faces(P["src"], T)
        if side: F = [f for f in F if (f[1] + f[3] / 2 < src_size[0] / 2) == (side == "L")]
        best = {}
        for f in F:
            if f[0] not in best or f[3] * f[4] > best[f[0]][3] * best[f[0]][4]: best[f[0]] = f
        if not best: sys.exit("no face found between %.2f and %.2f" % (a, b))
        cx, cy, h = (float(np.median([v(f) for f in best.values()])) for v in (lambda f: f[1] + f[3] / 2, lambda f: f[2] + f[4] / 2, lambda f: f[4])); z = (SIZE[k] if isinstance(k, str) else k) / h; z = min(max(z, 1.12), 3.4)      # never smaller than 1.12: the picture stays big
        w = 1080 / z; x0 = min(max(cx - w / 2 + dx, 0), src_size[0] - w); cfg = next((v for v in s[3:] if isinstance(v, dict)), {}); y0 = cy - (cfg.get("cy", 850) - HEAD) / z; c, wall = skin(P["src"], best[sorted(best)[len(best) // 2]]); K.append((c, wall, h)); C.append([a, b, round(z, 3), round(x0), round(y0), {k_: v for k_, v in cfg.items() if k_ != "cy"}])
    done = []                                                         # shots of the same camera get exactly the same colour
    for i, (c, wall, h) in enumerate(K):
        m = [j for j, (d, _, hh) in enumerate(K) if abs(d[1] / d[0] - c[1] / c[0]) < .05 and abs(d[2] / d[0] - c[2] / c[0]) < .07 and abs(d[0] - c[0]) < .06]; C[i][5]["eq"] = look(np.mean([K[j][0] for j in m], 0), float(np.mean([K[j][1] for j in m])), C[i][5].pop("sat", 1.03))
    return C


def readable(still, phrases, width, size, S):
    """Where can white words be read? Looks at the real picture under every caption. -> best y for the whole reel, list of (time, brightness) that are too bright there."""
    Y = [S["cap_y"]] if S.get("cap_y") else [1330, 1370, 1410, 1450, 1290]; T = []; imgs = []
    for c, a, b in phrases:
        f = still((a + b) / 2)
        if f is None: continue
        w = int(min(980, width(c)) / 2) + 10; T.append(a); imgs.append((f[:, 540 - w:540 + w].astype(np.float32) @ np.array([.114, .587, .299], np.float32)))
    best = None
    for y in Y:
        L = [float(np.percentile(g[y - int(size * .42):y + int(size * .42)], 80)) for g in imgs]; cost = sum(max(0, v - 112) for v in L) / max(1, len(L)) + abs(y - 1330) * .02
        if best is None or cost < best[0]: best = (cost, y, L)
    return best[1], [(round(t, 1), round(v)) for t, v in zip(T, best[2]) if v > 142]


def sheet(S, out, R, cuts, dur, he, et, phrases, cues):
    """The nine parts of an edit plan (Reel Editing Master) next to the film: OUT.sheet.md"""
    st = S.get("story", {}); lift = S["music"]["lift"]; L = [b - a for a, b in zip(cuts, cuts[1:])]; t = lambda x: "%05.2f" % x; g = S.get("grade", {}); fr = S.get("frame", {})
    o = ["# Edit sheet: " + re.sub(r"[*\\N]", " ", S.get("hook", "")).strip(), "", "Target length %.1f s | audience: %s | promise: %s | hook: %s | reveal: %.1f s = %.0f %% | end question: %s" % (dur, fr.get("who", "-"), S.get("value", {}).get("takeaway", "-"), S.get("hook", "").replace("*", ""), lift, 100 * lift / dur, S.get("end", "-").replace("*", "")), ""]
    o += ["## 1. Story map", "| time | beat | what happens |", "|---|---|---|"] + ["| %s | %s | %s |" % (b.get("t", "-"), b.get("beat", "-"), str(b.get("what", "-")).replace("|", "/")) for b in st.get("beats", [])] + ["| %s | reveal | %s |" % (t(lift), st.get("reveal", "-")), "| %s | question | %s |" % (t(et), S.get("end", "-").replace("*", "")), ""]
    o += ["## 2. Cut list (average %.1f s, longest %.1f s)" % (np.mean(L), max(L)), ", ".join("%s (%.1f s)" % (t(a), b - a) for a, b in zip(cuts, cuts[1:])), ""]
    o += ["## 3. Captions", "2-3 words, one line, y %s, words appear when spoken, keyword ExtraBold in yellow: %s" % (R.get("cap_y"), ", ".join(S.get("gold", []))), " / ".join(" ".join(x["w"] for x in c) for c, a, b in phrases), ""]
    o += ["## 4. Sound cue sheet", "| time | sound | level | why |", "|---|---|---|---|"] + ["| %s | %s | %s | %s |" % (t(max(0, q["t"])), q.get("f", q.get("name")), ("%g dB to the voice" % q["rel"]) if "rel" in q else "%s dB" % q.get("db"), q.get("why", "")) for q in sorted(cues, key=lambda q: q["t"])] + [""]
    M = S["music"]; o += ["## 5. Music", "%s, mood %s, calm part to %s, silence %s, strong part from the reveal %s. Under the voice %s dB (phone speaker), pauses %s, end %s." % (R["music"].get("track"), M["mood"], t((M.get("stop") or [lift])[0]), M.get("stop"), t(lift), R["music_under_voice_db"], R["music_in_pauses_db"], R["music_at_end_db"]), ""]
    o += ["## 6. Animation and effects", "title from the first frame | words one by one | slow eased push %.0f %% per shot | face zoom on the key line: %s | own fact on the picture: %s" % (100 * S.get("push", .035), S.get("punch") or "none", [q["text"] for q in S.get("notes", [])] or "none"), ""]
    o += ["## 7. Colour", "warm clean grade, skin natural, the same for every shot: " + json.dumps(g), "", "## 8. Export", "1080 x 1920, 30 fps, H.264 high, AAC 48 kHz stereo, %.1f LUFS, peak %.1f dB" % (R["final_lufs"], R["peak_db"]), "", "## 9. Checklist", "filled in by tools/put_clip.py", ""]
    open(out + ".sheet.md", "w").write("\n".join(o))
