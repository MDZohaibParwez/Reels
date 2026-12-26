#!/usr/bin/env python3
"""Is a clip CRISP? (RULE 53, his words 26 Dec 2026: "jo bhi part nikalo interesting hona chahiye, crisp crisp, ki log dekhe turant ruk ke. Reel kisi ki bhi ho, logon ko fark nahi padta.")
python3 tools/crisp.py FILE [FILE ...] [--gate]
Listens to the finished file and says: length, when the first word comes, the first sentence and when it ends, words a second, every hole without words, how much of the clip is talk.
--gate: exit 1 when a clip is not crisp (limits = the clips that worked, see RULE 53). The end picture (last 2 s) does not count as a hole."""
import json, os, re, subprocess, sys
import numpy as np

LIMIT = dict(start=.45, first_sentence=4.2, wps=2.45, hole=1.0, holes=1.6, length=36)
_M = []
def words(f):
    if not _M:
        from faster_whisper import WhisperModel
        _M.append(WhisperModel("small.en", compute_type="int8", cpu_threads=2))
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    return [(w.word.strip(), float(w.start), float(w.end)) for s in _M[0].transcribe(x, word_timestamps=True, beam_size=3, condition_on_previous_text=False)[0] for w in s.words], len(x) / 16000


def look(f):
    W, dur = words(f)
    if not W: return dict(file=os.path.basename(f), length=round(dur, 1), text="", crisp=False, why=["nobody talks"])
    end = next((i for i, w in enumerate(W) if re.search(r"[.!?]$", w[0]) and i >= 2), len(W) - 1); last = min(dur - 2.0, W[-1][2]) if W[-1][2] < dur - .5 else W[-1][2]
    hole = [(round(a[2], 1), round(b[1] - a[2], 2)) for a, b in zip(W, W[1:]) if b[1] - a[2] > .55]; r = dict(file=os.path.basename(f), length=round(dur, 1), start=round(W[0][1], 2), first_sentence=round(W[end][2], 1), wps=round(len(W) / max(1, W[-1][2] - W[0][1]), 2), hole=max([h for _, h in hole] + [0]), holes=round(sum(h for _, h in hole), 1), at=hole, first=" ".join(w[0] for w in W[: end + 1]), text=" ".join(w[0] for w in W))
    why = []
    if r["start"] > LIMIT["start"]: why.append("first word only at %.1f s" % r["start"])
    if r["first_sentence"] > LIMIT["first_sentence"]: why.append("first sentence ends only at %.1f s" % r["first_sentence"])
    if r["wps"] < LIMIT["wps"]: why.append("slow: %.2f words a second" % r["wps"])
    if r["hole"] > LIMIT["hole"]: why.append("hole of %.1f s without a word" % r["hole"])
    if r["holes"] > LIMIT["holes"]: why.append("%.1f s of holes in all" % r["holes"])
    if r["length"] > LIMIT["length"]: why.append("%.0f s long" % r["length"])
    return dict(r, crisp=not why, why=why)


if __name__ == "__main__":
    A = [a for a in sys.argv[1:] if not a.startswith("--")]; bad = 0
    if not A: sys.exit(__doc__)
    for f in A:
        r = look(f); bad += not r["crisp"]; print("%-34s %s %4.1f s | word 1 at %.2f | sentence 1 until %.1f | %.2f words/s | holes %.1f (longest %.1f) | %s" % (r["file"][11:45], "CRISP" if r["crisp"] else "SLOW ", r["length"], r.get("start", 9), r.get("first_sentence", 9), r.get("wps", 0), r.get("holes", 0), r.get("hole", 0), "; ".join(r["why"]))); print("      " + r["text"][:420], flush=True)
    sys.exit(1 if bad and "--gate" in sys.argv else 0)
