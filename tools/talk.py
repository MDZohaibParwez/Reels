#!/usr/bin/env python3
"""One talking reel from one long HD video: pick the seconds, everything else is done here (RULE 46).
python3 tools/talk.py PLAN.json OUT.mp4 [--timeline] [--frames 0.2,3,8,...]      --frames = only preview pictures, always look at them first
PLAN.json: { "src": "file or https address", "audio": "16k mono float32 .f32 of the whole video", "words": "words json of the whole video",
  "ranges": [[start, end, x], ...]   seconds in the source, best sentence FIRST; x = where the face is (0..1) at that moment
  "face": 0.2                        face height as a share of the picture height
  "height": 1.0, "top": 0.0          use only this part of the picture height (0.85 = come closer)
  "pause": 1.0                       pauses longer than this are removed (never below 0.8, or it looks chopped)
  "xmax": 0.9                        right limit of the cut (keeps a channel logo in the corner out)
  "value": {"takeaway": "...", "said_at": 726.4, "on_screen": "..."}   REQUIRED (RULE 48, tools/value_gate.py): the viewer's usable lesson,
                                     where it is said in the source, and the words of it that stand in the hook or end text
  "share": {"who","says","why","at"}, "watch": {"question","pays"}, "notes": [{"t","d","text","src"}]   REQUIRED (RULE 51, tools/share_gate.py): who sends it to whom,
                                     why one watches to the end, and one true fact of our own with its source. Full examples: tools/clean_example/podcast_*.json
  + every key of clean.py: hook, end, gold, fix, credit, headroom, grade, and the TIMELINE keys music, punch, broll, sfx (see clean.py) }
CHOOSING (RULE 48): read the transcript (--listen) FIRST and pick only a video that has a valuable part; "ranges" = that part.
  No valuable part = no reel, nothing gets cropped or rendered (talk.py stops at the start).
ORDER OF WORK: --timeline (prints every word with its second in the finished reel) -> write music / punch / broll / sfx into the plan
  -> --frames and LOOK -> full render -> read OUT.mp4.cues.txt: the last line MEASURED must say "ok": true.
words json + f32 come from:  python3 tools/talk.py --listen VIDEO NAME START-END START-END ...   (prints the text with times)"""
import json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); SR = 16000


def listen(src, name, rs):
    from faster_whisper import WhisperModel
    if not os.path.exists(name + ".f32"): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ar", str(SR), "-ac", "1", "-f", "f32le", name + ".f32"], check=True)
    a = np.fromfile(name + ".f32", np.float32); m = WhisperModel("small.en", compute_type="int8", cpu_threads=os.cpu_count()); W = json.load(open(name + ".words.json")) if os.path.exists(name + ".words.json") else []
    for r in rs or ["0-%d" % (len(a) // SR)]:
        s0, s1 = map(float, r.split("-")); W = [w for w in W if not s0 <= w["s"] < s1]
        for s in m.transcribe(a[int(s0 * SR):int(s1 * SR)], word_timestamps=True, condition_on_previous_text=False)[0]:
            print(f"{s.start + s0:.1f}-{s.end + s0:.1f} {s.text}", flush=True); W += [dict(w=w.word.strip(), s=round(w.start + s0, 2), e=round(w.end + s0, 2)) for w in s.words]
    json.dump(sorted(W, key=lambda w: w["s"]), open(name + ".words.json", "w"))


def tighten(a, s, e, mn, keep=.2, thr=-48):
    n = int((e - s) / .05); L = [k for k in range(n) if 20 * np.log10(np.sqrt((a[int((s + k * .05) * SR):int((s + k * .05 + .05) * SR)] ** 2).mean()) + 1e-6) > thr]
    out, st, pr = [], L[0], L[0]
    for k in L[1:]:
        if (k - pr) * .05 > mn: out.append((st, pr)); st = k
        pr = k
    return [p for p in ((round(max(s + x * .05 - keep, s - .05), 2), round(s + (y + 1) * .05 + keep, 2)) for x, y in out + [(st, pr)]) if p[1] - p[0] > .45]


def main():
    P = json.load(open(sys.argv[1])); out = sys.argv[2]
    sys.path.insert(0, HERE); import value_gate, share_gate; value_gate.enforce(P); share_gate.enforce(P)   # RULE 48 + 51: no value = no reel, before any work
    a = np.fromfile(P["audio"], np.float32); W = json.load(open(P["words"])); pieces, words = [], []
    base = os.path.splitext(out)[0]
    for i, (s, e, x) in enumerate(P["ranges"]):
        f = f"{base}_f{s:.2f}.mov"
        if not os.path.exists(f):
            subprocess.run([sys.executable, os.path.join(HERE, "follow.py"), P["src"], str(max(s - .7, 0)), str(e + .9), f, "--x", str(x), "--face", str(P.get("face", .2)), "--height", str(P.get("height", 1)), "--top", str(P.get("top", 0)), "--xmax", str(P.get("xmax", 1))], check=True)
        q = tighten(a, s, e, max(P.get("pause", 1.0), .8)); pieces += [dict(src=f, t0=round(max(s - .7, 0), 2), s=u, e=v, crop="1080:1920:0:0", part=len(pieces)) for u, v in q]
        for w in W:
            if s - .1 <= w["s"] < e:
                w = dict(w)
                for (_, b1), (a2, _) in zip(q, q[1:]):
                    if b1 - .05 <= w["s"] < a2: w["s"] = round(a2 + .02, 2); w["e"] = max(w["e"], w["s"] + .15)
                w["s"] = max(w["s"], q[0][0]); words.append(w)
    S = dict(hold=1.7, end_len=1.7); S.update({k: v for k, v in P.items() if k not in ("src", "audio", "words", "ranges", "face", "height", "top", "pause", "xmax")}); S.update(pieces=pieces, words=words)
    json.dump(S, open(base + ".spec.json", "w"), indent=1); print(len(pieces), "pieces", round(sum(p["e"] - p["s"] for p in pieces), 1), "s", flush=True)
    if "--timeline" in sys.argv:                        # the clock for music, punch and cutaways: seconds of the FINISHED reel
        t = 0.0
        for q in pieces:
            print("%5.1f - %5.1f  %s" % (t, t + q["e"] - q["s"], " ".join(("%s@%.1f" % (w["w"], t + w["s"] - q["s"])) if k % 3 == 0 else w["w"] for k, w in enumerate(x for x in words if q["s"] - .06 <= x["s"] < q["e"] - .04)))); t += q["e"] - q["s"]
        return
    subprocess.run([sys.executable, os.path.join(HERE, "clean.py"), base + ".spec.json", out] + sys.argv[3:], check=True)


if __name__ == "__main__":
    listen(sys.argv[2], sys.argv[3], sys.argv[4:]) if sys.argv[1] == "--listen" else main()
