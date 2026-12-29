"""RULE 54: read WHOLE episodes before anything is cut. One hour of talk in about 2.5 minutes (faster-whisper tiny.en, straight from the show's podcast feed).
python3 tools/listen_episode.py list [N]            newest N episodes with number, date, guest (English guests from abroad first choice)
python3 tools/listen_episode.py read FO582 FO503    -> work/ep/FO582.txt : every line starts with its second (same clock as the YouTube video when both lengths agree)
python3 tools/listen_episode.py read FO233:Saloni    two episodes with one number in the feed: a word of the title picks the right one (file work/ep/FO233.txt)
python3 tools/listen_episode.py find FO582 "dad|father|died|cry|wife|divorce|friend|ashamed"      lines that touch people
python3 tools/listen_episode.py show FO582 7780 7940                                             the passage in one piece
Never commit the texts (the repo is public, the words belong to the show): work/ is ignored by git."""
import html, json, os, re, subprocess, sys
FEED = "https://anchor.fm/s/f5347ab0/podcast/rss"; W = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work", "ep")


def feed():
    f = os.path.join(W, "feed.xml"); os.makedirs(W, exist_ok=True); import time
    if not os.path.exists(f) or time.time() - os.path.getmtime(f) > 86400: subprocess.run(["curl", "-sL", "-m", "120", "-o", f, FEED], check=True)
    R = []; g = lambda p, x: (lambda m: html.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", m.group(1))).strip() if m else "")(re.search(p, x, re.S))
    for x in re.findall(r"<item>(.*?)</item>", open(f, errors="ignore").read(), re.S):
        t = g(r"<title>(.*?)</title>", x); e = re.search(r'<enclosure[^>]*url="([^"]+)"', x); n = re.search(r"FO\s?(\d+)", t); R.append(dict(n="FO" + n.group(1) if n else "", t=t, d=g(r"<pubDate>(.*?)</pubDate>", x)[5:16], du=g(r"<itunes:duration>(.*?)</itunes:duration>", x), mp3=html.unescape(e.group(1)) if e else ""))
    return R


def read(ids):
    from faster_whisper import WhisperModel; import soundfile as sf
    R = {r["n"]: r for r in feed()}; M = WhisperModel("tiny.en", device="cpu", compute_type="int8", cpu_threads=2)
    F = feed()
    for k in ids:
        k, _, word = k.partition(":")
        if word: R[k] = next(r for r in F if r["n"] == k and word.lower() in r["t"].lower())
        o = os.path.join(W, k + ".txt")
        if os.path.exists(o): print(k, "is already read"); continue
        mp, wv = os.path.join(W, k + ".mp3"), os.path.join(W, k + ".wav"); subprocess.run(["curl", "-sL", "-m", "900", "-o", mp, R[k]["mp3"]], check=True)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp], capture_output=True, text=True).stdout); s = 0; f = open(o + ".part", "w"); f.write("# %s | %s | %.0f s\n" % (k, R[k]["t"], dur))
        while s < dur:                                              # ten minutes at a time, a whole episode does not fit into the memory
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-t", "600", "-i", mp, "-ar", "16000", "-ac", "1", wv]); a, _ = sf.read(wv, dtype="float32")
            for x in M.transcribe(a, beam_size=1, vad_filter=True, condition_on_previous_text=False)[0]: f.write("%d %s\n" % (s + x.start, x.text.strip()))
            f.flush(); s += 600
        f.close(); os.replace(o + ".part", o); os.remove(mp); os.remove(wv); print(k, round(dur), "s read ->", o, flush=True)


if __name__ == "__main__":
    a = sys.argv[1:] or ["-h"]; L = lambda k: [(int(x.split(" ", 1)[0]), x.split(" ", 1)[1].rstrip()) for x in open(os.path.join(W, k + ".txt")) if x[0].isdigit() and " " in x]
    if a[0] == "list": [print(r["n"], r["d"], r["du"], r["t"][:140]) for r in feed()[: int(a[1]) if len(a) > 1 else 60]]
    elif a[0] == "read": read(a[1:])
    elif a[0] == "find": [print(t, x[:190]) for t, x in L(a[1]) if re.search(a[2], x, re.I)]
    elif a[0] == "show": print(" ".join("[%d] %s" % q for q in L(a[1]) if int(a[2]) <= q[0] <= int(a[3])))
    else: print(__doc__)
