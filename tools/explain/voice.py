#!/usr/bin/env python3
"""The narrator of our own explainers (RULE 52). Free voice that may be used for business: Qwen3-TTS, voice "Aiden" (Apache 2.0). Spare voice: Kokoro (Apache 2.0).
With "how" in plan.json (for the whole film or for one line) the big model (1.7B) speaks and does what the sentence says: "how": "Like a close friend telling a hard truth late at night: calm, low, warm, with real pauses." Without "how" the small one (0.6B) speaks.
(ElevenLabs free plan = no commercial use, so never for this page.)
python3 tools/explain/voice.py REELDIR [--takes 2]      reads REELDIR/plan.json -> writes voice.wav + cues.json (second of every word)
plan.json "lines": [{"show": [["spoken words", "words on screen"], ...], "gap": 0.16, "take": 11}]   gap = silence before the line, take = fixed seed (else the clearest take wins)
"blocks": [{"lines": [0, 7], "how": "...", "take": 11}, ...] = these lines are spoken in ONE breath and cut apart afterwards. Always use it for a story: spoken line by line the voice jumps up and down like different people (26 Dec: 92 to 212 Hz), in one breath it stays one person.
"tempo": 1.08, "max_pause": 0.28, "tail": 0.6. First start on a new machine: about 3 minutes of setup; then 5-6 seconds of work per second of voice (both models)."""
import difflib, hashlib, json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.expanduser("~/.cache/explain"); VENV, SR = HOME + "/v", 48000; MODEL = {False: (HOME + "/qwen06", "Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice"), True: (HOME + "/qwen17", "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice")}
MAKE = '''
import sys, json, torch, soundfile as sf, os
torch.set_num_threads(os.cpu_count() or 2)
from qwen_tts import Qwen3TTSModel
m = Qwen3TTSModel.from_pretrained(sys.argv[1], device_map="cpu", dtype=torch.bfloat16 if "17" in sys.argv[1] else torch.float32)
for text, speaker, seed, out, how in json.loads(sys.argv[2]):
    torch.manual_seed(seed); w, sr = m.generate_custom_voice(text=text, language="English", speaker=speaker, **({"instruct": how} if how else {})); sf.write(out, w[0], sr); print("take", os.path.basename(out), round(len(w[0]) / sr, 1), "s", flush=True)
'''


def setup(big=False):
    folder, name = MODEL[big]
    if not os.path.exists(VENV + "/ok"):
        os.makedirs(HOME, exist_ok=True); sh = lambda *a: subprocess.run(a, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); uv = subprocess.run(["which", "uv"], capture_output=True, text=True).stdout.strip()
        if not uv: sh(sys.executable, "-m", "pip", "install", "--break-system-packages", "-q", "uv"); uv = "uv"
        sh(uv, "venv", "-q", "--clear", "-p", "3.12", VENV); py = VENV + "/bin/python"; sh(uv, "pip", "install", "-q", "-p", py, "torch", "torchaudio", "--index-url", "https://download.pytorch.org/whl/cpu"); sh(uv, "pip", "install", "-q", "-p", py, "qwen-tts", "soundfile", "setuptools<81"); open(VENV + "/ok", "w").write("ok")
    if not os.path.exists(folder + "/ok"):
        subprocess.run([VENV + "/bin/python", "-c", "from huggingface_hub import snapshot_download as d; d(%r, local_dir=%r)" % (name, folder)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); open(folder + "/ok", "w").write("ok")


def read(f, sr=SR, af=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f] + (["-af", af] if af else []) + ["-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True); return np.frombuffer(r.stdout, np.float32).copy()


def write(f, x, sr=SR): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", f], input=np.asarray(x, np.float32).tobytes(), check=True)


def tidy(x, longest):
    """No dead air: edges cut, every pause at most `longest` seconds, joined with a soft 12 ms fade."""
    b = SR // 100; e = np.sqrt((x[: len(x) // b * b].reshape(-1, b) ** 2).mean(1)) + 1e-7; db = 20 * np.log10(e); on = np.convolve(db > np.percentile(db, 95) - 38, np.ones(3), "same") >= 1; i = np.nonzero(on)[0]; a, z = max(0, i[0] - 2), min(len(on), i[-1] + 5); out = []; s = a; k = a
    while k < z:
        if not on[k]:
            j = k
            while j < z and not on[j]: j += 1
            if (j - k) / 100 > longest: h = int(longest * 50); out.append(x[s * b:(k + h) * b]); s = j - h
            k = j
        else: k += 1
    out.append(x[s * b:z * b]); y = out[0]; n = int(.012 * SR)
    for q in out[1:]: f = np.linspace(0, 1, n); y = np.concatenate([y[:-n], y[-n:] * (1 - f) + q[:n] * f, q[n:]])
    f = int(.006 * SR); y = y.copy(); y[:f] *= np.linspace(0, 1, f); y[-f * 4:] *= np.linspace(1, 0, f * 4); return y


BAND = [100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000, 12500]
# average speech in third-octave bands (Byrne 1994), with 2-3 dB more between 2 and 5 kHz so that every word is clear on a phone
SPEECH = [54, 58, 60, 62, 61, 61, 62, 62, 60.5, 57, 54, 53.5, 53, 51, 51, 50, 48.5, 47, 46, 45, 44, 41]
def tone(y, most=6.5):
    """brings the voice to the tone of natural speech: compares its bands with SPEECH, turns each at most `most` dB, no phase change"""
    n = 8192; w = np.hanning(n); F = [np.abs(np.fft.rfft(y[i:i + n] * w)) ** 2 for i in range(0, len(y) - n, n // 2)]; E = np.array([p.sum() for p in F]); P = np.mean([p for p, e in zip(F, E) if e > np.percentile(E, 90) * .02], 0); f = np.fft.rfftfreq(n, 1 / SR); L = np.array([10 * np.log10(P[(f > c / 1.122) & (f < c * 1.122)].sum() + 1e-12) for c in BAND])
    S = np.array(SPEECH, float); q = slice(6, 11); g = np.clip(((S - S[q].mean()) - (L - L[q].mean())) * .85, -most, most); g = np.convolve(np.pad(g, 1, mode="edge"), [.25, .5, .25], "valid"); m = len(y); k = np.fft.rfftfreq(m, 1 / SR); z = np.fft.irfft(np.fft.rfft(y) * 10 ** (np.interp(np.log(np.maximum(k, 20)), np.log(BAND), g) / 20), m)
    print("tone:", " ".join("%d:%+.0f" % (c, x) for c, x in zip(BAND, g) if abs(x) >= 1.5) or "natural already"); return z.astype(np.float32)


_W = {}
def ears(x16, prompt=None):
    from faster_whisper import WhisperModel
    if "m" not in _W: _W["m"] = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 2)
    s, _ = _W["m"].transcribe(x16, language="en", beam_size=5, word_timestamps=True, initial_prompt=prompt); return [w for q in s for w in q.words]


norm = lambda w: re.sub(r"[^a-z0-9$%]", "", w.lower())


def times(x, words):
    """Second of every script word: matched words from the listener, words in between by their length."""
    x16 = np.interp(np.arange(0, len(x), 3), np.arange(len(x)), x).astype(np.float32); H = ears(x16, " ".join(words)); a, b = [norm(w) for w in words], [norm(h.word) for h in H]; T = [None] * len(words)
    for i, j, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(n): T[i + k] = (H[j + k].start, H[j + k].end)
    i = 0; dur = len(x) / SR
    while i < len(T):
        if T[i] is None:
            j = i
            while j < len(T) and T[j] is None: j += 1
            s = T[i - 1][1] if i else 0.0; e = T[j][0] if j < len(T) else dur; L = [len(a[k]) + 2 for k in range(i, j)]; u = s
            for k in range(i, j): v = u + (e - s) * L[k - i] / sum(L); T[k] = (u, v); u = v
            i = j
        else: i += 1
    miss = [w for w, q in zip(words, a) if q not in b]; return [(round(float(s), 3), round(float(min(e, dur)), 3)) for s, e in T], miss


def speak(jobs):
    """jobs = {False: [...small model], True: [...big model]}, one entry = [text, voice, seed, file, how]"""
    for big, j in jobs.items():
        j = [x for x in j if not os.path.exists(x[3])]
        if j: setup(big); subprocess.run([VENV + "/bin/python", "-c", MAKE, MODEL[big][0], json.dumps(j)], check=True, stderr=subprocess.DEVNULL)


def in_one_breath(P, n, who, K):
    """lines of a block come out of one take: spoken together, then cut at the quietest place between two lines. -> {line number: file}"""
    out = {}; text = lambda i: " ".join(p[0] for p in P["lines"][i]["show"]); J = []
    for b in P.get("blocks", []):
        a, z = b["lines"]; how = b.get("how", P.get("how", "")); t = " ".join(text(i) for i in range(a, z + 1)); h = hashlib.md5((who + how + t).encode()).hexdigest()[:10]; J.append((b, a, z, how, t, h, [(s, os.path.join(K, "%s_%s_%d.wav" % (h, who, s))) for s in ([b["take"]] if "take" in b else [11 + 12 * i for i in range(n)])]))
    speak({big: [[t, who, s, g, how] for b, a, z, how, t, h, F in J if bool(how) == big for s, g in F] for big in (False, True)})
    for b, a, z, how, t, h, F in J:
        best = None
        for s, g in F:
            x = read(g); T, miss = times(x, t.split()); cost = len(miss); print("   block %d-%d take %d: %.1f s%s" % (a, z, s, len(x) / SR, "  not heard: %s" % miss if miss else ""), flush=True)
            if best is None or cost < best[0]: best = (cost, x, T, s)
        _, x, T, s = best; k = SR // 100; e = np.convolve((x[: len(x) // k * k].reshape(-1, k) ** 2).mean(1), np.ones(3) / 3, "same"); cut, i = [0], 0
        for l in range(a, z):
            i += len(text(l).split()); u, v = int(max(T[i - 1][1] - .06, T[i - 1][0] + .05) * 100), int((T[i][0] + .04) * 100); v = max(v, u + 3); cut.append((u + int(np.argmin(e[u:v]))) * k)
        cut.append(len(x))
        for l in range(a, z + 1): out[l] = os.path.join(K, "%s_%s_%d_L%d.wav" % (h, who, s, l)); write(out[l], x[cut[l - a]:cut[l - a + 1]])
    return out


def main():
    d = sys.argv[1]; P = json.load(open(d + "/plan.json"))
    sys.path.insert(0, os.path.dirname(HERE)); import share_gate; r = share_gate.own_topic(P)       # M141: topic gate BEFORE the slow voice work
    if r: sys.exit("STOP " + r)
    n = int(sys.argv[sys.argv.index("--takes") + 1]) if "--takes" in sys.argv else P.get("takes", 2); who = P.get("voice", "Aiden"); K = os.path.join(HOME, "takes"); os.makedirs(K, exist_ok=True); jobs, L = {False: [], True: []}, []; one = in_one_breath(P, n, who, K)
    for i, q in enumerate(P["lines"]):
        t = " ".join(p[0] for p in q["show"]); how = q.get("how", P.get("how", "")); seeds = [q["take"]] if "take" in q else [11 + 12 * i for i in range(n)]; f = [os.path.join(K, "%s_%s_%d.wav" % (hashlib.md5((who + how + t).encode()).hexdigest()[:10], who, s)) for s in seeds]; f = [one[i]] if i in one else f; L.append((q, t, f)); jobs[bool(how)] += [[t, who, s, g, how] for s, g in zip(seeds, f)]
    speak(jobs)
    out, W, S, t0 = [], [], [], P.get("lead", .08); out.append(np.zeros(int(t0 * SR), np.float32))
    for i, (q, text, files) in enumerate(L):
        words = text.split(); best = None
        for f in files:
            x = tidy(read(f, af="rubberband=tempo=%.3f:pitchq=quality:formant=preserved" % P.get("tempo", 1.08)), q.get("max_pause", P.get("max_pause", .28))); T, miss = times(x, words); cost = len(miss) * 1.0 + len(x) / SR * .12
            if best is None or cost < best[0]: best = (cost, x, T, miss, f)
        _, x, T, miss, f = best; g = q.get("gap", .16) if i else 0; out.append(np.zeros(int(g * SR), np.float32)); t0 += int(g * SR) / SR; x = x / max(1e-6, np.sqrt((x ** 2).mean())) * .08
        W += [dict(w=w, s=round(t0 + s, 3), e=round(t0 + e, 3)) for w, (s, e) in zip(words, T)]; S.append(dict(s=round(t0 + T[0][0], 3), e=round(t0 + len(x) / SR, 3))); out.append(x); t0 += len(x) / SR; print("%d  %5.2f - %5.2f  %s  %s%s" % (i, S[-1]["s"], S[-1]["e"], os.path.basename(f), text[:60], "   NOT HEARD: %s" % miss if miss else ""), flush=True)
    dur = round((t0 + P.get("tail", .6)) * 30) / 30; y = np.concatenate(out); y = np.pad(y, (0, max(0, int(dur * SR) - len(y))))[: int(dur * SR)]; y = tone(y) if P.get("tone", True) else y; write(d + "/voice.wav", y / max(1e-6, np.abs(y).max()) * .9); json.dump(dict(dur=dur, lines=S, words=W), open(d + "/cues.json", "w")); print("voice.wav %.2f s, %d words, %.0f words a minute" % (dur, len(W), len(W) / dur * 60))


if __name__ == "__main__": main()
