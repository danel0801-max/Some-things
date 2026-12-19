"""Cover the Kling watermarks ("AI" badge top-left, "KlingAI ..." bottom-right) with nearby background.

Works when the corners are plain sky/snow, which is the case for our frames.
Usage: python clean_watermark.py input output
"""
import sys

from PIL import Image, ImageDraw, ImageFilter


def patch(im, box, src_dx, src_dy):
    """Replace `box` with the same-size area shifted by (src_dx, src_dy), feathered."""
    x0, y0, x1, y1 = box
    src = im.crop((x0 + src_dx, y0 + src_dy, x1 + src_dx, y1 + src_dy))
    m = Image.new("L", src.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((4, 4, src.size[0] - 4, src.size[1] - 4), radius=8, fill=255)
    im.paste(src, (x0, y0), m.filter(ImageFilter.GaussianBlur(4)))


def clean(im: Image.Image) -> Image.Image:
    im = im.convert("RGB").copy()
    w, h = im.size
    sx, sy = w / 1129, h / 2000  # boxes measured on Kling's 1129x2000 output
    # top-left "AI" badge: take sky from just to the right
    patch(im, (int(10 * sx), int(15 * sy), int(75 * sx), int(70 * sy)), int(90 * sx), 0)
    # bottom-right "KlingAI 3.0 Omni": take snow from just above
    patch(im, (int(790 * sx), int(1910 * sy), int(1110 * sx), int(1985 * sy)), 0, -int(95 * sy))
    return im


if __name__ == "__main__":
    clean(Image.open(sys.argv[1])).save(sys.argv[2])
