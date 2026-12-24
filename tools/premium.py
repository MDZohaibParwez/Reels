#!/usr/bin/env python3
"""premium.py — "premium podcast" reel renderer (style learned 2026-11-25 from Zohaib's references:
the Jensen Huang premium edit + the Mark Sut before/after reel).

    python3 tools/premium.py aroll.mp4 words.json scenes.json out.mp4

aroll.mp4  = full-bleed 1080x1920 speech edit (assemble.py with "size": [1080,1920]; per-piece "crop" w:h:x:y picked
             from frames so the speaker's face sits upper-middle; crop OFF any burned-in source subtitles)
words.json = plan_words.py output ([{"w","s","e"}], times in the aroll timeline)
scenes.json:
{
  "hook": "FaZe Rug [won] this house",      # RULE 1 hook, big from frame 0, [keyword] in serif italic accent
  "hook_end": 2.6,                          # seconds the hook stays
  "hook_y": 300,  "end_y": 360,                          # optional: top of the hook block (lower = 190 when a close-up face fills the top)
  "name": ["FaZe Rug", "YouTuber"],          # optional lower-third during the hook
  "accent": "auto" | "#3D7BFF",              # auto = picked from the footage (style fundamental #2)
  "special": ["house", "free"],              # words forced to be the big serif word in their caption
  "cards": [{"t0": 6.1, "t1": 8.0, "style": "paper"|"ink"|"pip", "text": "optional *special* override"},
            {"t0": 6.4, "t1": 7.9, "style": "pip", "src": "broll.mp4", "ss": 13, "speed": 6}],  # wide b-roll inset
  "punch": [[3.0, 4.6, 1.12]],               # punch-in zooms (t0, t1, zoom)
  "context": [{"t0": 3.4, "t1": 6.0, "text": "This ranch cost him *$40M*", "src": "campaign brief"}],
                                             # RULE 26 (M114): OUR added facts, not spoken in the clip. >= 3 notes / >= 6 s on every IG
                                             # reel slotted from 18 Dec ("context_y": top of the panel, auto 190 / 1375; "label": "FACT")
  "end_text": "House or $50K cash?",         # question shown the last ~2.2 s (loop/CTA)
  "music_db": -27,
  "box": [520, 1480],                        # 2026-12-17 boxed layout (campaign rule: black frame, video in the middle): everything
                                             # outside these rows is black; gfx cards are pasted inside the box
  "hook_persist": true                       # hook stays on screen for the whole reel (campaign rule)
}
gfx card (RULE 30, 2026-12-17): {"t0", "t1", "style": "gfx", "src": "card.mp4"} = a finished motion graphic (tools/mg.py) shown full frame
(or inside the box); live captions keep running on top ("caps": false = none, "cap_y": own caption height for this card).
"cut": true on a gfx card = hard cut in and out, no slide / push (M124, 18 Dec): needed when the card shows the SAME shot as the a-roll (mg.py kind "over"),
else the face slides over itself and the frame looks double-exposed.
Style fundamentals (from the references): 2 fonts only (thin sans Inter Light + special serif Lora Bold Italic),
one accent colour from the footage (+ dark version, cream, near-black), textures (paper / halftone / film grain),
A-roll for talking & resting, full-screen cards for value lines, pip card (text top + video inset), SFX on every card.
"""
import argparse, json, os, re, subprocess, sys, tempfile, colorsys

EARLY_CARD_S = 3.3   # M105: no card before this time (slide-in starts ~0.1 s before t0, must clear 3.0 s)
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
IN = "/usr/share/fonts/opentype/inter/"
LORA = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"
STOP = set("""a an the and or but so to of in on at for with from by is are was were be been am i you he she it we they me
him her us them my your his its our their this that these those there here what which who how why when where just like
really very do does did done have has had not no yes yeah oh okay ok um uh gonna wanna can could would should will
all any some more most much many if then than as about into out up down over also too get got go going one think it'll i'll you'll
they'll we'll dude sounds pretty that's there's let's don't doesn't didn't i've we've okay know thing things mean kind actually because right with their under""".split())


def font(kind, size):
    if kind == "serif":
        f = ImageFont.truetype(LORA, size); f.set_variation_by_name("Bold Italic"); return f
    return ImageFont.truetype(IN + {"thin": "Inter-Light.otf", "med": "Inter-Medium.otf", "semi": "Inter-SemiBold.otf",
                                    "bold": "Inter-Bold.otf", "xbold": "Inter-ExtraBold.otf"}[kind], size)


def clean(w):
    return re.sub(r"[^\w$%'-]", "", w).lower()


def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def auto_accent(src, dur):
    """Style fundamental #2: pick the colour that stands out in the A-roll, make a bright + dark version."""
    hues = np.zeros(36)
    for t in np.linspace(0.5, max(dur - 0.5, 0.6), 10):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", "-vf", "scale=72:128",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(raw) < 72 * 128 * 3: continue
        hsv = cv2.cvtColor(np.frombuffer(raw, np.uint8).reshape(128, 72, 3), cv2.COLOR_RGB2HSV).reshape(-1, 3).astype(float)
        m = (hsv[:, 1] > 80) & (hsv[:, 2] > 70)
        np.add.at(hues, (hsv[m, 0] / 5).astype(int) % 36, hsv[m, 1] / 255)
    if hues.sum() < 5: return (61, 123, 255)
    h = (np.argmax(np.convolve(np.r_[hues[-1], hues, hues[0]], [1, 2, 1], "valid")) * 10 + 5) / 360
    # 2026-11-25 test: accent = footage colour made text vanish on it (orange word on orange vest). Use the
    # complementary hue of the dominant colour -> the special word always pops off the A-roll.
    h = (h + 0.5) % 1.0
    return no_orange(tuple(int(c * 255) for c in colorsys.hsv_to_rgb(h, 0.70, 1.0)))


def no_orange(rgb):
    """RULE 38 (owner 22 Dec): NO orange anywhere. Orange / brown hues (8-46 deg) -> sunny lemon yellow (happy colour)."""
    h, s_, v = colorsys.rgb_to_hsv(*[c / 255 for c in rgb])
    if 0.02 < h < 0.13 and s_ > 0.25: h, s_, v = 0.155, 0.72, 1.0
    return tuple(int(c * 255) for c in colorsys.hsv_to_rgb(h, s_, v))


def darker(c, k=0.28):
    h, s, v = colorsys.rgb_to_hsv(*[x / 255 for x in c]); return tuple(int(x * 255) for x in colorsys.hsv_to_rgb(h, min(1, s * 1.05), v * k))


# ---------------------------------------------------------------- text layout (positions fixed up front, words revealed)
def layout_tokens(tokens, maxw, gap=0.28, lead=1.18, align="center"):
    """tokens: [(text, font, fill, extra)] -> list of (x, baseline_y, text, font, fill, idx), total height. Baseline-aligned lines."""
    lines, cur, cw = [], [], 0
    for i, (t, f, c, ex) in enumerate(tokens):
        w = f.getlength(t); sp = f.size * gap
        if cur and (cw + sp + w > maxw or ex.get("br")):
            lines.append(cur); cur, cw = [], 0
        cw += (sp if cur else 0) + w; cur.append((i, t, f, c, w, sp))
    if cur: lines.append(cur)
    out, y = [], 0
    for ln in lines:
        asc = max(f.getmetrics()[0] for _, _, f, _, _, _ in ln); y += asc * (1 if not out else lead)
        lw = sum(w for *_, w, _ in ln) + sum(sp for *_, sp in ln[1:])
        x = (maxw - lw) / 2 if align == "center" else 0
        for k, (i, t, f, c, w, sp) in enumerate(ln):
            if k: x += sp
            out.append((x, y, t, f, c, i)); x += w
    return out, y


def music_path(assets, name):
    """RULE 31 (owner 17 Dec 2026): real-sounding music made with ElevenLabs lives in tools/music/*.mp3 (committed).
    Look in assets first, then tools/music (same stem, .wav or .mp3)."""
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "music")
    stem = os.path.splitext(name)[0]
    for cand in (os.path.join(assets, name), os.path.join(here, name), os.path.join(here, stem + ".mp3"), os.path.join(assets, stem + ".wav")):
        if os.path.exists(cand): return cand
    return os.path.join(assets, name)


NAVY = (20, 40, 122)          # RULE 43: ink for bright backgrounds (blue, never black)
_INKS = {}


def _rel_lum(rgb):
    v = np.asarray(rgb, float) / 255.0
    v = np.where(v <= 0.03928, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    return v[..., 0] * 0.2126 + v[..., 1] * 0.7152 + v[..., 2] * 0.0722


def _contrast(l1, l2):
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def deep(rgb):
    """Same hue, dark and saturated: an accent word that stays readable on a white shirt / window."""
    h, s_, v = colorsys.rgb_to_hsv(*[c / 255 for c in rgb])
    if 0.09 < h < 0.2: return (206, 16, 58)   # RULE 45: dark yellow is a muddy olive -> crimson instead
    for val in (0.72, 0.62, 0.52, 0.42):
        c = tuple(int(x * 255) for x in colorsys.hsv_to_rgb(h, max(s_, 0.92), val))
        if _rel_lum(c) < 0.16: return c
    return NAVY


def plate_inks(placed):
    raise SystemExit("STOP: plates behind text are forbidden (owner, 24 Dec 2026, RULE 45)")
    """RULE 45: the same clean plate look for a whole block (scenes "plate": true = every hook, caption and end question over footage)."""
    o = {n: (NAVY if tuple(p[4][:3]) == (255, 255, 255) else deep(p[4][:3])) for n, p in enumerate(placed)}; o["plate"] = (255, 255, 255); return o


def inks_for(placed, ox, oy, make_bg):
    """RULE 43 (24 Dec 2026, fixes M132 / M136 = white text vanished on white shirts once RULE 39 removed the black shadow):
    every word looks at the picture UNDER it once (first time it is drawn) and keeps that ink: white on dark footage, navy on
    bright footage; an accent word turns into a deep version of its own colour. No plate, no outline, no shadow."""
    key = (id(placed), ox, oy)
    if key in _INKS and _INKS[key][0] is placed: return _INKS[key][1]
    bg = np.asarray(make_bg().convert("RGB")); H_, W_ = bg.shape[:2]; out, lo_, hi_ = {}, [], []
    for n, (x, y, t, f, c, i) in enumerate(placed):
        l, tp, r, b = f.getbbox(t, anchor="ls")
        x0, x1 = int(np.clip(ox + x + l, 0, W_ - 2)), int(np.clip(ox + x + r, 1, W_)); y0, y1 = int(np.clip(oy + y + tp, 0, H_ - 2)), int(np.clip(oy + y + b, 1, H_))
        q = _rel_lum(bg[y0:max(y1, y0 + 1):3, x0:max(x1, x0 + 1):3]) if t.strip() else np.zeros(1)
        lo_.append(float(np.percentile(q, 12))); hi_.append(float(np.percentile(q, 88)))
    # RULE 45 (24 Dec): ONE ink for the whole block, judged on the WORST part of the picture under each word (a white shirt with a
    # black microphone in front fooled the average). Neither ink readable everywhere -> a clean WHITE plate with navy text.
    WHITE, navyL = (255, 255, 255), float(_rel_lum(NAVY)); isw = lambda c: tuple(c[:3]) == WHITE
    ok_w = all(_contrast(1.0, h) >= 3.3 for h in hi_); ok_n = all(_contrast(navyL, l) >= 3.0 for l in lo_)
    for n, (x, y, t, f, c, i) in enumerate(placed):
        if ok_w: out[n] = WHITE if isw(c) or _contrast(float(_rel_lum(c[:3])), hi_[n]) < 1.9 else tuple(c[:3])
        else: out[n] = NAVY if isw(c) else deep(c[:3])
    if not ok_w and not ok_n:      # owner 24 Dec 12:07: NEVER a plate. Take the ink that is less bad and say so: the text has to move to an even area.
        w = min(_contrast(1.0, h) for h in hi_) >= min(_contrast(navyL, l) for l in lo_)
        for n, p in enumerate(placed): out[n] = (WHITE if isw(p[4]) else tuple(p[4][:3])) if w else (NAVY if isw(p[4]) else deep(p[4][:3]))
        print("WARN RULE 45: text over a mixed picture - move it to an even area (headroom / hook_y / cap_y)", file=sys.stderr)
    _INKS[key] = (placed, out)   # keep the list alive so its id is never reused
    return out


def draw_tokens(img, placed, ox, oy, visible, shadow=False, ages=None, box=None, stroke=0, glow=0, dark_glow=False, inks=None):
    """Draw revealed tokens. ages[i] = frames since the word appeared -> 3-frame rise + fade.
    RULE 39 (owner 22 Dec, said many times): NO black shadow, NO black glow, NO black outline behind ANY text. `shadow`
    and `dark_glow` are ignored; the only glow is a soft one in the word's OWN colour."""
    shadow = False; dark_glow = False
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    masks = {}   # RULE 39: glow = per-colour alpha mask blurred separately (blurring an RGBA layer on (0,0,0,0) leaks a GREY/BLACK halo)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    if inks is not None and inks.get("plate") and any(p[5] in visible for p in placed):   # RULE 45: one rounded plate per text line, under the words that are already said
        glow = 0; lines = {}
        for x, y, t, f, c, i in placed:
            if i not in visible: continue
            l, tp, r, b = d.textbbox((ox + x, oy + y), t, font=f, anchor="ls"); q = lines.setdefault(int(y), [l, tp, r, b])
            q[0], q[1], q[2], q[3] = min(q[0], l), min(q[1], tp), max(q[2], r), max(q[3], b)
        a_ = max((ages.get(p[5], 99) for p in placed if p[5] in visible), default=99) if ages else 99
        for l, tp, r, b in lines.values(): d.rounded_rectangle((l - 24, tp - 15, r + 24, b + 17), 20, fill=inks["plate"] + (int(255 * min(1.0, (a_ + 1) / 3)),))
    for n_, (x, y, t, f, c, i) in enumerate(placed):
        if i not in visible: continue
        if inks is not None: c = inks.get(n_, c)
        a = ages.get(i, 99) if ages else 99
        k = min(1.0, (a + 1) / 4); dy = int((1 - k) * 22); al = int(255 * k)
        X, Y = ox + x, oy + y + dy
        if box and i in box:
            l, tp, r, b = d.textbbox((X, Y), t, font=f, anchor="ls")
            d.rounded_rectangle((l - 14, tp - 6, r + 14, b + 12), 10, fill=box[i] + (al,))
        if shadow: ds.text((X, Y + 4), t, font=f, fill=(0, 0, 0, int(al * 0.85)), anchor="ls", stroke_width=stroke + 4)
        if glow:  # 2026-12-03 owner: captions "thoda glowing" - soft outer glow in the word's own colour
            # RULE 39: same-colour soft bloom only (the 17 Dec black glow on coloured words was the "black shadow" the owner banned).
            gc = c; ga, gw = (0.45, 1) if c != (255, 255, 255) else (0.35, 2)
            if _rel_lum(c[:3]) < 0.17: gc, ga, gw = (255, 255, 255), 0.55, 3   # RULE 43: dark ink glows WHITE, never dark (RULE 39)
            if ga:
                m = masks.setdefault(gc, Image.new("L", img.size, 0))
                ImageDraw.Draw(m).text((X, Y), t, font=f, fill=int(al * ga), anchor="ls", stroke_width=gw)
        # RULE 27 (owner 17 Dec 2026): NO black outline on any caption/text. Readability comes from the soft blurred
        # shadow (and dark glow on bright footage) only - never from a hard stroke around the letters.
        d.text((X, Y), t, font=f, fill=c + (al,), anchor="ls")
    if shadow:
        sh = sh.filter(ImageFilter.GaussianBlur(9)); img.alpha_composite(sh)
    if glow:
        for gc, m in masks.items():
            g1 = Image.new("RGBA", img.size, gc + (0,)); g1.putalpha(m.filter(ImageFilter.GaussianBlur(glow)))
            img.alpha_composite(g1); img.alpha_composite(g1)
    img.alpha_composite(lay)


# ---------------------------------------------------------------- captions (A-roll)
def chunk_words(words, maxn=3, stop_after=()):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w); nxt = words[i + 1] if i + 1 < len(words) else None
        txt = " ".join(x["w"] for x in cur)
        if (len(cur) >= maxn or len(txt) >= 15 or re.search(r"[.,!?;:]$", w["w"]) or nxt is None or nxt["s"] - w["e"] > 0.35
                or clean(w["w"]) in stop_after):   # keyword captions: the phrase ENDS on the keyword (no third line under it)
            out.append(cur); cur = []
    for k, c in enumerate(out):
        c_end = out[k + 1][0]["s"] if k + 1 < len(out) else c[-1]["e"] + 0.6
        for w in c: w["_end"] = min(c_end, c[-1]["e"] + 0.8)
    return out


def pick_special(chunk, forced):
    for f in forced:  # forced words in the order given in scenes.json (brand name first wins)
        for j, w in enumerate(chunk):
            if clean(w["w"]) == f: return j
    if CAP_STYLE == "keyword" and forced and not any(re.search(r"\d", w["w"]) for w in chunk): return None   # accent = only the words chosen in "special" + numbers
    cands = [(len(clean(w["w"])), j) for j, w in enumerate(chunk) if clean(w["w"]) not in STOP and len(clean(w["w"])) >= 4]
    if any(re.search(r"\d", w["w"]) for w in chunk):  # numbers are always the special word
        return next(j for j, w in enumerate(chunk) if re.search(r"\d", w["w"]))
    return max(cands)[1] if cands else None


CAP_STYLE = "keyword"   # scenes.json "cap_style": "keyword" (default since 17 Dec 2026, RULE 30) | "serif" (old thin sans + serif word)
ONE_WORD_COLS = [(64, 224, 255), (255, 72, 72), (92, 235, 120), (255, 255, 255)]


def caption_layout(chunk, sp, accent, one_word=None):
    toks = []
    if one_word is not None:  # RULE 18c (owner reference 2026-12-08): one bold word at a time, colour changes word to word
        w = chunk[0]
        if sp is not None: toks.append((w["w"].strip(",."), font("serif", 150), accent, {}))
        else: toks.append((w["w"], font("xbold", 118), ONE_WORD_COLS[one_word % len(ONE_WORD_COLS)], {}))
        return layout_tokens(toks, 980)
    if CAP_STYLE == "keyword":   # RULE 30 (2026-12-17): 1-3 BIG words, heavy sans, ONE accent colour on the keyword, keyword on its own line
        for j, w in enumerate(chunk):
            if j == sp:
                t = w["w"].strip(",.").upper(); size = 138
                while font("xbold", size).getlength(t) > 900: size -= 6
                toks.append((t, font("xbold", size), accent, {"br": j > 0}))
            else: toks.append((w["w"], font("xbold", 84), (255, 255, 255), {"br": sp is not None and j == sp + 1}))
        return layout_tokens(toks, 960, lead=1.0)
    for j, w in enumerate(chunk):
        if j == sp: toks.append((w["w"].strip(",."), font("serif", 128), accent, {"br": j > 0}))
        elif sp is None: toks.append((w["w"], font("xbold", 76), (255, 255, 255), {}))
        else: toks.append((w["w"], font("semi", 62), (255, 255, 255), {}))
    return layout_tokens(toks, 960)


# ---------------------------------------------------------------- backgrounds / textures
def grain_frames(n=6, amp=5.0):
    rng = np.random.default_rng(7)
    return [np.clip(rng.normal(0, amp, (H, W, 1)), -14, 14).astype(np.int16) for _ in range(n)]


def halftone(size, color, corner="br", maxr=9, step=26):
    w, h = size; im = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(0, h, step):
        for x in range(0, w, step):
            fx = x / w if "r" in corner else 1 - x / w; fy = y / h if "b" in corner else 1 - y / h
            r = maxr * max(0.0, (fx + fy - 0.9)) ** 1.4
            if r > 0.8: d.ellipse((x - r, y - r, x + r, y + r), fill=color)
    return im


def paper_bg(accent):
    rng = np.random.default_rng(3)
    base = np.ones((H, W, 3)) * np.array([238, 233, 219])
    low = cv2.GaussianBlur(rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32), (0, 0), 3)
    low = cv2.resize(low, (W, H))[..., None] * 7
    fib = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.8)[..., None] * 4
    im = Image.fromarray(np.clip(base + low + fib, 0, 255).astype(np.uint8)).convert("RGBA")
    im.alpha_composite(halftone((W, H), (20, 20, 20, 26), "br"))
    ImageDraw.Draw(im).rectangle((W - 200, 150, W - 110, 160), fill=(222, 38, 38, 255))  # small red tab (Mark Sut reference)
    return im


def ink_bg(accent):
    dark = darker(accent, 0.22)
    g = np.linspace(0, 1, H)[:, None, None]
    base = np.array(dark) * (1 - g) + np.array([8, 9, 14]) * g
    im = Image.fromarray(np.broadcast_to(base, (H, W, 3)).astype(np.uint8)).convert("RGBA")
    im.alpha_composite(halftone((W, H), accent + (40,), "bl", maxr=7, step=22))
    return im


def orb(accent, r, pulse):
    s = int(r * 2.6); im = np.zeros((s, s, 4), np.float32); yy, xx = np.mgrid[0:s, 0:s]
    d = np.hypot(xx - s / 2, yy - s / 2) / (r * (1 + 0.04 * pulse))
    a = np.clip(1.25 - d, 0, 1) ** 2.2
    core = np.clip(1 - d * 2.4, 0, 1)
    rgb = np.array(accent, np.float32) * (1 - core[..., None]) + 255 * core[..., None]
    im[..., :3] = rgb; im[..., 3] = a * 255
    return Image.fromarray(im.astype(np.uint8), "RGBA")


def gradient_top(h=900, a=0.72):
    al = (np.linspace(a, 0, h) ** 1.3 * 255).astype(np.uint8)
    arr = np.zeros((h, W, 4), np.uint8); arr[..., 3] = al[:, None]
    return Image.fromarray(arr, "RGBA")


# ---- v2 (2026-12-03): grade, motion, transitions -------------------------------------------------------------
_LW = np.array([0.299, 0.587, 0.114], np.float32)


def grade_v2(fr, G):
    """Owner's grading reference (Drive 1nw7BrKSEU..., LESSONS 14c): ~1.65x saturation, warm midtones, lifted film
    blacks, brighter highlights, highlight glow. G = dict(sat, warm, lift, gain, bloom) from scenes.json "grade"."""
    x = fr.astype(np.float32) * (1 / 255)
    if "lo" in G:   # auto levels (2026-12-03 test: a fixed lift washed out a bright white interior, p5 L 83 vs target ~28)
        x = 0.07 + (x - G["lo"]) * (0.88 - 0.07) / max(G["hi"] - G["lo"], 0.2)
    y = x @ _LW
    x = y[..., None] + (x - y[..., None]) * G["sat"]
    m = (4 * y * (1 - y))[..., None]
    x = x + m * (np.array([0.035, 0.010, -0.040], np.float32) * G["warm"])
    x = np.clip(x, 0, 1)
    x = 0.7 * x + 0.3 * (x * x * (3 - 2 * x))                      # gentle S-curve
    if "lo" not in G:
        x = 1 - (1 - x) ** G["gain"]                                # brighter highlights
        x = G["lift"] + x * (1 - G["lift"])                         # soft film blacks
    if G["bloom"] > 0:
        sm = cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        lum = sm @ _LW
        br = sm * np.clip((lum - 0.62) / 0.38, 0, 1)[..., None]
        br = cv2.GaussianBlur(br, (0, 0), 9)
        br = cv2.resize(br, (W, H), interpolation=cv2.INTER_LINEAR)
        x = 1 - (1 - x) * (1 - G["bloom"] * br)
    return x * 255


def ease_out(k):
    k = min(max(k, 0.0), 1.0); return 1 - (1 - k) ** 3


def slide(img_rgb, dx, dy, blur_px=0, horiz=False):
    """Translate an RGB(A) PIL image with directional motion blur (3 taps) - for slide/whip transitions."""
    base = Image.new(img_rgb.mode, img_rgb.size, (0, 0, 0, 0) if img_rgb.mode == "RGBA" else (0, 0, 0))
    if not blur_px:
        base.paste(img_rgb, (int(dx), int(dy))); return base
    taps = []
    for f in (-1, -0.5, 0, 0.5, 1):
        b = base.copy(); ox = dx + (f * blur_px if horiz else 0); oy = dy + (0 if horiz else f * blur_px)
        b.paste(img_rgb, (int(ox), int(oy))); taps.append(np.asarray(b, np.float32))
    return Image.fromarray(np.clip(sum(taps) / len(taps), 0, 255).astype(np.uint8), img_rgb.mode)


def rounded_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m


# ---------------------------------------------------------------- main
def text_over_face(aroll, blocks):
    """blocks: [(name, t0, t1, y_top, height)] in 1080x1920 px. Returns problems where the text block covers the
    eye/brow band of the biggest face (YuNet, sampled 3x per block). Fix: scenes.json hook_y / end_y."""
    import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import cv2
        from precheck import _frames, FACE_MODEL
    except ImportError:
        return []
    try: cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
    except Exception: pass
    det = cv2.FaceDetectorYN.create(FACE_MODEL, "", (540, 960), 0.6)
    out = []
    for name, t0, t1, y, h in blocks:
        for t in (t0 + 0.05, (t0 + t1) / 2, max(t1 - 0.1, t0 + 0.05)):
            fr = _frames(aroll, t, t + 0.05, 20, 540, 960, "bgr24")
            if not len(fr): continue
            _, fs = det.detect(fr[0])
            if fs is None: continue
            f = max(fs, key=lambda r: r[2] * r[3]) * 2           # back to 1080x1920
            if f[2] < 1080 * 0.10: continue
            eyes = (f[5] + f[7]) / 2                              # YuNet landmarks: right eye y, left eye y
            band = (eyes - 0.10 * f[3], eyes + 0.06 * f[3])             # brow-to-eyes band (box top = forehead/cap)
            if y < band[1] and y + h > band[0]:
                up = int(band[0] - h - 10)
                out.append(f"{name} y {int(y)}-{int(y + h)} covers eyes {int(band[0])}-{int(band[1])} at {t:.1f}s -> "
                           + (f"set {'hook_y' if name == 'hook' else 'end_y'} <= {up}" if up >= 90 else
                              "shorten the text to 2 lines or crop so the face sits lower"))
                break
    return out


def shot_cuts(aroll, t0, t1, thr=28.0, fps=30):
    """Hard cuts in [t0, t1]: mean abs grey difference between consecutive frames > thr (same test as facetrack.py)."""
    import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from precheck import _frames
    g = _frames(aroll, t0, t1, fps, 108, 192, "gray")[..., 0].astype(np.int16)
    return [round(t0 + i / fps, 2) for i in range(1, len(g)) if np.abs(g[i] - g[i - 1]).mean() > thr]


def name_window(aroll, S, hook_end):
    """2026-12-09 (LESSONS M68): the lower-third was drawn from 0.3 s to the end of the hook over WHATEVER shot was on
    screen - vulcan_deal showed 'Ian Fleming, Founder' over Daymond John's face at 1 s (cut Ian -> Daymond at 0.6 s).
    A name tag must stay inside ONE shot where a face is on screen. Default window 0.3 s .. hook_end, clipped at the
    first hard cut (if >= 0.8 s remain); scenes.json "name_t": [t0, t1] sets it explicitly (must contain no cut).
    Returns (t0, t1) or None; exits 'NAME TAG FAIL before render' otherwise."""
    name = S.get("name")
    if not name: return None
    explicit = "name_t" in S
    t0, t1 = [float(x) for x in S.get("name_t", [0.3, hook_end])]
    cuts = sorted([c for c in shot_cuts(aroll, max(0.0, t0 - 0.04), t1) if t0 + 0.04 < c < t1 - 0.04] +
                  [float(c) for c in S.get("cuts", []) if t0 < float(c) < t1])
    if cuts:
        if not explicit and cuts[0] - 0.05 - t0 >= 0.8:
            print(f"name tag clipped to {t0:.2f}-{cuts[0] - 0.05:.2f} s (shot cut at {cuts[0]:.2f} s)")
            t1 = cuts[0] - 0.05
        else:
            raise SystemExit(f"NAME TAG FAIL before render: the shot changes at {cuts[0]:.2f} s while '{name[0]}' is on "
                             f"screen ({t0:.2f}-{t1:.2f} s) - the tag would label the wrong person. Set scenes.json "
                             f"\"name_t\": [start, end] inside one shot where {name[0]} is on screen (>= 0.8 s, no cut).")
    if t1 - t0 < 0.8:
        raise SystemExit(f"NAME TAG FAIL before render: name window {t0:.2f}-{t1:.2f} s is shorter than 0.8 s")
    try:
        import cv2
        from precheck import _frames, FACE_MODEL
        det = cv2.FaceDetectorYN.create(FACE_MODEL, "", (540, 960), 0.6)
        for t in (t0 + 0.1, (t0 + t1) / 2, t1 - 0.1):
            fr = _frames(aroll, t, t + 0.05, 20, 540, 960, "bgr24")
            if not len(fr): continue
            _, fs = det.detect(fr[0])
            if fs is None or max(float(f[2]) for f in fs) < 540 * 0.10:
                raise SystemExit(f"NAME TAG FAIL before render: no face on screen at {t:.2f} s while the tag "
                                 f"'{name[0]}' shows - set \"name_t\" to the shot where {name[0]} is on screen")
    except ImportError:
        pass
    return (t0, t1)


def name_vs_text(aroll, S, name_win, caps, hook_end, hook_h):
    """2026-12-10 (LESSONS M74, repeat of M36 'name tag collided with the lowered captions' - M36 fix was only a manual
    name_y option): both 2nd Opinion reels drew the lower-third (name_y 1500) INTO the one-word caption band
    (father_absence 1.5 s: 'until' over '2nd Opinion'). Gate before render: the name box must keep >= 16 px from every
    caption block and the hook block shown during its window. On a collision it moves the tag just above the caption
    band (or below the hook), checks the new place is not over the speaker's eyes, and else exits NAME TAG FAIL.
    Returns the name_y to draw at."""
    if not name_win: return S.get("name_y", 1500)
    t0, t1 = name_win; NH = 92; GAP = 16                      # tag = bar 74 px + 2nd line descenders
    CY = S.get("cap_y", 1330)
    blocks = []
    for c, placed, hgt in caps:
        s, e = c[0]["s"], c[-1].get("_end", c[-1]["e"])
        if e <= t0 or s >= t1: continue
        cy0 = S.get("cap_low", CY) if s < hook_end + 0.2 else CY
        blocks.append((cy0 - hgt, cy0))
    if t0 < hook_end + 0.2:
        hy = S.get("hook_y", 300); blocks.append((hy, hy + hook_h))
    hit = lambda y: [b for b in blocks if y - GAP < b[1] and y + NH + GAP > b[0]]
    y = S.get("name_y", 1500)
    if not hit(y): return y
    cap_tops = [b[0] for b in blocks if b[0] > 700]
    hook_b = [b[1] for b in blocks if b[0] < 700]
    tries = ([min(cap_tops) - NH - GAP - 4] if cap_tops else []) + \
            ([max(hook_b) + GAP + 4] if hook_b else []) + [max(b[1] for b in blocks) + GAP + 4]
    why = []
    for ny in tries:
        ny = int(ny)
        if not 160 <= ny <= 1640 - NH: why.append(f"{ny}: off the safe zone"); continue
        if hit(ny): why.append(f"{ny}: still overlaps text"); continue
        if text_over_face(aroll, [("name_tag", t0, t1, ny, NH)]): why.append(f"{ny}: over the speaker's eyes"); continue
        print(f"name tag moved {y} -> {ny} (it collided with the caption/hook band {hit(y)[0]})")
        return ny
    raise SystemExit(f"NAME TAG FAIL before render: the lower-third at name_y {y} overlaps the caption/hook text "
                     f"{sorted(set(hit(y)))} during {t0:.2f}-{t1:.2f} s and no free spot was found ({'; '.join(why)}) - set scenes.json \"name_y\" "
                     f"(and/or \"cap_y\") so they keep >= {GAP} px apart.")


# ---------------------------------------------------------------- context notes (RULE 26, M114, 2026-12-17)
CTX_W, CTX_PAD = 900, 26


def context_toks(text, acc):
    return [(x.strip("*"), font("bold", 54), acc if x.startswith("*") else (255, 255, 255), {}) for x in text.split()]


def context_notes(aroll, S, words, cards, caps, hook_end, end_t, acc):
    """Instagram's own rule (creators.instagram.com/original-content-guidelines): subtitles, a border, a credit, a speed change or a
    new caption do NOT make a clip original; on-image text with MORE CONTEXT than what is happening, or graphics with NEW
    INFORMATION, do. So a note must add facts the clip does not say: >= 2 content words that are neither spoken nor in the hook,
    and they must be >= half of the note. Every note needs a source ("src") - never invent a fact. Exits before any render."""
    notes = sorted(S.get("context", []), key=lambda n: n["t0"])
    said = {clean(w["w"]) for w in words} | {clean(x) for x in re.sub(r"[\[\]]", "", S["hook"]).split()}
    if notes and "context_y" not in S:   # auto: above the face, or under the captions when a tight close-up fills the top
        for y in (190, 1375):
            S["context_y"] = y
            try:
                got = context_notes(aroll, S, words, cards, caps, hook_end, end_t, acc)
                print(f"context notes at y {y}"); return got
            except SystemExit as e:
                err = e
        raise err
    bad, out = [], []
    y = S.get("context_y", 190)
    for i, n in enumerate(notes):
        t0, t1, tx = float(n["t0"]), float(n["t1"]), n["text"].strip()
        nm = f"note '{tx[:40]}'"
        placed, h = layout_tokens(context_toks(tx, acc), CTX_W - 2 * CTX_PAD - 14, align="left", lead=1.1)
        bh = int(h + 46 + 2 * CTX_PAD + 14)
        cont = [clean(x) for x in tx.split() if clean(x) and clean(x) not in STOP]
        new = [x for x in cont if x not in said]
        if len(new) < 2 or len(new) < 0.5 * len(cont):
            bad.append(f"{nm}: only repeats the clip (new words: {new}) - add a fact the clip does not say")
        if not str(n.get("src", "")).strip(): bad.append(f"{nm}: no \"src\" (where is this fact from?)")
        if len(tx) > 60: bad.append(f"{nm}: {len(tx)} chars (max 60)")
        if t1 - t0 < 2.0: bad.append(f"{nm}: {t1 - t0:.1f} s on screen (min 2.0 to be read)")
        if t0 < hook_end + 0.2 or t1 > end_t: bad.append(f"{nm}: must sit between the hook ({hook_end + 0.2:.1f} s) and the end question ({end_t:.1f} s)")
        if i and t0 < float(notes[i - 1]["t1"]): bad.append(f"{nm}: overlaps the note before it")
        if any(t0 < c["t1"] and t1 > c["t0"] for c in cards): bad.append(f"{nm}: overlaps a full-screen card")
        for c, _, hgt in caps:
            if c[0]["s"] < t1 and c[-1]["_end"] > t0 and y + bh + 16 > S.get("cap_y", 1330) - hgt and y < S.get("cap_y", 1330) + 30:
                bad.append(f"{nm}: panel y {y}-{y + bh} runs into the captions - change context_y"); break
        # M126 -> M128 (2026-12-23, CODE): a note on screen WITH live captions = two text blocks at once. 4 of 4 blind reviews
        # since 22 Dec took edit points for it (snap_600k, sneaker_gpa x2, raptor) and those reels missed the 72 bar by 1-2.
        # A note may share at most 0.5 s with spoken captions -> put it on a caption-free beat (B-roll / reaction / pause),
        # or make the fact a gfx card "fact" (counts for RULE 26 too).
        shared = sum(max(0.0, min(t1, c[-1]["_end"]) - max(t0, c[0]["s"])) for c, _, _ in caps)
        if shared > 0.5:
            bad.append(f"{nm}: on screen together with live captions for {shared:.1f} s (max 0.5, M128 text clutter) - move it to a "
                       f"caption-free beat or turn it into a gfx card \"fact\"")
        bad += [x.replace("end_y", "context_y") for x in text_over_face(aroll, [(nm, t0, t1, y, bh + 40)])]   # +40: the zoom snaps move the face up under the panel
        out.append((t0, t1, placed, h, bh, y))
    if bad: raise SystemExit("CONTEXT NOTE FAIL before render: " + "; ".join(bad))
    return out


def draw_context(img, note, t, acc, label):
    t0, t1, placed, h, bh, y = note
    k = ease_out((t - t0) / 0.2); al = min(1.0, (t - t0) / 0.12 + 0.2, max((t1 - t) / 0.12, 0.0))
    x = (W - CTX_W) // 2 - int((1 - k) * 160)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rounded_rectangle((x, y, x + CTX_W, y + bh), 22, fill=(12, 13, 18, 226))
    d.rounded_rectangle((x, y, x + 12, y + bh), 6, fill=acc + (255,))
    d.text((x + CTX_PAD + 14, y + CTX_PAD + 28), label, font=font("bold", 32), fill=acc + (255,), anchor="ls")
    draw_tokens(ov, placed, x + CTX_PAD + 14, y + CTX_PAD + 40, set(range(len(placed))), shadow=False)
    if al < 1: ov.putalpha(ov.getchannel("A").point(lambda v: int(v * al)))
    img.alpha_composite(ov)


# ---------------------------------------------------------------- SFX from the owner's pack (RULE 19 / 19b, 2026-12-08)
PACK_ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _peak_db(f, t=None):
    cmd = ["ffmpeg", "-v", "info", "-i", f] + (["-t", str(t)] if t else []) + ["-af", "volumedetect", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True).stderr
    m = re.search(r"max_volume: ([-\d.]+) dB", r); mm = re.search(r"mean_volume: ([-\d.]+) dB", r)
    return (float(m.group(1)) if m else -3.0), (float(mm.group(1)) if mm else -20.0)


def duck_plan(words, dur, S):
    """RULE 35 (owner 21 Dec 2026, skill pro-video-sound-design): BGM ducks to voice-mean - duck_db (default 22 dB,
    the -20..-24 dB band) WHILE someone talks and swells back to voice-mean - swell_db (default 12) in every pause
    >= 0.6 s (B-roll / silent beats), with 0.25 s ramps. Returns (gaps, gain expression relative to the swell level)."""
    duck, swell, ramp = S.get("duck_db", 22.0), S.get("swell_db", 12.0), 0.25
    segs = []
    for w in words:
        if segs and w["s"] - segs[-1][1] < 0.6: segs[-1][1] = max(segs[-1][1], w["e"])
        else: segs.append([w["s"], w["e"]])
    edges = [0.0] + [x for s in segs for x in s] + [dur]
    gaps = [(edges[i], edges[i + 1]) for i in range(0, len(edges), 2) if edges[i + 1] - edges[i] >= 0.6]
    D = 10 ** (-(duck - swell) / 20)
    terms = "+".join(f"clip(min((t-{g0:.2f})/{ramp},({g1:.2f}-t)/{ramp}),0,1)" for g0, g1 in gaps) or "0"
    return gaps, segs, f"{D:.4f}+{1 - D:.4f}*clip({terms},0,1)"


def write_cues(path, dur, cards, card_exits, cuts, spec_times, ev, segs, gaps, reveal, mid, arc, S):
    """Skill output format: one line per cue -> time | visual | BGM state | SFX (dB)."""
    rows = [(0.0, "hook frame 0", "", "")]
    rows += [(c["t0"], "card in", "", "") for c in cards] + [(t, "card out", "", "") for t in card_exits]
    rows += [(t, "cut", "", "") for t in cuts] + [(t, "text pop", "", "") for t in spec_times]
    rows += [(t, "", "", f"{os.path.basename(f)[:22]} {db:+.0f}dB") for f, t, db in ev]
    rows += [(s, "", f"DUCK -{S.get('duck_db', 22):.0f}dB under voice", "") for s, _ in segs]
    rows += [(g0, "", f"SWELL -{S.get('swell_db', 12):.0f}dB (pause)", "") for g0, _ in gaps]
    if reveal and reveal > 2.0: rows.append((reveal - 0.8, "", "SILENCE (bed cut before payoff)", ""))
    if arc: rows.append((mid, "", "BGM arc -> calm bed", ""))
    rows.append((max(dur - 1.2, 0), "", "BGM fade out 1.2s", ""))
    with open(path, "w") as fh:
        fh.write("time   | visual        | BGM                                | SFX\n")
        for t, v, b, s in sorted(rows, key=lambda r: r[0]):
            fh.write(f"{t:6.2f} | {v:13s} | {b:34s} | {s}\n")


def pack_events(aroll, dur, cards, card_exits, spec_times, reveal, S):
    """RULE 19b cheat sheet: hook = impact + whoosh on frame 0; whoosh starting ~0.1 s BEFORE every cut / card in-out;
    pop on the exact frame a special word appears (max every 1.5 s); riser ending ON the payoff + one impact; money ding on
    numbers (scenes "dings"); end = whoosh + pop. Impacts max ~1 per 10 s. >= 0.3 s between SFX. Levels are set from
    each file's measured peak so every SFX sits under the voice (voice peak - offset). Never the same file twice."""
    import random
    idx = json.load(open(os.path.join(PACK_ROOT, "sfx_pack", "index.json")))
    rnd = random.Random(hash(aroll) & 0xffff); used = set()
    def pick(cat, maxdur=None):
        c = [x for x in idx[cat] if x["file"] not in used and (maxdur is None or x["dur"] <= maxdur)] or idx[cat]
        x = rnd.choice(c[:max(3, len(c) // 2)] if maxdur else c); used.add(x["file"]); return os.path.join(PACK_ROOT, x["file"])
    vpk, vmean = _peak_db(aroll)
    cuts = sorted(set([round(c["t0"], 2) for c in cards] + [round(t, 2) for t in card_exits] + [round(t, 2) for t in S.get("cuts", [])]))
    want = [("explosions", 0.0, 10.0 if S.get("_talk0") else 5.0, "impact"), ("whoosh", 0.0, 12.0 if S.get("_talk0") else 8.0, "whoosh")]   # M117: somebody talks on frame 0 -> the hit must not bury the first words
    for t in cuts:
        if 0.4 < t < dur - 0.5: want.append(("whoosh", t - 0.1, 8.0, "whoosh"))
    if reveal and reveal > 2.0:
        want.append(("risers", None, 11.0, ("riser", reveal)))
        want.append(("action_sound", reveal, 7.0, "impact"))
    for q in S.get("stamps", []): want.append(("percussion", q["t0"], 7.0, "impact"))
    for t in S.get("dings", []): want.append(("money" if S.get("ding_cat") != "positive" else "positive", t, 11.0, "ding"))
    lastpop = -9
    for t in spec_times:
        if t - lastpop >= 1.5: want.append(("button", t, 13.0, "pop")); lastpop = t
    want += [("whoosh", dur - 0.45, 9.0, "whoosh"), ("digital", dur - 0.2, 13.0, "pop")]
    ev = []; taken = []
    prio = {"impact": 0, "riser": 0, "whoosh": 1, "ding": 2, "pop": 3}
    for cat, t, off, kind in sorted(want, key=lambda w: prio[w[3] if isinstance(w[3], str) else "riser"]):
        if isinstance(kind, tuple):  # riser: ends exactly on the payoff
            # M134 (24 Dec): a 3.6 s riser at voice-peak - 11 dB sat under continuous speech and masked "personal trainer, $7,000"
            # (medium.en lost the words on the FINAL mix; blind reviewer: riser +6 dB over the voice mean). A riser is SUSTAINED energy,
            # so peak-matching makes it far louder than a whoosh: use the SHORTEST riser and 18 dB under the voice peak.
            f = os.path.join(PACK_ROOT, min(idx[cat], key=lambda x: x["dur"])["file"]); used.add(os.path.relpath(f, PACK_ROOT))
            d = next(x["dur"] for x in idx[cat] if os.path.join(PACK_ROOT, x["file"]) == f); t = max(kind[1] - d, 0.2); off = 18.0
            kind = "riser"
        else:
            f = pick(cat, 1.2 if cat in ("whoosh", "button", "digital", "money", "positive") else None)
        if kind in ("pop", "ding", "whoosh") and any(abs(t - x) < 0.3 for x in taken) and not (kind == "whoosh" and t < 0.05):
            continue
        pk, _ = _peak_db(f, None if kind == "riser" else 1.5)   # M134: a riser builds up - its first 1.5 s are quiet, so a 1.5 s peak over-boosted it
        db = (vpk - off) - pk + rnd.uniform(-0.8, 0.8)   # SFX peak = voice peak - off (8-10 dB under for whooshes)
        ev.append((f, max(t, 0.0), min(db, 18.0))); taken.append(t)
    ev = [e for e in ev if e[1] < dur - 0.1]
    mute = ""
    if reveal and reveal > 2.0:   # silence is an SFX: bed drops ~0.8 s before the payoff
        mute = f",volume='if(between(t,{reveal - 0.8:.2f},{reveal:.2f}),0.1,1)':eval=frame"
    print("SFX pack:", ", ".join(f"{os.path.basename(f)[:18]}@{t:.2f}({db:+.0f})" for f, t, db in sorted(ev, key=lambda e: e[1])))
    return ev, mute


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("aroll"); ap.add_argument("words"); ap.add_argument("scenes"); ap.add_argument("out")
    ap.add_argument("--assets", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets"))
    ap.add_argument("--track", help="facetrack.py --track json: punch-ins zoom on the face")
    ap.add_argument("--remix", help="an already rendered reel of the SAME scenes: keep its picture, redo only music / SFX / levels (~15 s, 2026-12-17)")
    ap.add_argument("--preview", help="comma list of seconds -> write PNG frames only (fast look before a full render;\n                    pip b-roll frames are not exact in preview)")
    a = ap.parse_args()
    S = json.load(open(a.scenes)); words = json.load(open(a.words))
    globals()["CAP_STYLE"] = S.get("cap_style", "keyword")
    if S.get("allow_text_over_face"): globals()["text_over_face"] = lambda *x: []
    # 2026-11-26 (LESSONS M27): a 9-word hook rendered fine and only failed precheck AFTER the full render -> re-render.
    # Run the same hook gate as precheck.py BEFORE rendering (preview too), so a bad hook can't cost a render.
    import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from precheck import hook_checks
    bad = [f"{n} ({d})" for n, ok, d in hook_checks(S["hook"], S.get("spectacle")) if not ok]
    if bad: raise SystemExit("HOOK FAIL before render: " + "; ".join(bad))
    # 2026-12-02 (LESSONS M31): faceless, static openings were our 4 worst reels -> same opening gate as precheck,
    # on the a-roll, BEFORE any render. Faceless on purpose? scenes.json "spectacle": "<what moves on frame 0>".
    from precheck import opening_checks
    bad = [f"{n} ({d})" for n, ok, d in opening_checks(a.aroll, S.get("spectacle")) if not ok]
    if bad: raise SystemExit("OPENING FAIL before render: " + "; ".join(bad) +
                             " -> start the a-roll on the speaker's face (reorder pieces / later 'vs'), or a real spectacle")
    # 2026-12-04 (LESSONS M46): a BOXABL cut almost kept the founder's "that's bulls**t" (brand campaigns = positive /
    # clean). Whisper writes swears as "f**k" / "bulls**t" or plain. Refuse before render unless the campaign allows the
    # speaker's own strong language (scenes.json "allow_profanity": true, e.g. Jo Koy).
    swear = re.compile(r"\*\*|fuck|shit|bitch|asshole|\bdamn|\bcrap\b|motherf", re.I)
    bad = [w["w"] for w in words if swear.search(w["w"])]
    if bad and not S.get("allow_profanity"):
        raise SystemExit(f"PROFANITY before render: {bad} -> cut that word out of the plan (new piece boundaries) or set allow_profanity")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.aroll],
                               capture_output=True, text=True).stdout)
    if "cap_dark_glow" not in S:
        # 2026-12-03 (LESSONS M40): white captions + white glow vanished on a cream hoodie (Cal.com reel) and needed a
        # manual fix. Bright caption band (mean luma > 165 on sampled frames) -> dark glow + thicker stroke automatically.
        lums = []
        for k in range(5):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{dur * (k + 0.5) / 5:.2f}", "-i", a.aroll, "-frames:v", "1",
                                  "-vf", "format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
            if len(raw) >= 1080 * 1920:
                g = np.frombuffer(raw[:1080 * 1920], np.uint8).reshape(1920, 1080)
                lo = int(S.get("cap_y", S.get("cap_low", 1330))); lums.append(g[max(lo - 380, 0):lo, 160:920].mean())
        if lums and float(np.mean(lums)) > 165:
            S["cap_low_contrast"] = True   # RULE 39: no dark glow any more; maker must move captions to a darker band
            print(f"bright caption band (luma {np.mean(lums):.0f}) -> navy ink picked per word (RULE 43)")
    acc = no_orange(hexrgb(S["accent"])) if S.get("accent", "auto") != "auto" else auto_accent(a.aroll, dur)
    print("accent", "#%02X%02X%02X" % acc)
    forced = [clean(x) for x in S.get("special", [])]
    cards = sorted(S.get("cards", []), key=lambda c: c["t0"])
    if cards and 0 < dur - cards[-1]["t1"] < 0.4: cards[-1]["t1"] = dur + 0.1   # 2026-12-17: 2-5 raw a-roll frames flashed after a card that should end the reel (catacombs)
    # 2026-12-15 (LESSONS M105, repeat of rule 19 / M53 "speaker stays on screen 0-3 s"): samham_huarache's paper card slid in
    # at 2.9 s and covered the speaker (frame 3.0 = beige card + blurred "All"). Written rule broken -> gate before render.
    if cards and cards[0]["t0"] < EARLY_CARD_S and not S.get("allow_early_card"):
        raise SystemExit(f"EARLY CARD before render: first card starts at {cards[0]['t0']} s - the speaker must own 0-3 s "
                         f"(rule 19, M105). Move it to >= {EARLY_CARD_S} s (scenes \"allow_early_card\": true only for a "
                         f"declared spectacle)")
    hook_end = S.get("hook_end", 2.6); end_text = S.get("end_text", ""); end_t = dur - 2.2

    # captions: words inside cards are shown by the card, not as captions
    in_card = lambda t: any(c["t0"] - 0.05 <= t < c["t1"] for c in cards if not (c.get("style") == "gfx" and c.get("caps", True)))
    cap_words = [w for w in words if not in_card(w["s"])]
    ONEW = bool(S.get("one_word"))
    chunks = chunk_words(cap_words, 1 if ONEW else 3, forced if CAP_STYLE == "keyword" else ())
    caps = []; spec_times = []
    for ci, c in enumerate(chunks):
        sp = pick_special(c, forced)
        if ONEW and sp is not None and clean(c[0]["w"]) not in forced and not re.search(r"\d", c[0]["w"]) and ci % 3:
            sp = None  # one-word mode: serif accent only on forced/number words + every 3rd long word
        placed, hgt = caption_layout(c, sp, acc, ci if ONEW else None)
        caps.append((c, placed, hgt))
        if sp is not None: spec_times.append(c[sp]["s"])

    # hook layout
    htoks = []
    for t in re.findall(r"\[[^\]]+\]|[^\s\[\]]+", S["hook"]):
        if t.startswith("["): htoks.append((t[1:-1].upper(), font("xbold", S.get("hook_size", 92) * 130 // 92), acc, {}) if CAP_STYLE == "keyword"
                                     else (t[1:-1], font("serif", S.get("hook_size", 92) * 156 // 92), acc, {}))
        else: htoks.append((t, font("xbold", S.get("hook_size", 92)), (255, 255, 255), {}))
    ki = next((i for i, t in enumerate(re.findall(r"\[[^\]]+\]|[^\s\[\]]+", S["hook"])) if t.startswith("[")), None)
    if CAP_STYLE == "keyword" and ki is not None and 0 < len(htoks) - 1 - ki <= 2: htoks[ki + 1][3]["br"] = True   # "FIGHT OFF / a cougar", not "FIGHT OFF a / cougar"
    hook_placed, hook_h = layout_tokens(htoks, 940, lead=1.1 if CAP_STYLE == "keyword" else 1.18)
    etoks = [(t, font("xbold", 74), (255, 255, 255), {}) for t in end_text.split()]
    end_placed, end_h = layout_tokens(etoks, 920) if end_text else ([], 0)
    # 2026-12-02 (LESSONS M34): hook / end question landed on the speaker's eyes 3x in one batch (and before, M29) -
    # caught only by eye in previews. Gate: YuNet eye line vs the text block, BEFORE any render/preview.
    over = text_over_face(a.aroll, [("hook", 0.0, hook_end, S.get("hook_y", 300), hook_h),
                                    ("end_text", end_t, dur - 0.1, S.get("end_y", 360), end_h + 110)] if end_text else
                                   [("hook", 0.0, hook_end, S.get("hook_y", 300), hook_h)])
    if over: raise SystemExit("TEXT OVER FACE before render: " + "; ".join(over))
    name_win = name_window(a.aroll, S, hook_end)   # M68: lower-third only inside one shot with a face
    name_y = name_vs_text(a.aroll, S, name_win, caps, hook_end, hook_h)   # M74: never on top of captions / hook
    # 2026-12-13 (LESSONS M94): vulcan_stop_selling 1.0 s drew the live caption ("you can stop") ON the hook's last line
    # ("selling") - hook_y 1130 (moved down off a tight face) + cap_low 1610: caption block top 1380 < hook bottom 1420.
    # No gate checked hook vs caption, only eyes (M34) and the name tag (M74). Gate before render: every caption shown
    # in the hook window (and in the end-question window) must start >= 44 px below that text block's last baseline; cap_low is pushed
    # down to fit (max 1720 = above IG's bottom UI), else exit.
    lows = []
    for c, placed, hgt in caps:
        s = c[0]["s"]
        if s < hook_end + 0.2: lows.append((S.get("hook_y", 300) + hook_h, hgt, "hook"))
        elif end_placed and s >= end_t: lows.append((S.get("end_y", 360) + end_h + 110, hgt, "end question"))
    if lows:
        cap_low = S.get("cap_low", S.get("cap_y", 1330))
        need = max(int(b + 44 + h) for b, h, _ in lows)   # +descender/glow of the hook's last line
        if need > cap_low:
            if need > 1720:
                raise SystemExit(f"CAPTION OVER HOOK before render: a caption needs cap_low {need} (> 1720) to clear the "
                                 f"{'/'.join(sorted(set(w for *_, w in lows)))} text - raise hook_y/end_y or shorten the hook")
            print(f"cap_low {cap_low} -> {need} (caption would overlap the hook/end text, M94)"); S["cap_low"] = need

    ctx = context_notes(a.aroll, S, words, cards, caps, hook_end, end_t if end_text else dur, acc)   # M114

    # cards
    bgs = {"paper": paper_bg(acc), "ink": ink_bg(acc), "pip": paper_bg(acc), "gfx": Image.new("RGBA", (W, H), (0, 0, 0, 255))}
    BOX = S.get("box")
    for c in cards:
        st = c.get("style", "paper")
        if st == "gfx": c["_groups"] = []; continue
        if c.get("text"):
            raw = c["text"].split(); n = len(raw); span = (c["t1"] - c["t0"]) * 0.6
            cw = [{"w": x.strip("*"), "s": c["t0"] + span * i / max(n, 1), "sp": x.startswith("*")} for i, x in enumerate(raw)]
        else:
            cw = [dict(w) for w in words if c["t0"] - 0.05 <= w["s"] < c["t1"]]
            sp = pick_special(cw, forced) if cw else None
            for j, w in enumerate(cw): w["sp"] = j == sp
        # Mark Sut / Jensen cards: ONE short phrase at a time (2-3 words), big, special word in serif.
        for w in cw: w.setdefault("e", w["s"] + 0.25)
        ink = (255, 255, 255) if st == "ink" else (18, 18, 18)
        size = {"paper": 118, "pip": 98, "ink": 104}[st]
        groups = []
        # 2026-12-05 (LESSONS M57, repeat of rule 13e): "up to *five* stories" / "build almost *anything*" split into
        # two chunks -> the card showed a lone leftover word ("stories"). A text card must be ONE chunk.
        if c.get("text") and len(chunk_words([dict(w) for w in cw])) > 1 and not S.get("allow_card_chunks"):
            raise SystemExit(f"CARD TEXT FAIL before render: '{c['text']}' splits into "
                             f"{len(chunk_words([dict(w) for w in cw]))} chunks - keep it to <= 3 words / 15 chars")
        for ch in chunk_words([dict(w) for w in cw]):
            spj = next((j for j, w in enumerate(ch) if w.get("sp")), None)
            if spj is None: spj = pick_special(ch, forced)
            toks = []
            for j, w in enumerate(ch):
                if j == spj:
                    toks.append((w["w"].strip(",."), font("serif", int(size * 1.55)) if st != "ink" else font("bold", size),
                                 darker(acc, 0.55) if st != "ink" else (255, 255, 255), {"br": j > 0 and st != "ink"}))
                else:
                    toks.append((w["w"], font("bold" if st != "ink" else "thin", size), ink, {}))
            placed, hgt = layout_tokens(toks, 880, gap=0.26, lead=1.05, align="left" if st != "ink" else "center")
            box = {spj: acc} if st == "ink" and spj is not None else None
            groups.append((ch, placed, hgt, box))
        c["_groups"] = groups

    punches = S.get("punch", [])
    grains = grain_frames()
    yy, xx = np.mgrid[0:H, 0:W]
    vign = (1 - float(S.get("vignette", 0.14)) * np.clip((np.hypot((xx - W / 2) / (W * 0.75), (yy - H * 0.42) / (H * 0.62))) - 0.35, 0, 1) ** 1.6)[..., None]
    lut = np.clip((np.arange(256) / 255 - 0.5) * 1.1 + 0.5 + 0.01, 0, 1) * 255
    topgrad = gradient_top()
    mask_pip = rounded_mask(900, 1000, 40); mask_wide = rounded_mask(940, 530, 34)
    name = S.get("name")
    # 2026-12-04: campaigns that require a brand logo/watermark on screen the WHOLE clip (Aspire/Emma Grede, The Inside
    # Deal). scenes.json "logo": {"src": png, "w": 300, "y": 232, "white": true} -> drawn on every frame (cards too),
    # centred, with a soft shadow so it reads on any footage.
    logo_im = None
    if S.get("logo"):
        L = S["logo"]; li = Image.open(L["src"]).convert("RGBA")
        li = li.resize((int(L.get("w", 300)), int(li.height * L.get("w", 300) / li.width)), Image.LANCZOS)
        al = li.getchannel("A")
        amax = max(al.getextrema()[1], 1)   # Aspire's PNG ships at 40% alpha -> normalise so the mark is fully opaque
        if amax < 250: al = al.point(lambda v: min(255, int(v * 255 / amax)))
        wl = Image.new("RGBA", li.size, (255, 255, 255, 255)); wl.putalpha(al)   # white on footage
        dl = Image.new("RGBA", li.size, (20, 20, 20, 255)); dl.putalpha(al)       # dark on light paper cards
        sh = Image.new("RGBA", (li.width + 40, li.height + 40), (0, 0, 0, 0))
        blk = Image.new("RGBA", li.size, (0, 0, 0, 255)); blk.putalpha(al.point(lambda v: int(v * 0.75)))
        sh.alpha_composite(blk, (20, 22)); sh = sh.filter(ImageFilter.GaussianBlur(7)); sh.alpha_composite(wl, (20, 20))
        dk = Image.new("RGBA", sh.size, (0, 0, 0, 0)); dk.alpha_composite(dl, (20, 20))
        logo_im = (sh, (W - sh.width) // 2 if "x" not in L else int(L["x"]), int(L.get("y", 232)) - 20, dk)
    # ---- v2 (2026-12-03, owner: "fast karo, movement honi hi chahiye, dekhne wale ka dimag na ruke")
    V2 = S.get("v2", True)
    G = {"sat": 1.65, "warm": 1.7, "lift": 0.10, "gain": 1.18, "bloom": 0.20, "auto": True}; G.update(S.get("grade", {}))
    GR = None; gr_samples = []; src_samples = []
    if V2 and not a.remix:
        # 2026-12-05: grade_v2 (1.65x saturation + warmth + bloom on everything) made reels look WORSE (orange skin,
        # neon skies, 8 % clipped whites). Now the colourist pipeline from the owner's grading courses: per-shot
        # correction + shot matching + restrained look + skin protection + roll-off (tools/grade.py).
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import grade as _grade
        if S.get("grade_engine", _grade.active()):
            GR = _grade.Grader(a.aroll, S.get("look", "podcast"))
    track = json.load(open(a.track)) if a.track else None
    chunk_starts = [c[0]["s"] for c, _, _ in caps]
    for i, c in enumerate(cards):
        c["_prev"] = next((d for d in cards if d is not c and 0 <= c["t0"] - d["t1"] < 0.08), None)
    card_exits = [c["t1"] for c in cards if not any(d is not c and abs(d["t0"] - c["t1"]) < 0.08 for d in cards)]
    shakes = sorted([0.0] + [c["t0"] for c in cards] + card_exits)
    ALT = S.get("alt_zoom", 1.08)
    vign_l = 1 - 0.30 * (1 - vign)  # very light vignette (course: avoid excessive vignettes)

    def motion_zoom(t):
        """Jump-cut feel: alternate wide/tight on every caption phrase (snap in 4 frames), slow push inside the phrase,
        quick punch on each special word."""
        k = max([i for i, st in enumerate(chunk_starts) if st <= t + 1e-3], default=-1)
        lvl = lambda i: 1.0 if i % 2 == 0 else ALT
        if k < 0: z, st = 1.0, 0.0
        else:
            st = chunk_starts[k]; prev = lvl(k - 1) if k > 0 else 1.0
            z = prev + (lvl(k) - prev) * ease_out((t - st) / 0.13)
        z *= 1 + 0.03 * min(max(t - st, 0), 2.5)
        for ts in spec_times:
            d = t - ts
            if 0 <= d < 0.5: z *= 1 + 0.06 * ease_out(d / 0.07) * np.exp(-d * 5)
        return z

    def shake(t):
        for ts in shakes:
            d = t - ts
            if 0 <= d < 0.3:
                amp = 15 * np.exp(-d * 13); return amp * np.sin(d * 95), amp * np.cos(d * 70)
        return 0.0, 0.0

    tmp = tempfile.mkdtemp(); vid = os.path.join(tmp, "v.mp4")
    total = dur
    vkbps = max(3000, min(5000, int(27 * 8000 / total) - 250))  # 5 Mbps cap: IG/FB re-encode lower anyway, halves storage
    times = [float(x) for x in a.preview.split(",")] if a.preview else None
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.aroll, "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = None if times or a.remix else subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-maxrate", f"{vkbps}k", "-bufsize", f"{2 * vkbps}k",
         "-g", "30", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    nfr = int(round(dur * FPS)); fi = 0; prev_card_end = -9; last_cut = False
    if a.remix: vid = a.remix; nfr = 0
    while fi < nfr:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        t = fi / FPS
        if times and not any(abs(t - x) < 0.5 / FPS for x in times): fi += 1; continue
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        card = next((c for c in cards if c["t0"] <= t < c["t1"]), None)
        # ---- A-roll grade + punch / re-entry zoom
        z = 1.0
        for p0, p1, zz in punches:
            if p0 <= t < p1: z = zz
        since = t - prev_card_end
        if V2:
            z *= motion_zoom(t)
            if 0 <= since < 0.23 and not last_cut: z *= 1 + 0.18 * (1 - ease_out(since / 0.23))        # zoom-through out of a card
            if card is not None and t - card["t0"] < 0.23 and card["_prev"] is None and not card.get("cut"):
                z *= 1 + 0.15 * ease_out((t - card["t0"]) / 0.23)                    # a-roll pushes away as card slides in
            ctr = (W / 2, H * 0.38)
            if track and fi < len(track) and track[fi]:
                bx, by = track[fi][0], track[fi][1]; ctr = (float(np.clip(bx, W * 0.3, W * 0.7)), float(np.clip(by, H * 0.2, H * 0.6)))
            M = cv2.getRotationMatrix2D(ctr, 0, z); sx, sy = shake(t); M[0, 2] += sx; M[1, 2] += sy
            fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            gr_out = GR.apply(fr, fi) if GR is not None else grade_v2(fr, G)
            if GR is not None and card is None and fi % 45 == 15:      # scopes sample: graded footage, no overlays
                gr_samples.append(cv2.resize(np.clip(gr_out, 0, 255).astype(np.uint8), (216, 384), interpolation=cv2.INTER_AREA))
                src_samples.append(cv2.resize(fr, (216, 384), interpolation=cv2.INTER_AREA))
            base = gr_out * vign_l
        else:
            if 0 <= since < 0.22: z *= 1 + 0.07 * (1 - since / 0.22) ** 2
            if z != 1.0:
                M = cv2.getRotationMatrix2D((W / 2, H * 0.4), 0, z); fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR)
            base = lut[fr].astype(np.float32) * vign
        img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
        if card:
            st = card.get("style", "paper"); k = min(1.0, (t - card["t0"]) / 0.13)
            cv = bgs[st].copy()
            if st == "ink":
                o = orb(acc, 170, np.sin(t * 3)); cv.alpha_composite(o, (W // 2 - o.width // 2, 1180 - o.height // 2))
            if st == "gfx":
                gh = (BOX[1] - BOX[0]) if BOX else H
                if card.get("_dec") is None:
                    card["_dec"] = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(card.get("ss", 0) + (t - card["t0"])), "-i", card["src"], "-vf",
                                                     f"fps={FPS},scale={W}:{gh}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
                pb = card["_dec"].stdout.read(W * gh * 3)
                if len(pb) == W * gh * 3: card["_last"] = Image.fromarray(np.frombuffer(pb, np.uint8).reshape(gh, W, 3))
                if card.get("_last") is not None: cv.paste(card["_last"], (0, BOX[0] if BOX else 0))
                if times: card["_dec"].kill(); card["_dec"] = None      # preview: exact frame for every asked time
            if st == "pip" and card.get("src"):
                # wide b-roll inset (e.g. the whole home / the lot) from its own source, 16:9 at full width
                if card.get("_dec") is None:
                    card["_dec"] = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(card["ss"]), "-i", card["src"], "-vf",
                                                     f"setpts=PTS/{card.get('speed', 1)},fps={FPS},scale=940:530:force_original_aspect_ratio=increase,crop=940:530",
                                                     "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
                pb = card["_dec"].stdout.read(940 * 530 * 3)
                if len(pb) == 940 * 530 * 3: card["_last"] = Image.fromarray(np.frombuffer(pb, np.uint8).reshape(530, 940, 3))
                shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(shadow).rounded_rectangle((76, 996, 1016, 1526), 34, fill=(0, 0, 0, 0))   # RULE 39: no black card shadow
                if card.get("_last") is not None: cv.paste(card["_last"], (70, 980), mask_wide)
            elif st == "pip":
                src = Image.fromarray(fr[260:1460, :, :]).resize((900, 1000)).convert("RGBA")
                shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(shadow).rounded_rectangle((96, 846, 996, 1846), 40, fill=(0, 0, 0, 0))   # RULE 39: no black card shadow
                cv.paste(src, (90, 820), mask_pip)
            g = [x for x in card["_groups"] if x[0][0]["s"] - 0.04 <= t] or card["_groups"][:1]
            if g:   # 2026-12-11 (M84): a pip card over a pause has no words -> IndexError crashed the render; show video only
                ch, placed, hgt, box = g[-1]
                if st == "pip" and card.get("src"): oy = 900 - hgt - 30
                elif st == "pip": oy = 520 - hgt / 2
                else: oy = 900 - hgt / 2
                vis = {j for j, w in enumerate(ch) if w["s"] <= t + 0.04}
                ages = {j: int((t - w["s"]) * FPS) for j, w in enumerate(ch)}
                draw_tokens(cv, placed, 100, oy, vis, shadow=False, ages=ages, box=box)
            if V2 and t - card["t0"] < 0.23 and not card.get("cut"):
                e = ease_out((t - card["t0"]) / 0.23); mb = int(70 * (1 - e))
                prevc = card["_prev"].get("_img") if card["_prev"] is not None else None
                if prevc is not None:   # card -> card: whip pan (old out left, new in from right), never a cross-blend
                    wimg = Image.new("RGBA", (W, H), (0, 0, 0, 255))
                    wimg.alpha_composite(slide(prevc, -W * e, 0, mb, True)); wimg.alpha_composite(slide(cv, W * (1 - e), 0, mb, True))
                    img = wimg
                else:                   # a-roll -> card: card slides up with motion blur over the pushed-away a-roll
                    dark = Image.new("RGBA", (W, H), (0, 0, 0, int(110 * e))); img.alpha_composite(dark)
                    img.alpha_composite(slide(cv, 0, H * 0.6 * (1 - e), mb))
            elif not V2 and k < 1:
                sc = 1.05 - 0.05 * k
                cs = cv.resize((int(W * sc), int(H * sc))).crop((int((W * sc - W) / 2), int((H * sc - H) / 2),
                                                                  int((W * sc - W) / 2) + W, int((H * sc - H) / 2) + H))
                img = Image.blend(img, cs, k)
            else:
                img = cv
            card["_img"] = cv
            if t + 1 / FPS >= card["t1"]: prev_card_end = card["t1"]; last_cut = bool(card.get("cut"))
        if BOX:   # boxed campaign layout: black outside the box (after zoom / shake / card slide, so the frame never moves)
            blk = Image.new("RGBA", (W, H), (0, 0, 0, 255)); blk.paste(img.crop((0, BOX[0], W, BOX[1])), (0, BOX[0])); img = blk
        if card is None or (card.get("style") == "gfx" and card.get("caps", True)):
            # ---- captions
            for c, placed, hgt in caps:
                if c[0]["s"] - 0.02 <= t < c[-1]["_end"]:
                    vis = {j for j, w in enumerate(c) if w["s"] <= t + 0.04}
                    ages = {j: int((t - w["s"]) * FPS) for j, w in enumerate(c)}
                    # captions drop to the lower band while a low hook / end question uses the middle (scenes "cap_low")
                    CY = S.get("cap_y", 1330)
                    cy0 = S.get("cap_low", CY) if (t < hook_end + 0.2 or (end_placed and t >= end_t)) else CY
                    if card is not None: cy0 = card.get("cap_y", cy0)
                    PLAIN = S.get("plain_caps", False)  # campaigns that forbid glow/outline/animated subtitles (Vulcan Pest)
                    draw_tokens(img, placed, 60, cy0 - hgt, vis, ages=None if PLAIN else ages,
                                stroke=0 if PLAIN else S.get("cap_stroke", 4 if V2 else 3), glow=0 if PLAIN else (12 if V2 else 0),
                                inks=plate_inks(placed) if S.get("plate") and card is None else inks_for(placed, 60, cy0 - hgt, lambda: img) if S.get("auto_ink", True) else None)
                    break
        # ---- hook (frame 0, fully visible on frame 0)
        if t < hook_end + 0.2 or S.get("hook_persist"):
            al = 1.0 if t < hook_end or S.get("hook_persist") else 1 - (t - hook_end) / 0.2
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            if not BOX and S.get("topgrad"): ov.alpha_composite(topgrad)   # RULE 44: no dark smoke over the picture unless a scene asks for it
            draw_tokens(ov, hook_placed, 70, S.get("hook_y", 300), set(range(len(htoks))), ages=None, stroke=4,
                        glow=14 if V2 else 0,  # hook_y: move the hook off a big close-up face (2026-11-26)
                        inks=plate_inks(hook_placed) if S.get("plate") else inks_for(hook_placed, 70, S.get("hook_y", 300), lambda: Image.alpha_composite(img, ov)) if S.get("auto_ink", True) else None)
            if V2 and t < 0.27:   # fly-in: hook lands from 112% in 8 frames (readable on frame 0)
                sc = 1.12 - 0.12 * ease_out(t / 0.27); cyh = S.get("hook_y", 300) + hook_h / 2
                big = ov.resize((int(W * sc), int(H * sc)))
                ov = big.crop((int((W * sc - W) / 2), int(cyh * sc - cyh), int((W * sc - W) / 2) + W, int(cyh * sc - cyh) + H))
            if al < 1: ov.putalpha(ov.getchannel("A").point(lambda v: int(v * al)))
            img.alpha_composite(ov)
        # ---- name lower-third: only inside its own shot (M68, name_window)
        if name_win and name_win[0] <= t < name_win[1] and not card:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov); y0 = name_y
            nw = max(font("bold", 46).getlength(name[0]), font("med", 34).getlength(name[1]) if len(name) > 1 else 0)
            d.rounded_rectangle((58, y0 - 14, 96 + nw + 26, y0 + 92), 16, fill=(12, 13, 18, 205))   # 2026-12-17: white name vanished on skin / bright shirts
            d.rectangle((70, y0, 77, y0 + 74), fill=acc + (255,))
            d.text((96, y0 + 34), name[0], font=font("bold", 46), fill=(255, 255, 255, 255), anchor="ls")
            if len(name) > 1: d.text((96, y0 + 74), name[1], font=font("med", 34), fill=(225, 225, 225, 255), anchor="ls")
            na = min(1.0, (t - name_win[0]) / 0.12, (name_win[1] - t) / 0.12)
            if na < 1: ov.putalpha(ov.getchannel("A").point(lambda v: int(v * na)))
            img.alpha_composite(ov)
        # ---- stamps (RULE 30, 2026-12-17): {"t0","t1","text","x","y","color","rot","size"} = rubber-stamp pop ("OUT", "$0", "DEAL") on the beat
        for q in S.get("stamps", []):
            if q["t0"] <= t < q["t1"]:
                f = font("xbold", q.get("size", 120)); col = hexrgb(q.get("color", "#FF3B30")); w0 = int(f.getlength(q["text"])) + 90; h0 = int(f.size * 1.35)
                st_im = Image.new("RGBA", (w0, h0), (0, 0, 0, 0)); sd = ImageDraw.Draw(st_im)
                sd.rounded_rectangle((4, 4, w0 - 5, h0 - 5), 24, fill=(12, 12, 16, 205), outline=col + (255,), width=10)
                sd.text((w0 / 2, h0 / 2), q["text"], font=f, fill=col + (255,), anchor="mm")
                st_im = st_im.rotate(q.get("rot", 9), expand=True, resample=Image.BICUBIC); k = 1 + 0.9 * (1 - ease_out((t - q["t0"]) / 0.14))
                if k > 1.01: st_im = st_im.resize((int(st_im.width * k), int(st_im.height * k)))
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(st_im, (int(q["x"] - st_im.width / 2), int(q["y"] - st_im.height / 2))); img.alpha_composite(lay)
        # ---- context notes (RULE 26)
        for n in ctx:
            if n[0] <= t < n[1] and not card: draw_context(img, n, t, acc, S.get("label", "CONTEXT"))
        # ---- end question
        if end_placed and t >= end_t and not card:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            if not BOX and S.get("topgrad"): ov.alpha_composite(topgrad)   # RULE 44: no dark smoke over the picture unless a scene asks for it
            ages = {i: int((t - end_t) * FPS) for i in range(len(etoks))}
            eink = plate_inks(end_placed) if S.get("plate") else inks_for(end_placed, 80, S.get("end_y", 360), lambda: Image.alpha_composite(img, ov)) if S.get("auto_ink", True) else None
            draw_tokens(ov, end_placed, 80, S.get("end_y", 360), set(range(len(etoks))), ages=ages, stroke=3, inks=eink)
            hcol = NAVY if eink and (eink.get("plate") or NAVY in eink.values()) else acc   # the handle follows the same ink
            ImageDraw.Draw(ov).text((W / 2, S.get("end_y", 360) + 20 + end_h + 70), "@mictalkclips", font=font("bold", 40),
                                    fill=hcol + (255,), anchor="ms")
            img.alpha_composite(ov)
        if logo_im is not None:
            lightbg = card is not None and card.get("style", "paper") != "ink" and (not V2 or t - card["t0"] >= 0.23)
            img.alpha_composite(logo_im[3] if lightbg else logo_im[0], (logo_im[1], logo_im[2]))
        if V2 and 1 <= fi <= 3:  # white flash on frames 1-3 (frame 0 stays clean for the cover)
            img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(85 * (4 - fi) / 3))))
        out = np.asarray(img.convert("RGB")).astype(np.int16) + grains[fi % len(grains)]
        out = np.clip(out, 0, 255).astype(np.uint8)
        if times:
            Image.fromarray(out).save(f"{a.out}_{t:05.2f}.png")
        else:
            enc.stdin.write(out.tobytes())
        fi += 1
    dec.stdout.close(); dec.wait()
    if times: print("preview frames written"); return
    if enc: enc.stdin.close(); enc.wait()

    # ---- audio (all generated, copyright-free)
    if any(not os.path.exists(os.path.join(a.assets, f)) for f in
           ("whoosh.wav", "pad.wav", "impact.wav", "energy.wav", "swish.wav", "hit.wav", "pop.wav", "riser.wav")):
        subprocess.run(["python3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx.py"), a.assets], check=True)
    mixed = os.path.join(tmp, "mix.mp4")
    # 2026-12-17 (M117): the Dragons' Den pitch is recorded quiet and uneven; a fixed bed (-15 dB) + SFX set from the PEAK sat 7 dB ABOVE the voice
    # in 4 of 10 windows (first line not understood by whisper on the final mix). Now: the voice is levelled first (dynaudnorm), SFX and bed
    # are set from the levelled voice: bed mean = voice mean - "bed_under" (default 13 dB, before ducking).
    voice = os.path.join(tmp, "voice.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.aroll, "-vn", "-af", "highpass=f=70,dynaudnorm=f=200:g=5:p=0.75:m=12:s=6,acompressor=threshold=-22dB:ratio=3:attack=5:release=150:makeup=4dB,alimiter=limit=0.8:level=0" if S.get("level_voice", True) else "anull",
                    "-ac", "2", "-ar", "44100", voice], check=True)
    if S.get("original_audio"):
        # 2026-12-03: campaigns that say "original audio only, no music" (Jo Koy / Eclipse) -> no bed, no SFX.
        inputs = ["-i", a.aroll]
        fl = ["[1:a]aformat=channel_layouts=stereo,aresample=44100[a]"]
        print("original_audio: no music, no SFX")
    elif V2:
        # owner 2026-11-26/12-03: whoosh + hit on frame 0, energetic bed from 0 s, suspense (bed drops + riser) before
        # the reveal, punchy swish+hit ON every card cut, pops on special words, soft swish on each zoom snap.
        ev = [("hit.wav", 0.0, -7), ("swish.wav", 0.0, -9)]
        for c in cards:
            ev += [("swish.wav", c["t0"] - 0.26, -5), ("hit.wav", c["t0"], -8)]
        ev += [("swish.wav", t1 - 0.24, -10) for t1 in card_exits]
        busy = [e[1] for e in ev]; last_pop = -9
        for ts in spec_times:
            if ts - last_pop > 0.6 and all(abs(ts - b) > 0.3 for b in busy): ev.append(("pop.wav", ts, -15)); last_pop = ts
        for st in chunk_starts[1:]:
            if all(abs(st - e[1]) > 0.35 for e in ev): ev.append(("swish.wav", st - 0.22, -20))
        reveal = S.get("suspense_t", cards[0]["t0"] if cards else None)
        mute = ""
        if reveal and reveal > 1.6:
            ev.append(("riser.wav", reveal - 1.1, -11)); mute = f",volume='if(between(t,{reveal - 1.1:.2f},{reveal:.2f}),0.07,1)':eval=frame"
        ev = [(os.path.join(a.assets, f), max(t0, 0.0), db) for f, t0, db in ev if t0 < dur - 0.1]
        if S.get("sfx", "pack") == "pack":
            S["_talk0"] = bool(words) and words[0]["s"] < 0.6
            ev, mute = pack_events(voice, dur, cards, card_exits, spec_times, reveal, S)
        mus = music_path(a.assets, S.get("music", "energy_pro.mp3")); vm, mm = _peak_db(voice)[1], _peak_db(mus, 30)[1]
        # RULE 35: with word timings the bed sits at voice-mean - swell_db in pauses and is ducked by volume automation
        # to voice-mean - duck_db under speech (exact, not a guessing compressor). Without words: old sidechain path.
        auto_duck = S.get("auto_duck", True) and bool(words)
        gaps, segs, gexpr = duck_plan(words, dur, S) if auto_duck else ([], [], "1")
        bed_db = S["music_db"] if "music_db" in S and not S.get("level_voice", True) else \
            vm - (S.get("swell_db", 12.0) if auto_duck else S.get("bed_under", 13)) - mm
        if S.get("bed") is False:
            # 2026-12-22: campaigns that forbid unrelated music (Jordan Welch) still get SFX + room tone, but NO music bed.
            bed_db = -120.0
        print(f"levels: voice mean {vm:.1f} dB, bed gain {bed_db:.1f} dB, auto-duck {auto_duck} ({len(gaps)} swells)")
        inputs = ["-i", voice, "-stream_loop", "-1", "-i", mus]
        for f, _, _ in ev: inputs += ["-i", f]
        # RULE 29 (owner ref 17 Dec 2026): BGM ARC - energetic bed from the start to the middle, then cross-fade to a
        # CALM bed (pad.wav) from the middle to the end. Turn off with scenes "bgm_arc": false; move with "calm_at" (s).
        arc = S.get("bgm_arc", True) and dur > 8 and os.path.exists(music_path(a.assets, S.get("calm_music", "calm_pro.mp3")))
        mid = float(S.get("calm_at", dur * 0.5)); xf = 0.8
        if arc:
            inputs += ["-stream_loop", "-1", "-i", music_path(a.assets, S.get("calm_music", "calm_pro.mp3"))]
            ci = 3 + len(ev); cms = int((mid - xf / 2) * 1000)
            bed = (f"[2:a]atrim=0:{mid + xf / 2:.2f},aformat=channel_layouts=stereo,aresample=44100,"
                   f"afade=t=out:st={mid - xf / 2:.2f}:d={xf}[en];"
                   f"[{ci}:a]atrim=0:{dur - mid + xf / 2:.2f},aformat=channel_layouts=stereo,aresample=44100,"
                   f"volume={S.get('calm_db_boost', 0)}dB,afade=t=in:d={xf},adelay={cms}|{cms}[ca];"
                   f"[en][ca]amix=inputs=2:normalize=0:duration=longest,atrim=0:{dur}")
        else:
            bed = f"[2:a]atrim=0:{dur},aformat=channel_layouts=stereo,aresample=44100"
        # room tone (skill layer 4): soft pink noise ~voice-mean - 40 dB so cuts never fall into dead digital silence
        room = os.path.join(tmp, "room.wav"); ri = 3 + len(ev) + (1 if arc else 0)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anoisesrc=color=pink:amplitude=0.5:sample_rate=44100:duration={dur:.2f}",
                        "-af", "highpass=f=90,lowpass=f=1200", "-ac", "2", room], check=True)
        room_db = vm - S.get("room_under", 40) - _peak_db(room)[1]
        inputs += ["-i", room]
        fl = ["[1:a]aformat=channel_layouts=stereo,aresample=44100" + ("[v]" if auto_duck else ",asplit=2[v][vsc]"),
              f"{bed},volume={bed_db:.1f}dB{mute},"
              + (f"volume='{gexpr}':eval=frame," if auto_duck else "")
              + f"afade=t=in:d=0.5,afade=t=out:st={max(dur - 1.2, 0)}:d=1.2[m0]",
              "[m0][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=10:release=280[m]" if not auto_duck else "[m0]anull[m]",
              f"[{ri}:a]volume={room_db:.1f}dB,afade=t=in:d=0.3,afade=t=out:st={max(dur - 0.8, 0)}:d=0.8[rt]"]
        mix = "[v][m][rt]"
        for k, (f, t0, db) in enumerate(ev):
            ms = int(t0 * 1000); fl.append(f"[{k + 3}:a]aformat=channel_layouts=stereo,aresample=44100,volume={db:.1f}dB,"
                                           + ("atrim=0:1.15,afade=t=out:st=0.75:d=0.4," if "explosions" in f else "")
                                           + f"afade=t=in:d=0.04,adelay={ms}|{ms}[e{k}]")
            mix += f"[e{k}]"
        fl.append(f"{mix}amix=inputs={len(ev) + 3}:normalize=0:duration=first[a]")
        print("sound events:", len(ev), "reveal", reveal)
        write_cues(a.out + ".cues.txt", dur, cards, card_exits, S.get("cuts", []), spec_times, ev, segs, gaps,
                   reveal, mid, arc, S)
    else:
        hits = [max(c["t0"] - 0.18, 0) for c in cards] + [hook_end - 0.1]
        inputs = ["-i", a.aroll, "-stream_loop", "-1", "-i", os.path.join(a.assets, "pad.wav")]
        for k in hits: inputs += ["-i", os.path.join(a.assets, "whoosh.wav")]
        # (explicit index map: 0 = rendered video, 1 = aroll audio, 2 = pad, 3.. = whooshes)
        fl = [f"[1:a]aformat=channel_layouts=stereo,aresample=44100[v]",
              f"[2:a]atrim=0:{dur},volume={S.get('music_db', -27)}dB,afade=t=out:st={max(dur - 1.2, 0)}:d=1.2[m]"]
        mix = "[v][m]"
        for k, h0 in enumerate(hits):
            fl.append(f"[{k + 3}:a]volume=-9dB,adelay={int(h0 * 1000)}|{int(h0 * 1000)}[w{k}]"); mix += f"[w{k}]"
        fl.append(f"{mix}amix=inputs={len(hits) + 2}:normalize=0:duration=first[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid] + inputs + ["-filter_complex", ";".join(fl), "-map", "0:v",
                    "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur}", mixed], check=True, stderr=None)
    subprocess.run(["python3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "loudfix.py"), mixed, a.out], check=True)
    if GR is not None and gr_samples:
        rep = _grade.check_frames(gr_samples, S.get("look", "podcast"), src_samples)
        # 2026-12-17: a gfx card that shows a sourced fact of ours (card "fact": {"text", "src"}, >= 2 s) is also added context
        rep["context"] = [{k: n[k] for k in ("t0", "t1", "text", "src")} for n in S.get("context", [])] + \
                         [{"t0": c["t0"], "t1": c["t1"], **f} for c in cards for f in ([c["fact"]] if isinstance(c.get("fact"), dict) else c.get("fact", [])) if c["t1"] - c["t0"] >= 2.0]   # precheck originality gate (M114)
        json.dump(rep, open(a.out + ".grade.json", "w"), indent=1)
        _grade.embed(a.out, rep)
        print("grade scopes:", "PASS" if rep["pass"] else "FAIL", {k: v for k, v in rep.items() if k != "checks"})
    if a.remix:
        import grade as _g; rep = _g.read_report(a.remix)
        if rep: json.dump(rep, open(a.out + ".grade.json", "w"), indent=1); _g.embed(a.out, rep)
    print("rendered", a.out)


if __name__ == "__main__":
    main()
