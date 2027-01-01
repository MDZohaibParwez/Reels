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
PERSON_NOUNS = ("commentator", "announcer", "host", "founder", "founders", "guy", "man", "woman", "kid", "kids", "dad", "mom", "father", "mother", "ceo",
                "shark", "sharks", "therapist", "doctor", "monk", "host", "boss", "billionaire", "millionaire", "teen",
                "girl", "boy", "student", "students", "son", "daughter", "wife", "husband", "brother", "sister", "streamer", "comedian")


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
    brand = first in BRAND_OPENERS
    thing = brand or (first in THING_OPENERS and not any(w in PERSON_NOUNS for w in nxt))
    # M141 (26 Dec 2026): "Starbucks made $222 million from coffee it never served" PASSED this gate - the brand list only knew our old
    # campaigns. Any well-known company as the subject (share_gate.BRANDS) is thing-led too.
    try:
        import share_gate as _sg
        lead = " ".join(words[:2])
        if _sg.BRANDS.match(lead):          # (company-money titles of own films: share_gate.own_topic; "Kevin made $10M" stays person-led)
            thing = brand = True
    except ImportError:
        pass
    if spectacle and thing and not brand:      # a spectacle may open on a thing, never on a company (M141: own film = spectacle, "Starbucks made...")
        yield "hook led by a person (thing-led allowed: declared spectacle)", True, f"{plain!r}; spectacle: {spectacle}"
    else:
        yield ("hook led by a PERSON, not a thing/brand (M88: thing-led median skip 56 % vs person-led 37 %) - "
               "rewrite e.g. 'This offer had a $10 catch' -> 'Kevin wanted a [$10] cut'"), not thing, plain
    # M141: a COMPANY as the subject fails on every platform and for spectacles/own films too (the name has no IG-only words on purpose)
    yield "subject of the hook is not a COMPANY (M141: Starbucks own film 14 FB views in 4 h vs 136-3,913 for person-led clips that day)", not brand, plain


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
    # 2026-12-14: a "parked" reel (held with no slot, e.g. Cal.com while IG pays $0.00/1K under 100 followers) will not post
    # on its id's day, so it must not use up that day's seated slots.
    used = [r.get("id") for r in others if str(r.get("id", "")).startswith(day) and r.get("seated") and not r.get("parked")]
    yield f"seated/low-motion reel declared, max {MAX_SEATED_PER_DAY} per day", len(used) < MAX_SEATED_PER_DAY, \
        f"motion {m}; seated: {seated}; already today: {used or 'none'}"


EYES_CLOSED = 0.45   # mean eyeBlink blendshape of the biggest face; calibrated 14 Dec on frame 0 of 11 reels


def eyes_checks(f, spectacle=None):
    """M100 (2026-12-14, CODE; 3rd repeat of a written rule - RULE 1 "eyes open on frame 0"): MediaPipe FaceLandmarker
    blendshapes on frames 0.0 + 0.1 s. FAIL when the biggest face has its eyes closed / looking down on the first frame with a
    face (mean eyeBlink >= 0.45). Calibration: daymond_work 0.50 (eyes down, approved anyway 13 Dec), daymond_zoo 0.62 (closed) vs open-eyed
    pump_jacket 0.03, stop_selling 0.04, lori_out 0.14, crocodile_dad 0.02, cal_mum 0.38. No face found by MediaPipe = WARN only
    (hook text over the face / face down - the YuNet gate above judges presence). Fix a FAIL by starting the piece 0.1-0.5 s
    later on an open-eyed frame. Missing mediapipe/model = WARN (never block the pipeline on the environment)."""
    model = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "face_landmarker.task")
    if spectacle:
        return []
    try:
        import numpy as np, mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=model), output_face_blendshapes=True, num_faces=3))
    except Exception as e:
        print(f"WARN eyes-open gate skipped ({str(e)[:60]})")
        return []
    scores = []
    for t in (0.0, 0.1):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", f, "-frames:v", "1", "-vf", "scale=540:960",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(raw) != 540 * 960 * 3:
            continue
        r = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.frombuffer(raw, np.uint8).reshape(960, 540, 3).copy()))
        if not r.face_blendshapes:
            scores.append(None); continue
        i = max(range(len(r.face_landmarks)), key=lambda k: max(p.x for p in r.face_landmarks[k]) - min(p.x for p in r.face_landmarks[k]))
        b = {c.category_name: c.score for c in r.face_blendshapes[i]}
        scores.append(round((b["eyeBlinkLeft"] + b["eyeBlinkRight"]) / 2, 2))
    lm.close()   # explicit: the destructor at interpreter exit prints a TypeError traceback
    known = [x for x in scores if x is not None]
    if not known:
        print("WARN eyes-open gate: MediaPipe found no face on frames 0 / 0.1 s - look at frame 0 yourself (eyes to camera?)")
        return []
    return [("eyes open on frame 0 (RULE 1, M100)", known[0] < EYES_CLOSED,   # frame 0 = IG cover
             f"blink {scores} (>= {EYES_CLOSED} = closed/down)")]


def card_cover_checks(f, upto=3.2, step=0.1, cover=0.40):
    """M105 (2026-12-15, CODE; repeat of rule 19 / M53 "the speaker stays on screen 0-3 s"): FAIL when a full-screen paper card
    (premium.py cream paper, >= 40 % of the frame) is visible in 0-3.0 s. samham_huarache: card in at 2.9 s -> 3.0 s frame = beige
    card + blurred word instead of Samham. Detector tested 15 Dec on 31 premium reels: earliest card otherwise 3.4 s (proud_failure,
    skip 57.9 %); huarache 3.0 s; reels with pip/no paper cards = none. Paper = r>200, g>195, b>175, warm (r-b 8..45)."""
    try:
        import numpy as np
        w, h = 90, 160
        raw = subprocess.run(["ffmpeg", "-v", "error", "-t", str(upto + 0.05), "-i", f, "-vf", f"fps={round(1 / step)},scale={w}:{h}",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        a = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(int)
    except Exception as e:
        print(f"WARN card-cover gate skipped ({str(e)[:60]})")
        return []
    hit = None
    for i, fr in enumerate(a):
        r, g, b = fr[..., 0], fr[..., 1], fr[..., 2]
        paper = (r > 200) & (g > 195) & (b > 175) & (r - b > 8) & (r - b < 45) & (abs(r - g) < 15)
        if paper.mean() >= cover:
            hit = round(i * step, 1); break
    return [("speaker owns 0-3 s: no full-screen card before 3.2 s (rule 19, M105)", hit is None,
             "none" if hit is None else f"card covers the frame at {hit} s - start it >= 3.3 s")]


def fill_checks(f, y0=440, y1=1670, band=0.20, share=0.25, fps=4):
    """M148 (2026-12-29, CODE; repeat of RULE 56.6 of 27 Dec "a show pop-up is NOT hidden by leaving the lower third black" and of
    rule 7 / 25 Nov "black bands = our old mistake"): FAIL when the picture leaves an empty black band in the face + caption zone
    (y 440-1670 of 1920; the title sits above, Facebook's own text below) - more than 20 % of that zone empty black for more than
    25 % of the reel. giang_father (272 views, KILL) 83 % of its time, kiara_marry 58 %, galloway_cars 38 %; the hits mel_husband 0 %,
    drk_divorce 0 %, evy_school_buses 22 % (all measured 29 Dec). Cause: "bottom" / a "mid" shot too wide for a 16:9 source.
    Fix in the plan: a closer shot, the listener, or another second - never a black floor."""
    try:
        import numpy as np
        w, h = 270, 480
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"fps={fps},scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                             capture_output=True).stdout
        a = np.frombuffer(raw, np.uint8).reshape(-1, h, w)[:, round(y0 * h / 1920):round(y1 * h / 1920), :]
    except Exception as e:
        print(f"WARN fill gate skipped ({str(e)[:60]})")
        return []
    if not len(a): return []
    dark = (a.mean(axis=2) < 14) & (np.percentile(a, 95, axis=2) < 40)      # an empty black row (rows with caption letters are not empty)
    frac = dark.mean(axis=1); bad = float((frac > band).mean())
    worst = int(frac.argmax())
    return [(f"picture fills the frame: no black floor in y {y0}-{y1} (M148, RULE 56.6)", bad <= share,
             f"{bad:.0%} of the time > {band:.0%} empty black (max {frac.max():.0%} at {worst / fps:.1f} s)" +
             ("" if bad <= share else " - use a closer shot / the listener / another second instead of \"bottom\""))]


def same_person_checks(f, cutaway=None, t1=3.0, step=0.25):
    """2026-12-22 (M125): blind reviewers 2/2 marked jw_snap_600k down because the hook ('His parents thought HIS $600K...')
    sat over a cut to the INTERVIEWER at 1.3-3.8 s ('a viewer can easily take the wrong person as the 16-year-old').
    Rule 19 only blocked SILENT listeners. Now: the biggest face of every sampled frame in 0-3 s must be the frame-0 person
    (YuNet + SFace cosine >= 0.30); faceless frames (phone, b-roll) are fine. A different person for >= 0.5 s = FAIL,
    unless declared with --cutaway "<why>" (e.g. the hook names the interviewer)."""
    try:
        import cv2, numpy as np
        try: cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
        except Exception: pass
        sf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "face_recognition_sface_2021dec.onnx")
        if not os.path.exists(sf):
            return [("hook person owns 0-3 s (M125)", True, "WARN SFace model missing - check skipped")]
        det = cv2.FaceDetectorYN.create(FACE_MODEL, "", (540, 960), 0.6); rec = cv2.FaceRecognizerSF.create(sf, "")
        ref, other = None, []
        for i, im in enumerate(_frames(f, 0, t1 + 0.01, round(1 / step), 540, 960, "bgr24")):
            _, fs = det.detect(im)
            if fs is None: continue
            b = max(fs, key=lambda x: x[2] * x[3])
            if b[2] < 540 * 0.10: continue
            e = rec.feature(rec.alignCrop(im, b))
            if ref is None: ref = e; continue
            if rec.match(ref, e, cv2.FaceRecognizerSF_FR_COSINE) < 0.30: other.append(round(i * step, 2))
    except Exception as e:
        return [("hook person owns 0-3 s (M125)", True, f"WARN check skipped ({str(e)[:60]})")]
    bad = len(other) * step >= 0.5
    if bad and cutaway:
        return [("hook person owns 0-3 s (M125) - declared cutaway", True, f"other face at {other}: {cutaway}")]
    return [("hook person owns 0-3 s: no cut to a different person before 3 s (M125) - or declare --cutaway \"<why>\"", not bad,
             "same person" if not other else f"different face at {other} s")]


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


def budget_checks(own, caption, campaign, status_file):
    """M107 (2026-12-15, CODE): campaign BUDGET gate. Samham filled ~$600/day; the 14 Dec batch read "$4,008 / $8K spent" and still
    held 2 Samham reels for 15-16 Dec - the campaign ran out on 14 Dec, so both slots would have earned $0. campaign_status.json
    "budgets": {key: {"match": [...], "left": $, "burn_per_day": $, "checked": "YYYY-MM-DD"}} (written by the batch run from the CR
    campaign page). FAIL when the projected budget at the reel's slot day is < $50 (left - burn x days since checked); WARN when the
    reel's campaign has no budget record or it is > 1 day old (batch run must re-read the CR page)."""
    import datetime as _dt
    try:
        b = json.load(open(status_file)).get("budgets") or {}
    except Exception:
        b = {}
    text = f"{caption}\n{campaign}".lower()
    rec = next(((k, v) for k, v in b.items() if isinstance(v, dict) and any(m.lower() in text for m in v.get("match", []))), None)
    if not rec:
        return [("WARN campaign budget known (campaign_status.json budgets)", True, "no budget record - read the CR page and add one")]
    k, v = rec
    m = re.match(r"(\d{4}-\d{2}-\d{2})", (own or {}).get("slot") or "")
    day = _dt.date.fromisoformat(m.group(1)) if m else _dt.date.today()
    chk = _dt.date.fromisoformat(v["checked"])
    proj = float(v.get("left", 0)) - float(v.get("burn_per_day", 0)) * max((day - chk).days, 0)
    out = [(f"campaign budget left at slot day ({k})", proj >= 50,
            f"${v.get('left')} left on {v['checked']}, burn ${v.get('burn_per_day', 0)}/day -> ~${proj:.0f} on {day}"
            + ("" if proj >= 50 else " -> out of budget, a post earns $0: park it / pick another campaign"))]
    if (_dt.date.today() - chk).days > 1:
        out.append(("WARN budget record fresh (<= 1 day)", True, f"checked {v['checked']} - re-read the CR campaign page"))
    return out


def payout_checks(own, others, caption, campaign, status_file):
    """RULE 33 / M122 (2026-12-18, CODE): a clip earns $0 until it reaches the campaign's minimum (min payout / rate). Measured on all 76
    Content Rewards submissions: 0 ever reached it - median 122 views, best 408, while the campaigns we picked need 1,000-3,334. From slot
    `since` the campaign's "views_to_min" must be in campaign_status.json budgets (tools/cr_scan.py prints it as "need") and be <=
    `max_views_to_min`; one reel per day may go higher when the queue entry says why ("payout_exception", e.g. owner release)."""
    try:
        st = json.load(open(status_file)); cfg = st.get("payout_gate") or {}
    except Exception:
        st, cfg = {}, {}
    if (own or {}).get("lane", "").startswith("own page"):
        return []                          # not a paid campaign clip (owner, 24 Dec 2026: Facebook views target), so there is no minimum to reach
    if not cfg or not own or own.get("posted") or "instagram" not in [p.lower() for p in own.get("platforms", ["instagram"])]:
        return []
    m = re.match(r"\d{4}-\d{2}-\d{2}", own.get("slot") or own.get("approve_from") or own.get("id") or "")
    day = m.group(0) if m else ""
    text = f"{caption}\n{campaign}".lower()
    rec = next((v for v in (st.get("budgets") or {}).values() if isinstance(v, dict) and any(x.lower() in text for x in v.get("match", []))), {})
    need, top = rec.get("views_to_min"), cfg.get("max_views_to_min", 1000)
    name = f"campaign pays from <= {top} views per clip (RULE 33, M122)"
    if need is not None and need <= top:
        return [(name, True, f"needs {need}")]
    info = (f"needs {need} views, our best clip ever has 408" if need is not None else
            "views_to_min unknown - run tools/cr_scan.py, add it to campaign_status.json budgets")
    if day < cfg.get("since", ""):
        return [("WARN " + name, True, info + f" - slot before {cfg['since']}, not judged")]
    why = own.get("payout_exception")
    if not why:
        return [(name, False, info + ' -> pick a lower-bar campaign, or queue "payout_exception": "<why>" (max 1 per day)')]
    used = [r.get("id") for r in others if (r.get("slot") or "").startswith(day) and r.get("payout_exception") and (r.get("approved") or r.get("posted"))]
    return [(f"payout exception declared, max 1 per day (RULE 33)", not used, f"{info}; {why}; already on {day}: {used or 'none'}")]


def slot_checks(own, others, status_file):
    """M98 (2026-12-14, CODE): Instagram posting-slot gate. campaign_status.json "ig_slots": {"allowed": ["09:00", "13:00"], ...}
    -> a reel whose queue slot is another IST time FAILS, and so does a 3rd approved/posted IG reel on the same date (the poster
    posts the OLDEST approved reel at every run and ignores "slot", so the daily count is what really keeps evenings empty).
    Why: since 8 Dec the 18:00 + 21:00 IST posts were 6/8 zero-reach vs 09:00 + 13:00 2/12 (Fisher p = 0.02), across campaigns
    (inside Vulcan 4/6 vs 1/6). FB-only reels (queue "platforms" without "instagram") are exempt."""
    try:
        cfg = json.load(open(status_file)).get("ig_slots") or {}
    except Exception:
        cfg = {}
    allowed = cfg.get("allowed")
    if not allowed or not own:
        return []
    if "instagram" not in [p.lower() for p in own.get("platforms", ["instagram"])]:
        return [("IG slot gate (not an Instagram reel)", True, "")]
    m = re.match(r"(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})", own.get("slot") or "")
    if not m:
        return [(f"queue slot set (IG slots {allowed})", False, f"slot {own.get('slot')!r}")]
    day, hm = m.groups()
    if cfg.get("since") and day < cfg["since"]:
        return [(f"IG slot gate (slot before {cfg['since']}, not judged)", True, "")]
    same = [r.get("id") for r in others if (r.get("slot") or "").startswith(day) and (r.get("approved") or r.get("posted"))
            and "instagram" in [p.lower() for p in r.get("platforms", ["instagram"])]]
    return [(f"IG slot is one of {allowed} (M98 experiment since {cfg.get('since')})", hm in allowed,
             f"slot {own.get('slot')}" + ("" if hm in allowed else f" -> hold it for the next free {'/'.join(allowed)} slot (approve_from)")),
            (f"max {len(allowed)} IG reels approved/posted on {day}", len(same) < len(allowed), f"already: {same or 'none'}")]


def look_checks(f, own, others, status_file, queue):
    """M108 (2026-12-16, CODE): LOOK-REPEAT gate. fifty_mice (0.86 similar to 401k_loan, posted the day before) and audition (0.92
    similar to fifty_mice) both got 0 reach; since 2 Dec reels >= 0.70 similar to an IG reel of the previous 7 days: 7/9 zero-reach
    vs 9/35 for the rest. Hypothesis under test - config in campaign_status.json "look_gate" {"max_sim", "days", "since"}."""
    try:
        cfg = json.load(open(status_file)).get("look_gate") or {}
    except Exception:
        cfg = {}
    if not cfg or not own or "instagram" not in [p.lower() for p in own.get("platforms", ["instagram"])]:
        return []
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lookalike import neighbours, ist
    near = neighbours(f, own, others, os.path.dirname(os.path.abspath(queue)), cfg.get("days", 7))
    s, i = near[0] if near else (0.0, None)
    t = ist(own)
    name = f"does not LOOK like an IG reel of the last {cfg.get('days', 7)} days (similarity < {cfg['max_sim']}, M108)"
    info = f"{s:.2f} vs {i}" if i else "nothing recent"
    if s < cfg["max_sim"]:
        return [(name, True, info)]
    if t and t.strftime("%Y-%m-%d") < cfg.get("since", ""):
        return [("WARN " + name, True, info + f" - went out before the gate ({cfg['since']}), not judged")]
    return [(name, False, info + " -> other scene / person / framing (RULE 25), or hold it until that reel is 7 days old")]


def originality_checks(f, own, status_file):
    """M114 (2026-12-17, CODE): ORIGINALITY gate. The whole page reached 1 person on 15 Dec and 1 on 16 Dec, with completely new
    looks and campaigns. Instagram's published rule: an account that mostly posts content it did not create or MATERIALLY edit is not
    recommended to new people, and subtitles / borders / credits / speed changes / a new caption do not count as material
    (creators.instagram.com/original-content-guidelines). That describes our reels. Every IG reel slotted from `since` must carry
    context notes = facts WE add (premium.py scenes "context"; stored inside the mp4, so a queue note alone can't pass it).
    Config: campaign_status.json "originality_gate" {"since", "min_notes", "min_s"}."""
    try:
        cfg = json.load(open(status_file)).get("originality_gate") or {}
    except Exception:
        cfg = {}
    if not cfg or not own or own.get("posted") or "instagram" not in [p.lower() for p in own.get("platforms", ["instagram"])]:
        return []
    m = re.match(r"\d{4}-\d{2}-\d{2}", own.get("slot") or own.get("approve_from") or own.get("id") or "")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from grade import read_report
    notes = (read_report(f) or {}).get("context") or []
    sec = sum(float(n["t1"]) - float(n["t0"]) for n in notes)
    ok = len(notes) >= cfg.get("min_notes", 3) and sec >= cfg.get("min_s", 6) and all(n.get("src") for n in notes)
    name = f"adds our own context (>= {cfg.get('min_notes', 3)} sourced notes, >= {cfg.get('min_s', 6)} s; IG originality rule, M114)"
    info = f"{len(notes)} notes, {sec:.1f} s"
    if not ok and m and m.group(0) < cfg.get("since", ""):
        return [("WARN " + name, True, info + f" - slot before {cfg['since']}, not judged")]
    return [(name, ok, info + ("" if ok else " -> add scenes.json \"context\" facts the clip does not say and re-render (RULE 26)"))]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--campaign-status", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "campaign_status.json"))
    p.add_argument("file"); p.add_argument("--caption"); p.add_argument("--queue", default="queue.json")
    p.add_argument("--hook", help="the --top hook text given to render2.py (default: queue.json entry's 'hook')")
    p.add_argument("--spectacle", help="faceless opening on purpose: say what moves on frame 0 (default: queue 'spectacle')")
    p.add_argument("--seated", help="low-motion (seated talking head) reel on purpose: say why (max 2/day, M52)")
    p.add_argument("--cutaway", help="a different person on screen inside 0-3 s on purpose: say why (M125)")
    p.add_argument("--fb", action="store_true", help="Facebook-only reel (RULE 42): Instagram-only gates print WARN instead of FAIL")
    p.add_argument("--own", action="store_true", help="our own 3D explainer (RULE 52): no face, 15-60 s, title up to 10 words")
    a = p.parse_args()
    if a.own or "_own_" in os.path.basename(a.file): a.own = a.fb = True; a.spectacle = a.spectacle or "own 3D film"
    try:
        reels = json.load(open(a.queue))["reels"]
    except Exception:
        reels = []
    me = os.path.basename(a.file)
    own = next((r for r in reels if os.path.basename(r.get("file", "")) == me), None)
    others = [r for r in reels if r is not own]
    res = []
    if (own or {}).get("platforms") == ["facebook"]: a.fb = True
    # RULE 42 (24 Dec 2026): this is a TECHNICAL check, not a score. These gates were measured on Instagram only (slot, page
    # distribution, campaign payout, skip rate); on Facebook the same reels got 8,900-22,000 views, so there they only warn.
    IG_ONLY = ("campaign not paused", "budget", "payout", "views needed", "slot", "look", "originality", "context facts", "action in 0-3s",
               "movement in 0-3s", "seated", "hook led by", "blink", "eyes")
    def check(name, ok, info=""):
        soft = not ok and a.fb and any(k in name.lower() for k in IG_ONLY)
        res.append(ok or soft); print(("PASS " if ok else "WARN (Instagram-only gate) " if soft else "FAIL ") + name + (f"  ({info})" if info else ""))

    d = probe(a.file)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    dur = float(d["format"]["duration"]); size = int(d["format"]["size"]) / 1e6
    check("1080x1920", (v["width"], v["height"]) == (1080, 1920), f'{v["width"]}x{v["height"]}')
    check("30fps", v["r_frame_rate"] in ("30/1", "30000/1001"), v["r_frame_rate"])
    check("length 15-60s (own film)" if a.own else "length 15-35s", 15 <= dur <= (60 if a.own else 35), f"{dur:.1f}s")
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
    for name, ok, info in eyes_checks(a.file, a.spectacle or (own or {}).get("spectacle")):
        check(name, ok, info)
    for name, ok, info in motion_checks(a.file):
        check(name, ok, info)
    if not a.own:                                  # own 3D films are drawn full-frame; the gate is for cut footage
        for name, ok, info in fill_checks(a.file):
            check(name, ok, info)
    if not a.spectacle and not (own or {}).get("spectacle"):
        for name, ok, info in same_person_checks(a.file, a.cutaway or (own or {}).get("cutaway")):
            check(name, ok, info)
    if not a.spectacle and not (own or {}).get("spectacle"):
        for name, ok, info in card_cover_checks(a.file):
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
            print("WARN no grade report (normal for tools/clean.py reels: natural colours on purpose, RULE 46)") if a.fb or os.path.exists(a.file + ".cues.txt") else check("grade report exists (render with premium.py / render2.py after 2026-12-05 06:00 IST)", False, "missing")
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
            if a.own and name.startswith("hook <= 8"): name, ok = "hook <= 10 words (own film, three lines)", len(hook.split()) <= 10
            check(name, ok, info)

    # Campaign gate (2026-12-04, M44): campaigns whose reels IG does not distribute are paused in campaign_status.json.
    for name, ok, info in campaign_checks(a.caption or (own or {}).get("caption", ""), (own or {}).get("campaign", ""),
                                          a.campaign_status):
        check(name, ok, info)

    # Budget gate (2026-12-15, M107): a reel slotted after its campaign's budget runs out earns $0.
    for name, ok, info in budget_checks(own, a.caption or (own or {}).get("caption", ""), (own or {}).get("campaign", ""),
                                        a.campaign_status):
        check(name, ok, info)

    # Payout gate (2026-12-18, M122): never again a full queue of campaigns whose minimum views we cannot reach.
    if not gaming:
        for name, ok, info in payout_checks(own, others, a.caption or (own or {}).get("caption", ""), (own or {}).get("campaign", ""),
                                            a.campaign_status):
            check(name, ok, info)

    # Slot gate (2026-12-14, M98): evening IG posts were 6/8 zero-reach since 8 Dec -> only the allowed slots, max N per day.
    for name, ok, info in slot_checks(own, others, a.campaign_status):
        check(name, ok, info)

    # Look-repeat gate (2026-12-16, M108): same shot, same crop as a reel of the last 7 days.
    if not gaming:
        try:
            for name, ok, info in look_checks(a.file, own, others, a.campaign_status, a.queue):
                check(name, ok, info)
        except Exception as e:
            check("look-repeat gate ran (M108)", False, str(e)[:100])

    # Originality gate (2026-12-17, M114): subtitles + hook text alone are "unoriginal" for Instagram.
    if not gaming:
        try:
            for name, ok, info in originality_checks(a.file, own, a.campaign_status):
                check(name, ok, info)
        except Exception as e:
            check("originality gate ran (M114)", False, str(e)[:100])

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
