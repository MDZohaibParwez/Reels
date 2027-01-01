#!/usr/bin/env python3
"""A whole podcast part (many cameras, split screens) turned upright, shot by shot (25 Dec 2026).
python3 tools/podcast.py upright IN.mp4 OUT.mp4      one face -> close-up on it, two faces -> one above the other. Leaves OUT.mp4.shots.json
python3 tools/podcast.py patch IN.mp4 UP.mp4 OUT.mp4 FIX.json     another crop for a few seconds (see patch below)
python3 tools/podcast.py words IN.mp4 NAME           exact words -> NAME.words.json + NAME.f32 (times = seconds of IN.mp4)
python3 tools/podcast.py make PLAN.json OUT.mp4 [--timeline] [--frames ...]
PLAN: {"src": upright file, "audio", "words", "ranges": [[start, end], ...] best line FIRST; [start, end, "keep"] = do not cut the silence (room for a note or a laugh), "value": {...}, "hook", "end", "srcs": [[from, to, file], ...] (other picture file for this part of the timeline), "crops": [[from, to, zoom, x0, y0], ...] (then "src" is the ORIGINAL 1920x1080 file, no upright step), or simply "shots": [[from, to, "wide"|"mid"|"close", "L"|"R" (which of two people), +-pixels sideways], ...] = framed from the real face (RULE 56), "bottom": source y below which something unwanted lies (mug, pop-up), ... every key of clean.py}
The picture is black behind the speakers, so clean.py's headroom gives an even place for the text. Always show the show's name ("credit")."""
import json, os, re, subprocess, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); W, H, SR = 1080, 1920, 16000


def shots(path):
    c = cv2.VideoCapture(path); fps = c.get(5); pv = None; cut = [0]; k = 0
    while True:
        ok, f = c.read()
        if not ok: break
        g = cv2.resize(f, (64, 36), interpolation=cv2.INTER_AREA).astype(np.int16)
        if pv is not None and np.abs(g - pv).mean() > 9 and k - cut[-1] > 6: cut.append(k)
        pv = g; k += 1
    return fps, cut + [k]


def clear_logo(x0, y0, cw, ch, logo):
    """Never half a logo: slide the picture left so the show's corner logo is fully outside (the show is named on screen instead)."""
    if logo and x0 + cw > logo[0] and x0 < logo[1] and y0 < logo[3] and y0 + ch > logo[2]: return max(0, logo[0] - cw)
    return x0


def upright(src, out, logo="1650,1860,30,235", room="0"):
    logo = [float(x) for x in logo.split(",")] if logo and logo != "0" else None
    fps, cut = shots(src); c = cv2.VideoCapture(src); SW, SH = int(c.get(3)), int(c.get(4)); det = cv2.FaceDetectorYN_create(os.path.join(HERE, "models", "face_detection_yunet_2023mar.onnx"), "", (SW // 2, SH // 2), .7, .3, 20); plan = []
    for a, b in zip(cut, cut[1:]):
        F = []
        K = np.linspace(a + 1, b - 2, max(2, int((b - a) / fps * 3))).astype(int)
        for k in K:
            c.set(1, int(k)); ok, f = c.read()
            if not ok: continue
            r = det.detect(cv2.resize(f, (SW // 2, SH // 2)))[1]; F.append([] if r is None else sorted([tuple(2 * x for x in q[:4]) for q in r if q[3] * 2 > SH * .11], key=lambda q: q[0]))
        n = int(np.median([len(x) for x in F])) if F else 0; G = [x for x in F if len(x) == n]
        way = None
        if n == 1 and len(F) == len(K):                          # the head moves: glide after it, slowly, never jitter
            q = [(k, x[0][0] + x[0][2] / 2) for k, x in zip(K, F) if len(x) == 1]; y = np.interp(np.arange(a, b), *zip(*q)); s = max(3, int(fps * .55)); w0 = np.exp(-.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2); way = np.convolve(np.pad(y, 3 * s, mode="edge"), w0 / w0.sum(), "valid")
        plan.append((a, b, [tuple(np.median([[x[i][j] for j in range(4)] for x in G], 0)) for i in range(n)] if n else [], way))
    w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", out], stdin=subprocess.PIPE)
    def crop(f, face, h, eye):
        x, y, fw, fh = face; z = max(W / SW * 1.2, min(h * .34 / fh, 2.0), h / SH); cw, ch = W / z, h / z; x0 = min(max(x + fw / 2 - cw / 2, 0), SW - cw); y0 = min(max(y + fh / 2 - ch * eye, 0), SH - ch); x0 = clear_logo(x0, y0, cw, ch, logo)
        return cv2.warpAffine(f, np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]]), (W, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    c = cv2.VideoCapture(src); k = 0; last = [(SW * .42, SH * .1, SH * .3, SH * .35)]; vis = H - 330
    for a, b, faces, way in plan:
        wide = not faces and b - a > fps; faces = faces[:2] or last; last = faces
        small = None
        if wide and room == "0":                                  # wide shot: a film-like crop on the guest (the rightmost small face) instead of two tiny people. room=1 keeps the whole room (a photo on the wall)
            S = []; d2 = cv2.VideoCapture(src)
            for j in np.linspace(a + 2, b - 3, 9).astype(int):
                d2.set(1, int(j)); ok, g = d2.read(); det.setInputSize((SW, SH)); r = det.detect(g)[1] if ok else None; det.setInputSize((SW // 2, SH // 2))
                if r is not None: S += [max((tuple(q[:4]) for q in r if q[3] > SH * .035), key=lambda q: q[0], default=None)]
            S = [q for q in S if q]; small = tuple(np.median(S, 0)) if len(S) >= 3 else None
        while k < b:
            ok, f = c.read()
            if not ok: break
            if small:
                x, y, fw, fh = small; near = (k - a) > (b - a) / 2 and b - a > 5 * fps; z = min((290 if near else 215) / fh, 3.6 if near else 2.7); cw, ch = W / z, H / z; x0 = min(max(x + fw / 2 - cw * .56, 0), SW - cw); y0 = min(max(y - 500 / z, -400 / z), SH - ch)
                o = cv2.warpAffine(f, np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]]), (W, H), flags=cv2.INTER_LANCZOS4, borderValue=(0, 0, 0)); o = cv2.addWeighted(o, 1.5, cv2.GaussianBlur(o, (0, 0), 2), -.5, 0)
            elif wide and room == "0" and f[:SH // 8].mean() > 40:  # a table or a board from above: below the text
                z = 1458 / SH; o = cv2.warpAffine(f, np.float32([[z, 0, (W - SW * z) / 2], [0, z, 462]]), (W, H), flags=cv2.INTER_AREA, borderValue=(0, 0, 0))
            elif wide:                                              # nobody close: the whole room (or a photo they show), full width, in the middle of the black
                z = W / (SW * .417); o = cv2.warpAffine(f, np.float32([[z, 0, (W - SW * z) / 2], [0, z, 40]]), (W, H), flags=cv2.INTER_AREA, borderValue=(0, 0, 0))
            elif len(faces) == 2:
                m = (faces[0][0] + faces[0][2] + faces[1][0]) / 2; seam = SW // 2 if abs(m - SW / 2) < SW * .16 else int(m); L, R = f[:, :seam], f[:, seam:]; o = np.zeros((H, W, 3), np.uint8); y1 = 0
                for part, fc, off, h in ((R, faces[1], seam, 900), (L, faces[0], 0, vis - 900)):
                    x, y, fw, fh = fc; x -= off; pw = part.shape[1]; z = max(W / pw, min(h * .55 / fh, 2.1), h / SH); z = max(z, W / (logo[0] - off)) if logo and off and logo[0] - off > 400 else z; cw, ch = W / z, h / z; x0 = min(max(x + fw / 2 - cw / 2, 0), pw - cw); y0 = min(max(y + fh / 2 - ch * .46, 0), SH - ch); x0 = clear_logo(x0 + off, y0, cw, ch, logo) - off; x0 = max(x0, 0)
                    o[y1:y1 + h] = cv2.warpAffine(part, np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]]), (W, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); y1 += h
                o[y1:] = o[y1 - 1]
            else:
                fc = faces[0]
                if way is not None: fc = (way[k - a] - fc[2] / 2,) + tuple(fc[1:])
                o = crop(f, fc, H, .25)
            w.stdin.write(o.tobytes()); k += 1
    w.stdin.close(); w.wait(); json.dump([[round(a / fps, 3), round(b / fps, 3), len(f)] for a, b, f, _ in plan], open(out + ".shots.json", "w")); print(len(plan), "shots", [len(p[2]) for p in plan])


def patch(src, up, out, fix):
    """Another crop for a few seconds of an upright file (a phone in the hand, a pop-up of the show at the bottom). FIX.json = [[from, to, zoom, x0, y0], ...] in seconds and SOURCE pixels.
    zoom 1.472, y0 0 = the whole height of a 1080p source below the text (hands and table are in the picture)."""
    F = json.load(open(fix)); c, d = cv2.VideoCapture(src), cv2.VideoCapture(up); fps = d.get(5); k = 0; at = -1
    w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-i", up, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-pix_fmt", "yuv420p", "-c:a", "copy", out], stdin=subprocess.PIPE)
    while True:
        ok, f = d.read()
        if not ok: break
        q = next((q for q in F if q[0] <= k / fps < q[1]), None)
        if q:
            if at != k: c.set(1, k)
            ok, g = c.read(); at = k + 1; z, x0, y0 = q[2:5]
            if ok: f = cv2.warpAffine(g, np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        w.stdin.write(f.tobytes()); k += 1
    w.stdin.close(); w.wait(); print("patched", len(F), "parts")


def words(src, name):
    from faster_whisper import WhisperModel
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ar", str(SR), "-ac", "1", "-f", "f32le", name + ".f32"], check=True); a = np.fromfile(name + ".f32", np.float32); Q = []
    for s in WhisperModel("small.en", compute_type="int8", cpu_threads=2).transcribe(a, word_timestamps=True, condition_on_previous_text=False)[0]:
        print("%.1f-%.1f %s" % (s.start, s.end, s.text.strip()), flush=True); Q += [dict(w=w.word.strip(), s=round(w.start, 2), e=round(w.end, 2)) for w in s.words]
    json.dump(Q, open(name + ".words.json", "w"))


def swapped(src, S, out):
    """"swap": [[at, length, from, zoom], ...]  the sound goes on, the picture shows another moment of the same talk (a listening face, a smile). Never a moment where the lips say something else."""
    if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(src) and json.load(open(out + ".swap")) == S: return out
    c = cv2.VideoCapture(src); fps = c.get(5); g = ["[0:v]setpts=PTS-STARTPTS[v0]"]
    for k, (at, d, fr, z) in enumerate(S): g.append(f"[{k + 1}:v]setpts=PTS-STARTPTS+{at}/TB,crop=iw/{z}:ih/{z}:(iw-ow)/2:0,scale={W}:{H}:flags=lanczos[s{k}];[v{k}][s{k}]overlay=eof_action=pass:enable='between(t,{at},{at + d})'[v{k + 1}]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src] + sum((["-ss", str(fr), "-t", str(d + .1), "-i", src] for _, d, fr, _ in S), []) + ["-filter_complex", ";".join(g), "-map", f"[v{len(S)}]", "-map", "0:a", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-c:a", "copy", out], check=True); json.dump(S, open(out + ".swap", "w")); return out


def make(plan, out, rest):
    import talk, value_gate, share_gate; P = json.load(open(plan)); std = P.get("std", 56) == 56; pre = P.get("pretest") and "--frames" in rest; value_gate.enforce(P) if not P.get("fun") and not pre else None; share_gate.enforce(P) if not pre else None      # pretest = only stills of the first 3 seconds, never a film
    a = np.fromfile(P["audio"], np.float32); A = json.load(open(P["words"])); base = os.path.splitext(out)[0]; S = dict(hold=1.6, end_len=1.8, headroom=330, black_top=True, y=300, push=.045); pieces, ws = [], []
    for r, n in zip(P["ranges"], P["ranges"][1:]):              # two ranges that follow each other without a gap (only the picture changes): the border lies on a whole frame, so the voice runs through without the smallest click
        if abs(r[1] - n[0]) < .002: r[1] = n[0] = round(r[0] + max(1, round((r[1] - r[0]) * 30)) / 30, 5)
    for r in P["ranges"]:
        s, e = r[:2]; q = [(s, e)] if len(r) > 2 and r[2] == "keep" else talk.tighten(a, s, e, max(P.get("pause", .9), .55), keep=.16); pieces += [dict(src=P["src"], t0=0, s=u, e=v, crop="1080:1920:0:0", part=len(pieces), **(dict(look=round(r[3] + u - s, 3)) if len(r) > 3 else {})) for u, v in q]      # r[3] = "look": the sound of s-e, the PICTURE from another second (tears, a hand before the face, the silent listener)
        for x in A:
            if s - .1 <= x["s"] < e: x = dict(x); x["s"] = max(x["s"], q[0][0]); ws.append(x)
    if P.get("swap") and "--timeline" not in rest:
        f = swapped(P["src"], P["swap"], base + ".swap.mp4")
        for p in pieces: p["src"] = f
    for a0, b0, fl in P.get("srcs", []):                        # another picture file for a part of the same timeline (new crops for the first seconds without coding the whole talk again)
        for p in pieces:
            if a0 <= p["s"] < b0: p["src"] = fl
    if P.get("shots"): import std56; P["crops"] = std56.auto_crops(P); print("crops from the face:", P["crops"])      # "shots": [[from, to, "wide|mid|close"], ...] = the tool finds the face and frames it for the standard layout
    if P.get("crops"):                                          # [[from, to, zoom, x0, y0], ...] in seconds and pixels of the ORIGINAL file: no upright copy of the whole talk needed (minutes and 400 MB saved); a border inside a sentence = a punch-in
        Q, SHS = [], {}
        for p in pieces:
            u = p["s"]; off = p.get("look", u) - u
            while u < p["e"] - .02:
                c = next((c for c in P["crops"] if c[0] - .018 <= u + off < c[1] - .018), None)
                if c is None: sys.exit("no crop for second %.2f" % (u + off))
                v = min(p["e"], c[1] - off); v = u + max(1, round((v - u) * 30)) / 30 if v < p["e"] - .034 else p["e"]; w_, h_ = round(W / c[2] / 2) * 2, round(H / c[2] / 2) * 2; sh = SHS.setdefault(p["src"], int(cv2.VideoCapture(p["src"]).get(4)))
                cr = "%d:%d:%d:0,pad=%d:%d:0:%d:black" % (w_, min(sh, h_ + c[4]), c[3], w_, h_, -c[4]) if c[4] < 0 else "%d:%d:%d:%d" % (w_, h_, c[3], c[4]) if c[4] + h_ <= sh else "%d:%d:%d:%d,pad=%d:%d:0:0:black" % (w_, sh - c[4], c[3], c[4], w_, h_)      # a zoom below 1.78 is higher than the 1080p picture: black underneath (it lies below the visible part)
                Q.append(dict(p, s=round(u, 5), e=round(v, 5), part=len(Q), crop=cr, **(lambda B: {"fade": round(440 + (B - c[4]) * c[2]) - 130} if B and 440 + (B - c[4]) * c[2] < 1920 else {})((c[5].get("bottom") if len(c) > 5 else None) or P.get("bottom") or (sh - 4 if std else None)), **({"eq": c[5]["eq"]} if len(c) > 5 and c[5].get("eq") and not P.get("grade") else {}), **(dict(look=round(u + off, 3)) if off else {}))); u = v
        pieces = Q
    S.update({k: v for k, v in P.items() if k not in ("crops", "swap", "src", "srcs", "audio", "words", "ranges", "pause", "fun")}); S["notes"] = [n for n in S.get("notes", []) if n.get("in") != "caption"]; [S.pop(k, None) for k in ("shots", "bottom", "post", "ledger")]
    if std: S.update(std=56, headroom=440, black_top=True, size=P.get("size", 94), hook_size=92); [S.pop(k, None) for k in ("y", "credit_y")]      # RULE 56: layout of the standard, old heights in a plan do not count any more
    S.update(pieces=pieces, words=ws); json.dump(S, open(base + ".spec.json", "w"), indent=1); print(len(pieces), "pieces", round(sum(p["e"] - p["s"] for p in pieces), 1), "s")
    if "--timeline" in rest:
        t = 0.0
        for q in pieces: print("%5.1f - %5.1f  %s" % (t, t + q["e"] - q["s"], " ".join("%s@%.1f" % (x["w"], t + x["s"] - q["s"]) for x in ws if q["s"] - .06 <= x["s"] < q["e"] - .04))); t += q["e"] - q["s"]
    else: subprocess.run([sys.executable, os.path.join(HERE, "clean.py"), base + ".spec.json", out] + rest, check=True)


if __name__ == "__main__":
    c = sys.argv[1]; upright(*sys.argv[2:6]) if c == "upright" else patch(*sys.argv[2:6]) if c == "patch" else words(*sys.argv[2:4]) if c == "words" else make(sys.argv[2], sys.argv[3], sys.argv[4:])
