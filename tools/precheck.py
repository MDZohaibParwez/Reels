#!/usr/bin/env python3
"""Pre-post gate for a rendered reel (creator-audit-master, section 7).

python3 tools/precheck.py clips/<file>.mp4 [--caption "..."] [--queue queue.json]

Checks what a script can measure; prints PASS/FAIL per check and exits 1 if any FAIL.
Things it cannot judge (is the hook interesting? is frame 0 the best visual?) still need eyes on frames.
"""
import argparse, json, os, re, subprocess, sys


def probe(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration,size",
                          "-of", "json", f], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def lufs(f):
    err = subprocess.run(["ffmpeg", "-nostats", "-i", f, "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    return float(m[-1]) if m else None


def luma(f, t):
    err = subprocess.run(["ffmpeg", "-v", "info", "-ss", str(t), "-i", f, "-frames:v", "1", "-vf", "signalstats,metadata=print",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r"YAVG=([\d.]+)", err)
    return float(m.group(1)) if m else None


QWORDS = ("how", "what", "why", "who", "when", "where", "which", "is", "are", "do", "does", "can", "should")
LABEL = [r"^[A-Z][\w.']+( [A-Z][\w.']+)* on ",          # "Rick Caruso on BOXABL homes"
         r"\bis (more|not just|the future)\b", r"^this is\b", r"\bexplained\b", r"^the (story|truth) of\b"]


def hook_checks(hook):
    """RULE 1: <= 8 words, one [keyword], curiosity/stakes line - not a question or a topic label."""
    plain = re.sub(r"[\[\]]", "", hook).strip()
    words = plain.split()
    first = words[0].lower().strip("\"'") if words else ""
    yield "hook <= 8 words", 1 <= len(words) <= 8, f"{len(words)}: {plain!r}"
    yield "hook has one [keyword]", len(re.findall(r"\[[^\]]+\]", hook)) == 1, hook
    yield "hook is not a question/topic opener (How/What/Why...)", first not in QWORDS and "?" not in plain, plain
    bad = [x for x in LABEL if re.search(x, plain, flags=re.I if not x.startswith("^[A-Z]") else 0)]
    yield "hook is not a topic label", not bad, (bad[0] if bad else "")


FACE_MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "face_detection_yunet_2023mar.onnx")


def _frames(f, t0, t1, fps, w, h, fmt):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", f, "-vf",
                          f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", fmt, "-"], capture_output=True).stdout
    import numpy as np
    ch = 3 if fmt == "bgr24" else 1
    n = len(raw) // (w * h * ch)
    return np.frombuffer(raw[:n * w * h * ch], np.uint8).reshape(n, h, w, ch) if n else np.zeros((0, h, w, ch), np.uint8)


def opening_stats(f, t1=1.0):
    """Biggest face (fraction of frame width, YuNet) and footage motion (mean abs frame diff below the hook band)
    in the first t1 seconds. Works on a finished reel or a raw 9:16 a-roll."""
    import cv2
    try: cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
    except Exception: pass
    det = cv2.FaceDetectorYN.create(FACE_MODEL, "", (540, 960), 0.6)
    face = 0.0
    for im in _frames(f, 0, t1 + 0.01, 4, 540, 960, "bgr24"):
        _, fs = det.detect(im)
        if fs is not None:
            face = max(face, max(float(x[2]) for x in fs) / 540)
    g = _frames(f, 0, t1, 10, 108, 192, "gray")[:, 65:, :, 0].astype(float)   # skip top ~650 px (hook text)
    motion = float(abs(g[1:] - g[:-1]).mean()) if len(g) > 1 else 0.0
    return round(face, 2), round(motion, 1)


def early_motion(f, t1=3.0):
    """Mean abs frame diff (10 fps, 108x192 gray, below the hook band) over the first t1 seconds."""
    g = _frames(f, 0, t1, 10, 108, 192, "gray")[:, 65:, :, 0].astype(float)
    return round(float(abs(g[1:] - g[:-1]).mean()), 1) if len(g) > 1 else 0.0


MIN_MOTION_3S = 5.0


def motion_checks(f):
    """2026-12-03 (LESSONS M37). Instagram skip rate (= % who swipe away in the first 3 s, from Metricool) is THE number
    that decides our views: r = -0.84 vs views over 27 reels. Measured: reels whose 0-3 s movement (this metric) was
    < 5 had median skip 55.5% / median 111.5 views (n=10, incl. every reel < 70 views); >= 5 had median skip 36% / 140
    views (n=17). A premium v2 render of static footage measures ~13-20, a v1/static render 2-5 -> FAIL below 5."""
    try:
        m = early_motion(f)
    except Exception as e:
        yield "movement in 0-3s measurable", False, str(e)
        return
    yield f"movement in 0-3s >= {MIN_MOTION_3S} (zoom snaps / cuts / fly-in; static = high skip rate)", \
        m >= MIN_MOTION_3S, f"motion {m}"


def opening_checks(f, spectacle=None):
    """RULE 2 gate (2026-12-02, LESSONS M31). Measured on all 24 posted reels: every reel with a face >= 10% of the
    frame width in its first second got 117-203 views (16/16); all 4 reels under 70 views had no face there
    (caruso 46, phase2 52, house_in_a_box 60, factory_disney 67). A faceless opening is allowed only as a declared
    spectacle (--spectacle "what moves") AND with real motion (car_drop 4.3 / house_per_minute 9.5 passed;
    factory doors 1.8, house_in_a_box 3.6, caruso 1.9 fail)."""
    try:
        face, motion = opening_stats(f)
    except ImportError:
        yield "opening gate needs opencv (pip install --break-system-packages opencv-python-headless)", False, ""
        return
    info = f"face {face:.2f} of width, motion {motion}"
    if face >= 0.10:
        yield "face on screen in 0-1s (>= 10% width)", True, info
    elif spectacle:
        yield "faceless opening = declared spectacle with motion >= 4", motion >= 4.0, f"{info}; spectacle: {spectacle}"
    else:
        yield "face on screen in 0-1s (>= 10% width) - or pass --spectacle \"<what moves on frame 0>\"", False, info


def campaign_checks(caption, campaign, status_file="campaign_status.json"):
    """FAIL a reel for a campaign marked 'paused' in campaign_status.json (e.g. Carvana: 0 reach on IG, M44)."""
    try:
        camps = json.load(open(status_file))["campaigns"]
    except Exception:
        return [("campaign_status.json readable", False, f"cannot read {status_file}")]
    text = f"{caption}\n{campaign}".lower()
    out = []
    for key, c in camps.items():
        hit = [m for m in c.get("match", []) if m.lower() in text]
        if hit and c.get("status") == "paused":
            out.append((f"campaign not paused ({key})", False,
                        f"PAUSED since {c.get('since')}: {c.get('reason', '')[:140]}..."))
    if not out:
        out.append(("campaign not paused", True, ""))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--campaign-status", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "campaign_status.json"))
    p.add_argument("file"); p.add_argument("--caption"); p.add_argument("--queue", default="queue.json")
    p.add_argument("--hook", help="the --top hook text given to render2.py (default: queue.json entry's 'hook')")
    p.add_argument("--spectacle", help="faceless opening on purpose: say what moves on frame 0 (default: queue 'spectacle')")
    a = p.parse_args()
    try:
        reels = json.load(open(a.queue))["reels"]
    except Exception:
        reels = []
    me = os.path.basename(a.file)
    own = next((r for r in reels if os.path.basename(r.get("file", "")) == me), None)
    others = [r for r in reels if r is not own]
    res = []
    def check(name, ok, info=""):
        res.append(ok); print(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""))

    d = probe(a.file)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    dur = float(d["format"]["duration"]); size = int(d["format"]["size"]) / 1e6
    check("1080x1920", (v["width"], v["height"]) == (1080, 1920), f'{v["width"]}x{v["height"]}')
    check("30fps", v["r_frame_rate"] in ("30/1", "30000/1001"), v["r_frame_rate"])
    check("length 15-35s", 15 <= dur <= 35, f"{dur:.1f}s")
    check("size < 30 MB", size < 30, f"{size:.1f} MB")
    has_a = any(s["codec_type"] == "audio" for s in d["streams"])
    check("has audio", has_a)
    if has_a:
        L = lufs(a.file)
        check("loudness -16..-12 LUFS", L is not None and -16 <= L <= -12, f"{L} LUFS")
    y0 = luma(a.file, 0.0)
    check("frame 0 not black", y0 is not None and y0 > 22, f"YAVG {y0}")
    for name, ok, info in opening_checks(a.file, a.spectacle or (own or {}).get("spectacle")):
        check(name, ok, info)
    for name, ok, info in motion_checks(a.file):
        check(name, ok, info)
    # 2026-12-05 owner: "colour grading video ko aur kharab kar rahi hai" -> scopes gate on EVERY reel (tools/grade.py)
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from grade import scope_check, active as _grade_active
        _, sc = scope_check(a.file, verbose=False)
        if not _grade_active():   # gate goes live with the new grading engine (6 Dec); before that: report only
            print("INFO grade scopes (gate live from 2026-12-06):", sc); raise StopIteration
        check("grade: highlights not clipped (< 2 % pure white)", sc["clipped_pct"] < 2.0, f'{sc["clipped_pct"]} %')
        check("grade: blacks not crushed (< 3 % pure black)", sc["crushed_pct"] < 3.0, f'{sc["crushed_pct"]} %')
        check("grade: saturation natural (mean 45-115, p95 < 215)", 45 <= sc["sat_mean"] <= 115 and sc["sat_p95"] < 215,
              f'mean {sc["sat_mean"]} p95 {sc["sat_p95"]}')
        check("grade: skin on the skin-tone line (< 12 deg)", sc["skin_hue_err_deg"] is None or sc["skin_hue_err_deg"] < 12,
              f'{sc["skin_hue_err_deg"]} deg')
    except StopIteration:
        pass
    except Exception as e:
        check("grade scopes ran", False, str(e)[:80])

    if a.caption is not None:
        c = a.caption
        first = c.strip().split("\n")[0]
        tags = re.findall(r"#\w+", c)
        check("caption first line <= 125 chars (shows before 'more')", len(first) <= 125, f"{len(first)}")
        check("3-5 hashtags", 3 <= len(tags) <= 5, f"{len(tags)}")
        check("no spam tags", not any(t.lower() in ("#viral", "#fyp", "#foryou", "#trending", "#explore") for t in tags))
        if "boxabl" in c.lower():
            check("BOXABL: tags @boxabl", "@boxabl" in c.lower())
        body = "\n".join(l for l in c.split("\n") if not re.match(r"^\s*([@#]\S+\s*)+$", l))
        q = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", body) if s.strip().endswith("?")]
        check("ends with a question (comment trigger)", bool(q))
        prev = [r.get("caption", "") for r in others][-6:]
        last_q = q[-1].strip().lower() if q else ""
        reused = sum(1 for pc in prev if last_q and last_q in pc.lower())
        # 2026-11-25: was "<= 1" and counted the reel itself -> a question used once before still passed.
        check("question not reused in last 6 captions", reused == 0, f"used {reused}x before")

    # Hook gate (RULE 1). 2026-11-25: LESSONS said precheck checks hooks (M3) but it did not -> now it does.
    hook = a.hook if a.hook is not None else (own or {}).get("hook")
    if hook is None:
        check("hook given (--hook or queue 'hook')", False, "missing")
    else:
        for name, ok, info in hook_checks(hook):
            check(name, ok, info)

    # Campaign gate (2026-12-04, M44): campaigns whose reels IG does not distribute are paused in campaign_status.json.
    for name, ok, info in campaign_checks(a.caption or (own or {}).get("caption", ""), (own or {}).get("campaign", ""),
                                          a.campaign_status):
        check(name, ok, info)

    print("RESULT:", "PASS" if all(res) else "FAIL")
    sys.exit(0 if all(res) else 1)


if __name__ == "__main__":
    main()
