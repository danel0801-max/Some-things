"""Final color grade for all keyframes: white snow + livelier colors.

Day frames: removes the grey/green/blue cast from snow (only low-saturation pixels are corrected,
coloured things like the jacket, skis and sky are left alone), brightens the snow to near white,
then raises the saturation of coloured areas. Interior and sunset frames: saturation only.
Originals in keyframes/ are not touched; results go to keyframes_graded/.

Usage (from the project folder): ~/.venvs/print3d/bin/python -I tools/grade_frames.py
"""
import os
import numpy as np
from PIL import Image, ImageFilter

M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
WHITE = np.array([0.95047, 1.0, 1.08883])


def to_lab(rgb):
    c = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    xyz = c @ M.T / WHITE
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def to_rgb(lab):
    fy = (lab[..., 0] + 16) / 116
    fx = fy + lab[..., 1] / 500
    fz = fy - lab[..., 2] / 200
    f = np.stack([fx, fy, fz], -1)
    xyz = np.where(f ** 3 > 0.008856, f ** 3, (f - 16 / 116) / 7.787) * WHITE
    c = np.clip(xyz @ np.linalg.inv(M).T, 0, 1)
    return np.where(c > 0.0031308, 1.055 * c ** (1 / 2.4) - 0.055, 12.92 * c)


# frame -> mode
FRAMES = [
    ("01", "interior"), ("02", "interior"), ("03", "interior"),
    ("04", "day"), ("05", "day"), ("06", "day"), ("07", "day"), ("08", "day"), ("08a", "day"),
    ("09", "day"), ("10", "day"), ("11", "day"), ("11a", "day"), ("12", "day"), ("13", "day"),
    ("14", "day"),
    ("15", "sunset"), ("16", "sunset"),
]
SAT = {"interior": 1.18, "day": 1.28, "sunset": 1.15}
SNOW_TARGET_B = -2.0      # snow very slightly cool white (0 = neutral)
SNOW_HIGHLIGHT_L = 95.0   # bright snow should reach this lightness


def neutralize_snow(lab):
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    C = np.hypot(a, b)
    snow = (L > 35) & (C < 24)
    if snow.sum() < 500:
        return lab
    # cast of the snow per lightness band (shadows and highlights can have different casts)
    edges = np.arange(30, 101, 5)
    centers, ma, mb = [], [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = snow & (L >= lo) & (L < hi)
        if m.sum() > 200:
            centers.append((lo + hi) / 2)
            ma.append(np.median(a[m]))
            mb.append(np.median(b[m]))
    if not centers:
        return lab
    off_a = np.interp(L, centers, 0.0 - np.array(ma))
    off_b = np.interp(L, centers, SNOW_TARGET_B - np.array(mb))
    w = np.clip(1.0 - C / 36.0, 0, 1) * np.clip((L - 20) / 20, 0, 1)   # only near-neutral, not too dark
    out = lab.copy()
    out[..., 1] = a + off_a * w
    out[..., 2] = b + off_b * w
    # brighten the snow: the bright snow reaches near white, darks stay where they are
    p90 = np.percentile(L[snow], 90)
    k = np.clip(SNOW_HIGHLIGHT_L / max(p90, 1), 1.0, 1.25)
    t = np.clip(L / 100.0, 0, 1)
    out[..., 0] = np.clip(L + (L * k - L) * t, 0, 100)
    return out


def saturate(lab, s):
    a, b = lab[..., 1], lab[..., 2]
    C = np.hypot(a, b)
    w = np.clip((C - 6) / 14, 0, 1)      # neutral snow / greys stay neutral
    g = 1 + (s - 1) * w
    out = lab.copy()
    out[..., 1] = a * g
    out[..., 2] = b * g
    return out


# Brighter brick-red jacket (and red skis). In several frames the jacket is dark and brownish
# (low chroma), so a plain multiply is not enough: jacket-coloured pixels are pulled up to a
# minimum colourfulness that depends on their lightness, a little lighter, and a little towards red.
# Faces and log walls are yellower (hue ~55-75), sky and skin highlights lighter: left alone.
JACKET_HUE = 42.0


def skin_protect(lab):
    """1 = leave alone: faces and hands (skin-coloured areas, widened so face shadows are covered)."""
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    C = np.hypot(a, b)
    hue = np.degrees(np.arctan2(b, a))
    skin = (hue > 52) & (hue < 80) & (C > 10) & (C < 45) & (L > 36) & (L < 80)
    m = Image.fromarray((skin * 255).astype("uint8"))
    m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))   # drop specks
    big = max(9, (min(m.size) // 40) | 1)
    m = m.filter(ImageFilter.MaxFilter(big)).filter(ImageFilter.GaussianBlur(big / 2))
    return np.clip(np.asarray(m).astype(float) / 255 * 1.6, 0, 1)


def brighten_reds(lab, protect=None):
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    C = np.hypot(a, b)
    hue = np.degrees(np.arctan2(b, a))
    w_h = np.clip((hue - 26) / 6, 0, 1) * np.clip((63 - hue) / 7, 0, 1)
    w_c = np.clip((C - 8) / 6, 0, 1)
    w_l = np.clip((58 - L) / 8, 0, 1)
    w = w_h * w_c * w_l
    if protect is not None:
        w = w * (1 - protect)
    target = np.clip(2.3 * L + 8, 0, 60)            # dark pixels cannot hold as much colour
    C2 = C + (np.maximum(target, C * 1.25) - C) * w
    h2 = hue + (JACKET_HUE - hue) * 0.5 * w
    out = lab.copy()
    out[..., 1] = C2 * np.cos(np.radians(h2))
    out[..., 2] = C2 * np.sin(np.radians(h2))
    out[..., 0] = np.clip(L + 6.0 * w * np.clip((50 - L) / 20, 0, 1), 0, 100)
    return out


def find(n):
    for ext in (".webp", ".png"):
        p = f"keyframes/{n}_ps2{ext}"
        if os.path.exists(p):
            return p
    return None


def main():
    os.makedirs("keyframes_graded", exist_ok=True)
    for n, mode in FRAMES:
        p = find(n)
        if p is None:
            print("missing", n)
            continue
        im = Image.open(p).convert("RGB")
        lab = to_lab(np.asarray(im).astype(np.float64) / 255)
        protect = skin_protect(lab)
        if mode == "day":
            lab = neutralize_snow(lab)
        lab = saturate(lab, SAT[mode])
        if mode in ("day", "sunset"):
            lab = brighten_reds(lab, protect)
        out = (np.clip(to_rgb(lab), 0, 1) * 255 + 0.5).astype(np.uint8)
        dst = f"keyframes_graded/{n}_ps2.png"
        Image.fromarray(out).save(dst)
        print(dst, mode)


if __name__ == "__main__":
    main()
