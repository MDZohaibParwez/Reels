"""Clip bridge (25 Dec 2026): the server brings only the seconds we asked for. Runs every 2 minutes as user zbot.
Reads vps_jobs.json from the Reels repo:  [{"id": "evy_1", "yt": "WnYgRL456ps", "start": 812, "end": 870}, ...]
Downloads that part with the owner's own signed-in YouTube session (finder.run fallback chain, no bot-check tricks) to
/opt/clipper/out/<id>.mp4, which the web server hands out at http://SERVER/clips/<id>.mp4. status.json says how it went.
Strict on purpose: only a YouTube video id, only numbers, at most 20 minutes a job, at most 40 jobs. Files go after 2 days."""
import glob, json, os, re, sys, time, urllib.request
sys.path.insert(0, "/opt/clipper"); import finder

OUT, JOBS = "/opt/clipper/out", "https://raw.githubusercontent.com/MDZohaibParwez/Reels/main/vps_jobs.json"


def main():
    os.makedirs(OUT, exist_ok=True); sf = os.path.join(OUT, "status.json"); S = json.load(open(sf)) if os.path.exists(sf) else {}
    jobs = json.loads(urllib.request.urlopen(JOBS + "?t=%d" % time.time(), timeout=30).read())[:40]
    for j in jobs:
        i, y, a, b = str(j.get("id", "")), str(j.get("yt", "")), j.get("start"), j.get("end")
        if not re.fullmatch(r"[a-z0-9_-]{2,60}", i) or not re.fullmatch(r"[A-Za-z0-9_-]{11}", y) or not all(isinstance(x, (int, float)) for x in (a, b)) or not 0 <= a < b <= a + 1200: continue
        f = os.path.join(OUT, i + ".mp4"); st = S.get(i, {})
        if os.path.exists(f) or st.get("tries", 0) >= 3: continue
        r = finder.run(finder.YTDLP + ["-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/bv*[height<=1080]+ba/b", "--merge-output-format", "mp4", "--download-sections", f"*{a}-{b}", "--force-keyframes-at-cuts",
                                       "-o", os.path.join(OUT, i + ".tmp.%(ext)s"), "https://www.youtube.com/watch?v=" + y])
        t = os.path.join(OUT, i + ".tmp.mp4"); ok = os.path.exists(t) and os.path.getsize(t) > 50000
        if ok: os.replace(t, f)
        S[i] = {"ok": ok, "tries": st.get("tries", 0) + 1, "at": time.ctime(), "mb": round(os.path.getsize(f) / 1e6, 1) if ok else 0, "error": "" if ok else r.stderr[-300:]}; json.dump(S, open(sf, "w"), indent=1)
    for o in glob.glob(OUT + "/*"):
        if not o.endswith("status.json") and time.time() - os.path.getmtime(o) > 2 * 86400: os.remove(o)
    S["_alive"] = time.ctime(); json.dump(S, open(sf, "w"), indent=1)


if __name__ == "__main__": main()
