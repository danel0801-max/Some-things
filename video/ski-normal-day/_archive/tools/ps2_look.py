"""PS2-era "soapy" look for keyframes and stills.

Makes a sharp AI image look like the reference video: a game frame rendered at
low resolution, upscaled, slightly over-sharpened, with a light bloom and warm
grade.

Usage:
    python ps2_look.py input.png output.png [--scale 0.5] [--bloom 0.25] [--warm 1.0]

Parameters (defaults tuned on reference/style/clean_*.png):
    --scale   internal render resolution as a fraction of the output (lower = softer)
    --bloom   strength of the glow around bright areas (0 = off)
    --warm    warm color grade strength (0 = off, 1 = like the reference)
    --width   output width in px; height follows the aspect ratio (default: keep size)
"""
import argparse

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter


def ps2_look(im: Image.Image, scale=0.5, bloom=0.25, warm=1.0, width=None) -> Image.Image:
    im = im.convert("RGB")
    if width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    w, h = im.size

    # 1. Render at low resolution, then upscale: soft edges and smeared texture detail.
    low = im.filter(ImageFilter.GaussianBlur(0.6)).resize(
        (max(1, int(w * scale)), max(1, int(h * scale))), Image.BILINEAR)
    soft = low.resize((w, h), Image.BICUBIC)

    # 2. Mild over-sharpening, like a cheap upscaler: halos without real detail.
    soft = soft.filter(ImageFilter.UnsharpMask(radius=2.5, percent=45, threshold=2))

    a = np.asarray(soft, dtype=np.float32) / 255.0

    # 3. Bloom: blurred highlights added back with a screen blend.
    if bloom > 0:
        lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
        mask = np.clip((lum - 0.68) / 0.32, 0, 1)[..., None]
        glow_src = Image.fromarray((a * mask * 255).astype(np.uint8))
        glow = np.asarray(glow_src.filter(ImageFilter.GaussianBlur(w / 60)), dtype=np.float32) / 255.0
        a = 1 - (1 - a) * (1 - glow * bloom)

    # 4. Warm grade on skin, snow and highlights only, so the sky stays deep blue.
    if warm > 0:
        lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
        bluish = np.clip((a[..., 2] - a[..., 0]) * 4, 0, 1)  # 1 on sky, 0 on skin/snow
        k = (warm * (1 - bluish) * np.clip(lum * 1.5, 0, 1))[..., None]
        a = a * (1 + k * np.array([0.06, 0.015, -0.07], dtype=np.float32))

    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    # 5. Punchy console colors: more contrast and saturation, like the reference.
    out = ImageEnhance.Contrast(out).enhance(1 + 0.10 * warm)
    return ImageEnhance.Color(out).enhance(1 + 0.18 * warm)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--scale", type=float, default=0.5)
    p.add_argument("--bloom", type=float, default=0.25)
    p.add_argument("--warm", type=float, default=1.0)
    p.add_argument("--width", type=int, default=None)
    args = p.parse_args()
    ps2_look(Image.open(args.input), args.scale, args.bloom, args.warm, args.width).save(args.output)


if __name__ == "__main__":
    main()
