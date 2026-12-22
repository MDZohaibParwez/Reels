"""RULE 39 gate: fails (exit 1) if caption/hook drawing adds ANY dark pixel (shadow, glow, halo) around text.
Draws test words in several colours on a light and a mid background and checks that no pixel outside the letters
gets darker than the background. Called by premium.py before every render."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import premium as P

def check():
    bad = []
    for bg in [(235, 235, 235), (128, 140, 150)]:
        for col in [(255, 255, 255), (255, 242, 71), (61, 123, 255), (255, 59, 48), (47, 210, 122)]:
            img = Image.new("RGBA", (900, 260), bg + (255,)); f = P.font("xbold", 100)
            P.draw_tokens(img, [(40, 170, "TEST WORD", f, col, 0)], 0, 0, {0}, shadow=True, glow=12, dark_glow=True, stroke=6)
            mask = Image.new("L", img.size, 0); ImageDraw.Draw(mask).text((40, 170), "TEST WORD", font=f, fill=255, anchor="ls", stroke_width=3)
            a = np.array(img)[:, :, :3].astype(int); out = np.array(mask) == 0
            # a pixel was pushed toward BLACK (not toward the word's own colour): compare its change with both directions
            r = a - np.array(bg); to_col = np.array(col) - np.array(bg); to_blk = -np.array(bg, float)
            n = np.linalg.norm(r, axis=2) + 1e-6
            c_col = (r @ to_col) / n / (np.linalg.norm(to_col) + 1e-6); c_blk = (r @ to_blk) / n / np.linalg.norm(to_blk)
            darker = (n > 18) & (c_blk > c_col + 0.05) & out
            if darker.sum() > 20: bad.append((bg, col, int(darker.sum())))
    return bad

if __name__ == "__main__":
    b = check()
    if b: print("RULE 39 FAIL - black/grey around text:", b); sys.exit(1)
    print("RULE 39 ok - no black shadow / glow / halo around text")
