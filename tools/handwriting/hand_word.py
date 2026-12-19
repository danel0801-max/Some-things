"""Draw the cursive word 'ноября' in the style of the sample 'декабря' (blue stylus, strong right slant,
long loops below the line in б/р, straight tail on я).

Letters are written in upright units (x-height = 1, baseline v = 0) and then slanted.
usage: python hand_word.py sample.png out_dir
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

sample, out = Path(sys.argv[1]), Path(sys.argv[2])

INK = (73, 103, 179)
H = 27.0          # x-height, px in the sample's scale
SLANT = np.tan(np.deg2rad(27))
BASE = 55.0       # baseline y in the sample
X0 = 44.0
USCALE = 1.55     # the sample's letters are wide
WIDTH = 3.7       # stroke width, px
SS = 8            # supersampling

# one continuous stroke per pen-down; points (u, v) in upright x-height units
WORD = [
    [  # н о я б р я  — written in one go like the sample
        # н: entry hook, first stem
        (-0.2, 0.12), (-0.02, 0.45), (0.15, 0.85), (0.25, 1.0), (0.18, 0.92), (0.05, 0.45), (-0.05, 0.02),
        # back up the stem, crossbar, second stem
        (0.02, 0.35), (0.15, 0.52), (0.55, 0.55), (0.8, 0.62), (0.9, 0.95), (0.95, 1.02), (0.88, 0.7),
        (0.8, 0.25), (0.82, 0.03), (0.98, 0.0), (1.2, 0.25), (1.45, 0.75),
        # о: start top right, counter-clockwise, out from the top
        (1.7, 0.98), (1.55, 1.0), (1.35, 0.8), (1.25, 0.4), (1.32, 0.05), (1.55, 0.0), (1.75, 0.3),
        (1.82, 0.7), (1.72, 0.97), (1.6, 0.95), (1.85, 0.9), (2.15, 0.85),
        # я: oval, stem down past the line, hook up into б
        (2.55, 0.98), (2.3, 1.0), (2.1, 0.82), (2.08, 0.58), (2.25, 0.45), (2.5, 0.5), (2.62, 0.7),
        (2.7, 1.0), (2.62, 0.5), (2.52, 0.0), (2.5, -0.35), (2.55, -0.45), (2.68, -0.25), (2.8, 0.05),
    ],
    [   # pen lifted: б bowl counter-clockwise, then a tall stroke up with the flag
        (3.32, 0.9), (3.2, 0.85), (3.05, 0.95), (2.85, 0.75), (2.78, 0.3), (2.9, 0.02), (3.12, 0.0), (3.3, 0.3),
        (3.4, 0.9), (3.45, 1.35), (3.53, 1.6), (3.68, 1.75), (3.92, 1.8), (4.08, 1.72),
        (3.9, 1.68), (3.75, 1.5),
        # р: long stem down along it, narrow loop back up, bowl
        (3.65, 1.2), (3.5, 0.3), (3.3, -0.8), (3.15, -1.55), (3.05, -1.75), (3.0, -1.55), (3.15, -0.7),
        (3.4, 0.2), (3.6, 0.8), (3.75, 0.98), (3.98, 1.0), (4.12, 0.8), (4.05, 0.45), (3.82, 0.3),
        (3.65, 0.4), (3.85, 0.62), (4.15, 0.75), (4.45, 0.88),
        # я (last): oval, long straight tail
        (4.85, 0.98), (4.62, 1.0), (4.42, 0.82), (4.4, 0.58), (4.56, 0.45), (4.82, 0.5), (4.95, 0.7),
        (5.05, 1.02), (4.97, 0.5), (4.88, 0.0), (4.8, -0.55), (4.77, -0.75),
    ],
]


def catmull_rom(pts, n=24):
    p = np.asarray(pts, float)
    p = np.vstack([p[0] * 2 - p[1], p, p[-1] * 2 - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        # centripetal parametrisation avoids cusps and self-loops
        t0 = 0.0
        t1 = t0 + np.linalg.norm(p1 - p0) ** 0.5 + 1e-6
        t2 = t1 + np.linalg.norm(p2 - p1) ** 0.5 + 1e-6
        t3 = t2 + np.linalg.norm(p3 - p2) ** 0.5 + 1e-6
        for t in np.linspace(t1, t2, n, endpoint=False):
            a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
            a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
            a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
            b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
            out.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    out.append(p[-2])
    return np.array(out)


def to_px(uv):
    u, v = uv[:, 0], uv[:, 1]
    return np.c_[X0 + (u * USCALE + v * SLANT) * H, BASE - v * H]


def render(size, scale=1.0, bg=None):
    w, h = size
    S = SS * scale
    mask = Image.new("L", (int(w * S), int(h * S)), 0)
    d = ImageDraw.Draw(mask)
    r = WIDTH * S / 2
    for stroke in WORD:
        pts = to_px(catmull_rom(stroke)) * S
        for k, (x, y) in enumerate(pts):
            rr = r * (0.75 + 0.25 * min(1, k / 12, (len(pts) - 1 - k) / 12))  # lighter start and end
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=255)
    mask = mask.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    img = Image.new("RGBA", mask.size, INK + (0,))
    img.putalpha(mask)
    if bg is not None:
        base = bg.convert("RGBA").resize(mask.size, Image.LANCZOS)
        img = Image.alpha_composite(base, img)
    return img


if __name__ == "__main__":
    out.mkdir(parents=True, exist_ok=True)
    smp = Image.open(sample).convert("RGB")
    w, h = smp.size
    # blank copy of the field: paper with the same underlines, ink removed
    a = np.array(smp).astype(int)
    from scipy import ndimage
    blue = ndimage.binary_dilation((a[..., 2] - a[..., 0]) > 12, iterations=2)
    keep = (a.sum(2) < 200) & ~ndimage.binary_dilation((a[..., 2] - a[..., 0]) > 40, iterations=1)
    a[blue & ~keep] = 255
    dark = np.array(smp).astype(int).sum(2) < 200
    def longest_run(row):
        best = cur = 0
        for v in row:
            cur = cur + 1 if v else 0
            best = max(best, cur)
        return best
    rows = dark.sum(1)
    thin_lines = [y for y in range(3, h - 3) if rows[y] > 100 and rows[y - 3] < 40 and rows[y + 3] < 40]
    thin_lines += [y for y in range(3) if rows[y] > 100]
    for y in thin_lines:  # repaint the form's underlines where ink crossed them
        xs = np.where(dark[y])[0]
        a[y, xs.min():xs.max() + 1] = np.minimum(a[y, xs.min():xs.max() + 1], np.median(a[y, xs], 0))
    blank = Image.fromarray(a.astype(np.uint8))
    render((w, h)).save(out / "ноября.png")                    # transparent, sample scale
    render((w, h), 4).save(out / "ноября-HD.png")              # transparent, x4
    render((w, h), 4, blank).convert("RGB").save(out / "ноября-на-бланке-HD.png")
    # side-by-side with the sample for checking
    s4 = smp.resize((w * 4, h * 4), Image.LANCZOS)
    n4 = render((w, h), 4, blank).convert("RGB")
    sheet = Image.new("RGB", (w * 4, h * 8), "white")
    sheet.paste(s4, (0, 0)); sheet.paste(n4, (0, h * 4))
    sheet.save(out / "сравнение.png")
    one = render((w, h), 1, blank).convert("RGB")
    real = Image.new("RGB", (w, h * 2), "white"); real.paste(smp, (0, 0)); real.paste(one, (0, h))
    real.resize((w * 3, h * 6), Image.NEAREST).save(out / "сравнение-1к1.png")
    one.save(out / "ноября-на-бланке.png")
