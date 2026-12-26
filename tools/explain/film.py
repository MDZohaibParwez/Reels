#!/usr/bin/env python3
"""Films a reel folder (reel.js + cues.json) frame by frame: python3 tools/explain/film.py REELDIR OUT.mp4 [--frames 0.1,3,...] [--from a --to b] [--patch a-b] [--sounds]
--frames = only stills (OUT_0.10.jpg ...), look at these BEFORE the full film. --sounds = print the sound cues that reel.js names."""
import base64, functools, http.server, json, os, subprocess, sys, threading, time
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); FONTS = os.path.join(os.path.dirname(HERE), "fonts"); FPS = 30


def serve(reel):
    class Q(http.server.SimpleHTTPRequestHandler):
        def translate_path(s, p):
            p = p.split("?")[0].lstrip("/"); root = reel if p.startswith("reel/") else FONTS if p.startswith("fonts/") else HERE; p = p.partition("/")[2] if root != HERE else p
            q = os.path.realpath(os.path.join(root, p)); return q if q.startswith(os.path.realpath(root)) else "/nonexistent"
        def end_headers(s): s.send_header("Cache-Control", "no-store"); super().end_headers()
        def log_message(s, *a): pass
    v = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Q); threading.Thread(target=v.serve_forever, daemon=True).start(); return v.server_address[1]


class Film:
    def __init__(s, reel):
        s.p = sync_playwright().start(); exe = "/usr/bin/google-chrome"
        s.b = s.p.chromium.launch(executable_path=exe if os.path.exists(exe) else None, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--no-sandbox"]); s.g = s.b.new_page(viewport={"width": 1080, "height": 1920}); s.err = []
        s.g.on("pageerror", lambda e: s.err.append(str(e)[:600])); s.g.on("console", lambda m: s.err.append(m.text[:400]) if m.type == "error" and "favicon" not in m.text and "404" not in m.text else None)
        s.g.goto("http://127.0.0.1:%d/page.html" % serve(os.path.abspath(reel)))
        try: s.g.wait_for_function("window.ready===true", timeout=90000)
        except Exception: sys.exit("PAGE ERROR: " + " | ".join(s.err))
    def shot(s, t, q=.97): return base64.b64decode(s.g.evaluate("([t,q])=>shot(t,q)", [t, q]))
    def beats(s): return s.g.evaluate("beats()")
    def close(s): s.b.close(); s.p.stop()


def frames_of(p): return int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True, check=True).stdout.strip().strip(","))


def main():
    a = sys.argv; reel, out = a[1], a[2] if len(a) > 2 and not a[2].startswith("--") else "x"; opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    f = Film(reel); dur = json.load(open(os.path.join(reel, "cues.json")))["dur"]
    if "--sounds" in a: print(json.dumps(f.beats())); return f.close()
    if "--frames" in a:
        for t in (float(x) for x in opt("--frames").split(",")): open("%s_%05.2f.jpg" % (os.path.splitext(out)[0], t), "wb").write(f.shot(t))
        return f.close()
    if "--patch" in a:                                                                       # film only these seconds again and put them into the finished film: --patch 0-4
        f.close(); x, y = opt("--patch").split("-"); x, y = int(float(x)), min(int(-(-float(y) // 1)), -(-dur // 1)); n0 = frames_of(out); q = out + ".new.mp4"; subprocess.run([sys.executable, os.path.abspath(__file__), reel, q, "--from", str(x), "--to", str(min(y, dur))], check=True); L = []
        for k, cut in enumerate((["-to", str(x)], None, ["-ss", str(y)])):
            if cut is None: L.append(q); continue
            if (k == 0 and x == 0) or (k == 2 and y >= dur): continue
            w = "%s.k%d.mp4" % (out, k); subprocess.run(["ffmpeg", "-y", "-v", "error"] + (cut if k == 2 else []) + ["-i", out] + (cut if k == 0 else []) + ["-c", "copy", "-avoid_negative_ts", "make_zero", w], check=True); L.append(w)
        open(out + ".txt", "w").write("".join("file '%s'\n" % os.path.abspath(p) for p in L)); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", out + ".txt", "-c", "copy", out + ".j.mp4"], check=True); n1 = frames_of(out + ".j.mp4")
        if n0 != n1: sys.exit("patch does not fit: %d frames before, %d after (an older film without a key picture every second? film it whole)" % (n0, n1))
        os.replace(out + ".j.mp4", out); [os.remove(p) for p in L + [out + ".txt"]]; return print("patched %d-%d s of" % (x, y), out)
    if "--from" not in a and int(opt("--jobs", 2)) > 1:                                      # parts side by side, joined without a second encode
        f.close(); n = int(opt("--jobs", 2)); N = round(dur * FPS); cut = [round(N * k / n) for k in range(n + 1)]; t0 = time.time(); parts = ["%s.p%d.mp4" % (out, k) for k in range(n)]
        R = [subprocess.Popen([sys.executable, os.path.abspath(__file__), reel, parts[k], "--from", repr(cut[k] / FPS), "--to", repr(cut[k + 1] / FPS)], stdout=subprocess.DEVNULL if k else None) for k in range(n)]
        if any([r.wait() for r in R]): sys.exit("a part of the film failed")
        open(out + ".txt", "w").write("".join("file '%s'\n" % os.path.abspath(p) for p in parts)); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", out + ".txt", "-c", "copy", out], check=True); [os.remove(p) for p in parts + [out + ".txt"]]; return print("filmed", out, "%d frames," % N, round(time.time() - t0), "s")
    i0, i1 = round(float(opt("--from", 0)) * FPS), round(float(opt("--to", dur)) * FPS); tmp = out + ".part.mp4"; t0 = time.time()
    e = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-g", str(FPS), "-keyint_min", str(FPS), "-sc_threshold", "0", "-pix_fmt", "yuv420p", "-r", str(FPS), "-video_track_timescale", "15360", tmp], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        e.stdin.write(f.shot(i / FPS))
        if (i - i0) % 150 == 149: print("%d / %d frames, %.2f s each" % (i - i0 + 1, i1 - i0, (time.time() - t0) / (i - i0 + 1)), flush=True)
    e.stdin.close(); f.close()
    if e.wait(): sys.exit("ffmpeg failed")
    os.replace(tmp, out); print("filmed", out, round(time.time() - t0), "s")


if __name__ == "__main__": main()
