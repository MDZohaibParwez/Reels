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
  python3 tools/grade.py check graded.mp4                                         # scope gate on graded footage
  (renderers write <reel>.mp4.grade.json with the scopes of the graded a-roll; precheck reads it)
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
    "gaming":  dict(contrast=0.22, vib=0.24, sat=1.05, split=0.028, hal=0.04, wb=0.45, mid=0.45, sharp=0.35),
    "natural": dict(contrast=0.08, vib=0.10, sat=1.00, split=0.0, hal=0.0, wb=0.75, mid=0.45, sharp=0.15),
    # 2026-12-11 (M82): warm/coloured stage light on deep skin (WellWithAll NAACP panel) - the SOURCE already sits ~14 deg off
    # the skin line and the default 0.45 pull left it at 15-17 deg (gate FAIL). Same as natural + a stronger skin-line pull.
    "stage": dict(contrast=0.08, vib=0.10, sat=1.00, split=0.0, hal=0.0, wb=0.75, mid=0.45, sharp=0.15, skin_pull=1.0),
}
# skin-tone line: mean Cb/Cr hue angle of light / medium / deep skin references
_SK = np.array([[224, 172, 140], [198, 134, 100], [141, 85, 60], [95, 60, 45]], np.float32) / 255
_skY = _SK @ LW
SKIN_ANGLE = float(np.mean(np.arctan2((_SK[:, 0] - _skY) * 0.713, (_SK[:, 2] - _skY) * 0.564)))


IST = timezone(timedelta(hours=5, minutes=30))
GO_LIVE = datetime(2026, 12, 5, 6, 0, tzinfo=IST)   # owner 2026-12-05 00:54: "kal se colour grading usmai se hi karna"
# (the 02:45 batch that night keeps the old grade; everything from 5 Dec 06:00 IST uses this pipeline)


def active():
    """True from 5 Dec 2026 06:00 IST: every renderer switches to this pipeline."""
    return datetime.now(IST) >= GO_LIVE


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
        # 2026-12-05 (LESSONS M56): the podcast look FAILED its own gate on grey factory footage (orange vests +
        # vibrance + S-curve = colour boost p95 1.31x > 1.25x; boxabl_scooter_lego). The grader now calibrates
        # itself: measure the boost vs source on sampled frames and tone the LOOK down (vibrance, sat, split, then
        # contrast) until it sits under 96 % of the look's gate limits. Never turns grading off.
        self.calibration = []
        if len(sm):
            lim = LIM.get(look, LIM["podcast"])
            sidx = np.linspace(0, len(sm) - 1, min(24, len(sm))).astype(int)
            src = [cv2.resize(sm[i], (216, 384), interpolation=cv2.INTER_CUBIC) for i in sidx]
            sm_, sp_ = _chroma_stats(src)
            # 2026-12-17 (M115): JRE neon sign (source chroma 0.11) was pulled to 0.76x of its own colour by the absolute cap -> grey skin,
            # pale neon. The cap exists to stop US adding colour: a source that is already above it may keep its own colour (<= 1.0x).
            cap = max(0.85 * lim[0], 0.97 * sm_)
            for it in range(14):
                out = [self.apply(f, int(i)).astype(np.uint8) for f, i in zip(src, sidx)]
                gm, gp = _chroma_stats(out)
                bm, bp = gm / max(sm_, 1e-3), gp / max(sp_, 1e-3)
                self.calibration.append((round(bm, 3), round(bp, 3)))
                if bm <= 0.96 * lim[2] and bp <= 0.96 * lim[3] and gm <= cap: break
                L = self.L
                L["vib"] *= 0.6; L["split"] *= 0.6; L["sat"] = 1 + (L["sat"] - 1) * 0.5; L["contrast"] *= 0.85
                # 2026-12-08 (LESSONS M62): an already-saturated source (Shark Tank set, chroma 0.083) failed the ABSOLUTE
                # chroma cap (0.099 > 0.085) with only a 1.2x boost. Calibrate that too: pull saturation under the cap.
                # 2026-12-08 (M62): near-black studio sources (chroma ~0.02) kept a 1.37x boost after 8 rounds -> after 6
                # rounds also pull saturation itself below 1 until the boost fits.
                if it >= 5 and (bm > 0.96 * lim[2] or bp > 0.96 * lim[3]):
                    L["sat"] = min(L["sat"], 1.0) * 0.94
                # 2026-12-12 (LESSONS M90): Barbara's red jacket - calibration sampled 0.90x cap and stopped, the final
                # 16-frame gate measured 0.089 > 0.085 (and 0.082 > 0.075 natural). Sampling differs -> keep a 15 % margin.
                if gm > cap:
                    L["sat"] = min(L["sat"], 1.0) * max(0.70, 0.96 * cap / gm)
        if verbose:
            print(f"grade: look={look} shots={len(self.shots)} " + " | ".join(
                f"[{a}-{b}] p50 {s['p50']:.2f} wb {np.round(p['wb'], 3).tolist()} g {p['gamma']:.2f}"
                for (a, b), s, p in zip(self.shots, self.stats, self.params)) + f" | calib {self.calibration}")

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
        ang = ang + L.get("skin_pull", 0.45) * m * np.clip(d, -0.35, 0.35)                               # pull skin onto the skin line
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


# (chroma mean max, chroma p95 max without source, boost-vs-source mean max, boost p95 max)
LIM = {"podcast": (0.085, 0.33, 1.35, 1.25), "natural": (0.075, 0.30, 1.20, 1.15), "stage": (0.075, 0.30, 1.20, 1.15), "gaming": (0.11, 0.36, 1.60, 1.30)}


def _chroma_stats(fs):
    m, p = [], []
    for f in fs:
        f = cv2.resize(f, (216, 384), interpolation=cv2.INTER_AREA) if f.shape[:2] != (384, 216) else f
        x = f.astype(np.float32) / 255; y = x @ LW
        ch = np.sqrt(((x[..., 2] - y) * 0.564) ** 2 + ((x[..., 0] - y) * 0.713) ** 2)
        m.append(ch.mean()); p.append(np.percentile(ch, 95))
    return float(np.mean(m)), float(np.mean(p))


def check_frames(frames, look="podcast", src_frames=None):
    """6 GATE on GRADED FOOTAGE (before captions/cards - text is pure white / accent on purpose and must not count).
    frames: list of uint8 RGB arrays (any size)."""
    rows, skin_err = [], []
    for f in frames:
        f = cv2.resize(f, (216, 384), interpolation=cv2.INTER_AREA) if f.shape[:2] != (384, 216) else f
        x = f.astype(np.float32) / 255; y = x @ LW
        # vectorscope chroma (not HSV S, which calls every dark pixel "saturated")
        ch = np.sqrt(((x[..., 2] - y) * 0.564) ** 2 + ((x[..., 0] - y) * 0.713) ** 2)
        rows.append([(f.max(2) >= 252).mean() * 100, (f.max(2) <= 4).mean() * 100, ch.mean(), np.percentile(ch, 95)])
        m = skin_mask_small(f) > 0.5
        if m.mean() > 0.03:
            cb = (x[..., 2] - y) * 0.564; cr = (x[..., 0] - y) * 0.713
            a = np.arctan2(cr[m], cb[m]); d = (a - SKIN_ANGLE + np.pi) % (2 * np.pi) - np.pi
            skin_err.append(float(np.degrees(np.median(np.abs(d)))))
    r = np.array(rows)
    rep = dict(frames=len(rows), clipped_pct=round(float(np.percentile(r[:, 0], 90)), 2),
               crushed_pct=round(float(np.percentile(r[:, 1], 90)), 2), sat_mean=round(float(r[:, 2].mean()), 3),
               sat_p95=round(float(np.percentile(r[:, 3], 90)), 3), look=look,
               skin_hue_err_deg=round(float(np.median(skin_err)), 1) if skin_err else None)
    rep["checks"] = {
        "highlights not clipped (< 2 % pure white)": rep["clipped_pct"] < 2.0,
        "blacks not crushed (< 3 % pure black)": rep["crushed_pct"] < 3.0,
        # absolute ceiling (real colourful objects allowed): chroma mean / p95
        "not oversaturated (chroma mean <= %.3f)" % LIM[look][0]: rep["sat_mean"] <= LIM[look][0],
        "skin on the skin-tone line (< 12 deg)": rep["skin_hue_err_deg"] is None or rep["skin_hue_err_deg"] < 12}
    if src_frames:
        # the real "did WE overdo it" test: chroma boost vs the ungraded source (5 Dec: new grade 1.15x, old v2 ~1.6x+)
        sm, sp = _chroma_stats(src_frames); gm, gp = _chroma_stats(frames)
        rep["chroma_boost_mean"] = round(gm / max(sm, 1e-3), 2); rep["chroma_boost_p95"] = round(gp / max(sp, 1e-3), 2)
        k = "not oversaturated (chroma mean <= %.3f)" % LIM[look][0]     # M115: never above the source's own colour
        rep["checks"][k] = rep["sat_mean"] <= max(LIM[look][0], 1.03 * sm)
        rep["checks"]["colour boost vs source mean <= %.2fx" % LIM[look][2]] = rep["chroma_boost_mean"] <= LIM[look][2]
        rep["checks"]["colour boost vs source p95 <= %.2fx" % LIM[look][3]] = rep["chroma_boost_p95"] <= LIM[look][3]
    else:
        rep["checks"]["no neon colours (chroma p95 <= %.2f)" % LIM[look][1]] = rep["sat_p95"] <= LIM[look][1]
    rep["pass"] = all(rep["checks"].values())
    return rep


def video_frames(path, n=12):
    _, _, dur = probe(path); out = []
    for t in np.linspace(0.4, max(dur - 0.4, 0.5), n):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1", "-vf",
                              "scale=216:384", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(raw) == 216 * 384 * 3: out.append(np.frombuffer(raw, np.uint8).reshape(384, 216, 3))
    return out


def embed(path, rep):
    """Store the scope report INSIDE the mp4 (comment tag) so it survives copying the clip into clips/."""
    tmp = path + ".meta.mp4"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-map", "0", "-c", "copy", "-movflags", "+faststart",
                        "-metadata", "comment=GRADE " + json.dumps(rep, separators=(",", ":")), tmp])
    if r.returncode == 0: subprocess.run(["mv", tmp, path])


def read_report(path):
    import os
    if os.path.exists(path + ".grade.json"): return json.load(open(path + ".grade.json"))
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags=comment", "-of", "default=nw=1:nk=1", path],
                         capture_output=True, text=True).stdout.strip()
    return json.loads(out[6:]) if out.startswith("GRADE ") else None


def scope_check(path, n=12, verbose=True, look="podcast", src=None):
    """Scopes of a GRADED clip without overlays (e.g. render2's graded segment). Final reels: use the .grade.json."""
    rep = check_frames(video_frames(path, n), look, video_frames(src, n) if src else None)
    if verbose:
        for k, v in rep["checks"].items(): print(("PASS " if v else "FAIL ") + k)
        print("SCOPES", {k: v for k, v in rep.items() if k != "checks"}); print("GRADE RESULT:", "PASS" if rep["pass"] else "FAIL")
    return rep["pass"], rep


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("apply"); p1.add_argument("src"); p1.add_argument("out"); p1.add_argument("--look", default="podcast")
    p2 = sub.add_parser("check"); p2.add_argument("video"); p2.add_argument("--look", default="podcast")
    p3 = sub.add_parser("compare"); p3.add_argument("src"); p3.add_argument("out"); p3.add_argument("--look", default="podcast")
    p3.add_argument("--at", default="1,4,8")
    a = ap.parse_args()
    if a.cmd == "check":
        ok, _ = scope_check(a.video, look=a.look); sys.exit(0 if ok else 1)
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
