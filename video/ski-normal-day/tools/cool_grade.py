"""Tone down too-warm light: cooler white balance, less saturation in warm highlights, softer highlights.
Usage: ~/.venvs/print3d/bin/python -I tools/cool_grade.py IN OUT strength(0..1)
"""
import sys
import numpy as np
from PIL import Image

src, dst, k = sys.argv[1], sys.argv[2], float(sys.argv[3])
a = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255.0
# white balance toward cooler
a = a * np.array([1 - 0.08 * k, 1 - 0.02 * k, 1 + 0.07 * k], np.float32)
# desaturate warm, bright pixels more than others
lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])[..., None]
warm = np.clip((a[..., 0] - a[..., 2]) * 2.0, 0, 1)[..., None]
bright = np.clip((lum - 0.35) * 2.0, 0, 1)
sat = 1 - k * (0.12 + 0.35 * warm * bright)
a = lum + (a - lum) * sat
# soften the hottest highlights
a = np.where(a > 0.8, 0.8 + (a - 0.8) * (1 - 0.45 * k), a)
Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(dst)
print(dst)
