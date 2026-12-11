"""Dither the brain logo: transparent background, an 8-colour palette, 4x4 Bayer
ordered dither at 120 px wide, scaled up with nearest-neighbour.

    backend/.venv/bin/python docs/img/src/make_logo.py   (needs Pillow + NumPy)

Writes docs/img/logo-dither.png (480 px), docs/img/src/logo-200.png (240 px,
embedded in hero.svg) and docs/img/favicon.png.
"""
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

IMG = Path(__file__).resolve().parents[1]
PALETTE = np.array([[18, 18, 20], [58, 58, 62], [110, 110, 116], [168, 168, 172],
                    [150, 40, 10], [232, 90, 20], [255, 170, 40], [255, 232, 150]], float)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.5

a = np.array(Image.open(IMG / "logo-brain.png").convert("RGBA")).astype(float)
h, w = a.shape[:2]
bg = np.zeros((h, w), bool)
q = deque([(0, x) for x in range(w)] + [(h - 1, x) for x in range(w)] + [(y, 0) for y in range(h)] + [(y, w - 1) for y in range(h)])
while q:  # flood the white surround from the edges; interior light greys stay
    y, x = q.popleft()
    if not (0 <= y < h and 0 <= x < w) or bg[y, x]:
        continue
    r, g, b, al = a[y, x]
    if al < 10 or min(r, g, b) > 225:
        bg[y, x] = True
        q.extend([(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)])
a[bg, 3] = 0
im = Image.fromarray(a.astype(np.uint8))
im = im.crop(im.getbbox())
W = 120
H = round(im.height * W / im.width)
sm = np.array(im.resize((W, H), Image.LANCZOS)).astype(float)
out = np.zeros((H, W, 4), np.uint8)
for y in range(H):
    for x in range(W):
        if sm[y, x, 3] < 110:
            continue
        c = sm[y, x, :3] + BAYER[y % 4, x % 4] * 48
        out[y, x, :3] = PALETTE[((PALETTE - c) ** 2).sum(1).argmin()]
        out[y, x, 3] = 255
d = Image.fromarray(out)
d.resize((W * 4, H * 4), Image.NEAREST).save(IMG / "logo-dither.png", optimize=True)
d.resize((W * 2, H * 2), Image.NEAREST).save(IMG / "src" / "logo-200.png", optimize=True)
fav = Image.new("RGBA", (W, W))
fav.paste(d, (0, (W - H) // 2))
fav.resize((64, 64), Image.NEAREST).save(IMG / "favicon.png")
