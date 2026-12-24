#!/usr/bin/env python3
"""clean.py - the SIMPLE editor (RULE 46, owner 24 Dec 2026: "over edit ekdum nahi karna", "text font sahi nahi hai").

    python3 tools/clean.py spec.json out.mp4 [--frames 0.2,3,8]

One famous person, one strong thought, one line of text at a time. No cards, no emojis, no plates by default, no flashes, no zoom tricks.
spec.json:
{ "pieces": [{"src": "file or https url", "s": 612.4, "e": 618.0, "crop": "956:1700:1080:20"}, ...],   crop = w:h:x:y in the source; optional "t0" = source second at which a pre-cut "src" file starts
  "words": [{"w","s","e"}],            words of the source file, times in the SOURCE; clean.py keeps the ones inside the pieces
  "fix": {"wrong": "right"},           spelling fixes, lower-case keys ("" = leave the word out)
  "hook": "Warren Buffett bought his first stock at *11*", "hook_end": 2.6,
  "end": "How old were you when you started?", "end_len": 2.0,
  "gold": ["11", "stock"],             words shown in yellow (numbers and THE key word only)
  "credit": "Interview: Kunhardt Film Foundation",
  "hold": 1.6,                         the last picture stays this long for the end question (the source has no quiet shot)
  "y": 1430, "size": 66, "font": "Poppins", "ink": "light" | "dark" | "box",   box = white rounded look for bright footage
  "grade": {"bright": 0.05, "contrast": 1.06, "gamma": 1.25, "sat": 1.12}, "music": "calm_pro", "music_db": -23 }
Text never carries a black outline, shadow or box (RULES 27, 39, 44)."""
import json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); W, H, FPS = 1080, 1920, 30
run = lambda *a: subprocess.run([str(x) for x in a], check=True)
ts = lambda t: "%d:%02d:%05.2f" % (int(t // 3600), int(t % 3600 // 60), max(t, 0) % 60)


def main():
    S = json.load(open(sys.argv[1])); out = sys.argv[2]; tmp = tempfile.mkdtemp()
    G = {"bright": 0.0, "contrast": 1.05, "gamma": 1.0, "sat": 1.08, **S.get("grade", {})}
    eq = "eq=brightness=%(bright)s:contrast=%(contrast)s:gamma=%(gamma)s:saturation=%(sat)s" % G + (",colorbalance=rm=%s:bm=-%s:rh=%s:bh=-%s" % ((G["warm"],) * 4) if G.get("warm") else "")
    parts, words, t0, cuts = [], [], 0.0, []
    for i, p in enumerate(S["pieces"]):
        p["e"] = p["s"] + round((p["e"] - p["s"]) * FPS) / FPS; d = p["e"] - p["s"]; f = os.path.join(tmp, "p%02d.mov" % i)
        w, h, x, y = map(int, p["crop"].split(":"))
        if i % 2 and S.get("alt", 1.07) > 1:            # every second piece is framed a little closer, so a cut looks meant, not broken
            z = S.get("alt", 1.07); nw, nh = int(w / z) // 2 * 2, int(h / z) // 2 * 2; x, y, w, h = x + (w - nw) // 2, y + int((h - nh) * .35), nw, nh
        ph = int(round(W * h / w / 2)) * 2
        if ph >= H - 4: vf0 = f"crop={w}:{h}:{x}:{y},scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},{eq},format=yuv420p"
        else:   # the picture is wider than 9:16 (tight close-up, or a burned-in line at the bottom of the source): keep the whole head and let the
                # lowest rows (suit, shirt) run on downwards, soft, instead of zooming into the face
            mask = os.path.join(tmp, "m%d.png" % ph); from PIL import Image; import numpy as np
            a = np.full((ph, W), 255, np.uint8); a[-170:] = (np.linspace(1, 0, 170) ** 1.2 * 255).astype(np.uint8)[:, None]; Image.fromarray(a).save(mask)
            vf0 = (f"crop={w}:{h}:{x}:{y},scale={W}:{ph}:flags=lanczos,setsar=1,fps={FPS},{eq},format=yuv444p,split=2[a][b];[b]crop={W}:36:0:{ph - 40},scale={W}:{H - ph + 170}:flags=bicubic,gblur=sigma=16:sigmaV=30,pad={W}:{H}:0:{ph - 170}[bg];"
                   f"movie={mask},format=gray[mk];[a][mk]alphamerge[tp];[bg][tp]overlay=0:0:format=auto,format=yuv420p")
        if not os.path.exists(p.get("cache", "")):
            run("ffmpeg", "-v", "error", "-y", "-ss", max(p["s"] - p.get("t0", 0), 0), "-t", d + .3, "-i", p["src"], "-vf", vf0,
                "-af", "aresample=48000,aformat=channel_layouts=stereo", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-c:a", "pcm_s16le", "-t", d, f)
        parts.append(f)
        for q in S["words"]:
            if p["s"] - .06 <= q["s"] < p["e"] - .04: words.append({"w": q["w"], "s": t0 + max(q["s"] - p["s"], 0), "e": t0 + min(q["e"], p["e"]) - p["s"], "p": i})
        t0 += d; cuts.append(round(t0, 2))
    hold = float(S.get("hold", 0)); dur = t0 + hold; json.dump(p and S, open(sys.argv[1], "w"), indent=1)
    open(os.path.join(tmp, "l.txt"), "w").write("".join("file '%s'\n" % f for f in parts))
    run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), *(["-c", "copy"] if not hold else ["-vf", f"tpad=stop_mode=clone:stop_duration={hold}", "-af", f"apad=pad_dur={hold}", "-t", dur, "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-c:a", "pcm_s16le"]), os.path.join(tmp, "a.mov"))
    # ---- text (one layer at a time: hook -> captions -> end question)
    fx, gold = {k.lower(): v for k, v in S.get("fix", {}).items()}, {g.lower() for g in S.get("gold", [])}
    norm = lambda w: re.sub(r"[^\w$%']", "", w).lower()
    ink = S.get("ink", "light"); size = S.get("size", 66); font = S.get("font", "Poppins")
    base, hi = {"light": ("&H00FFFFFF", "&H0030D5FF&"), "dark": ("&H007A2814", "&H003A10CE&"), "box": ("&H007A2814", "&H003A10CE&")}[ink]
    st = "Style: %s,%s," + "%d," + base + ",&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,-1,0,0,0,100,100,%s,0," + ("3,16,0" if ink == "box" else "1,0,0") + ",5,70,70,0,1\n"
    ass = "[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\nScaledBorderAndShadow: yes\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
    ass += st % ("Cap", font, size, "0") + st % ("Hook", font, S.get("hook_size", size + 10), "-0.5")
    ass += "Style: Small,%s,30,&H40FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,1,0,0,5,60,60,0,1\n" % font
    ass += "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    Y = S.get("y", 1430); ev = lambda a, b, s, y, t, fade="60,60": "Dialogue: 0,%s,%s,%s,,0,0,0,,{\\an5\\pos(540,%d)\\fad(%s)}%s\n" % (ts(a), ts(b), s, y, fade, t)
    mark = lambda t: re.sub(r"\*([^*]+)\*", lambda m: "{\\c%s}%s{\\c%s&}" % (hi, m.group(1), base), t)
    he = S.get("hook_end", 2.6) if S.get("hook") else 0; et = dur - S.get("end_len", 2.0) if S.get("end") else dur + 1
    if S.get("hook"): ass += ev(0, he, "Hook", S.get("hook_y", Y), mark(S["hook"]), "0,120")
    if S.get("end"): ass += ev(et, dur, "Hook", S.get("hook_y", Y), mark(S["end"]), "120,0")
    if S.get("credit"): ass += ev(0, min(dur, S.get("credit_end", 5)), "Small", S.get("credit_y", 120), S["credit"])
    # captions: natural phrases of 2-5 words, never across a cut or a full stop
    WEAK = set("a an the i to of in on at and or but that my your his our is was were be if for with it we you they he she so as by not very".split()); ph, cur = [], []
    j = []
    for w in words:                                     # "one" "-man" / "105" ",100" are one word
        if j and re.match(r"^(%|[-,.]\S)", w["w"]) and w["p"] == j[-1]["p"]: j[-1]["w"] += w["w"]; j[-1]["e"] = w["e"]
        else: j.append(dict(w))
    words = [w for w in j if fx.get(norm(w["w"]), "x") != ""]
    for k, w in enumerate(words):
        cur.append(w); nx = words[k + 1] if k + 1 < len(words) else None; n = sum(len(c["w"]) + 1 for c in cur)
        if not nx or nx["p"] != w["p"] or re.search(r"[.?!,]$", w["w"]) and len(cur) > 1 or re.search(r"[.?!]$", w["w"]) or n + len(nx["w"]) > S.get("chars", 22) or nx["s"] - w["e"] > .45:
            keep = []
            if nx and nx["p"] == w["p"] and not re.search(r"[.?!,]$", w["w"]) and nx["s"] - w["e"] <= .45:
                while len(cur) > 2 and norm(cur[-1]["w"]) in WEAK: keep.insert(0, cur.pop())     # no line ends on "the" or "I"
            ph.append(cur); cur = keep
    j = []
    for c in ph:                                        # a lone "it" / "and" never stands on the screen by itself: it joins the next line (or the one before)
        if j and len(j[-1]) == 1 and norm(j[-1][0]["w"]) in WEAK and c[0]["s"] - j[-1][0]["e"] < 3.2: j[-1] = j[-1] + c
        elif j and len(c) == 1 and norm(c[0]["w"]) in WEAK and c[0]["s"] - j[-1][-1]["e"] < .6: j[-1] = j[-1] + c
        else: j.append(c)
    ph = j
    for k, c in enumerate(ph):
        a, b = c[0]["s"], (ph[k + 1][0]["s"] if k + 1 < len(ph) and ph[k + 1][0]["s"] - c[-1]["e"] < .5 else c[-1]["e"] + .25)
        a, b = max(a, he), min(b, et)
        if b - a < .12: continue
        tx = " ".join("*%s*" % t if norm(t) in gold else t for t in (fx.get(norm(x["w"]), x["w"]) for x in c))
        ass += ev(a, b, "Cap", Y, mark(tx.replace("* *", " ")), "40,30")
    af = os.path.join(tmp, "t.ass"); open(af, "w").write(ass)
    vf = f"ass={af}:fontsdir=/usr/share/fonts/truetype/google-fonts"
    if "--frames" in sys.argv:
        for t in sys.argv[sys.argv.index("--frames") + 1].split(","):
            run("ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "a.mov"), "-vf", vf, "-ss", t, "-frames:v", "1", out.rsplit(".", 1)[0] + "_%05.1f.png" % float(t))
        print("frames", round(dur, 2), "s", len(ph), "phrases"); return
    # ---- sound: voice on top, music ducked by the voice, one soft swish when the hook leaves
    if not os.path.exists(os.path.join(HERE, "assets", "swish.wav")): run(sys.executable, os.path.join(HERE, "sfx.py"), os.path.join(HERE, "assets"))     # fresh clone
    mus = os.path.join(HERE, "music", S.get("music", "calm_pro") + ".mp3"); mus = mus if os.path.exists(mus) else os.path.join(HERE, "assets", S.get("music", "calm_pro") + ".wav"); sw = os.path.join(HERE, "assets", "swish.wav"); db = S.get("music_db", -23)
    fc = (f"[0:a]highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000,asplit=2[v][k];[1:a]aresample=48000,loudnorm=I=-15:TP=-2,aresample=48000,volume={db + 9}dB,afade=t=in:d=0.6,afade=t=out:st={max(dur - 1.2, 0):.2f}:d=1.2[m];"
          f"[m][k]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=450[md];[2:a]aresample=48000,volume=-20dB,adelay={int(he * 1000)}|{int(he * 1000)}[s];[v][md][s]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.84[a]")
    run("ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "a.mov"), "-stream_loop", "-1", "-i", mus, "-i", sw, "-filter_complex", f"[0:v]{vf}[vo];" + fc, "-map", "[vo]", "-map", "[a]", "-t", dur,
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "6400k", "-bufsize", "12800k", "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)
    with open(out + ".cues.txt", "w") as fh:
        fh.write("time | visual | BGM | SFX\n0.00 | hook | %s, about %d dB under the voice | -\n%.2f | hook leaves, captions start | swells in pauses | soft swish -20 dB\n" % (S.get("music", "calm_pro"), db, he))
        fh.write("".join("%.2f | cut | - | -\n" % c for c in cuts[:-1]) + ("%.2f | end question | fades out | -\n" % et if S.get("end") else ""))
    print("done", out, round(dur, 2), "s")


if __name__ == "__main__": main()
