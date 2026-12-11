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


# 2026-12-12 (M88, Measured on 35 v3+ reels with skip rate): hooks whose SUBJECT is a thing/brand ("This offer...",
# "This rat trap...", "Most homes...", "A whole house...", "BOXABL built...") = median skip 56.0 % (n=11, 38.7-81.8);
# hooks led by a PERSON (named, He/His/She/They/You, "This founder") = median 37 % (n=24, 22.7-68.2).
# Best of 10-11 Dec: "His dad was a [crocodile] hunter" 32.5 %, "Barbara Corcoran grew up with [hundreds] of rats" 36.4 %.
THING_OPENERS = ("this", "these", "that", "those", "the", "a", "an", "most", "nothing", "every", "one")
BRAND_OPENERS = ("boxabl", "boxabl's", "carvana", "carvana's", "vulcan", "vulcan's", "cal.com", "radiovana", "aspire")
PERSON_NOUNS = ("founder", "founders", "guy", "man", "woman", "kid", "kids", "dad", "mom", "father", "mother", "ceo",
                "shark", "sharks", "therapist", "doctor", "monk", "host", "boss", "billionaire", "millionaire", "teen",
                "girl", "boy", "son", "daughter", "wife", "husband", "brother", "sister", "streamer", "comedian")


def hook_checks(hook, spectacle=None):
    """RULE 1: <= 8 words, one [keyword], curiosity/stakes line - not a question or a topic label;
    led by a PERSON, not a thing/brand (M88) unless the reel is a declared spectacle."""
    plain = re.sub(r"[\[\]]", "", hook).strip()
    words = plain.split()
    first = words[0].lower().strip("\"'") if words else ""
    yield "hook <= 8 words", 1 <= len(words) <= 8, f"{len(words)}: {plain!r}"
    yield "hook has one [keyword]", len(re.findall(r"\[[^\]]+\]", hook)) == 1, hook
    yield "hook is not a question/topic opener (How/What/Why...)", first not in QWORDS and "?" not in plain, plain
    bad = [x for x in LABEL if re.search(x, plain, flags=re.I if not x.startswith("^[A-Z]") else 0)]
    yield "hook is not a topic label", not bad, (bad[0] if bad else "")
    nxt = [w.lower().strip("\"',.:") for w in words[1:4]]
    thing = (first in BRAND_OPENERS) or (first in THING_OPENERS and not any(w in PERSON_NOUNS for w in nxt))
    if spectacle and thing:
        yield "hook led by a person (thing-led allowed: declared spectacle)", True, f"{plain!r}; spectacle: {spectacle}"
    else:
        yield ("hook led by a PERSON, not a thing/brand (M88: thing-led median skip 56 % vs person-led 37 %) - "
               "rewrite e.g. 'This offer had a $10 catch' -> 'Kevin wanted a [$10] cut'"), not thing, plain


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


ACTION_MOTION_3S = 16.0
MAX_SEATED_PER_DAY = 2


def action_checks(f, seated, day, others, gaming=False):
    """2026-12-05 (LESSONS M52, repeat of M30/M37 "static start" -> stronger gate). Measured on all 15 premium-style
    reels (v1 + v2) with Instagram skip data: 0-3 s movement >= 16 -> skip 31.9 / 33.3 / 33.3 / 37.0 (median 33.3,
    n=4: wall_kick, steel_overkill, faze_man_cave, faze_giveaway = people walking / kicking / moving in the footage);
    < 16 -> skip 38.5-81.8 (median 54.4, n=11), incl. v2 zoom-snap talking heads at 11.5-14.9 (waitlist 54.4,
    nothing_small 52.6, speed_million_week 59.4). The old >= 5 gate passed all of those. Zoom snaps alone do not save a
    seated talking head -> the MOMENT must have action. A seated/low-motion reel is allowed only when declared
    (--seated "<why this moment still works>" / queue 'seated') and max MAX_SEATED_PER_DAY per batch day, so podcast
    campaigns can still be tested while the data comes in. Gaming channel (no skip data yet) is exempt."""
    if gaming:
        return
    try:
        m = early_motion(f)
    except Exception as e:
        yield "action in 0-3s measurable", False, str(e)
        return
    if m >= ACTION_MOTION_3S:
        yield f"action in 0-3s: movement >= {ACTION_MOTION_3S} (walking / doing something, not seated)", True, f"motion {m}"
        return
    if not seated:
        yield (f"action in 0-3s: movement >= {ACTION_MOTION_3S} - or pick a moment where people move / do something, "
               f"or declare --seated \"<why>\" (max {MAX_SEATED_PER_DAY}/day)"), False, \
            f"motion {m}; premium reels < 16 = median skip 54% vs 33% (M52)"
        return
    used = [r.get("id") for r in others if str(r.get("id", "")).startswith(day) and r.get("seated")]
    yield f"seated/low-motion reel declared, max {MAX_SEATED_PER_DAY} per day", len(used) < MAX_SEATED_PER_DAY, \
        f"motion {m}; seated: {seated}; already today: {used or 'none'}"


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
    p.add_argument("--seated", help="low-motion (seated talking head) reel on purpose: say why (max 2/day, M52)")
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
    gaming = "gaming" in os.path.abspath(a.file).lower() or "gaming" in os.path.basename(a.queue).lower()
    day = (own or {}).get("id", "")[:10] or me[:10]
    for name, ok, info in action_checks(a.file, a.seated or (own or {}).get("seated"), day, others, gaming):
        check(name, ok, info)
    # 2026-12-05 owner: "colour grading video ko aur kharab kar rahi hai" -> scope gate on EVERY reel (rule 17).
    # Reads <reel>.mp4.grade.json written by premium.py / render2.py (scopes of the GRADED footage, before text).
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from grade import active as _grade_active, read_report
        sc = read_report(a.file)   # <reel>.mp4.grade.json or the report embedded in the mp4 itself
        if not _grade_active():
            print("INFO grade gate live from 2026-12-05 06:00 IST", "" if sc is None else sc.get("pass"))
        elif sc is None:
            check("grade report exists (render with premium.py / render2.py after 2026-12-05 06:00 IST)", False, "missing")
        else:
            for name, ok in sc["checks"].items():
                check("grade: " + name, ok, f'clip {sc["clipped_pct"]}% crush {sc["crushed_pct"]}% chroma {sc["sat_mean"]}/{sc["sat_p95"]} skin {sc["skin_hue_err_deg"]}')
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
        for name, ok, info in hook_checks(hook, a.spectacle or (own or {}).get("spectacle")):
            check(name, ok, info)

    # Campaign gate (2026-12-04, M44): campaigns whose reels IG does not distribute are paused in campaign_status.json.
    for name, ok, info in campaign_checks(a.caption or (own or {}).get("caption", ""), (own or {}).get("campaign", ""),
                                          a.campaign_status):
        check(name, ok, info)

    # Account alarm (2026-12-08, M59): metrics.py sets campaign_status.json "account" when IG stops distributing the
    # whole page. Not a FAIL (the reel itself is fine) - but say it loudly on every check until the owner clears it.
    try:
        acc = json.load(open(a.campaign_status)).get("account", {})
        if acc.get("status") == "check":
            print(f"WARN ACCOUNT DISTRIBUTION ALARM since {acc.get('since')}: {acc.get('reason')} - owner must check IG "
                  "Account status before this reel adds to the pile (LESSONS M59)")
    except Exception:
        pass
    print("RESULT:", "PASS" if all(res) else "FAIL")
    sys.exit(0 if all(res) else 1)


if __name__ == "__main__":
    main()
