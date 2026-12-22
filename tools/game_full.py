#!/usr/bin/env python3
"""game_full.py spec.json out.mp4 [reel_id] - FULL-BLEED 9:16 game/trailer reel (2026-12-17, gaming run).

render2.py puts the game in a 1080x1350 window with a blurred band on top = the "letterbox" that kept gaming reels at 72 (RULE 32).
This one crops a 4K/1080p source to the whole 1080x1920 frame, speeds it up while cutting  and draws:
hook on frame 0, numbered move labels + N-step progress bar, keyword captions, closing pick-one list. No outline on text (RULE 27).
spec: {"speed":1.15,"fps":30,"hook":["line","[accent] line"],"hook_end":1.4,"accent":[255,208,0],
 "pieces":[{"src":..,"s":audio start,"e":audio end,"vs":video start (opt),"cx":crop centre 0-1}],
 "moves":[{"p":piece index,"name":"GLIDE","sub":"what it does on screen"}],            # label + progress step start with that piece ("at": extra seconds)
 "caps":[{"t":SOURCE time,"e":SOURCE time,"p":piece,"text":"ONLY [ONE]"}], "end_list":{"p":piece,"title":"WHICH ONE FIRST?"},
 "sfx":[{"p":piece,"at":0,"f":"sfx_pack/..","db":-14}]}
grade.py always returns 30 fps, so fps must stay 30.
Original audio is kept as the bed (continuous source ranges sound best); pieces are logged in footage_used.json when reel_id is given."""
import json, os, re, subprocess, sys, tempfile
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import grade
S = json.load(open(sys.argv[1])); OUT = sys.argv[2]; RID = sys.argv[3] if len(sys.argv) > 3 else None
W, H = 1080, 1920; FPS = S.get("fps", 30); SP = S["speed"]; ACC = tuple(S.get("accent", [255, 208, 0])); P = S["pieces"]
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
run = lambda c: subprocess.run(c, check=True)
tmp = tempfile.mkdtemp(); t = 0.0; lst = []
for i, p in enumerate(P):
    n = round((p["e"] - p["s"]) / SP * FPS); p["n"] = n; p["t0"] = t; t += n / FPS; d = n / FPS
    vs = p.get("vs", p["s"]); cx = p.get("cx", 0.5); f = f"{tmp}/p{i:02d}.mov"; lst.append(f"file '{f}'\n")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{vs}", "-t", f"{d*SP+0.4}", "-i", p["src"], "-ss", f"{p['s']}", "-t", f"{d*SP+0.2}", "-i", p["src"],
         "-map", "0:v", "-map", "1:a", "-vf", f"setpts=(PTS-STARTPTS)/{SP},fps={FPS},crop=ih*9/16:ih:'min(max(iw*{cx}-ow/2,0),iw-ow)':0,scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p",
         "-af", f"atempo={SP},aresample=48000,aformat=channel_layouts=stereo,atrim=0:{d:.5f},afade=t=in:d=0.012,afade=t=out:st={d-0.012:.5f}:d=0.012",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "13", "-c:a", "pcm_s16le", "-frames:v", str(n), f])
open(f"{tmp}/l.txt", "w").writelines(lst); TOT = t
clean = f"{tmp}/clean.mov"; run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-c", "copy", clean])
seg = f"{tmp}/seg.mp4"; run(["ffmpeg", "-v", "error", "-y", "-i", clean, "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", seg])
gsrc = f"{tmp}/g.mp4"; run(["python3", f"{HERE}/grade.py", "apply", seg, gsrc, "--look", "gaming"])
_, rep = grade.scope_check(gsrc, verbose=False, look="gaming", src=seg)
# ---------- overlays
def text_img(lines, size, gap=8, spread=26):
    """lines with [accent] words -> RGBA with a soft dark halo, no outline."""
    f = ImageFont.truetype(FONT, size); rows = []
    for l in lines:
        rows.append([(re.sub(r"[\[\]]", "", x), x.startswith("[")) for x in re.findall(r"\[[^\]]+\]|[^\[\]]+", l)])
    w = max(sum(f.getlength(a) for a, _ in r) for r in rows); lh = int(size * 1.16) + gap; pad = 60
    im = Image.new("RGBA", (int(w) + 2 * pad, lh * len(rows) + 2 * pad)); d = ImageDraw.Draw(im)
    for k, r in enumerate(rows):
        x = pad + (w - sum(f.getlength(a) for a, _ in r)) / 2
        for a, acc in r:
            d.text((x, pad + k * lh + lh / 2), a, font=f, fill=(ACC if acc else (255, 255, 255)) + (255,), anchor="lm"); x += f.getlength(a)
    al = im.split()[3]; sh = Image.new("L", im.size)
    for rad, g in ((spread, 1.5), (9, 1.3)): sh = Image.fromarray(np.maximum(np.array(sh), np.clip(np.array(al.filter(ImageFilter.GaussianBlur(rad))) * g, 0, 205).astype("uint8")))
    sh = sh.point(lambda v: int(v * 0.55)); base = Image.new("RGBA", im.size, ACC + (0,)); base.putalpha(sh)   # RULE 39: own-colour bloom, never a black shadow; return np.array(Image.alpha_composite(base, im))
def paste(fr, im, cx, cy, sc=1.0, op=1.0):
    if sc != 1.0: im = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
    h, w = im.shape[:2]; x, y = int(cx - w / 2), int(cy - h / 2); x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    s = im[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32); a = s[..., 3:] / 255 * op
    fr[y0:y1, x0:x1] = (fr[y0:y1, x0:x1] * (1 - a) + s[..., :3] * a).astype(np.uint8)
def pop(dt, d=0.16):  # 0.6 -> 1.08 -> 1
    u = min(max(dt / d, 0), 1); return (0.6 + 0.48 * u / 0.7) if u < 0.7 else 1.08 - 0.08 * (u - 0.7) / 0.3
hook = text_img(S["hook"], S.get("hook_size", 168)); HE = S["hook_end"]
assert hook.shape[1] - 120 <= 1000, "hook wider than the safe area -> smaller hook_size or split the line"
M = S.get("moves", []); N = len(M)
for k, m in enumerate(M):
    m["t"] = P[m["p"]]["t0"] + m.get("at", 0) / SP; m["img"] = text_img([m["name"]], m.get("size", 230)); m["num"] = text_img([f"[{k+1}]"], 190)
    if m.get("sub"): m["simg"] = text_img([m["sub"]], 82)
for k, m in enumerate(M): m["end"] = m.get("until_p") and P[m["until_p"]]["t0"] or (M[k + 1]["t"] if k + 1 < N else None)
for m in M: m["t2"] = m["t"] + m["wait"] / SP if m.get("wait") else m["t"]
CAPS = [dict(c, t0=P[c["p"]]["t0"] + (c["t"] - P[c["p"]]["s"]) / SP, t1=P[c["p"]]["t0"] + (c["e"] - P[c["p"]]["s"]) / SP, img=text_img([c["text"]], c.get("size", 150))) for c in S.get("caps", [])]
EL = S.get("end_list")
if EL:
    EL["t"] = P[EL["p"]]["t0"]; EL["ti"] = text_img([EL["title"]], EL.get("size", 120)); rows = []; LW, LX = EL.get("w", 640), EL.get("x", 540)
    f1 = ImageFont.truetype(FONT, 84)
    for k, m in enumerate(M):
        im = Image.new("RGBA", (LW, 122)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, LW - 1, 121), 30, fill=(14, 9, 34, 215)); d.rounded_rectangle((12, 12, 110, 110), 22, fill=ACC + (255,))
        d.text((61, 60), str(k + 1), font=f1, fill=(18, 10, 40, 255), anchor="mm"); d.text((146, 60), m["name"].replace("[", "").replace("]", ""), font=f1, fill=(255, 255, 255, 255), anchor="lm"); rows.append(np.array(im))
def bar(fr, tm):
    k = sum(1 for m in M if tm >= m["t"]);
    if not k or tm >= (M[-1]['end'] or TOT): return
    x0, y0, gap, w = 90, 262, 14, (W - 180 - 14 * (N - 1)) / N; ov = fr[y0 - 8:y0 + 26].copy()
    for j in range(N):
        a = (int(x0 + j * (w + gap)), 8); fl = 1.0 if j < k - 1 else (min((tm - M[j]["t"]) / max((M[j]["end"] or TOT) - M[j]["t"], .1), 1) if j == k - 1 else 0)
        cv2.rectangle(ov, a, (int(a[0] + w), 24), (30, 22, 46), -1, cv2.LINE_AA)
        if fl > 0: cv2.rectangle(ov, a, (int(a[0] + w * fl), 24), ACC, -1, cv2.LINE_AA)
    fr[y0 - 8:y0 + 26] = cv2.addWeighted(ov, 0.92, fr[y0 - 8:y0 + 26], 0.08, 0)
cuts = [p["t0"] for p in P]
LG = S.get("logo")  # {"f": png, "w": px, "x": centre, "y": centre, "op": 0.9, "hide_from_p": piece} - brand logo visible start to end (campaign rule)
if LG:
    _l = Image.open(os.path.join(ROOT, LG["f"])).convert("RGBA"); _l = _l.resize((LG.get("w", 170), round(_l.height * LG.get("w", 170) / _l.width)), Image.LANCZOS)
    _sh = Image.new("RGBA", (_l.width + 40, _l.height + 40)); _sh.paste(_l, (20, 20), _l); _a = _sh.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v: min(v * 0.8, 170))
    LGI = np.array(_sh)   # RULE 39: logo without the black drop shadow
    LG_HIDE = P[LG["hide_from_p"]]["t0"] if "hide_from_p" in LG else 1e9
dec =subprocess.Popen(["ffmpeg", "-v", "error", "-i", gsrc, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
silent = f"{tmp}/v.mp4"; vk = int(min(9000, 26e6 * 8 / TOT / 1000 - 250))
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                        "-maxrate", f"{vk}k", "-bufsize", f"{2*vk}k", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
i = 0
while True:
    raw = dec.stdout.read(W * H * 3)
    if len(raw) < W * H * 3: break
    tm = i / FPS; fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy(); c = max(x for x in cuts if x <= tm + 1e-6); dt = tm - c
    z = 1.0 + 0.07 * max(0, 1 - dt / 0.22) ** 2 + 0.012 * dt; dx = dy = 0
    for m in M:
        u = tm - m["t2"]
        if m.get("shake") and 0 <= u < 0.35: dx, dy = 16 * np.sin(u * 90) * (1 - u / .35), 12 * np.cos(u * 75) * (1 - u / .35); z += 0.03
    if z > 1.0005: fr = cv2.warpAffine(fr, np.float32([[z, 0, W / 2 * (1 - z) + dx], [0, z, H / 2 * (1 - z) + dy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if tm < HE: paste(fr, hook, 540, 420, 1.0 if tm < .02 else 1.0 + 0.02 * tm, min(1, (HE - tm) / 0.12))
    inlist = EL and tm >= EL["t"] and ("until_p" not in EL or tm < P[EL["until_p"]]["t0"])
    if not inlist:
        bar(fr, tm)
        for m in M:
            if m["t"] <= tm < (m["end"] or TOT):
                paste(fr, m["num"], 540, 400, pop(tm - m["t"]))
                if tm >= m["t2"]: paste(fr, m["img"], 540, S.get("label_y", 1400), pop(tm - m["t2"])); m.get("sub") and tm >= m["t2"] + .12 and paste(fr, m["simg"], 540, S.get("label_y", 1400) + 168, pop(tm - m["t2"] - .12))
                elif m.get("wait_text"):
                    if "wi" not in m: m["wi"] = text_img([m["wait_text"]], 165)
                    paste(fr, m["wi"], 540, S.get("label_y", 1400), pop(tm - m["t"]))
    for q in CAPS:
        if q["t0"] <= tm < q["t1"]: paste(fr, q["img"], 540, q.get("y", S.get("label_y", 1400)), pop(tm - q["t0"], .12))
    if inlist:
        u = tm - EL["t"]; paste(fr, EL["ti"], 540, 430, pop(u))
        for k, r in enumerate(rows):
            v = min(max((u - 0.06 - 0.07 * k) / 0.14, 0), 1)
            if v > 0: paste(fr, r, LX - 260 * (1 - v) ** 2, 640 + 146 * k, 1.0, v)
    if LG and tm < LG_HIDE: paste(fr, LGI, LG.get("x", 930), LG.get("y", 150), 1.0, LG.get("op", 0.92))
    enc.stdin.write(fr.tobytes()); i += 1
enc.stdin.close(); enc.wait(); dec.wait()
inp = ["-i", silent, "-i", clean]; af = ["[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[b]"]; mix = ["[b]"]
MU = S.get("music")  # RULE 29 arc, own music only: {"energy": mp3, "calm": mp3, "calm_at": out seconds, "orig_db": None = drop trailer audio}
if MU:
    ca = MU.get("calm_at", TOT / 2); xf = MU.get("xfade", 1.2); inp = ["-i", silent, "-i", clean, "-i", os.path.join(ROOT, MU["energy"]), "-i", os.path.join(ROOT, MU["calm"])]
    af = [f"[2:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{ca + xf:.3f},afade=t=out:st={ca:.3f}:d={xf}[e]",
          f"[3:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{TOT:.3f},afade=t=in:d={xf},adelay={int(ca*1000)}|{int(ca*1000)}[c]",
          f"[e][c]amix=inputs=2:duration=longest:normalize=0,loudnorm=I={MU.get('lufs', -15)}:TP=-1.5:LRA=11,aresample=48000[b]"]
    if MU.get("orig_db") is not None: af.append(f"[1:a]aresample=48000,volume={MU['orig_db']}dB[o]"); mix.append("[o]")
    inp_off = 2
else: inp_off = 0
for k, x in enumerate(S.get("sfx", [])):
    ms = int(max(P[x["p"]]["t0"] + x.get("at", 0) / SP - x.get("lead", 0), 0) * 1000); inp += ["-i", os.path.join(ROOT, x["f"])]
    af.append(f"[{k+2+inp_off}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{x.get('len',1.6)},volume={x['db']}dB,adelay={ms}|{ms}[x{k}]"); mix.append(f"[x{k}]")
af.append("".join(mix) + f"amix=inputs={len(mix)}:duration=first:normalize=0,afade=t=out:st={TOT-0.25:.3f}:d=0.25,alimiter=limit=0.95[a]")
run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", ";".join(af), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-t", f"{TOT:.3f}", "-movflags", "+faststart", OUT])
json.dump(rep, open(OUT + ".grade.json", "w"), indent=1); grade.embed(OUT, rep)
if RID:
    from footage_id import fp
    L = f"{ROOT}/footage_used.json"; u = [x for x in json.load(open(L)) if x["reel"] != RID]
    for p in P: u.append({"reel": RID, "src": os.path.basename(p["src"]), "fp": fp(p["src"]), "s": p["s"], "e": p["e"]})
    json.dump(u, open(L, "w"), indent=0)
print("ok", OUT, f"{TOT:.2f}s", i, "frames; longest shot", round(max(p["n"] / FPS for p in P), 2))
