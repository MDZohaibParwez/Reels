#!/usr/bin/env python3
"""STANDARD.md 5: are the words on the picture there when they are spoken, and are they the right words?
python3 tools/sync_check.py FILE.mp4 [SPEC.json]        SPEC = what tools/podcast.py / clean.py wrote next to the film (FILE.spec.json)
A second listener (whisper) hears the FINISHED film with its music and is compared with the caption times. Prints the middle difference, every word that is
more than 0.25 s away and every word he heard differently: listen to those places yourself, the machine can be wrong too."""
import difflib, json, os, re, statistics, subprocess, sys


def check(f, spec=None, model="small.en"):
    import numpy as np
    from faster_whisper import WhisperModel
    S = json.load(open(spec or os.path.splitext(f)[0] + ".spec.json")); n = lambda t: re.sub(r"[^a-z0-9']", "", t.lower()); A = []; t0 = 0.0
    for p in S["pieces"]:                                # the same way as clean.py: source seconds -> seconds of the finished film
        A += [dict(w=q["w"], s=t0 + max(q["s"] - p["s"], 0), e=t0 + min(q["e"], p["e"]) - p["s"]) for q in S["words"] if p["s"] - .06 <= q["s"] < p["e"] - .04 and n(q["w"])]; t0 += round((p["e"] - p["s"]) * 30) / 30
    y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    seg, _ = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=2).transcribe(y, language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    B = [dict(w=w.word.strip(), s=w.start, e=w.end) for q in seg for w in (q.words or []) if n(w.word)]
    m = difflib.SequenceMatcher(None, [n(w["w"]) for w in A], [n(w["w"]) for w in B], autojunk=False); d, far, diff = [], [], []
    for tag, a, b, c, e in m.get_opcodes():
        if tag == "equal":
            for i, k in zip(range(a, b), range(c, e)): x = A[i]["s"] - B[k]["s"]; d.append(x); far.append((A[i]["w"], round(A[i]["s"], 2), round(B[k]["s"], 2))) if abs(x) > .25 else None
        else: diff.append((round((A[a]["s"] if a < len(A) else A[-1]["e"]), 2), "caption: " + " ".join(w["w"] for w in A[a:b]), "heard: " + " ".join(w["w"] for w in B[c:e])))
    return dict(words=len(A), matched=len(d), middle=round(statistics.median(d), 3) if d else None, far=far, differs=diff)


if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    r = check(*sys.argv[1:3]); print("%d words, %d heard the same, middle difference %+.2f s (minus = the word is on the picture early)" % (r["words"], r["matched"], r["middle"] or 0))
    for w, a, b in r["far"]: print("  far: %-14s on the picture %.2f, heard %.2f" % (w, a, b))
    for t, a, b in r["differs"]: print("  differs at %.2f  %s | %s" % (t, a, b))
