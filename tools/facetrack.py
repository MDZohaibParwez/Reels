#!/usr/bin/env python3
"""facetrack.py — real face tracking (owner 2026-11-26 / 2026-12-03: "face tracking karo, movement honi hi chahiye").

    python3 tools/facetrack.py wide.mp4 aroll.mp4 [--zoom 1.0] [--face-y 0.36] [--bottom-cut 0.0] [--track tracks.json]

Input  = any-aspect speech edit (assemble.py with "size": [1920,1080] for 16:9 sources, or native 9:16 sources).
Output = 1080x1920, 30 fps, audio copied. A 9:16 window follows the BIGGEST face (YuNet, tools/models/), smoothed with
a critically-damped spring so the camera glides like a hand-held operator; on a hard cut (big frame difference) the
window jumps straight to the new face (no slow pan across a cut). No face -> holds the last position / centre.
--bottom-cut 0.12 keeps the window above burned-in source subtitles (bottom 12% of the source).
--track writes per-frame face boxes in OUTPUT coordinates (premium.py uses them for punch-in centres).
"""
import sys, argparse, json, os, subprocess
import numpy as np, cv2

OW, OH, FPS = 1080, 1920, 30
MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "face_detection_yunet_2023mar.onnx")


def probe(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-show_entries", "format=duration", "-of", "json", f], capture_output=True, text=True).stdout
    j = json.loads(out); s = j["streams"][0]
    return s["width"], s["height"], float(j["format"]["duration"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--zoom", type=float, default=1.0, help="1.0 = tallest 9:16 window that fits; 1.2 = tighter")
    ap.add_argument("--face-y", type=float, default=0.36, help="where the face centre sits in the output (0=top)")
    ap.add_argument("--bottom-cut", type=float, default=0.0, help="ignore the bottom fraction of the source")
    ap.add_argument("--track", help="write per-frame face boxes (output coords) to this json")
    # 2026-12-05 (LESSONS M55): "biggest face" followed the silent LISTENER (Enes) while Paolo talked (hinge_move).
    # --follow "0-16.2:right,16.2-30:left" = follow the left-/right-most face (among faces >= 25% of the biggest)
    # in those aroll seconds -> the SPEAKER stays on screen.
    ap.add_argument("--follow", default="", help='speaker side per time range, e.g. "0-9:left,9-22:right" (or center)')
    # 2026-12-14: a burned-in GRAPHIC with a big face photo (Samham's "LeBron James 6'8.5" card) is the biggest face, and the
    # speaker in a wide shot is < 25 % of its area, so --follow never saw him. --follow-min lowers that share for --follow ranges.
    ap.add_argument("--follow-min", type=float, default=0.25, help="--follow considers faces >= this share of the biggest face")
    ap.add_argument("--allow-soft", default="", help="accept an upscaled (soft) window on purpose: say why (M130)")
    ap.add_argument("--size", default="1080x1920", help="output WxH (2026-12-17: boxed campaign layouts, e.g. 1080x960)")
    a = ap.parse_args()
    OW, OH = [int(v) for v in a.size.split("x")]
    follow = [(float(r.split(":")[0].split("-")[0]), float(r.split(":")[0].split("-")[1]), r.split(":")[1])
              for r in a.follow.split(",") if r.strip()]
    sw, sh, dur = probe(a.src)
    usable_h = sh * (1 - a.bottom_cut)
    wh = min(usable_h, sw * OH / OW) / a.zoom          # window height in source px
    ww = wh * OW / OH
    # M130 (2026-12-23, CODE): RULE 38.3 'A1 only'. A 4K source assembled at 1920x1080 gave a 486 px window blown up 2.2x
    # (jw_sneaker v3, blind reviewers: soft picture). Refuse a window under 75 % of the output width unless --allow-soft.
    if ww < 0.75 * OW and not a.allow_soft:
        sys.exit(f'LOW-RES WINDOW: {int(ww)} px wide -> {OW} px = {OW / ww:.1f}x upscale. Assemble 4K sources with "size": [3840, 2160] '
                 'in plan.json (assemble.py downscales to the plan size), or pass --allow-soft "<why>"')
    det = cv2.FaceDetectorYN.create(MODEL, "", (320, 320), 0.6, 0.3, 50)
    dsw = 640; dsh = int(round(sh * dsw / sw)); det.setInputSize((dsw, dsh)); k = sw / dsw

    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.src, "-vf", f"fps={FPS}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                           stdout=subprocess.PIPE)
    tmpv = a.out + ".v.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", tmpv],
                           stdin=subprocess.PIPE)
    cx, cy = sw / 2, wh * a.face_y        # camera = position of the face we follow (source px)
    vx = vy = 0.0; tx, ty = cx, cy; prev_small = None; boxes = []; last_face = None; fi = 0; lost = 0
    omega = 2 * np.pi * 1.1                # spring stiffness (~1 s settle), critically damped
    dt = 1 / FPS
    while True:
        buf = dec.stdout.read(sw * sh * 3)
        if len(buf) < sw * sh * 3: break
        fr = np.frombuffer(buf, np.uint8).reshape(sh, sw, 3)
        small = cv2.resize(fr, (dsw, dsh))
        cut = False
        if prev_small is not None:
            diff = np.abs(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.int16) -
                          cv2.cvtColor(prev_small, cv2.COLOR_BGR2GRAY).astype(np.int16)).mean()
            cut = diff > 28
        prev_small = small
        if cut: lost = 0
        if fi % 2 == 0 or cut:
            _, faces = det.detect(small)
            face = None
            if faces is not None and len(faces):
                fs = [f for f in faces if (f[1] + f[3] / 2) * k < usable_h]
                if fs:
                    # biggest face, but prefer staying on the same person (within 25% of frame width) unless cut
                    fs.sort(key=lambda f: -f[2] * f[3])
                    face = fs[0]
                    side = next((sd for t0, t1, sd in follow if t0 <= fi / FPS < t1), None)
                    if side in ("left", "right", "center"):
                        big = [f for f in fs if f[2] * f[3] >= a.follow_min * fs[0][2] * fs[0][3]]
                        if side == "center":
                            face = min(big, key=lambda f: abs((f[0] + f[2] / 2) * k - sw / 2))
                        else:
                            face = (max if side == "right" else min)(big, key=lambda f: f[0] + f[2] / 2)
                    elif last_face is not None and not cut:
                        near = [f for f in fs if abs((f[0] + f[2] / 2) * k - last_face[0]) < sw * 0.25
                                and f[2] * f[3] > 0.5 * fs[0][2] * fs[0][3]]
                        if near: face = near[0]; lost = 0
                        else:   # 2026-12-17 (M116): a wall ornament / blur was "the biggest face" for a few frames and the window ran off the
                            lost += 1                      # speaker (mypip 20.4 s). Far-away face without a cut = ignored until it stays ~0.5 s.
                            if lost < 8: face = None
            if face is not None:
                fx, fy, fw, fh = [float(v) * k for v in face[:4]]
                tx, ty = fx + fw / 2, fy + fh / 2
                last_face = (tx, ty, fw, fh)
        if cut or fi == 0:
            cx, cy, vx, vy = tx, ty, 0.0, 0.0
        else:
            ax = omega * omega * (tx - cx) - 2 * omega * vx; ay = omega * omega * (ty - cy) - 2 * omega * vy
            vx += ax * dt; vy += ay * dt; cx += vx * dt; cy += vy * dt
        x0 = int(np.clip(cx - ww / 2, 0, sw - ww)); y0 = int(np.clip(cy - wh * a.face_y, 0, usable_h - wh))
        win = fr[y0:y0 + int(wh), x0:x0 + int(ww)]
        out = cv2.resize(win, (OW, OH), interpolation=cv2.INTER_CUBIC if ww < OW else cv2.INTER_AREA)
        enc.stdin.write(out.tobytes())
        if last_face is not None:
            s = OW / ww; lx, ly, lw, lh = last_face
            boxes.append([round((lx - x0) * s), round((ly - y0) * s), round(lw * s), round(lh * s)])
        else:
            boxes.append(None)
        fi += 1
    dec.stdout.close(); dec.wait(); enc.stdin.close(); enc.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmpv, "-i", a.src, "-map", "0:v", "-map", "1:a?", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", a.out], check=True)
    os.remove(tmpv)
    if a.track: json.dump(boxes, open(a.track, "w"))
    found = sum(b is not None for b in boxes)
    print(f"tracked {a.out}: {fi} frames, face found {found}/{fi}, window {int(ww)}x{int(wh)} of {sw}x{sh}")


if __name__ == "__main__":
    main()
