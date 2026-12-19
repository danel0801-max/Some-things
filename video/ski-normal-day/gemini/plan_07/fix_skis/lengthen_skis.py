"""Plan 7: make the skis and poles adult-size by a local warp (Gemini kept them child-size twice).

Skis: the top part (black tip + graphic) is moved up along each ski's own tilt so the tips go past
the top edge; the plain red part just above the bindings is stretched to fill the gap. Going up,
each ski is widened a little (like a real ski's shovel), so the new ski fully covers the old one and
no background has to be invented. Bindings and everything below stay untouched.
Poles: the grips are removed and the shafts are continued up along their tilt until they leave the
frame on the right.

Usage (from this folder): ~/.venvs/print3d/bin/python -I lengthen_skis.py
"""
import numpy as np
from PIL import Image, ImageFilter

B_PATH = "result_1.webp"   # Gemini fix 1: skis a bit longer, poles unchanged
OUT = "result_2_local.png"

# --- skis (pixels of the 756x1344 frame), measured on result_1 ---
Y_TIP = 247        # top of the black tips
Y_G = 658          # default: where the stretched (plain red) part starts
Y0 = 700           # top of the bindings: anchor, nothing below changes
TIP_TARGET = -45   # new tip top (above the frame edge) -> about 165 cm ski
WIDEN_TOP = 1.18   # widening of the upper ski (shovel); 1.0 at the bindings
WIDEN_FROM, WIDEN_TO = 690, 420   # widening ramps up between these rows (going up)
# rough centre at y=360 and tilt (to find each ski) + where its stretched part starts: just above
# the place where its red turns darker, so that change becomes a soft gradient, not a hard line
SKI_GUESS = [(623.0, 0.129, 650), (702.0, 0.121, 660)]
HALF_BAND = 36

# --- poles, measured between y=900 and y=1340 ---
POLES = [  # x at y=1340, tilt, half width
    (659.5, 0.117, 5.0),
    (696.5, 0.100, 4.7),
]
HOLE_Y = (772, 888)   # rows of the grips and straps to remove


def lum(im):
    return im[..., 0] * 0.3 + im[..., 1] * 0.59 + im[..., 2] * 0.11


def find_ski(img, c360, sl):
    """Per-row left/right edge of one ski between the tips and the bindings + fitted axis.
    Ski = red body / light graphic, plus its thin dark-red outline; the tips are near-black.
    The dark car interior next to the skis is grey-blue, so it is not taken."""
    H, W, _ = img.shape
    R, G, Bc = img[..., 0], img[..., 1], img[..., 2]
    L = lum(img)
    red = (R > 110) & (R - G > 55) & (R - Bc > 40)
    graphic = (R > 170) & (R - Bc > 50) & (R - G > 25)
    outline = (L < 110) & (R - G >= 12) & (R - Bc >= 8)
    black = (L < 32) & (Bc - R < 8)
    rows, lefts, rights = [], [], []
    for y in range(Y_TIP - 3, Y0 + 12):
        c = c360 - sl * (y - 360)
        x0, x1 = int(c - HALF_BAND), int(min(W - 1, c + HALF_BAND))
        tip_row = y < Y_TIP + 88
        core = (red | graphic | outline | black)[y] if tip_row else (red | graphic)[y]
        xs = np.nonzero(core[x0:x1 + 1])[0]
        if len(xs) == 0:
            continue
        xs = xs + x0
        runs, s_, p_ = [], xs[0], xs[0]
        for x in xs[1:]:
            if x - p_ > 2:
                runs.append((s_, p_))
                s_ = x
            p_ = x
        runs.append((s_, p_))
        s_, p_ = min(runs, key=lambda r: abs((r[0] + r[1]) / 2 - c) - 0.5 * (r[1] - r[0]))
        if p_ - s_ < 6:
            continue
        # extend through the dark-red outline (a few px)
        k = 0
        while k < 6 and s_ - 1 >= 0 and (outline[y, s_ - 1] or (tip_row and black[y, s_ - 1])):
            s_ -= 1
            k += 1
        k = 0
        while k < 6 and p_ + 1 < W and (outline[y, p_ + 1] or (tip_row and black[y, p_ + 1])):
            p_ += 1
            k += 1
        rows.append(y)
        lefts.append(s_)
        rights.append(p_)
    rows = np.array(rows)
    lv, rv = np.array(lefts, float), np.array(rights, float)
    k = 3
    lv = np.array([np.median(lv[max(0, i - k):i + k + 1]) for i in range(len(rows))])
    rv = np.array([np.median(rv[max(0, i - k):i + k + 1]) for i in range(len(rows))])
    # smooth edges: a robust cubic fit below the tip shoulders, a moving average on the tip
    body = rows >= Y_TIP + 88
    for v in (lv, rv):
        yb, vb = rows[body].astype(float), v[body].copy()
        keep = np.ones(len(yb), bool)
        for _ in range(4):
            cf = np.polyfit(yb[keep], vb[keep], 3)
            res = np.abs(np.polyval(cf, yb) - vb)
            keep = res < max(1.5, 2.5 * np.median(res[keep]))
        v[body] = np.polyval(cf, yb)
        tip = ~body
        vt = v[tip].copy()
        v[tip] = np.array([vt[max(0, i - 2):i + 3].mean() for i in range(len(vt))])
    sel = rows > Y_TIP + 80
    cen = (lv[sel] + rv[sel]) / 2
    slope, inter = np.polyfit(Y0 - rows[sel], cen, 1)   # centre = inter + slope*(Y0 - y)
    return rows, lv, rv, inter, slope


def bilinear(img, xs, ys):
    H, W = img.shape[:2]
    x0 = np.clip(np.floor(xs).astype(int), 0, W - 2)
    y0 = np.clip(np.floor(ys).astype(int), 0, H - 2)
    fx = np.clip(xs - x0, 0, 1)[..., None]
    fy = np.clip(ys - y0, 0, 1)[..., None]
    a = img[y0, x0] * (1 - fx) + img[y0, x0 + 1] * fx
    b = img[y0 + 1, x0] * (1 - fx) + img[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy


def ski_edge_right(b, y):
    """x of the right ski's dark-red right edge on row y (below the bindings' top)."""
    R_, G_ = b[y, 640:700, 0], b[y, 640:700, 1]
    xs = np.nonzero((R_ - G_ > 30) & (R_ > 50))[0]
    return (xs.max() + 640) if len(xs) else 660


def main():
    b = np.asarray(Image.open(B_PATH).convert("RGB")).astype(float)
    H, W, _ = b.shape
    out = b.copy()

    delta = Y_TIP - TIP_TARGET
    yg_new = Y_G - delta
    ys_out = np.arange(0, Y0 + 1, dtype=float)
    ysrc = np.where(ys_out <= yg_new, ys_out + delta,
                    Y0 - (Y0 - ys_out) * (Y0 - Y_G) / (Y0 - yg_new))
    t = np.clip((WIDEN_FROM - ys_out) / (WIDEN_FROM - WIDEN_TO), 0, 1)
    t = t * t * (3 - 2 * t)
    widen = 1.0 + (WIDEN_TOP - 1.0) * t            # per output row

    old_mask = np.zeros((H, W), bool)
    new_alpha = np.zeros((Y0 + 1, W))
    new_rgb = np.zeros((Y0 + 1, W, 3))
    X = np.arange(W, dtype=float)
    for c360, sl, yg in SKI_GUESS:
        yg_new = yg - delta
        ysrc = np.where(ys_out <= yg_new, ys_out + delta,
                        Y0 - (Y0 - ys_out) * (Y0 - yg) / (Y0 - yg_new))
        print(f'   stretched part starts at y={yg} (x{(Y0 - yg_new) / (Y0 - yg):.1f})')
        rows, lv, rv, inter, slope = find_ski(b, c360, sl)
        print(f"ski: axis x={inter:.1f} at y={Y0}, tilt {slope:.3f}, rows {rows.min()}..{rows.max()}")
        src_mask = np.zeros((H, W), float)
        for y, l, r in zip(rows, lv, rv):
            src_mask[y, int(round(l)):int(round(r)) + 1] = 1.0
            old_mask[y, int(round(l)):int(round(r)) + 1] = True
        # Output span per row, so that the new ski covers the old one exactly and has no steps:
        #  - above the old tips, the black tip keeps its own shape (centred on the axis);
        #  - from there down to the old shovel, a constant shovel width (and at least the old span);
        #  - from the old shovel down to the bindings, exactly the old ski's span.
        span = {int(y): (l, r) for y, l, r in zip(rows, lv, rv)}
        axis = lambda y: inter + slope * (Y0 - y)
        y_sh = Y_TIP + 88                      # first row of the full-width old shovel
        half_max = float(np.median([(span[y][1] - span[y][0]) / 2 for y in range(y_sh, y_sh + 45) if y in span]))
        print(f"   shovel half width {half_max:.1f}px")
        Lo = np.full(len(ys_out), np.nan)
        Ro = np.full(len(ys_out), np.nan)
        Ls = np.full(len(ys_out), np.nan)
        Rs = np.full(len(ys_out), np.nan)
        for i, yo in enumerate(ys_out):
            ysr = int(round(ysrc[i]))
            if ysr not in span:
                continue
            ls, rs = span[ysr]
            Ls[i], Rs[i] = ls, rs
            yo_i = int(yo)
            if ysr < y_sh:          # the black tip itself: keep its shape
                off = (ls + rs) / 2 - axis(ysr)
                h = (rs - ls) / 2
                Lo[i], Ro[i] = axis(yo) + off - h, axis(yo) + off + h
            elif yo_i < y_sh:       # long body above the old shovel
                l_, r_ = axis(yo) - half_max, axis(yo) + half_max
                if yo_i in span:
                    l_, r_ = min(l_, span[yo_i][0] - 1), max(r_, span[yo_i][1] + 1)
                Lo[i], Ro[i] = l_, r_
            else:                   # old shovel .. bindings: exactly the old span
                Lo[i], Ro[i] = span[yo_i] if yo_i in span else (axis(yo) - half_max, axis(yo) + half_max)
        # smooth the edges a little (not at the tip, not at the bindings)
        def smooth(v, r=6):
            o = v.copy()
            for i in range(len(v)):
                if np.isnan(v[i]):
                    continue
                w = v[max(0, i - r):i + r + 1]
                o[i] = np.nanmean(w)
            return o
        tip_rows = ys_out < (y_sh - delta)
        Lo2, Ro2 = smooth(Lo), smooth(Ro)
        Lo2[tip_rows], Ro2[tip_rows] = Lo[tip_rows], Ro[tip_rows]
        Lo2[-8:], Ro2[-8:] = Lo[-8:], Ro[-8:]
        # where the old ski is, never be narrower than it
        for i, yo in enumerate(ys_out):
            yo_i = int(yo)
            if yo_i in span and not np.isnan(Lo2[i]):
                Lo2[i] = min(Lo2[i], span[yo_i][0])
                Ro2[i] = max(Ro2[i], span[yo_i][1])
        for i, yo in enumerate(ys_out):
            if np.isnan(Lo2[i]):
                continue
            yi = int(yo)
            x0, x1 = int(np.floor(Lo2[i])) - 1, int(np.ceil(Ro2[i])) + 1
            xo = np.arange(max(0, x0), min(W, x1 + 1), dtype=float)
            if len(xo) == 0:
                continue
            f = (xo - Lo2[i]) / max(Ro2[i] - Lo2[i], 1.0)
            xs = Ls[i] + f * (Rs[i] - Ls[i])
            yy = np.full(xs.shape, ysrc[i])
            col = bilinear(b, np.clip(xs, 0, W - 2), yy)
            al = np.clip(np.minimum(xo - Lo2[i] + 1.0, Ro2[i] - xo + 1.0), 0, 1)
            idx = xo.astype(int)
            take = al > new_alpha[yi, idx]
            new_rgb[yi, idx[take]] = col[take]
            new_alpha[yi, idx[take]] = al[take]

    # leftovers of the old skis that the new ones do not cover: fill along the row from outside
    old_d = np.asarray(Image.fromarray((old_mask * 255).astype("uint8")).filter(ImageFilter.MaxFilter(3))) > 0
    newm = np.zeros((H, W), bool)
    newm[:Y0 + 1] = new_alpha > 0.5
    left_over = old_d & ~newm
    left_over[Y0 + 1:] = False
    blocked = old_d | newm
    n_left = 0
    for y in range(0, Y0 + 1):
        xs = np.nonzero(left_over[y])[0]
        if len(xs) == 0:
            continue
        runs, s, p = [], xs[0], xs[0]
        for x in xs[1:]:
            if x - p > 1:
                runs.append((s, p))
                s = x
            p = x
        runs.append((s, p))
        for s, p in runs:
            n_left += p - s + 1
            lx = s - 1
            while lx >= 0 and blocked[y, lx]:
                lx -= 1
            rx = p + 1
            while rx < W and blocked[y, rx]:
                rx += 1
            touch_new_left = s - 1 >= 0 and newm[y, s - 1]
            touch_new_right = p + 1 < W and newm[y, p + 1]
            lc = out[y, lx].copy() if lx >= 0 else None
            rc = out[y, rx].copy() if rx < W else None
            for x in range(s, p + 1):
                if touch_new_left and rc is not None:
                    out[y, x] = rc
                elif touch_new_right and lc is not None:
                    out[y, x] = lc
                elif lc is not None and rc is not None:
                    f = (x - lx) / max(1, rx - lx)
                    out[y, x] = lc * (1 - f) + rc * f
                else:
                    out[y, x] = lc if lc is not None else rc
    print("leftover pixels filled:", n_left)

    # composite the new skis with a soft edge
    a = Image.fromarray((np.clip(new_alpha, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.6))
    a = np.asarray(a).astype(float)[..., None] / 255.0
    out[:Y0 + 1] = out[:Y0 + 1] * (1 - a) + new_rgb * a

    # --- poles: remove grips + straps, fill each row from the background just right of the ski ---
    hy0, hy1 = HOLE_Y
    # the right ski's right edge as a straight line (per-row detection fails where the binding
    # covers the edge), then start the patch a few px right of it
    ey = np.arange(hy0 - 30, hy1 + 30)
    ex = np.array([ski_edge_right(b, y) for y in ey], float)
    keep = np.ones(len(ey), bool)
    for _ in range(4):
        cf = np.polyfit(ey[keep], ex[keep], 1)
        res = ex - np.polyval(cf, ey)
        keep = np.abs(res) < 2.0
    print("   right ski edge near the grips: x = %.1f at y=%d .. %.1f at y=%d" % (
        np.polyval(cf, hy0), hy0, np.polyval(cf, hy1), hy1))
    starts = {y: int(round(np.polyval(cf, y))) + 4 for y in range(hy0 - 3, hy1 + 3)}
    # background colour per row: pixels right of the ski that are not red, not the bright binding,
    # not the dark strap/grip; then smoothed over a few rows
    Lb = lum(b)
    cols, prev = [], None
    for y in range(hy0, hy1):
        seg = b[y, starts[y]:700]
        ls = Lb[y, starts[y]:700]
        ok = (seg[:, 0] - seg[:, 1] < 12) & (ls > 38) & (ls < 150) & (np.abs(seg[:, 0] - seg[:, 2]) < 30)
        col = np.median(seg[ok], axis=0) if ok.sum() >= 2 else prev
        if col is None:
            col = np.array([60.0, 63.0, 70.0])
        cols.append(col)
        prev = col
    cols = np.array(cols)
    cols = np.array([np.median(cols[max(0, i - 4):i + 5], axis=0) for i in range(len(cols))])
    for k, y in enumerate(range(hy0, hy1)):
        x_start = starts[y]
        n = W - x_start
        out[y, x_start:] = cols[k][None, :] * np.linspace(1.0, 0.96, n)[:, None]
    # soften the patch a little, only right of the ski
    ys0, ys1 = hy0 - 3, hy1 + 3
    region = out[ys0:ys1, 660:W].copy()
    blur = np.asarray(Image.fromarray(np.clip(region, 0, 255).astype("uint8")).filter(
        ImageFilter.GaussianBlur(1.5))).astype(float)
    for y in range(ys0, ys1):
        xs0 = starts[y] + 1 - 660
        out[y, 660 + xs0:W] = blur[y - ys0, xs0:]

    # shaft colour profile sampled on the snow (rows 1180..1300) of pole 1
    x1340, sl, hw = POLES[0]
    offs = np.arange(-9, 10)
    prof = []
    for y in range(1180, 1300):
        cx = x1340 + sl * (1340 - y)
        prof.append(bilinear(b, cx + offs.astype(float), np.full(len(offs), float(y))))
    prof = np.median(np.array(prof), axis=0)
    pl = lum(prof)
    snow_l = np.median(np.concatenate([pl[:3], pl[-3:]]))
    alpha = np.clip((snow_l - pl) / (snow_l - pl.min() + 1e-6), 0, 1)
    snow_col = np.median(np.concatenate([prof[:3], prof[-3:]]), axis=0)
    core_col = np.median(prof[alpha > 0.85], axis=0)
    shaft_col = np.where(alpha[:, None] > 0.25,
                         (prof - (1 - alpha[:, None]) * snow_col) / np.maximum(alpha[:, None], 0.25),
                         core_col)
    shaft_col = np.clip(shaft_col, 0, 255)

    for (x1340, sl, hw) in POLES:
        scale = hw / 5.0
        for y in range(0, hy1 + 6):
            cx = x1340 + sl * (1340 - y)
            if cx - hw * 2 > W:
                continue
            for i, o in enumerate(offs):
                if alpha[i] <= 0.02:
                    continue
                xf = cx + o * scale
                xi = int(np.floor(xf))
                f = xf - xi
                for xx, wgt in ((xi, 1 - f), (xi + 1, f)):
                    if 0 <= xx < W:
                        al = alpha[i] * wgt
                        if y <= Y0 and a[y, xx, 0] > 0.5:
                            continue   # behind the skis
                        if y > hy1 - 2:
                            al *= max(0.0, (hy1 + 6 - y) / 8.0)
                        out[y, xx] = out[y, xx] * (1 - al) + shaft_col[i] * al

    Image.fromarray(np.clip(out, 0, 255).astype("uint8")).save(OUT)
    print("saved", OUT, "| tip moved up by", delta, "px")


if __name__ == "__main__":
    main()
