"""Middle-class value finder (owner 21 Dec 2026, target 1M views in 18 days).
Searches YouTube for long Hindi/Hinglish videos where a real person shows HOW they earn, save, learn or fix
something ("ye banda kar raha hai toh main bhi kar sakta hoon"), ranks by views per day, downloads the top ones
(<=1080p) and pushes them to Google Drive (rclone remote 'gdrive:ReelsRaw') for the reels machine.
Order of trust: 1) campaign sources (sources.txt, one URL per line, paid/allowed) 2) search results.
Run: python finder.py [--dry] [--top 6]"""
import argparse, json, os, subprocess, sys, time, glob

BASE = "/opt/clipper"
YTDLP = [os.path.join(BASE, "venv/bin/yt-dlp"), "--no-warnings", "--ignore-errors"]
QUERIES = [
    # owner 22 Dec: ENGLISH reels - FB audience is USA 41 %, South Africa 17 %, India 10 %, Nigeria 7 %, UK 6 %.
    # Middle-class value: "he did it, so can I" / "I learned something real".
    "how I paid off debt on a normal salary podcast", "side hustle that actually worked interview", "how I built a business from zero podcast",
    "money mistakes middle class families make", "how to save money on a low income interview", "first million story podcast interview",
    "skills that pay without a degree interview", "how I got my first client freelancing podcast", "real estate on a small budget podcast",
    "investing for beginners interview podcast", "AI tools to make money real story", "career change at 30 story podcast",
    "frugal habits millionaires interview", "teen entrepreneur how he got rich interview", "job vs business honest podcast",
]
MIN_VIEWS, MIN_DUR, MAX_DUR, MAX_AGE_DAYS = 100_000, 6 * 60, 3 * 3600, 365


def run(cmd):
    """Owner 22 Dec: videos must never stop. Fallback chain: 1) plain 2) cookies.txt 3) cookies straight from the VPS
    browser's own YouTube login (chromium profile). First one that works is used."""
    tries = [[]]
    if os.path.exists(os.path.join(BASE, "cookies.txt")): tries.append(["--cookies", os.path.join(BASE, "cookies.txt")])
    for prof in ("/home/zbot/.config/chromium", "/home/zbot/.config/google-chrome"):
        if os.path.isdir(prof): tries.append(["--cookies-from-browser", "chromium:" + prof if "chromium" in prof else "chrome:" + prof])
    r = None
    for extra in tries:
        r = subprocess.run(cmd[:1] + extra + cmd[1:], capture_output=True, text=True)
        if r.returncode == 0 or "not a bot" not in r.stderr and "Sign in to confirm" not in r.stderr: return r
        print("YouTube bot-check -> next fallback")
    open(os.path.join(BASE, "logs", "BOTCHECK_ALERT"), "w").write(time.ctime() + "\n")   # seen by the daily review -> owner told
    return r


def search(q, n=25):
    r = run(YTDLP + ["--dump-json", "--skip-download", f"ytsearch{n}:{q}"])
    out = []
    for line in r.stdout.splitlines():
        try: v = json.loads(line)
        except ValueError: continue
        out.append(v)
    if r.returncode and not out: print("search fail:", q, r.stderr[-300:])
    return out


def score(v):
    views, dur = v.get("view_count") or 0, v.get("duration") or 0
    up = v.get("upload_date") or "20000101"
    age = max((time.time() - time.mktime(time.strptime(up, "%Y%m%d"))) / 86400, 1)
    if views < MIN_VIEWS or not (MIN_DUR <= dur <= MAX_DUR) or age > MAX_AGE_DAYS: return 0
    if v.get("is_live") or v.get("was_live"): return 0
    return views / age


def drive_cleanup(keep_days=3):
    """Owner 22 Dec: Drive storage is Claude's job. Only touches folders INSIDE ReelsRaw that this finder made
    (names YYYY-MM-DD): moves ones older than keep_days to Drive trash (recoverable 30 days). Logs Drive usage."""
    dirs = subprocess.run(["rclone", "lsf", "gdrive:ReelsRaw", "--dirs-only"], capture_output=True, text=True).stdout.split()
    for d in dirs:
        d = d.rstrip("/")
        try: age = (time.time() - time.mktime(time.strptime(d, "%Y-%m-%d"))) / 86400
        except ValueError: continue
        if age > keep_days:
            subprocess.run(["rclone", "delete", f"gdrive:ReelsRaw/{d}", "--rmdirs"]); print("drive cleanup: trashed ReelsRaw/" + d)
    about = subprocess.run(["rclone", "about", "gdrive:", "--json"], capture_output=True, text=True).stdout
    try:
        a = json.loads(about); print(f"drive used {a.get('used', 0) / 1e9:.1f} GB of {a.get('total', 0) / 1e9:.1f} GB")
    except ValueError: pass


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dry", action="store_true"); ap.add_argument("--top", type=int, default=6)
    a = ap.parse_args()
    seen_f = os.path.join(BASE, "seen.json"); seen = set(json.load(open(seen_f))) if os.path.exists(seen_f) else set()
    pool = {}
    src_f = os.path.join(BASE, "sources.txt")
    for u in (open(src_f).read().split() if os.path.exists(src_f) else []):
        pool[u] = {"url": u, "title": "campaign source", "score": 1e12, "channel": "campaign"}
    for q in QUERIES:
        for v in search(q):
            s = score(v); vid = v.get("id")
            if s and vid not in seen:
                pool.setdefault(vid, {"url": f"https://www.youtube.com/watch?v={vid}", "title": v.get("title"), "score": s,
                                      "channel": v.get("channel"), "views": v.get("view_count"), "dur": v.get("duration"), "q": q})
    best, per_ch = [], {}
    for x in sorted(pool.values(), key=lambda x: -x["score"]):
        if per_ch.get(x["channel"], 0) >= 2: continue          # variety: max 2 per channel a day
        per_ch[x["channel"]] = per_ch.get(x["channel"], 0) + 1; best.append(x)
        if len(best) >= a.top: break
    day = time.strftime("%Y-%m-%d"); json.dump(best, open(os.path.join(BASE, f"candidates_{day}.json"), "w"), indent=1, ensure_ascii=False)
    for x in best: print(f"{x['score']:>10.0f}/day  {x.get('views')}  {x['channel']}  {x['title']}")
    if a.dry: return
    outdir = os.path.join(BASE, "raw", day); os.makedirs(outdir, exist_ok=True)
    for x in best:
        r = run(YTDLP + ["-f", "bv*[height<=1080]+ba/b[height<=1080]", "--merge-output-format", "mp4", "--write-info-json",
                         "--write-auto-subs", "--sub-langs", "hi,en", "-o", os.path.join(outdir, "%(id)s.%(ext)s"), x["url"]])
        print("downloaded" if r.returncode == 0 else "FAIL " + r.stderr[-200:], x["url"])
        seen.add(x["url"].split("=")[-1])
    json.dump(sorted(seen), open(seen_f, "w"))
    json.dump(best, open(os.path.join(outdir, "candidates.json"), "w"), indent=1, ensure_ascii=False)
    if subprocess.run(["rclone", "listremotes"], capture_output=True, text=True).stdout.find("gdrive:") >= 0:
        subprocess.run(["rclone", "copy", outdir, f"gdrive:ReelsRaw/{day}", "--transfers", "2"])
        # owner OK 22 Dec ("haan kar"): ONLY the ReelsRaw folder is shared "anyone with link" so the cloud reels machine can read it
        link = subprocess.run(["rclone", "link", "gdrive:ReelsRaw"], capture_output=True, text=True).stdout.strip()
        if link: open(os.path.join(BASE, "drive_link.txt"), "w").write(link + "\n"); print("ReelsRaw link:", link)
        drive_cleanup()
    for old in glob.glob(os.path.join(BASE, "raw", "*")):         # keep disk free: 4 days only
        if time.time() - os.path.getmtime(old) > 4 * 86400: subprocess.run(["rm", "-rf", old])


if __name__ == "__main__":
    main()
