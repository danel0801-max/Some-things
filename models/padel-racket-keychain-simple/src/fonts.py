"""Text in a system font as shapely geometry (mm), for lettering that has to print with the 0.4 nozzle.

    text_2d("PADEL CLUB", FONTS["copperplate_bold"], width=23.0, cap_height=2.7)
gives the line at exactly `width` (letter spacing is adjusted to fill it) with capitals `cap_height`
tall, its centre at the origin.
"""

import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTCollection, TTFont
from shapely import affinity
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "padel-racket-keychain" / "src"))
import logo  # noqa: E402

SUP, SYS = "/System/Library/Fonts/Supplemental/", "/System/Library/Fonts/"
FONTS = {  # name: (file, face index in the collection)
    "copperplate_bold": (SUP + "Copperplate.ttc", 2),
    "optima_bold": (SYS + "Optima.ttc", 1),
    "gill_sans_semibold": (SUP + "GillSans.ttc", 4),
    "gill_sans_bold": (SUP + "GillSans.ttc", 1),
    "futura_medium": (SUP + "Futura.ttc", 0),
    "avenir_next_demibold": (SYS + "Avenir Next.ttc", 2),
    "rockwell_bold": (SUP + "Rockwell.ttc", 2),
    "avenir_next_condensed_bold": (SYS + "Avenir Next Condensed.ttc", None),  # index looked up by name
}
FACE_NAMES = {"avenir_next_condensed_bold": "Avenir Next Condensed Bold"}


def _font(spec):
    path, idx = spec
    if not path.endswith(".ttc"):
        return TTFont(path)
    fonts = TTCollection(path).fonts
    if idx is None:  # find the face by its full name
        want = [n for k, n in FACE_NAMES.items() if FONTS[k] == spec][0]
        return next(f for f in fonts if f["name"].getDebugName(4) == want)
    return fonts[idx]


def _cap_height(font):
    os2 = font["OS/2"]
    ch = getattr(os2, "sCapHeight", 0)
    if ch:
        return ch
    gs = font.getGlyphSet()
    from fontTools.pens.boundsPen import BoundsPen
    bp = BoundsPen(gs)
    gs[font.getBestCmap()[ord("H")]].draw(bp)
    return bp.bounds[3]


def text_2d(text, spec, width, cap_height):
    font = _font(spec)
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    s = cap_height / _cap_height(font)
    glyphs, x = [], 0.0
    for ch in text:
        name = cmap[ord(ch)]
        adv = font["hmtx"][name][0]
        if ch != " ":
            pen = SVGPathPen(gs)
            gs[name].draw(TransformPen(pen, (s, 0, 0, s, x, 0)))
            g = logo._rings_to_geometry(logo._svg_path_rings(pen.getCommands()))
            glyphs.append(g)
        else:
            glyphs.append(None)
        x += adv * s
    # spread the letters (keep words together as letters) to fill `width`
    parts = [g for g in glyphs if g is not None]
    natural = unary_union(parts).bounds
    extra = (width - (natural[2] - natural[0])) / max(len(text) - 1, 1)
    out = []
    for i, g in enumerate(glyphs):
        if g is not None:
            out.append(affinity.translate(g, i * extra, 0))
    geom = unary_union(out)
    x0, y0, x1, y1 = geom.bounds
    return affinity.translate(geom, -(x0 + x1) / 2, -(y0 + y1) / 2)
