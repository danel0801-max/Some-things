"""Make a 'written again' variation of the handwritten date: each glyph gets its own small
rotation, scale, slant, shift and a gentle smooth warp of the stroke."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

src, out_hd, out_sm, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
rng = np.random.default_rng(seed)
a = np.array(Image.open(src).convert("RGB")).astype(float)
H, W, _ = a.shape

# ink colour and coverage (alpha) from the red channel (ink is blue, paper white)
blue = (a[..., 2] - a[..., 0]) > 40
core = ndimage.binary_erosion(blue, iterations=4)
ink = np.median(a[core], axis=0)
alpha = np.clip((255 - a[..., 0]) / (255 - ink[0]), 0, 1) * ndimage.binary_dilation(blue, iterations=3)

lab, n = ndimage.label(blue, structure=np.ones((3, 3)))
canvas = np.zeros((H, W))
for i, sl in enumerate(ndimage.find_objects(lab), start=1):
    pad = 40
    y0, y1 = max(sl[0].start - pad, 0), min(sl[0].stop + pad, H)
    x0, x1 = max(sl[1].start - pad, 0), min(sl[1].stop + pad, W)
    region = ndimage.binary_dilation(lab[y0:y1, x0:x1] == i, iterations=3)
    g = alpha[y0:y1, x0:x1] * region
    h, w = g.shape
    small = (sl[0].stop - sl[0].start) < 60  # the dots
    rot = np.deg2rad(rng.uniform(-3.5, 3.5))
    sx, sy = rng.uniform(0.95, 1.05, 2)
    shear = rng.uniform(-0.06, 0.06)
    dx, dy = (rng.uniform(-14, 14), rng.uniform(-10, 10)) if not small else (rng.uniform(-8, 8), rng.uniform(-6, 6))
    # inverse map: output coords -> source coords around the glyph centre
    cy, cx = h / 2, w / 2
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    u, v = xx - cx - dx, yy - cy - dy
    c, s = np.cos(-rot), np.sin(-rot)
    u, v = c * u - s * v, s * u + c * v
    u = u - shear * v
    u, v = u / sx, v / sy
    if not small:  # gentle smooth warp so the stroke itself differs a little
        amp = 5.0
        for _ in range(2):
            fx, fy, ph = rng.uniform(0.8, 1.6) / h, rng.uniform(0.8, 1.6) / h, rng.uniform(0, 2 * np.pi, 2)
            u += amp * np.sin(2 * np.pi * fy * yy + ph[0])
            v += amp * np.sin(2 * np.pi * fx * xx + ph[1])
    warped = ndimage.map_coordinates(g, [v + cy, u + cx], order=1, cval=0)
    canvas[y0:y1, x0:x1] = np.maximum(canvas[y0:y1, x0:x1], warped)

base = a.copy()
base[blue | (alpha > 0)] = 255  # erase old ink, keep the underline
A = canvas[..., None]
res = base * (1 - A) + ink * A
img = Image.fromarray(np.clip(res, 0, 255).astype(np.uint8))
img.save(out_hd)
img.resize((W // 8, H // 8), Image.LANCZOS).save(out_sm)
print("ink", ink.round(), "glyphs", n)
