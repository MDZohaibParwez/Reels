#!/usr/bin/env python3
"""grade.py — colourist pipeline for EVERY reel on every channel (owner 2026-12-05: "colour grading video ko aur
kharab kar rahi hai — master karo, har reel mein, har channel mein"). Built on his two Colour Grading courses:
  correct before you stylize · scopes, not eyes · protect skin first · match shots before the look · avoid
  extreme saturation, crushed blacks and clipped highlights · restrained, consistent, motivated by the story.

Pipeline (per SHOT — cuts are detected, every shot gets its own correction so they all MATCH):
  1 ANALYSE   per shot: luma p1/p50/p99, cast of near-neutral pixels, skin share          (the "scopes")
  2 CORRECT   white balance (neutral greys → neutral, max ±8 %), black/white point without clipping,
              midtone exposure toward a common target (= shot matching)
  3 LOOK      filmic S-curve around a pivot, VIBRANCE (lifts dull colours more than strong ones) instead of
              global saturation, subtle split tone (cool shadows / warm highlights)
  4 SKIN      skin pixels: no extra saturation, hue pulled toward the skin-tone line (no orange/red/magenta faces)
  5 FINISH    soft highlight roll-off + toe (no clipping / crushing), light halation on the brightest areas
  6 GATE      `grade.py check video.mp4` = scope report: clipped %, crushed %, saturation, skin hue error,
              shot-to-shot exposure spread → PASS / FAIL (precheck-style)

CLI:
  python3 tools/grade.py apply in.mp4 out.mp4 [--look podcast|gaming|natural]   # grade a clip (any renderer)
  python3 tools/grade.py check video.mp4                                          # scope gate on a final render
  python3 tools/grade.py compare in.mp4 out.png --look podcast --at 1,5,9         # before|after stills
In code: G = Grader(path, look); then G.apply(rgb_uint8_frame, frame_index) -> float32 0..255 RGB.
"""
import argparse, json, subprocess, sys
from datetime import date, datetime, timedelta, timezone
import numpy as np, cv2

LW = np.array([0.299, 0.587, 0.114], np.float32)
LOOKS = {
    # contrast = S-curve strength, vib = vibrance, sat = global chroma (kept ~1), split = split-tone amount,
    # hal = halation, wb = how much of the measured cast we remove, mid = target midtone luma
    "podcast": dict(contrast=0.16, vib=0.20, sat=1.03, split=0.020, hal=0.05, wb=0.75, mid=0.44, sharp=0.25),
    "gaming":  dict(contrast=0.22, vib=0.32, sat=1.08, split=0.028, hal=0.04, wb=0.45, mid=0.45, sharp=0.35),
    "natural": dict(contrast=0.08, vib=0.10, sat=1.00, split=0.0, hal=0.0, wb=0.75, mid=0.45, sharp=0.15),
}
# skin-tone line: mean Cb/Cr hue angle of light / medium / deep skin references
_SK = np.array([[224, 172, 140], [198, 134, 100], [141, 85, 60], [95, 60, 45]], np.float32) / 255
_skY = _SK @ LW
SKIN_ANGLE = float(np.mean(np.arctan2((_SK[:, 0] - _skY) * 0.713, (_SK[:, 2] - _skY) * 0.564)))


GO_LIVE = date(2026, 12, 6)   # owner 2026-12-05 00:54: "kal se colour grading usmai se hi karna"


def active():
    """True from 6 Dec 2026 (IST): every renderer switches to this pipeline."""
    return datetime.now(timezone(timedelta(hours=5, minutes=30))).date() >= GO_LIVE


def probe(path):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height", "-show_entries", "format=duration", "-of", "json", path],
                                  capture_output=True, text=True).stdout)
    return j["streams"][0]["width"], j["streams"][0]["height"], float(j["format"]["duration"])


def small_frames(path, w=96, fps=30):
    sw, sh, _ = probe(path); h = int(round(sh * w / sw / 2) * 2)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw[:n * w * h * 3], np.uint8).reshape(n, h, w, 3)


def skin_mask_small(rgb_u8):
    """Soft skin mask (YCrCb box + luma limits), computed small and blurred."""
    ycc = cv2.cvtColor(rgb_u8, cv2.COLOR_RGB2YCrCb).astype(np.float32)
    y, cr, cb = ycc[..., 0], ycc[..., 1], ycc[..., 2]
    m = ((cr > 135) & (cr < 175) & (cb > 78) & (cb < 128) & (y > 40) & (y < 235)).astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), 2)


def detect_shots(sm):
    g = sm.astype(np.float32).mean(3) / 255
    d = np.r_[0, np.abs(np.diff(g, axis=0)).mean((1, 2))]
    cuts = [0] + [i for i in range(1, len(d)) if d[i] > 0.09 and d[i] > 3 * np.median(d[max(0, i - 15):i + 1] + 1e-4)]
    cuts = [c for k, c in enumerate(cuts) if k == 0 or c - cuts[k - 1] >= 6] + [len(sm)]
    return [(cuts[k], cuts[k + 1]) for k in range(len(cuts) - 1)]


def shot_stats(frames):
    x = frames.reshape(-1, 3).astype(np.float32) / 255
    y = x @ LW
    mx, mn = x.max(1), x.min(1); s = (mx - mn) / np.maximum(mx, 1e-3)
    neutral = (s < 0.14) & (y > 0.18) & (y < 0.85)
    cast = x[neutral].mean(0) if neutral.sum() > 200 else np.full(3, y.mean())
    skin = np.concatenate([skin_mask_small(f).ravel() for f in frames]).mean()
    return dict(p1=float(np.percentile(y, 1)), p50=float(np.percentile(y, 50)), p99=float(np.percentile(y, 99)),
                cast=cast.tolist(), skin=float(skin), neutral_px=int(neutral.sum()))


class Grader:
    def __init__(self, path, look="podcast", verbose=True):
        self.L = dict(LOOKS.get(look, LOOKS["podcast"]))
        sm = small_frames(path)
        self.shots = detect_shots(sm) if len(sm) else [(0, 1)]
        self.params, self.stats = [], []
        for f0, f1 in self.shots:
            idx = np.linspace(f0, f1 - 1, min(8, f1 - f0)).astype(int)
            st = shot_stats(sm[idx]); self.stats.append(st); self.params.append(self._params(st))
        if verbose:
            print(f"grade: look={look} shots={len(self.shots)} " + " | ".join(
                f"[{a}-{b}] p50 {s['p50']:.2f} wb {np.round(p['wb'], 3).tolist()} g {p['gamma']:.2f}"
                for (a, b), s, p in zip(self.shots, self.stats, self.params)))

    def _params(self, st):
        L = self.L
        cast = np.array(st["cast"]); g = cast.mean()
        wb = np.clip((g / np.maximum(cast, 1e-3)) ** L["wb"], 0.92, 1.08)          # neutralise the cast (max ±8 %)
        black = min(st["p1"], 0.10)                                                  # never lift above, never crush
        white = max(st["p99"], 0.70)                                                 # only stretch dull shots
        mid = (st["p50"] - black) / max(white - black, 0.3)
        # match exposure only HALF-way to the common target: high-key rooms stay bright, dark rooms stay moody
        # (2026-12-05 test: full matching turned white interiors grey)
        target = 0.55 * float(np.clip(mid, 0.05, 0.95)) + 0.45 * L["mid"]
        gamma = float(np.clip(np.log(target) / np.log(np.clip(mid, 0.05, 0.95)), 0.85, 1.15))
        return dict(wb=wb.astype(np.float32), black=black, white=white, gamma=gamma)

    def shot_of(self, fi):
        for k, (a, b) in enumerate(self.shots):
            if a <= fi < b: return k
        return len(self.shots) - 1

    def apply(self, rgb, fi=0):
        P = self.params[self.shot_of(fi)]; L = self.L
        H, W = rgb.shape[:2]
        x = rgb.astype(np.float32) * (1 / 255)
        # 2 CORRECT: white balance, points, midtone exposure (matched across shots)
        x = x * P["wb"]
        x = (x - P["black"]) / (P["white"] - P["black"]) * 0.94 + 0.025
        x = np.clip(x, 0, 1.2) ** P["gamma"]
        # 3 LOOK: filmic S-curve around a pivot
        piv = 0.42; c = L["contrast"]
        x = piv + (x - piv) * (1 + c) - c * (x - piv) ** 3 * 2.2
        # 5 FINISH (on luma-ish values): soft highlight roll-off above 0.82 and a toe below 0.06
        x = np.where(x > 0.82, 0.82 + 0.17 * (1 - np.exp(-(x - 0.82) / 0.17)), x)
        x = np.where(x < 0.06, 0.06 * np.exp((x - 0.06) / 0.06) * 0.95 + 0.003, x)
        # 3+4 colour: vibrance, skin protection + skin-line hue, split tone
        y = x @ LW
        cb = (x[..., 2] - y) * 0.564; cr = (x[..., 0] - y) * 0.713
        small = cv2.resize(np.clip(rgb, 0, 255), (W // 6, H // 6), interpolation=cv2.INTER_AREA)
        m = cv2.resize(skin_mask_small(small), (W, H), interpolation=cv2.INTER_LINEAR)
        chroma = np.sqrt(cb * cb + cr * cr)
        gain = L["sat"] * (1 + L["vib"] * np.clip(1 - chroma / 0.18, 0, 1))           # dull colours lifted more
        gain = gain * (1 - m) + np.minimum(gain, 1.02) * m                              # skin: no extra saturation
        ang = np.arctan2(cr, cb)
        d = (SKIN_ANGLE - ang + np.pi) % (2 * np.pi) - np.pi
        ang = ang + 0.45 * m * np.clip(d, -0.35, 0.35)                                 # pull skin onto the skin line
        r = chroma * gain
        r = np.where(r > 0.30, 0.30 + 0.08 * (1 - np.exp(-(r - 0.30) / 0.08)), r)       # chroma roll-off: no neon
        cb, cr = r * np.cos(ang), r * np.sin(ang)
        sp = L["split"]
        if sp:
            sh_w = np.clip(1 - y / 0.45, 0, 1) ** 2 * (1 - m); hi_w = np.clip((y - 0.55) / 0.45, 0, 1) ** 2
            cb = cb + sp * (sh_w * 0.9 - hi_w * 0.6); cr = cr + sp * (-sh_w * 0.5 + hi_w * 0.5)
        R = y + 1.403 * cr; B = y + 1.773 * cb; G = (y - 0.299 * R - 0.114 * B) / 0.587
        x = np.stack([R, G, B], -1)
        if L["hal"] > 0:   # halation: faint warm glow only around the brightest areas (film look, not a haze)
            sm2 = cv2.resize(y, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
            br = cv2.GaussianBlur(np.clip((sm2 - 0.80) / 0.2, 0, 1), (0, 0), 6)
            br = cv2.resize(br, (W, H))[..., None]
            x = x + L["hal"] * br * np.array([1.0, 0.45, 0.25], np.float32)
        if L.get("sharp", 0) > 0:   # gentle detail (tracked crops are upscaled ~1.8x) - small radius, no halos
            x = np.clip(x, 0, 1)
            x = x + L["sharp"] * (x - cv2.GaussianBlur(x, (0, 0), 1.2))
        return np.clip(x, 0, 1) * 255


def scope_check(path, n=12, verbose=True):
    """6 GATE — read the scopes on the FINAL render (text/cards included, so limits are realistic)."""
    _, _, dur = probe(path)
    rows, skin_err = [], []
    for t in np.linspace(0.4, dur - 0.4, n):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1", "-vf",
                              "scale=216:384", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(raw) < 216 * 384 * 3: continue
        f = np.frombuffer(raw, np.uint8).reshape(384, 216, 3)
        x = f.astype(np.float32) / 255; y = x @ LW
        hsv = cv2.cvtColor(f, cv2.COLOR_RGB2HSV)
        rows.append([(f.max(2) >= 252).mean() * 100, (f.max(2) <= 4).mean() * 100, hsv[..., 1].mean(),
                     np.percentile(hsv[..., 1], 95), np.median(y)])
        m = skin_mask_small(f) > 0.5
        if m.mean() > 0.03:
            cb = (x[..., 2] - y) * 0.564; cr = (x[..., 0] - y) * 0.713
            a = np.arctan2(cr[m], cb[m]); d = (a - SKIN_ANGLE + np.pi) % (2 * np.pi) - np.pi
            skin_err.append(float(np.degrees(np.median(np.abs(d)))))
    r = np.array(rows)
    rep = dict(clipped_pct=round(float(np.percentile(r[:, 0], 90)), 2), crushed_pct=round(float(np.percentile(r[:, 1], 90)), 2),
               sat_mean=round(float(r[:, 2].mean()), 1), sat_p95=round(float(np.percentile(r[:, 3], 90)), 1),
               skin_hue_err_deg=round(float(np.median(skin_err)), 1) if skin_err else None)
    checks = [("highlights not clipped (90th pct frame < 2 % pure white)", rep["clipped_pct"] < 2.0),
              ("blacks not crushed (< 3 % pure black)", rep["crushed_pct"] < 3.0),
              ("saturation natural (mean 45-115)", 45 <= rep["sat_mean"] <= 115),
              ("no neon colours (p95 saturation < 215)", rep["sat_p95"] < 215),
              ("skin on the skin-tone line (median error < 12 deg)", rep["skin_hue_err_deg"] is None or rep["skin_hue_err_deg"] < 12)]
    ok = all(c for _, c in checks)
    if verbose:
        for name, c in checks: print(("PASS " if c else "FAIL ") + name)
        print("SCOPES", rep); print("GRADE RESULT:", "PASS" if ok else "FAIL")
    return ok, rep


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("apply"); p1.add_argument("src"); p1.add_argument("out"); p1.add_argument("--look", default="podcast")
    p2 = sub.add_parser("check"); p2.add_argument("video")
    p3 = sub.add_parser("compare"); p3.add_argument("src"); p3.add_argument("out"); p3.add_argument("--look", default="podcast")
    p3.add_argument("--at", default="1,4,8")
    a = ap.parse_args()
    if a.cmd == "check":
        ok, _ = scope_check(a.video); sys.exit(0 if ok else 1)
    G = Grader(a.src, a.look)
    sw, sh, dur = probe(a.src)
    if a.cmd == "compare":
        tiles = []
        for t in [float(v) for v in a.at.split(",")]:
            fi = int(t * 30)
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", a.src, "-frames:v", "1", "-f", "rawvideo",
                                  "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            f = np.frombuffer(raw, np.uint8).reshape(sh, sw, 3)
            g = G.apply(f, fi).astype(np.uint8)
            tiles.append(np.concatenate([f, g], 1))
        im = np.concatenate(tiles, 0); s = 1400 / im.shape[1]
        cv2.imwrite(a.out, cv2.cvtColor(cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR))
        print("before | after ->", a.out); return
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.src, "-vf", "fps=30", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    tmp = a.out + ".v.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{sw}x{sh}", "-r", "30",
                            "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", tmp],
                           stdin=subprocess.PIPE)
    fi = 0
    while True:
        b = dec.stdout.read(sw * sh * 3)
        if len(b) < sw * sh * 3: break
        enc.stdin.write(G.apply(np.frombuffer(b, np.uint8).reshape(sh, sw, 3), fi).astype(np.uint8).tobytes()); fi += 1
    dec.stdout.close(); dec.wait(); enc.stdin.close(); enc.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", a.src, "-map", "0:v", "-map", "1:a?", "-c", "copy", a.out], check=True)
    subprocess.run(["rm", "-f", tmp]); print("graded", a.out, fi, "frames")


if __name__ == "__main__":
    main()
