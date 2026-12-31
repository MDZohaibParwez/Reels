#!/usr/bin/env python3
"""Second source for the line (31 Dec 2026, M153): YouTube videos whose uploader chose the CREATIVE COMMONS licence (reuse allowed, CC BY).
Owner 31 Dec 11:27: the page may never run dry again. Figuring Out is nearly read out for women + heartbreak in English.
python3 tools/cc_find.py "engineer your life heartbreak" ["more words" ...]     long talks from YouTube's own Creative Commons filter
python3 tools/cc_find.py proof VIDEOID "exact title"                             the licence proof put_clip wants: the id must come out of that filter
python3 tools/cc_find.py jobs NAME VIDEOID SECONDS                               whole talk in 20 minute pieces into vps_jobs.json (then push)
python3 tools/cc_find.py read NAME                                               pieces from the server -> work/ep/NAME.txt, seconds = YouTube clock; then listen_episode.py find / show NAME
YouTube answers 403 now and then: the search is repeated a few times, nothing else (no bot-check tricks)."""
import json, os, re, subprocess, sys, time, urllib.parse
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = os.path.join(R, "work", "ep"); SRV = "http://191.215.55.9/clips/"


def search(q, n=20):
    q = " ".join(re.findall(r"[A-Za-z0-9']+", q))          # a dash or quote in a title is a search operator for YouTube
    u = "https://www.youtube.com/results?search_query=%s&sp=EgIwAQ%%3D%%3D" % urllib.parse.quote_plus(q)
    for t in range(6):
        p = subprocess.run(["yt-dlp", "--flat-playlist", "-I", "1:%d" % n, u, "--print", "%(id)s\t%(title)s\t%(channel)s\t%(duration)s\t%(view_count)s"], capture_output=True, text=True)
        o = [l.split("\t") for l in p.stdout.splitlines() if l.count("\t") == 4]
        if o: return o
        time.sleep(4 + 3 * t)
    return []


def read(name):
    from faster_whisper import WhisperModel
    os.makedirs(W, exist_ok=True); J = [j for j in json.load(open(os.path.join(R, "vps_jobs.json"))) if j["id"].startswith("cc-%s-" % name)]; assert J, "no jobs for " + name
    M = WhisperModel("tiny.en", device="cpu", compute_type="int8", cpu_threads=2); o = os.path.join(W, name + ".txt"); f = open(o + ".part", "w")
    for j in sorted(J, key=lambda j: j["start"]):
        wv = os.path.join(W, j["id"] + ".wav")           # only the sound is kept: the disk here is small
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRV + j["id"] + ".mp4", "-vn", "-ar", "16000", "-ac", "1", wv], capture_output=True, text=True)
        if r.returncode: sys.exit("%s is not on the server yet: %s" % (j["id"], r.stderr[-150:]))
        import soundfile as sf
        L = sf.info(wv).frames
        for s in range(0, L, 9600000):
            a, _ = sf.read(wv, start=s, frames=9600000, dtype="float32")
            for x in M.transcribe(a, beam_size=1, vad_filter=True, condition_on_previous_text=False)[0]: f.write("%d %s\n" % (j["start"] + s / 16000 + x.start, x.text.strip()))
            f.flush()
        os.remove(wv)
    f.close(); os.replace(o + ".part", o); print("read ->", o)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "proof":
        rs = search(a[2], 20); ok = any(r[0] == a[1] for r in rs)
        if not rs: sys.exit("YouTube did not answer, try again in a few minutes")
        print("CC BY: YES, listed under YouTube's Creative Commons filter" if ok else "NOT PROVED: do not use"); sys.exit(0 if ok else 1)
    if a[0] == "jobs":
        p = os.path.join(R, "vps_jobs.json"); J = json.load(open(p)); n, y, d = a[1].lower(), a[2], int(a[3])
        for s in range(0, d, 1200): J.append({"id": "cc-%s-%02d" % (n, s // 1200), "yt": y, "start": s, "end": min(d, s + 1200)})
        J = J[-24:]; json.dump(J, open(p, "w"), indent=1); print(len(J), "jobs in the list (newest 24 stay, the server takes 40)"); sys.exit()
    if a[0] == "read": read(a[1].lower()); sys.exit()
    seen = set()
    for q in a:
        for r in search(q):
            if r[0] in seen or not r[3].replace(".", "").isdigit() or float(r[3]) < 600: continue
            seen.add(r[0]); print(" | ".join(r))
