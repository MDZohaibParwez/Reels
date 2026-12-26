#!/usr/bin/env python3
"""Our own explainer in the waiting line (RULE 52).
python3 tools/own_reel.py add REELDIR FILE.mp4 --slot "2026-12-26 23:52"    checks it, copies it to clips/, puts it exactly on this Facebook slot (India time), the others keep their order
python3 tools/own_reel.py label                                             own reels that are posted, have no "made with AI" mark in the file and no label yet (normally none)
python3 tools/own_reel.py labelled ID                                       note that the label is set
python3 tools/own_reel.py line                                              the waiting line with its slots"""
import json, os, re, shutil, subprocess, sys
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); os.chdir(ROOT)
from queue_io import load, save
IST = timezone(timedelta(hours=5, minutes=30)); SLOTS = ["05:52", "08:52", "12:52", "17:52", "20:52", "23:52"]; RAW = "https://raw.githubusercontent.com/MDZohaibParwez/Reels/main/"
wait = lambda q: sorted([r for r in q["reels"] if r.get("approved") and "facebook" in r.get("platforms", []) and not r.get("fb_done")], key=lambda r: r.get("order", 999))


def slots(n):
    """the next n posting times"""
    t = datetime.now(IST); out = []; d = t.date()
    while len(out) < n:
        for s in SLOTS:
            x = datetime.combine(d, datetime.strptime(s, "%H:%M").time(), IST)
            if x > t + timedelta(minutes=1) and len(out) < n: out.append(x)
        d += timedelta(days=1)
    return out


def when(r):
    """The own film's fixed time ("slot"). The posting task leaves it alone until then (27 Dec 2026: with fewer strong clips in the line, RULE 54, it would have gone out at noon)."""
    m = re.match(r"(\d{4}-\d\d-\d\d \d\d:\d\d)", str(r.get("slot") or "")); return datetime.strptime(m.group(1), "%Y-%m-%d %H:%M").replace(tzinfo=IST) if m else None


def line(q):
    """What goes out when: smallest order first, a film with a slot only from its slot on. An empty time is allowed (RULE 54)."""
    W = wait(q)
    for s in slots(60):
        if not W: break
        r = next((r for r in W if not when(r) or when(r) <= s + timedelta(minutes=20)), None)
        print(s.strftime("%d %b %H:%M"), "|", ("order %s | %s | %s%s" % (r.get("order"), r["id"], r["hook"], " | OWN" if r.get("own") else "")) if r else "empty")
        if r: W.remove(r)


AI = "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"
def mark(path):
    """Writes the standard note "made with AI" (IPTC, XMP) into the film. Meta reads such notes and sets its "AI info" label by itself; through our posting tool nobody can set it (RULE 52, 11)."""
    if not shutil.which("exiftool"): subprocess.run("apt-get install -y libimage-exiftool-perl || (apt-get update && apt-get install -y libimage-exiftool-perl)", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not shutil.which("exiftool"): return False
    subprocess.run(["exiftool", "-q", "-overwrite_original", "-XMP-iptcExt:DigitalSourceType=" + AI, "-XMP-dc:Description=Narration: AI voice. Pictures: our own 3D animation.", path], check=True)
    return AI in subprocess.run(["exiftool", "-s3", "-XMP-iptcExt:DigitalSourceType", path], capture_output=True, text=True).stdout


def place(q, e, want):
    """Puts the entry e on the posting time `want`; every own film keeps ITS slot, the other clips flow around them in their order. -> index of the slot"""
    W = [r for r in wait(q) if r["id"] != e["id"]]; S = slots(len(W) + 8)
    if want not in S: sys.exit("NOT PLACED: %s is not one of the next posting times %s" % (want, SLOTS))
    k = S.index(want); pin = {k: e}
    for r in W:
        m = re.match(r"(\d{4}-\d\d-\d\d \d\d:\d\d)", str(r.get("slot") or "")) if r.get("own") else None; x = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M").replace(tzinfo=IST) if m else None
        if x in S and S.index(x) not in pin: pin[S.index(x)] = r
    free, L = [r for r in W if not any(r is p for p in pin.values())], []
    while free or pin: L.append(pin.pop(len(L)) if len(L) in pin else free.pop(0) if free else pin.pop(min(pin)))
    low = max([r.get("order", 0) for r in q["reels"] if r.get("fb_done") and isinstance(r.get("order"), (int, float)) and r.get("order", 0) < min([w.get("order", 999) for w in W] + [999])] + [0])
    for n, r in enumerate(L, int(low) + 1): r["order"] = n
    return k


def hold_gate(q, P, n=2):
    """M144 (27 Dec 2026). Facebook HOLD (small / app counter, fb_views.py) of the last n own films that can be measured (>= 12 h, >= 100 plays).
    All of them under 0.25 (clips: median 0.49) = viewers leave our films in the first seconds, whatever the test audience said (sorry_wrong: test 31.5 = our best).
    Then a new film of the same kind is NOT added: plan.json must name ONE change in the first 3 seconds ("first3_change": what is different from those films),
    so every new film is a one-variable test instead of more of the same. The change is copied into the queue entry ("own_variant") and judged by its own HOLD."""
    import fb_views
    M = [(r["id"], fb_views.measured_hold(r)) for r in sorted([r for r in q["reels"] + q.get("archive", []) if r.get("own") and r.get("fb_done")], key=lambda r: str(r.get("posted_at") or ""))]
    M = [(i, x) for i, x in M if x is not None][-n:]
    if len(M) < n or any(x >= fb_views.HOLD_LOW for _, x in M): return None
    ch = str(P.get("first3_change") or "").strip()
    if len(ch.split()) >= 4: return None
    return ("own films lose the viewers in the first seconds (M144): Facebook HOLD of the last %d = %s, clips about 0.49, low line %.2f. "
            "plan.json needs \"first3_change\": ONE thing in the first 3 s that is different from those films (for example: a face filling the frame in the first second instead of an object, "
            "no narrator before the first picture hit, a real-life situation instead of a symbol, the hook spoken by a second voice), at least 4 words"
            % (len(M), ", ".join("%s %.2f" % (i[11:], x) for i, x in M), fb_views.HOLD_LOW))


def standard(d, P, R, dur):
    """RULE 56 (STANDARD.md) for our own films. -> list of what is missing"""
    import ledger_check as lc; bad = []; fr, st = P.get("frame") or {}, P.get("story") or {}
    if P.get("std") != 56: bad.append('plan.json needs "std": 56 (words lower middle, sounds of the recipe)')
    miss = [k for k in ("topic", "why_now", "who", "knows", "question") if not str(fr.get(k, "")).strip()]; bad += ['"frame" without ' + ", ".join(miss)] if miss else []
    B = [b.get("beat", "") for b in st.get("beats", [])]; bad += ['"story" needs hook, context, 3-5 proofs, meaning and a reveal (found %s)' % B] if not ("hook" in B and "context" in B and sum("proof" in b for b in B) >= 3 and "meaning" in B and st.get("reveal")) else []
    if len(R.get("restless") or []) > 1: bad.append("words stand in a restless or too bright place at [second, brightness, unrest] %s: calm the scene between y 1250 and 1450 (no box, no outline)" % R["restless"])
    if not 62 <= R.get("reveal", 0) <= 86: bad.append("the turn (music.lift) stands at %s %% of the film, it belongs to 70-80 %%" % R.get("reveal"))
    if not -15.2 <= R.get("final_lufs", 0) <= -13 or R.get("peak_db", 0) > -1: bad.append("loudness %s LUFS, peak %s" % (R.get("final_lufs"), R.get("peak_db")))
    g = os.path.join(d, "dossier.md"); D = lc.rows(g) if os.path.exists(g) else []; F, _ = lc.check(D); said = [l["show"][i][j] for l in P["lines"] for i in range(len(l["show"])) for j in (0, 1)] + [" ".join(P["hook"])]; pos = sorted({int(m.group(1)) for x in said for m in [re.match(r"#(\d{1,2})\|", x)] if m})
    if len(pos) >= 3 and pos[-1] - pos[0] == len(pos) - 1: said = [re.sub(r"^#\d{1,2}\|", "", x) for x in said[:-1]] + [re.sub(r"\b%d\b" % pos[-1], "", said[-1])]      # 1, 2, 3 ... of a list are places, not facts
     F2, u = lc.script(D, [x.replace("#", " ").replace("|", " ") for x in said]); F3, _ = lc.script(D, P["caption"].split("\n"))
    bad += ["%s (from research/TEMPLATE_dossier.md): " % g + x for x in (F + F2 + F3)[:8]]; bad += ["%d different numbers in the film, at most 3: %s" % (len(u), u)] if len(u) > 3 else []; return bad


def add(d, f, slot):
    P = json.load(open(os.path.join(d, "plan.json"))); q = load(); c = P["caption"]; bad = []
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout); mb = os.path.getsize(f) / 1e6; cues = f + ".cues.txt"
    if not 15 <= dur <= 62: bad.append("length %.0f s (15-60)" % dur)
    if mb > 29: bad.append("%.0f MB (max 29)" % mb)
    if not os.path.exists(cues) or not json.loads(open(cues).read().strip().splitlines()[-1]).get("ok"): bad.append("sound report is not ok (last line of %s)" % cues)
    if not P.get("facts") or any(not (x.get("say") and x.get("url") and x.get("checked")) for x in P["facts"]): bad.append('"facts" must list every number: say, url of the ORIGINAL source, checked (day)')
    import share_gate; t = share_gate.own_topic(P)                                   # M141: relate / motivation, "you", no company, <= 3 numbers
    if t: bad.append(t)
    t = hold_gate(q, P)                                                                 # M144: the real Facebook HOLD of the last own films decides, not the test audience
    if t: bad.append(t)
    if "AI" not in c: bad.append('the caption must say that the voice is AI ("Voice: AI")')
    for a in (["--caption", c],):
        r = subprocess.run([sys.executable, os.path.join(HERE, "share_gate.py")] + a, capture_output=True, text=True)
        if r.returncode: bad.append((r.stdout + r.stderr).strip()[-300:])
    for k in ("share", "watch", "title"):
        if not P.get(k): bad.append("plan.json has no \"%s\"" % k)
    if slot[:10] >= "2026-12-28" or P.get("std") == 56: bad += standard(d, P, json.loads(open(cues).read().strip().splitlines()[-1]) if os.path.exists(cues) else {}, dur)
    if bad: sys.exit("NOT ADDED:\n- " + "\n- ".join(bad))
    want = datetime.strptime(slot, "%Y-%m-%d %H:%M").replace(tzinfo=IST); i = "%s_own_%s" % (want.strftime("%Y-%m-%d"), P["name"]); W = [r for r in wait(q) if r["id"] != i]; S = slots(len(W) + 8)
    if want not in S: sys.exit("NOT ADDED: %s is not one of the next posting times %s" % (slot, SLOTS))
    path = "clips/%s.mp4" % i; shutil.copyfile(f, path)
    if not mark(path): os.remove(path); sys.exit("NOT ADDED: the \"made with AI\" mark could not be written into the file (exiftool missing?)")
    hook = " ".join(P["hook"]).replace("*", ""); e = dict(id=i, own=True, hook=P.get("title_marked", hook), order=0, caption=c, source="our own film: script, 3D pictures, music and sounds made here; sources in %s/plan.json" % d, file=path, url=RAW + path, lane="own explainer, one a day (RULE 52)", rights="own work; voice Qwen3-TTS (Apache 2.0); map shapes US Census (public domain)",
        platforms=["facebook"], approved=True, approved_by="owner 25 Dec 2026 14:17 'roz ek reel khud banake upload karo ai voice ke sath'", edit="tools/explain", share=P["share"], watch=P["watch"], own_variant=P.get("first3_change"), bgm=(json.loads(open(cues).read().strip().splitlines()[-1]).get("music") or {}).get("track"), our_fact=[x["say"] for x in P["facts"]], ai_voice=True, ai_label="mark in the file", slot=slot + " IST")
    q["reels"] = [r for r in q["reels"] if r["id"] != i] + [e]; k = place(q, e, want)
    if len(W) < k: print("careful: only %d reels are waiting, it will go out earlier than %s" % (len(W), slot))
    save(q); print("added", i, "%.1f s, %.1f MB" % (dur, mb)); line(q)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["add"]: add(a[1].rstrip("/"), a[2], a[a.index("--slot") + 1])
    elif a[:1] == ["label"]: print(json.dumps([dict(id=r["id"], fb_video_id=r.get("fb_video_id")) for r in load()["reels"] if r.get("own") and r.get("fb_done") and r.get("ai_label") == "todo"]))
    elif a[:1] == ["labelled"]:
        q = load(); r = next(r for r in q["reels"] if r["id"] == a[1]); r["ai_label"] = "set"; save(q); print("noted")
    elif a[:1] == ["put"]:                                     # put ID --slot "2026-12-26 12:52" = a waiting clip or own film goes out at this time (an own film keeps the new time from then on)
        q = load(); r = next(r for r in q["reels"] if r["id"] == a[1] and r.get("approved") and not r.get("fb_done")); z = a[a.index("--slot") + 1]; r.update(slot=z + " IST") if r.get("own") else None; place(q, r, datetime.strptime(z, "%Y-%m-%d %H:%M").replace(tzinfo=IST)); save(q); line(q)
    elif a[:1] == ["line"]: line(load())
    else: sys.exit(__doc__)
