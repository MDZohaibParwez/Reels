#!/usr/bin/env python3
"""scan_long.py — transcript of a LONG source (podcast episode) in 10-min chunks, so it never runs out of memory.

    python3 tools/scan_long.py episode.mp4 scan.json [--model tiny.en] [--chunk 600]

2026-12-09 (LESSONS M70): whisper on a whole 85-min episode as one numpy array used 5.5 GB RSS and was OOM-killed
(7 GB box, a render running). Chunks of 600 s keep it < 1 GB. Output: [[start, end, text], ...] in source seconds,
rewritten after every chunk (a partial file is usable while it runs).
"""
import argparse, json, subprocess
import numpy as np
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--model", default="tiny.en"); ap.add_argument("--chunk", type=int, default=600)
a = ap.parse_args()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.src],
                           capture_output=True, text=True).stdout)
m = WhisperModel(a.model, device="cpu", compute_type="int8"); res = []
for s0 in range(0, int(dur) + 1, a.chunk):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(s0), "-t", str(a.chunk), "-i", a.src, "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(x, language="en", vad_filter=True)
    res += [(round(s0 + s.start, 1), round(s0 + s.end, 1), s.text.strip()) for s in segs]
    json.dump(res, open(a.out, "w"), indent=0); print("chunk", s0, "/", int(dur), flush=True)
