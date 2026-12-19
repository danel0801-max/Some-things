"""Console-era look as a post pass: downscale to PS2-like resolution, slight color depth reduction, upscale back.
Usage: ~/.venvs/print3d/bin/python -I tools/ps2_look.py IN OUT [short_side] [bits]
"""
import sys
from PIL import Image, ImageFilter, ImageEnhance

src, dst = sys.argv[1], sys.argv[2]
short = int(sys.argv[3]) if len(sys.argv) > 3 else 360
bits = int(sys.argv[4]) if len(sys.argv) > 4 else 5

im = Image.open(src).convert("RGB")
W, H = im.size
s = short / min(W, H)
small = im.resize((max(1, round(W * s)), max(1, round(H * s))), Image.BOX)
# texture smoothing inside surfaces, like low-res filtered textures
small = small.filter(ImageFilter.SMOOTH)
# reduce color depth a little (console-era banding)
small = small.point(lambda v: (v >> (8 - bits)) << (8 - bits) | (1 << (7 - bits)))
small = ImageEnhance.Color(small).enhance(0.92)
out = small.resize((720, round(720 * H / W)), Image.BILINEAR)
out.save(dst, quality=95)
print(dst, out.size)
