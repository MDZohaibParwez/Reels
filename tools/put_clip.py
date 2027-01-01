#!/usr/bin/env python3
"""THE ONLY DOOR into the line for a podcast clip (RULE 53-56, STANDARD.md). One miss = it does not go in. No "good enough".

python3 tools/put_clip.py PLAN.json FILE.mp4 ID [--test]      ID = 2026-12-26_bryson_father    --test = only the checks

PLAN.json is the plan of tools/podcast.py plus these keys:
 "frame": {"topic","why_now","who","knows","question"}                                      the question the reel answers
 "story": {"kind": "storytelling|knowledge|news|energy", "beats": [{"t","beat","what"}...], "reveal": "..."}     hook, context, 2-5 proofs, meaning; the reveal is the second "music.lift" (65-85 % of the length)
 "ledger": [{"id": "C1","claim","type","status","tier","sources": ["https://..."],"safe","note"}]     every number, date, name and quote of title, speech and caption (tools/ledger_check.py)
 "checked": {"mute_hook": "...", "synced": "...", "thumbnail": "...", "faces": "...", "names": "...", "fair": "..."}      what the maker LOOKED at, one short note each
 "post": {"caption": "...", "episode": "FO582", "source": "Raj Shamani, Figuring Out FO582 with ... (YouTube 67AUqNeRf6U), 7812-8026", "our_fact": ["... (source, https://...)"],
          "dum": {"line": the one sentence that hits a stranger, "feel": what the body does, "retell": told to a friend in one sentence, "person": the one person he thinks of},
          "topic_gate": {"speaker": "woman", "theme": "breakup|heartbreak|being_left|lied_to|cheated_on|divorce|marriage_that_hurts|loving_more|toxic_partner", "english": true,
                         "whose": "her_own" (her own heart / marriage) | "viewer" (said to the viewer: "that is me")}   M152: never a third person's story
          or {"second": "danger_courage", "why": "..."} (once a day) - M150, owner 28 Dec; "owner_topic": "<his words>" only for an episode he asked for himself,
          "slot": "2026-12-31 20:52" (optional; default = M152 prime_slot: the next free 20:52 / 22:52 IST = US midday),
          "spectacle": "why frame 0 has no open eyes" (only if true), "cutaway": "who else is seen before 3 s and why, or: the same person from the side" (only if true), "lane": optional}
Checks: dum | TOPIC GATE (M150) | story map | ledger | cuts | captions (2-3 words, place, readable) | sounds of the recipe | loudness, format | precheck | test audience | CRISP | caption with a question, no begging.
Writes edits/ID.md (the nine-part edit sheet with the ticked checklist). Afterwards: git add, commit, push, then the raw address must answer 200 with the same size."""
import json, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)


HAND = {"mute_hook": "hook works without sound", "synced": "words synced and readable, looked at", "thumbnail": "first picture works as a thumbnail", "faces": "faces, zooms and colour look natural in every shot", "names": "names, numbers, date and place checked by hand", "fair": "nobody is accused, the other side is not twisted, uncertain things are called uncertain"}
AVG = {"storytelling": 4.0, "knowledge": 3.0, "news": 2.5, "energy": 1.5}


def standard(P, N, f, s, bad):
    """RULE 56: the points a machine can check. -> dict for the checklist"""
    import ledger_check as lc; T = {}; ok = lambda k, c, why: (T.__setitem__(k, bool(c)), None if c else bad.append("standard, %s: %s" % (k, why)))
    fr, st = P.get("frame") or {}, P.get("story") or {}; miss = [k for k in ("topic", "why_now", "who", "knows", "question") if not str(fr.get(k, "")).strip()]; ok("one clear idea, question set before the cut", not miss, "frame without " + ", ".join(miss))
    B = [b.get("beat", "") for b in st.get("beats", [])]; pr = sum("proof" in b for b in B); ok("six beats", "hook" in B and "context" in B and pr >= 2 and "meaning" in B and st.get("reveal") and P.get("end"), "beats found: %s, reveal %r, end question %r" % (B, st.get("reveal"), P.get("end")))
    ok("reveal at 70-80 %", 65 <= s.get("reveal", 0) <= 85, "the turn (music.lift) stands at %s %% of the reel" % s.get("reveal"))
    sh = s.get("shots") or [9]; avg = sum(sh) / len(sh); mx = AVG.get(st.get("kind"), 3.0); ok("cut rhythm", min(sh) >= .5 and max(sh) <= 4.6 and avg <= mx, "average %.1f s (at most %.1f for %s), shortest %.2f, longest %.2f" % (avg, mx, st.get("kind"), min(sh), max(sh)))
    ok("captions 2-3 words, lower middle", (s.get("words_max") or 9) <= 3 and 1180 <= (s.get("cap_y") or 0) <= 1500, "%s words, y %s" % (s.get("words_max"), s.get("cap_y"))); br = s.get("too_bright") or []; ok("captions readable", len(br) <= 6 and all(v <= 165 for _, v in br), "too bright behind the words at %s: move the crop or calm the picture (no box, no outline, no shadow)" % br)
    fx = s.get("sfx") or []; lift = P["music"]["lift"]; has = lambda n, t: any(q[1] == n and abs(q[0] - t) < .2 for q in fx); wh = sorted(q[0] for q in fx if q[1] == "whoosh"); ok("sounds of the recipe", has("hit", 0) and has("hit", lift) and any(q[1] == "rcymbal" for q in fx) and any(q[1] == "down" for q in fx), "found: %s" % fx); ok("effects only on meaningful moments", len(wh) <= 3 and all(b - a >= 5 for a, b in zip(wh, wh[1:])), "whoosh at %s" % wh)
    stop = P["music"].get("stop") or [0, 0]; ok("half a second of silence before the key line", stop[1] >= .4 and abs(sum(stop) - lift) < .25, "music.stop %s, lift %s" % (stop, lift)); ok("voice above music, -14 LUFS, peak under -1", s.get("ok") and -15.2 <= s.get("final_lufs", 0) <= -13 and s.get("peak_db", 0) <= -1, "%s LUFS, peak %s" % (s.get("final_lufs"), s.get("peak_db")))
    pb = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", f], capture_output=True, text=True).stdout)["streams"]; V = next(x for x in pb if x["codec_type"] == "video"); A = next(x for x in pb if x["codec_type"] == "audio"); ok("export", (V["width"], V["height"]) == (1080, 1920) and V["codec_name"] == "h264" and V["r_frame_rate"] in ("30/1", "60/1") and A["sample_rate"] == "48000" and A["channels"] == 2, "%sx%s %s %s fps, sound %s Hz %s channels" % (V["width"], V["height"], V["codec_name"], V["r_frame_rate"], A["sample_rate"], A["channels"]))
    W = json.load(open(P["words"] if os.path.exists(P["words"]) else os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), P["words"]))); said = " ".join(w["w"] for r in P["ranges"] for w in W if r[0] - .06 <= w["s"] < r[1]); show = [re.sub(r"\*|\\\\N", " ", x) for x in (P["hook"], P.get("end", ""), P.get("credit", ""))] + [q["text"] for q in P.get("notes", []) if q.get("in") != "caption"]
    F1, Wn = lc.check(P.get("ledger") or []); F2, u1 = lc.script(P.get("ledger") or [], [said] + show); F3, u2 = lc.script(P.get("ledger") or [], N["caption"].split("\n")); ok("every claim has a source, primary page opened", not (F1 + F2 + F3), "; ".join((F1 + F2 + F3)[:6])); ok("at most three numbers", len(u1) <= 3, "numbers in the reel: %s" % u1); [print("WARN ledger", x) for x in Wn]
    ok("no begging", not re.search(r"\b(follow (us|me|for)|like and share|share this|tag someone|comment below|link in bio)\b", N["caption"], re.I), "caption begs"); h = P.get("checked") or {}
    for k, v in HAND.items(): ok(v, len(str(h.get(k, "")).strip()) >= 8, 'not looked at yet: plan "checked": {"%s": "what you saw"}' % k)
    return T


THEMES = {"breakup", "heartbreak", "being_left", "lied_to", "cheated_on", "divorce", "marriage_that_hurts", "loving_more", "toxic_partner"}
BANNED = (r"\b(career|start-?ups?|founders?|AI|ChatGPT|artificial intelligence|success(ful)?|resolutions?|grief|death|deaths|dying|died|biograph\w*|business\w*|"
          r"entrepreneur\w*|CEO|investors?|launch\w*|job|jobs|experience|father|dad|son|daughter|kids?|parents?|forgiv\w*)\b")      # checked in frame.topic + title only


def credit_tags(cap):
    """M156 (2 Jan 2027, CODE): a YouTube title copied into the credit line ('Clip from: SHOW, "TITLE #divorce #gaslighting"') brought its
    own hashtags into OUR caption: lysa_truth went out with 6 hashtags (2 of them inside the quoted title) and lysa_dinner waited with 6,
    because the door ran precheck WITHOUT the caption, so the caption gates never ran. The hashtags inside the quoted title are removed
    here (the title stays, word for word); the caption then goes through precheck's caption gates."""
    def one(line):
        if not line.lstrip().startswith("Clip from:"): return line
        return re.sub(r'"([^"]*)"', lambda m: '"%s"' % re.sub(r"\s*#\w+", "", m.group(1)).strip(), line)
    return "\n".join(one(x) for x in cap.split("\n"))


def licence_gate(N):
    """M153 (31 Dec 2026): a talk from another show than Figuring Out goes in only with its Creative Commons proof (tools/cc_find.py proof) and the credit in the caption."""
    if re.search(r"\bFO\s?\d{2,4}\b", "%s %s" % (N.get("episode") or "", N.get("source") or "")): return []
    out = []
    if not str(N.get("licence", "")).startswith("CC BY: YES"): out.append('licence: post.licence must hold the line that tools/cc_find.py proof printed ("CC BY: YES, ...")')
    if not re.search(r"(youtube|youtu\.be/|v=)\s?[A-Za-z0-9_-]{11}\b", str(N.get("source") or ""), re.I): out.append("licence: post.source must name the YouTube id")
    if "CC BY" not in str(N.get("caption", "")).split("Music:")[0]: out.append('licence: the credit line of the talk is missing in the caption, before "Music:" (Clip from: SHOW, "TITLE", YouTube, CC BY, edited)')
    return out


def usa_gate(N):
    """M154 (31 Dec 2026, owner by voice: "targeted USA audience hai toh Indian ki reels kahan se ban rahi hain"): the woman on screen is from the USA. post.usa = {"who": "American author ...", "proof": "https://..."}"""
    u = N.get("usa") or {}
    return [] if N.get("owner_topic") or (re.search(r"\bAmerican\b|\bUSA?\b|\bU\.S\.", str(u.get("who", ""))) and str(u.get("proof", "")).startswith("http")) else [
        'usa gate: post.usa must be {"who": "American ... (who she is)", "proof": "https://..."} - the audience is the USA (owner 31 Dec): no Indian, no South African guests. Take another talk']


def topic_gate(N, P, ident, L):
    """M150 (30 Dec 2026, CODE) - the owner's topic order of 28 Dec 23:39 / 23:55 ("video mai ladki kaha hai, topic bhi girl breakup ya heart
    breaking hi hona chahiye"). It was only written (and the 27 Dec "couples first" note M147 before it was broken the same night -> the owner
    had to complain). The numbers since: 4 of 4 gate clips 1,708-2,455 views at 2-19 h vs 272-1,699 for every other clip of the layout at 31-67 h.
    post.topic_gate = {"speaker": "woman", "theme": one of THEMES, "english": true}          first choice, every slot
                   or {"second": "danger_courage", "why": "..."}                              a true scene with danger or courage, at most ONE a day
    post.owner_topic = "<his own words>" lets one clip through that he asked for himself (FO583 Altman, 28 Dec). -> list of reasons, empty = pass"""
    g, out = N.get("topic_gate") or {}, []
    if str(N.get("owner_topic", "")).strip():
        return out
    text = " ".join(str(x) for x in ((P.get("frame") or {}).get("topic", ""), P.get("hook", "")))      # not the spoken line: "my father said" can stand in a breakup story
    hit = re.search(BANNED, text, re.I)
    if hit: out.append("topic gate: banned subject %r in frame.topic / title (owner 28 Dec: no career, start-up, AI, success, resolutions, parents' regret, death, grief, biography)" % hit.group(0))
    if g.get("second") == "danger_courage":
        day = ident.split("_", 1)[0]; same = [x["id"] for x in L if x["id"] != ident and x["id"].startswith(day) and (x.get("topic_gate") or {}).get("second")]
        if len(str(g.get("why", "")).strip()) < 8: out.append('topic gate: second choice needs "why" (the danger / the brave act in one line)')
        if same: out.append("topic gate: second choice (danger / courage) already used today by %s - at most one a day" % same)
    elif not (g.get("speaker") == "woman" and g.get("theme") in THEMES and g.get("english") is True):
        out.append('topic gate: post.topic_gate must be {"speaker": "woman", "theme": one of %s, "english": true, "whose": "her_own" | "viewer"} - a woman on screen speaks herself about '
                   "breakup / heartbreak (men only as the listening host); or {\"second\": \"danger_courage\", \"why\"} once a day. No fit = empty slot, read the next episode." % sorted(THEMES))
    elif g.get("whose") not in WHOSE:
        out.append('topic gate (M152): post.topic_gate.whose must be "her_own" (the woman on screen tells HER OWN heartbreak / marriage) or "viewer" (a line said to '
                   'the viewer so one person thinks "that is me"). A third person\'s story told by her is not the gate: zeller_bonjovi (a journalist on a fan\'s scam) '
                   '385 views @19 h vs her_own / viewer clips 1,796 - 41,963. Pick another passage.')
    if g.get("whose") in WHOSE and re.match(r"\s*\W*(she|her)\b", re.sub(r"[\[\]*]", "", P.get("hook", "")), re.I):
        out.append('topic gate (M152): the title starts with "she / her" ("%s"): the viewer takes the woman he sees for "she", and her own story would say "I". '
                   'Write it in her own words ("I thought I\'d marry him", "Married rich ...") or pick her own passage.' % P.get("hook", "")[:40])
    return out


WHOSE = {"her_own", "viewer"}
PRIME = ("20:52", "22:52")                  # IST = 10:22 / 12:22 New York


def prime_slot(L, want=None, now=None):
    """M152 (31 Dec 2026, CODE). Where a new clip goes out. Measured on the page (app views, 31 Dec 01:20): love / marriage clips posted at
    20:52-22:52 IST (US late morning) = drk_divorce 34,406, shefali_loved_more 20,970, vandana_750 41,963 (3 of 3 above 20,000); the same topic at
    05:52 / 07:52 IST (US evening) = mel_husband 56,798, roza 1,796, kiara 2,069, zeller 385 (1 of 4). Before this the clip simply took the NEXT run
    (zeller, made 03:00, went out 05:52) and 20:52 / 22:52 stayed empty because the night maker (02:45) had nothing left by evening (M151).
    -> "YYYY-MM-DD HH:MM IST": `want` if given, else the first 20:52 / 22:52 in the next 24 h that no waiting clip holds, else the first free run."""
    from datetime import datetime, timedelta, timezone
    import own_reel
    if want: return want if want.endswith("IST") else want + " IST"
    IST = timezone(timedelta(hours=5, minutes=30)); now = now or datetime.now(IST)
    held = {str(x.get("slot"))[:16] for x in L if x.get("approved") and not x.get("fb_done") and x.get("slot")}
    S = [s for s in own_reel.slots(12) if s > now + timedelta(minutes=30) and s.strftime("%Y-%m-%d %H:%M") not in held]
    day = [s for s in S if s <= now + timedelta(hours=24)]
    best = next((s for s in day if s.strftime("%H:%M") in PRIME), None) or (S[0] if S else None)
    return best.strftime("%Y-%m-%d %H:%M") + " IST" if best else None


def write_sheet(P, f, ident, tick):
    d = os.path.join(ROOT, "edits"); os.makedirs(d, exist_ok=True); g = f + ".sheet.md"
    if not os.path.exists(g): return
    t = open(g).read().replace("filled in by tools/put_clip.py", "\n".join("- [%s] %s%s" % ("x" if v else " ", k, (": " + P.get("checked", {}).get(next((a for a, b in HAND.items() if b == k), ""), "")) if k in HAND.values() else "") for k, v in tick.items()))
    L = P.get("ledger") or []; t += "\n## Facts\n| ID | claim | type | status | tier | sources | safe wording | note |\n|---|---|---|---|---|---|---|---|\n" + "\n".join("| %s |" % " | ".join(str(" ".join(r[k]) if isinstance(r.get(k), list) else r.get(k, "")).replace("|", "/") for k in ("id", "claim", "type", "status", "tier", "sources", "safe", "note")) for r in L) + "\n"
    open(os.path.join(d, ident + ".md"), "w").write(t)


def keep_plan(P, plan, ident):
    """plans/ID.json: everything needed to make this reel again, with or without the words on it (podcast.py make ... --clean), at any time. Only the words that are used, never the whole talk."""
    w = P["words"] if os.path.exists(P["words"]) else os.path.join(os.path.dirname(os.path.abspath(plan)), P["words"]); W = [x for x in json.load(open(w)) if any(r[0] - .1 <= x["s"] < r[1] for r in P["ranges"])]
    d = os.path.join(ROOT, "plans"); os.makedirs(d, exist_ok=True); json.dump(dict(P, words_used=W, again="1. bring the piece of the talk named in post.source with vps_jobs.json (same start second, so that the times fit)  2. save words_used as the file named in words  3. podcast.py make THIS.json OUT.mp4 --clean"), open(os.path.join(d, ident + ".json"), "w"), ensure_ascii=False, indent=1)


def main(plan, f, ident, test=False):
    import audience, crisp, queue_io; from first3 import measure
    P = json.load(open(plan)); N = P["post"]; bad = []; hook = re.sub(r"\*(.+?)\*", r"[\1]", P["hook"].replace("\\N", " ")); plain = re.sub(r"[\[\]]", "", hook)
    d = N.get("dum") or {}; miss = [k for k in ("line", "feel", "retell", "person") if not str(d.get(k, "")).strip()]
    if miss: bad.append("dum test not complete: " + ", ".join(miss))
    q0 = queue_io.load(); bad += licence_gate(N) + usa_gate(N); bad += topic_gate(N, P, ident, q0 if isinstance(q0, list) else next(v for v in q0.values() if isinstance(v, list)))      # M150
    src0 = {"source": N.get("source"), "episode": N.get("episode")}; who = str(N.get("person") or queue_io.person(src0) or "").strip()      # M155
    if not N.get("person") and who.lower() == str(queue_io.episode(src0) or "").lower(): bad.append('person: write post.person = the name of the woman on screen (M155: the same person never goes out twice in a row; the source line names nobody)')
    import fb_views; why = fb_views.paused(queue_io.load(), fb_views.guest(N.get("source")))          # M146: RULE 49 KILL = this guest pauses 7 days
    if why: bad.append("guest paused by RULE 49 KILL: " + why)
    N["caption"] = credit_tags(N["caption"])      # M156: no hashtags from a YouTube title; the caption gates of precheck run at the door
    r = subprocess.run([sys.executable, os.path.join(HERE, "precheck.py"), f, "--fb", "--hook", hook, "--caption", N["caption"]] + (["--spectacle", N["spectacle"]] if N.get("spectacle") else []) + (["--cutaway", N["cutaway"]] if N.get("cutaway") else []), capture_output=True, text=True).stdout
    if "RESULT: PASS" not in r: bad.append("precheck: " + " | ".join(x[:160] for x in r.splitlines() if x.startswith("FAIL")))
    a = audience.ask({k: float(v) for k, v in measure(f, plain).items()})
    if audience.PASS < a["skip"] <= audience.PASS + 1: print("NOTE test audience %.1f (pass %.1f): close to the line, a number never holds back a reel (owner, 24 Dec)" % (a["skip"], audience.PASS))
    if a["skip"] > audience.PASS + 1: bad.append("test audience: %.1f of 100 skip (at most %.1f) - %s" % (a["skip"], audience.PASS, "; ".join(a["fix"])))
    c = crisp.look(f)
    if not c["crisp"]: bad.append("not crisp: " + json.dumps(c["why"]))
    m = re.findall(r"^MEASURED (\{.*\})", open(f + ".cues.txt").read(), re.M); s = json.loads(m[-1]) if m else {}
    if not s.get("ok"): bad.append("sound: %s" % (s or "no measurement next to the file"))
    if "?" not in N["caption"]: bad.append("caption without a question")
    tick = standard(P, N, f, s, bad) if P.get("std", 56) == 56 else {}
    print("hook: %s | test audience %.1f | %s | music %.1f dB under the voice" % (hook, a["skip"], "CRISP" if c["crisp"] else "SLOW", s.get("music_under_voice_db", 0)))
    if bad: print("STOP, not in the line:\n - " + "\n - ".join(bad)); return 1
    if test: print("ALL CHECKS PASSED (test only)"); return 0
    q = queue_io.load(); L = q if isinstance(q, list) else next(v for v in q.values() if isinstance(v, list)); old0 = next((x for x in L if x["id"] == ident), None); day, topic = (ident.split("_", 1) + ["clip"])[:2]; v = 1 + int((re.findall(r"_v(\d+)\.mp4$", (old0 or {}).get("file", "")) or [0])[0]) if old0 else 1; rel = "clips/mictalkclips_%s_%s_v%d.mp4" % (topic.replace("_", "-"), day, v); write_sheet(P, f, ident, tick); shutil.copyfile(f, os.path.join(ROOT, rel)); keep_plan(P, plan, ident)
    old = next((x for x in L if x["id"] == ident), None)
    if old and (old.get("posted") or old.get("fb_done")): sys.exit("this reel is already online")
    e = dict(id=ident, hook=hook, order=old["order"] if old else max([x["order"] for x in L if isinstance(x.get("order"), (int, float)) and x.get("approved") and not x.get("posted") and not x.get("fb_done")] + [10]) + 1, caption=N["caption"], source=N["source"], episode=N["episode"], file=rel,
             url="https://raw.githubusercontent.com/MDZohaibParwez/Reels/main/" + rel, lane=N.get("lane", "own page, Facebook views target"),
             rights="podcast clip, show and guest named on screen and in the caption; owner decided to clip this show (25 Dec 2026, 'podcast ki cliping karna allowed hai', earlier: Raj allows clipping); no written permission on file",
             platforms=["facebook"], approved=True, approved_by="owner 25 Dec 00:36 'jo download karna hai upload karna hai karo'; chosen by RULE 54", edit="tools/podcast.py + clean.py, BGM RULE 55", bgm=(P.get("music") or {}).get("track"), nakli_skip=a["skip"], dum=d,
             share=P["share"], watch=P["watch"], our_fact=N.get("our_fact", []), topic_gate=N.get("topic_gate") or {"owner_topic": N.get("owner_topic")}, person=who, slot=(old or {}).get("slot") or prime_slot(L, N.get("slot")), slot_rule="M152 prime 20:52/22:52 IST", fb_done=False, posted=False, crisp=dict(length=c["length"], first_sentence=c["first_sentence"], words_per_second=c["wps"], longest_hole=c["hole"]))
    if old: L[L.index(old)] = e
    else: L.append(e)
    queue_io.save(q); e = next(x for x in (lambda z: z if isinstance(z, list) else next(v for v in z.values() if isinstance(v, list)))(queue_io.load()) if x["id"] == ident)
    print("IN THE LINE: %s order %s slot %s approved %s %s" % (ident, e["order"], e.get("slot"), e["approved"], e.get("hold_note", "")), os.path.getsize(os.path.join(ROOT, rel)), "bytes"); return 0


if __name__ == "__main__":
    if len(sys.argv) < 4: print(__doc__); sys.exit(2)
    sys.exit(main(*sys.argv[1:4], test="--test" in sys.argv))
