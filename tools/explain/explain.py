#!/usr/bin/env python3
"""Our own explainer short, from plan to finished file (RULE 52): narrator, 3D picture, words on screen, music, small sounds.
python3 tools/explain/explain.py REELDIR OUT.mp4                    everything (voice.py first if there is no cues.json)
python3 tools/explain/explain.py REELDIR OUT.mp4 --frames 0,5,...   finished stills WITH the words on them: look at these before the full film
python3 tools/explain/explain.py REELDIR OUT.mp4 --keep             picture stays (REELDIR/picture.mp4), only words and sound are made again
REELDIR: plan.json (script, words on screen, sources, hook, music, share, watch) + reel.js (the scenes; may export sounds(C) = [{t, f, db}])
Words on screen, one thing at a time, always at the same place (y 345), white with one yellow accent, never a box / outline / shadow:
  "text *accent*"   "two\\nlines"   "#43%|small line below"  = giant yellow number.   "src" of a line = its source, small, under the words
  "end_hold": .1 = the last words leave this long after they are spoken (when something moves through the text area at the end)
  "list": {"from": "left", "to": "california", "rows": [...], "small": "..."} = small rows under the picture (something worth a screenshot)"""
import json, os, re, subprocess, sys, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE); sys.path[:0] = [HERE, TOOLS]; W, H, FPS, SR = 1080, 1920, 30, 48000
from PIL import ImageFont
FONT = ImageFont.truetype(os.path.join(TOOLS, "fonts", "Poppins-ExtraBold.ttf"), 100); KF = 1.762;   # libass counts the Windows line height of Poppins (1135 + 627), so z = real letter size in px
INK, HI = "&HFFFFFF&", "&H4AD8FF&"
ts = lambda t: "%d:%02d:%05.2f" % (int(t // 3600), int(t % 3600 // 60), max(t, 0) % 60)
plain = lambda t: t.replace("*", ""); width = lambda t, z: FONT.getlength(plain(t)) * z / 100
low = lambda w: re.sub(r"[^a-z0-9$%]", "", w.lower())


def words_on_screen(P, C, y=345):
    head = "[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
    head += "Style: Cap,Poppins ExtraBold,100,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,-1,0,1,0,0,5,60,60,0,1\nStyle: Small,Poppins,52,&H22FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,1,0,0,5,60,60,0,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"; E, cues = [], []
    mark = lambda t, base=INK: re.sub(r"\*([^*]+)\*", lambda m: "{\\c%s}%s{\\c%s}" % (HI, m.group(1), base), t)
    def put(a, b, t, cy, z, pop=True, c=INK, style="Cap"):
        fx = "\\fscx88\\fscy88\\t(0,100,\\fscx100\\fscy100)" if pop else ""; E.append("Dialogue: 1,%s,%s,%s,,0,0,0,,{\\an5\\pos(540,%d)\\fs%d\\c%s%s\\fad(0,50)}%s" % (ts(a), ts(b), style, cy, round(z * KF) if style == "Cap" else z, c, fx, mark(t, c)))
    fit = lambda t, z, m=940: min(z, z * m / max(1, width(t, z)))
    he = C["lines"][0]["e"] + .06 if P.get("hook") else 0
    if P.get("hook"):                                                                    # stands from the first picture on, no animation
        S = [fit(t, 150 if t.startswith("*") else 72) for t in P["hook"]]; h = sum(z * 1.13 for z in S); u = P.get("hook_y", 392) - h / 2
        for t, z in zip(P["hook"], S): put(0, he, t, u + z * .565, z, False); u += z * 1.13
    i = 0; sh = []
    for k, q in enumerate(P["lines"]):
        for said, shown, *own in q["show"]:                                              # a third entry = its own source line ("" = none)
            n = len(said.split()); a, b = C["words"][i]["s"], C["words"][i + n - 1]["e"]; i += n; sh.append([a, b, shown, own[0] if own else ("Source: " + q["src"] if q.get("src") and any(c.isdigit() for c in shown) else None), k])
    if i != len(C["words"]): sys.exit("STOP: plan.json and cues.json do not fit, run voice.py again")
    for k, (a, b, t, src, li) in enumerate(sh):
        nx = sh[k + 1][0] if k + 1 < len(sh) else C["dur"] + .2; b = b + P["end_hold"] if k + 1 == len(sh) and "end_hold" in P else nx - .02 if nx - b < .75 else b + .35; a = max(a - .04, 0)
        if not t or b <= he: continue
        a = max(a, he)
        if t[0] == "#": big, _, small = t[1:].partition("|"); z = fit(big, 196); put(a, b, "*%s*" % big, y - (30 if small else 0), z); bot = y - 30 + z * .42; zs = fit(small, 62) if small else 0; small and put(a, b, small, bot + 50, zs, False); bot = bot + 50 + zs * .5 if small else y + z * .42
        else: L = t.split("\n"); z = min(fit(x, 88 if len(L) == 1 else 80) for x in L); lh = z * 1.12; [put(a, b, x, y + (j - (len(L) - 1) / 2) * lh, z) for j, x in enumerate(L)]; bot = y + len(L) / 2 * lh
        cues.append((a, t.replace("\n", " / ")))
        if src: E.append("Dialogue: 1,%s,%s,Small,,0,0,0,,{\\an5\\pos(540,%d)\\fad(160,60)}%s" % (ts(a + .08), ts(b), bot + 44, src))
    for q in ([P["list"]] if P.get("list") else []):
        g = lambda w: next(x["s"] for x in C["words"] if low(x["w"]) == low(re.split(r"[+-]", w)[0])) + float((re.findall(r"[+-][\d.]+$", w) or [0])[0]); a, b, u = g(q["from"]), g(q["to"]), q.get("y", 1345)      # "left+0.5" = half a second after the word
        for x in q["rows"]: put(a, b, x, u, fit(x, q.get("size", 54), 900), False); u += q.get("size", 54) * 1.24
        if q.get("small"): E.append("Dialogue: 1,%s,%s,Small,,0,0,0,,{\\an5\\pos(540,%d)\\fad(160,60)}%s" % (ts(a), ts(b), u + 4, q["small"]))
    return head + "\n".join(E) + "\n", cues


def main():
    d, out = sys.argv[1].rstrip("/"), sys.argv[2]; opt = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None; P = json.load(open(d + "/plan.json"))
    if not os.path.exists(d + "/cues.json"): subprocess.run([sys.executable, HERE + "/voice.py", d], check=True)
    C = json.load(open(d + "/cues.json")); import share_gate; share_gate.enforce({**P, "dur": C["dur"]}); tmp = tempfile.mkdtemp(); ass, shown = words_on_screen(P, C); af = tmp + "/t.ass"; open(af, "w").write(ass); vf = "ass=%s:fontsdir=%s" % (af, TOOLS + "/fonts"); grain = ",noise=alls=2:allf=t"
    if opt("--frames"):
        T = [float(x) for x in opt("--frames").split(",")]; subprocess.run([sys.executable, HERE + "/film.py", d, tmp + "/f.mp4", "--frames", opt("--frames")], check=True)
        for t in T: subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", "0.04", "-i", tmp + "/f_%05.2f.jpg" % t, "-vf", "setpts=PTS+%.3f/TB,%s" % (t, vf), "-frames:v", "1", "-q:v", "2", "%s_%05.2f.jpg" % (os.path.splitext(out)[0], t)], check=True)
        return
    pic = d + "/picture.mp4"
    if "--keep" not in sys.argv or not os.path.exists(pic): subprocess.run([sys.executable, HERE + "/film.py", d, pic], check=True)
    # ---- sound: narrator + own music + the small sounds that the scenes name
    from clean import mix, load_sfx, sound; import foley
    M = dict(P["music"]); g = lambda v: v if isinstance(v, (int, float)) else C["lines"][int(v[1:])]["s"] if v.startswith("L") else next(x["s"] for x in C["words"] if low(x["w"]) == low(v)); M["lift"] = round(g(M["lift"]), 2)
    if M.get("stop"): M["stop"] = [round(M["lift"] - M["stop"], 2), M["stop"] - .02]
    if M.get("build"): M["build"] = round(g(M["build"]), 2)
    J = json.loads(subprocess.run([sys.executable, HERE + "/film.py", d, "--sounds"], capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1]); Q = []
    for q in J: x = foley.sound(q["f"]); Q.append(dict(q, x=x if x is not None else load_sfx(q["f"])))
    v = sound(d + "/voice.wav"); y, R = mix(v, C["dur"], {"music": M, "duck": P.get("duck", -21), "swell": P.get("swell", -10), "free": P.get("free", -8)}, Q); wav = tmp + "/s.f32"; y.tofile(wav)
    part = out + ".part.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pic, "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", wav, "-map", "0:v", "-map", "1:a", "-vf", vf + grain + ",format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", str(P.get("crf", 19)), "-maxrate", "7M", "-bufsize", "14M", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", part], check=True); os.replace(part, out)
    sheet = sorted([(a, "words    ", t) for a, t in shown] + [(q["t"], "sound    ", "%s  %s dB" % (q["f"], q.get("db", -14))) for q in J] + [(M["lift"], "music    ", "%s: the lift" % M["mood"])] + ([(M["stop"][0], "music    ", "silence %.2f s" % M["stop"][1])] if M.get("stop") else []))
    open(out + ".cues.txt", "w").write("\n".join("%6.2f  %s%s" % x for x in sheet) + "\n" + json.dumps(R) + "\n"); print(out, "%.1f s" % C["dur"], "%.1f MB" % (os.path.getsize(out) / 1e6), json.dumps({k: v for k, v in R.items() if k != "music"}))


if __name__ == "__main__": main()
