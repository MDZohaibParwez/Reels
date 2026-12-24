#!/usr/bin/env python3
"""mg.py - motion-graphic inserts that EXPLAIN (RULE 30, 2026-12-17). Output = mp4 for a premium.py card {"style": "gfx", "src": ...}.

    python3 tools/mg.py spec.json out.mp4        (or from mg import render)

spec: {"kind": "versus" | "height" | "counter" | "board" | "equation" | "question" | "split", "dur": 3.0, "size": [1080, 1920], "accent": "#FF4030", ...}
  versus   {"a": ["emoji", "160 LB", "MAN"], "b": ["emoji", "160 LB", "COUGAR"], "title": "SAME WEIGHT", "t_b": 0.9}
  height   {"title": "HOW HIGH IT JUMPS", "bars": [["NBA rim", 10, "10 FT"], ["Cougar", 18, "18 FT"]], "emoji": "cat", "max": 20}
  counter  {"title": "...", "from": 1, "to": 186, "unit": "MILES", "sub": "...", "t_end": 1.2, "route": true}
  board    {"title": "THEIR GUESSES", "rows": [["Joe", "30 miles", 0.0, false], ["Real", "186 miles", 1.2, true]]}
  equation {"title": "...", "parts": [["$100K", "cash"], ["5%", "of the company"], ["$2M", "valuation"]], "ops": ["for", "="], "ts": [0, .7, 1.5]}
  question {"text": "Would you survive a cougar?"}
  over     {"video": {"src", "ss", "crop", "snaps"}, "graphic": {any spec}, "gy": [y0, y1] = band the graphic lives in, "shade": .62} = full-bleed footage + graphic (RULE 32)
  score    {"title", "a": ["RED", 4, "#FF3B30", t], "b": [...]}   checklist {"title", "rows": [["Legs", false, t], ["Thumbs", true, t]]}   (both made for "over")
  split    {"top": {"src", "ss", "crop": "w:h:x:y", "snaps": [..]}, "top_h": 820, "band": 230 (dark strip for the live captions: card "cap_y" = top_h + band - 30), "panel": {"src", "ss", "crop"}, "marks": [[x0, y0, x1, y1, t0]], "strip": "..."}
           = speaker on top (graded) + the REAL on-screen answer, uncropped and enlarged (marks = highlighter, px at 1080 wide);
           or "bottom": {any spec above} instead of "panel" = speaker + explaining graphic
Only true numbers: every number on a card must be spoken in the clip, on the source's screen, or have a source in the queue entry.
"""
import json, math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
IN = "/usr/share/fonts/opentype/inter/"; EMO = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"; FPS = 30
F = lambda k, s: ImageFont.truetype(IN + {"b": "InterDisplay-ExtraBold.otf", "k": "InterDisplay-Black.otf", "s": "Inter-SemiBold.otf", "m": "Inter-Medium.otf"}[k], int(s))
hexrgb = lambda h: tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
eo = lambda k: 1 - (1 - min(max(k, 0), 1)) ** 3


def back(k):            # ease-out-back: small overshoot = "pop"
    k = min(max(k, 0), 1); c = 1.9; return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2


def emoji(ch, size):
    f = ImageFont.truetype(EMO, 109); im = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=f, embedded_color=True); bb = im.getbbox(); im = im.crop(bb)
    if ch == "🐾": w = Image.new("RGBA", im.size, (255, 255, 255, 255)); w.putalpha(im.getchannel("A")); im = w   # blue paws look like a pet shop -> white
    k = size / max(im.size); return im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)


def bg(W, H, acc):
    yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot((xx - W / 2) / (W * .8), (yy - H * .42) / (H * .6))
    g = np.clip(1 - d, 0, 1)[..., None]
    a = np.array([15, 16, 22]) + g * (np.array(acc) * 0.16 + np.array([10, 11, 16]))
    im = Image.fromarray(a.astype(np.uint8)).convert("RGBA"); dr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); p = ImageDraw.Draw(dr)
    for x in range(0, W, 90): p.line((x, 0, x, H), fill=(255, 255, 255, 10))
    for y in range(0, H, 90): p.line((0, y, W, y), fill=(255, 255, 255, 10))
    im.alpha_composite(dr); return im


def put(img, sub, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.02 or alpha <= 0: return
    if abs(scale - 1) > .004: sub = sub.resize((max(int(sub.width * scale), 1), max(int(sub.height * scale), 1)), Image.BILINEAR)
    if alpha < 1: sub = sub.copy(); sub.putalpha(sub.getchannel("A").point(lambda v: int(v * alpha)))
    x, y = int(cx - sub.width / 2), int(cy - sub.height / 2)
    if x < 0 or y < 0: sub = sub.crop((max(-x, 0), max(-y, 0), sub.width, sub.height)); x, y = max(x, 0), max(y, 0)
    img.alpha_composite(sub, (x, y)) if x < img.width and y < img.height else None


def label(t, f, fill, glow=None):
    l, tp, r, b = f.getbbox(t); P = 40; im = Image.new("RGBA", (r - l + 2 * P, b - tp + 2 * P), (0, 0, 0, 0))
    if glow:
        mk = Image.new("L", im.size, 0); ImageDraw.Draw(mk).text((P - l, P - tp), t, font=f, fill=190); g = Image.new("RGBA", im.size, glow + (0,)); g.putalpha(mk.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(g)   # RULE 39: no grey halo
    ImageDraw.Draw(im).text((P - l, P - tp), t, font=f, fill=fill + (255,)); return im


def fit(t, k, size, maxw):
    while F(k, size).getlength(t) > maxw and size > 20: size -= 4
    return F(k, size)


def title(img, S, t, W, y):
    # M134 (24 Dec): 52 px grey kicker titles over light footage ("over" cards) were unreadable for 2/2 blind reviewers -> "title_size" / "title_color"
    if S.get("title"): put(img, label(S["title"], fit(S["title"], "s", S.get("title_size", 52), W - 120), hexrgb(S["title_color"]) if S.get("title_color") else (205, 208, 218)), W / 2, y - 24 * (1 - eo(t / .25)), 1, eo(t / .2))


def k_versus(S, t, img, W, H, acc):
    cy = S.get("cy", H * .40); title(img, S, t, W, cy - 430)
    for i, (key, t0) in enumerate((("a", 0.0), ("b", S.get("t_b", .9)))):
        e, big, small = S[key]; k = back((t - t0) / .32); hot = key == S.get("hot", "b")
        if t < t0: continue
        w, h = 460, 640; card = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
        d.rounded_rectangle((4, 4, w - 5, h - 5), 44, fill=(acc + (48,)) if hot else (255, 255, 255, 22), outline=(acc + (255,)) if hot else (255, 255, 255, 80), width=5)
        em = emoji(e, 300); card.alpha_composite(em, ((w - em.width) // 2, 60 + (300 - em.height) // 2))
        d.text((w / 2, 470), big, font=fit(big, "k", 96, w - 50), fill=(255, 255, 255, 255), anchor="ms")
        d.text((w / 2, 560), small, font=fit(small, "s", 58, w - 50), fill=(acc if hot else (205, 208, 218)) + (255,), anchor="ms")
        put(img, card, W / 2 + (-1 if i == 0 else 1) * 252, cy + 8 * math.sin(t * 3 + i * 2), k)
    tv = S.get("t_b", .9) + .12
    if t >= tv:
        c = Image.new("RGBA", (150, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(c); d.ellipse((3, 3, 146, 146), fill=(255, 255, 255, 255))
        d.text((75, 78), "VS", font=F("k", 62), fill=(15, 16, 22, 255), anchor="mm"); put(img, c, W / 2, cy, back((t - tv) / .25))


def k_height(S, t, img, W, H, acc):
    base = H * S.get("base", .66); top = H * S.get("top", .20); mx = S["max"]; px = (base - top) / mx; title(img, S, t, W, top - 170)
    d = ImageDraw.Draw(img); d.line((90, base, W - 90, base), fill=(255, 255, 255, 120), width=5)
    for ft in range(0, mx + 1, S.get("tick", 5)):
        y = base - ft * px; d.line((90, y, 118, y), fill=(255, 255, 255, 90), width=4); d.text((132, y), f"{ft}", font=F("m", 32), fill=(160, 164, 176, 255), anchor="lm")
    n = len(S["bars"]); bw = 230
    for i, (nm, v, lab) in enumerate(S["bars"]):
        t0 = .1 + i * S.get("gap", .55); k = eo((t - t0) / .55); hot = i == n - 1
        if t < t0: continue
        cx = W * (.40 + .36 * i); h = v * px * k; col = acc if hot else (120, 126, 142)
        if h > 8:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle((cx - bw / 2, base - h, cx + bw / 2, base), 26, fill=col + (235,))
            if hot: g = Image.new("RGBA", (W, H), col + (0,)); g.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(22))); img.alpha_composite(g)   # RULE 39: no grey halo
            img.alpha_composite(lay)
        d = ImageDraw.Draw(img); d.text((cx, base + 62), nm, font=fit(nm, "s", 46, 330), fill=(225, 228, 236, 255), anchor="ms")
        if hot and S.get("emoji"): put(img, emoji(S["emoji"], 190), cx, base - h - 88)
        a = eo((t - t0 - .3) / .2)
        if a > 0: put(img, label(lab, F("k", 76), (20, 28, 80) if (i == len(S["bars"]) - 1 and sum(acc) > 480) else (255, 255, 255)), cx, base - h + 72, 1, a)


def k_counter(S, t, img, W, H, acc):
    cy = H * S.get("cy", .40); title(img, S, t, W, cy - 250); k = eo(t / S.get("t_end", 1.2)); v = S["from"] + (S["to"] - S["from"]) * k
    txt = S.get("pre", "") + f"{int(round(v)):,}"; done = k >= .995
    sc = 1 + (.12 * math.exp(-(t - S.get("t_end", 1.2)) * 7) if t > S.get("t_end", 1.2) else 0)
    put(img, label(txt, fit(S.get("pre", "") + f"{S['to']:,}", "k", 360, W - 140), (255, 255, 255), acc), W / 2, cy, sc)
    put(img, label(S["unit"], F("b", 96), acc), W / 2, cy + 210, 1, eo(t / .2))
    x0, x1, y = 110, W - 110, cy + 340; d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0, y, x1, y + 26), 13, fill=(255, 255, 255, 36)); d.rounded_rectangle((x0, y, x0 + max((x1 - x0) * v / S["to"], 26), y + 26), 13, fill=acc + (255,))
    for m, lb in S.get("marks", []):
        xm = x0 + (x1 - x0) * m / S["to"]; d.line((xm, y - 18, xm, y + 44), fill=(255, 255, 255, 255), width=6)
        d.text((max(xm, x0 + 4), y + 92), lb, font=F("s", 42), fill=(225, 228, 236, 255), anchor="ls")
    if S.get("sub"): put(img, label(S["sub"], fit(S["sub"], "s", 50, W - 120), (225, 228, 236)), W / 2, cy + 520, 1, eo((t - S.get("t_end", 1.2)) / .2))


def k_board(S, t, img, W, H, acc):
    n = len(S["rows"]); rh = S.get("rh", 190); y0 = H * S.get("cy", .40) - n * rh / 2; title(img, S, t, W, y0 - 80)
    for i, row in enumerate(S["rows"]):
        nm, val, t0, hot = row[:4]; out = row[4] if len(row) > 4 else None
        if t < t0: continue
        c = Image.new("RGBA", (W - 140, rh - 26), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
        d.rounded_rectangle((3, 3, c.width - 4, c.height - 4), 34, fill=(acc + (255,)) if hot else (255, 255, 255, 26), outline=None if hot else (255, 255, 255, 70), width=4)
        ink = (15, 16, 22) if hot and sum(acc) > 380 else (255, 255, 255)
        d.text((44, c.height / 2), nm, font=fit(nm, "s", 56, c.width * .5), fill=ink + (255,), anchor="lm")
        d.text((c.width - 44, c.height / 2), val, font=fit(val, "k", 76, c.width * .5), fill=ink + (255,), anchor="rm")
        if out is not None and t > out:
            k = eo((t - out) / .18); d.line((34, c.height / 2, 34 + (c.width - 68) * k, c.height / 2), fill=(255, 64, 56, 255), width=12)
        put(img, c, W / 2 + (1 - eo((t - t0) / .25)) * 300, y0 + i * rh + rh / 2, back((t - t0) / .3) if hot else 1, eo((t - t0) / .15))


def k_equation(S, t, img, W, H, acc):
    n = len(S["parts"]); cy = H * S.get("cy", .42); rh = S.get("rh", 250); y0 = cy - n * rh / 2 + rh / 2; title(img, S, t, W, y0 - rh / 2 - 60)
    for i, (big, small) in enumerate(S["parts"]):
        t0 = S["ts"][i]
        if t < t0: continue
        hot = i == n - 1; k = back((t - t0) / .3); y = y0 + i * rh
        put(img, label(big, fit(big, "k", 220 if hot else 150, W - 160), acc if hot else (255, 255, 255), acc if hot else None), W / 2, y - 24, k)
        put(img, label(small, fit(small, "s", 48, W - 160), (205, 208, 218)), W / 2, y + (108 if hot else 72), 1, eo((t - t0) / .2))


def k_question(S, t, img, W, H, acc):
    ws = S["text"].split(); f = F("k", S.get("fs", 104)); lines, cur = [], ""
    for w in ws:
        if f.getlength((cur + " " + w).strip()) > W - 130: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    lines.append(cur); y = H * S.get("cy", .36) - (len(lines) - 1) * 62
    for i, l in enumerate(lines): put(img, label(l, f, acc if i == len(lines) - 1 else (255, 255, 255), acc if i == len(lines) - 1 else None), W / 2, y + i * 124, back((t - i * .12) / .3))


def k_score(S, t, img, W, H, acc):
    """scoreboard for the "over" kind: {"title": "FINAL SCORE", "a": ["RED", 4, "#FF3B30", 1.4], "b": ["BLUE", 3, "#3D8BFF", 0.2]} (last value = second it pops)"""
    cy = H / 2; title(img, S, t, W, cy - 170)
    for i, key in enumerate(("a", "b")):
        nm, v, col, t0 = S[key]; c = Image.new("RGBA", (440, 250), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
        d.rounded_rectangle((3, 3, 436, 246), 40, fill=hexrgb(col) + (238,)); d.text((34, 125), nm, font=fit(nm, "k", 64, 220), fill=(255, 255, 255, 255), anchor="lm")
        if t >= t0: d.text((400, 130), str(v), font=F("k", 190), fill=(255, 255, 255, 255), anchor="rm")
        else: d.text((400, 130), "?", font=F("k", 150), fill=(255, 255, 255, 120), anchor="rm")   # an empty box looked unfinished
        sc = 1 + (.22 * math.exp(-(t - t0) * 7) if t >= t0 else 0)
        put(img, c, W / 2 + (-1 if i == 0 else 1) * 228, cy + 20, sc, eo(t / .18))


def k_checklist(S, t, img, W, H, acc):
    """{"title": "HIS TRAINING", "rows": [["Legs", false, .2], ["Thumbs", true, .9]]} = cross / tick rows"""
    n = len(S["rows"]); rh = S.get("rh", 130); y0 = H / 2 - n * rh / 2; title(img, S, t, W, y0 - 50)
    for i, (nm, ok, t0) in enumerate(S["rows"]):
        if t < t0: continue
        w = S.get("rw", 620); c = Image.new("RGBA", (w, rh - 18), (0, 0, 0, 0)); d = ImageDraw.Draw(c); h = c.height
        d.rounded_rectangle((3, 3, w - 4, h - 4), 30, fill=(acc + (245,)) if ok else (14, 15, 20, 205)); ink = (15, 16, 22) if ok and sum(acc) > 380 else (255, 255, 255)
        d.text((36, h / 2), nm, font=fit(nm, "k", 62, w - 190), fill=ink + (255,), anchor="lm"); x, y, r = w - 70, h / 2, 26
        if ok: d.line([(x - r, y), (x - r * .25, y + r * .8), (x + r, y - r * .8)], fill=ink + (255,), width=13, joint="curve")
        else: d.line((x - r, y - r, x + r, y + r), fill=(255, 64, 56, 255), width=13); d.line((x - r, y + r, x + r, y - r), fill=(255, 64, 56, 255), width=13)
        put(img, c, W / 2, y0 + i * rh + rh / 2, back((t - t0) / .3), eo((t - t0) / .12))
    if S.get("foot"): put(img, label(S["foot"], fit(S["foot"], "s", 42, W - 120), (225, 228, 236)), W / 2, y0 + n * rh + 34, 1, eo((t - .3) / .2))   # one sourced fact under the rows


KIND = {k[2:]: v for k, v in globals().items() if k.startswith("k_")}


def reader(src, ss, dur, crop, w, h):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(dur + .2), "-i", src, "-vf", f"crop={crop},scale={w}:{h}:flags=lanczos,fps={FPS}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def top_frames(T, W, th, dur):
    """Speaker half of a split: cropped, graded like the a-roll (tools/grade.py), slow push + zoom snaps at T["snaps"]."""
    tmp = tempfile.mktemp(suffix=".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(T["ss"]), "-t", str(dur + .2), "-i", T["src"], "-vf", f"crop={T['crop']},scale={W}:{th}:flags=lanczos,fps={FPS}",
                    "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", tmp], check=True)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import grade, cv2
    G = grade.Grader(tmp, T.get("look", "podcast"), verbose=False); fr = reader(tmp, 0, dur, f"{W}:{th}:0:0", W, th); out = []; sn = T.get("snaps", [])
    for i, f in enumerate(fr):
        t = i / FPS; n = sum(x <= t for x in sn); last = max([x for x in sn if x <= t], default=0); A = 1.09
        z0, z1 = (A if (n - 1) % 2 else 1.0), (A if n % 2 else 1.0); z = (z0 + (z1 - z0) * eo((t - last) / .13)) if n else 1.0
        z *= 1 + .022 * min(t - last, 2.5); cx, cy = T.get("focus", [W / 2, th * .42])
        out.append(np.clip(G.apply(cv2.warpAffine(f, cv2.getRotationMatrix2D((cx, cy), 0, z), (W, th), borderMode=cv2.BORDER_REFLECT), i), 0, 255).astype(np.uint8))
    os.remove(tmp); return out


def render(S, out):
    """kind "split" = {"top": {...}, "top_h": 820, "band": 230 (dark strip for the live captions: card "cap_y" = top_h + band - 30), "panel": {...real answer...} | "bottom": {<any spec above>}}"""
    W, H = S.get("size", [1080, 1920]); acc = hexrgb(S.get("accent", "#2FD27A")); import colorsys as _cs; _h = _cs.rgb_to_hsv(*[c / 255 for c in acc]); acc = tuple(int(c * 255) for c in _cs.hsv_to_rgb(0.155, 0.72, 1.0)) if 0.02 < _h[0] < 0.13 and _h[1] > 0.25 else acc
    n = int(round(S["dur"] * FPS)); B = bg(W, H, acc)   # RULE 38 no orange (above). M129: this line used to sit inside that comment -> every mg card crashed (NameError B)
    if S.get("bg_color"):   # RULE 44: a bright coloured card instead of the near-black one
        c0 = np.array(hexrgb(S["bg_color"]), np.float32); g_ = np.linspace(1.08, .62, H)[:, None, None]; B = Image.fromarray(np.clip(np.repeat(c0[None, None] * g_, W, 1), 0, 255).astype(np.uint8)).convert("RGBA")
    split = S["kind"] == "split"; over = S["kind"] == "over"   # RULE 32 (18 Dec): "over" = full-bleed graded footage + the graphic on top, no dark panel
    if over:
        T = top_frames(S["video"], W, H, S["dur"]); gy0, gy1 = S.get("gy", [1180, 1640]); G_ = S["graphic"]
        # RULE 44 (24 Dec): the dark smoke behind "over" cards is gone (owner: no black behind text). A clean coloured card instead.
        px0 = S.get("pad", 44); _p = tuple(int(a_ * .20 + b_ * .80) for a_, b_ in zip(acc, (24, 30, 74))); _p = hexrgb(S["panel_color"]) if S.get("panel_color") else _p
        pl = Image.new("RGBA", (W * 2, (gy1 - gy0) * 2), (0, 0, 0, 0)); ImageDraw.Draw(pl).rounded_rectangle((px0 * 2, 0, (W - px0) * 2, (gy1 - gy0) * 2 - 1), 96, fill=_p + (S.get("panel_alpha", 238),))
        PL = pl.resize((W, gy1 - gy0), Image.LANCZOS)
    if split:
        th = S.get("top_h", 820); lo = th + S.get("band", 230); T = top_frames(S["top"], W, th, S["dur"])
        if S.get("panel"):
            c = S["panel"]["crop"].split(":"); ph = int(round(W * int(c[1]) / int(c[0]) / 2) * 2); P = reader(S["panel"]["src"], S["panel"]["ss"], S["dur"], S["panel"]["crop"], W, ph)
        else: bt = S["bottom"]; BB = B.crop((0, lo, W, H))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                            "-crf", "14", "-g", "15", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS; img = B.copy() if not over else None
        if over:
            img = Image.fromarray(T[min(i, len(T) - 1)]).convert("RGBA"); e = 1 if S.get("hold") else eo(t / .22)
            g = PL.copy(); KIND[G_["kind"]](G_, t, g, W, gy1 - gy0, acc)
            if e < 1: g.putalpha(g.getchannel("A").point(lambda v, e=e: int(v * e)))
            img.alpha_composite(g, (0, gy0 + int(60 * (1 - e))))
        elif split:
            img.paste(Image.fromarray(T[min(i, len(T) - 1)]), (0, 0)); e = 1 if S.get("hold") else eo(t / .28)
            if S.get("panel"):
                a = P[min(i, len(P) - 1)].astype(np.float32); m = np.zeros((ph, W, 1), bool)
                for x0, y0, x1, y1, t0 in S.get("marks", []):     # highlighter: sweeps left -> right, text stays readable (dark on yellow)
                    if t > t0: m[int(y0):int(y1), int(x0):int(x0 + (x1 - x0) * eo((t - t0) / .45))] = True
                k = np.clip((a.mean(2, keepdims=True) - 22) / 170, 0, 1); a = np.where(m, np.array(hexrgb(S.get("mark", "#FFE14A"))) * (1 - k) + np.array([10, 10, 14]) * k, a)
                low = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
            else:
                low = BB.copy(); KIND[bt["kind"]](bt, t, low, W, H - lo, acc)
            img.paste(low.convert("RGB"), (0, int(lo + (H - lo) * (1 - e) * .5)))
            ImageDraw.Draw(img).rectangle((0, th - 5, W, th + 3), fill=acc + (255,))
            if S.get("strip") and S.get("panel"): put(img, label(S["strip"], fit(S["strip"], "m", 36, W - 80), (210, 214, 224)), W / 2, lo + ph + 44)
        else: KIND[S["kind"]](S, t, img, W, H, acc)
        enc.stdin.write(np.asarray(img.convert("RGB")).tobytes())
    enc.stdin.close(); enc.wait(); print("gfx", out, n, "frames")


if __name__ == "__main__": render(json.load(open(sys.argv[1])), sys.argv[2])
