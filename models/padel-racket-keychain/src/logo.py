"""Brand artwork from the Bajada brand book PDF as 2D shapely geometry (millimetres).

Everything is taken as exact vector outlines from the PDF (page 3, green on white):
  - "player"     : the padel player silhouette (PDF drawing, no font involved)
  - "bajada"     : the word "Bajada", font Allegretto Script One (embedded in the PDF)
  - "padel_club" : "PADEL CLUB", already converted to outlines in the PDF

Then the artwork is adapted for printing with a 0.2 mm nozzle:
  - strokes thinner than MIN_STROKE are thickened (only the thin places, the rest is untouched);
  - the small racket in the player's hand is filled solid (no dot pattern).
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import pymupdf
import shapely
from shapely import affinity
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

PDF_PATH = Path("/Users/danelgabulov/Downloads/Bajada eng 2.pdf")
PDF_PAGE = 2  # 0-based: page 3, green logo on white

PT = 25.4 / 72.0  # one PDF point in mm (only used for reporting)
CURVE_STEPS = 24  # line segments per Bezier curve when flattening

# --------------------------------------------------------------------------- parsing


def _bezier(p0, p1, p2, p3, n=CURVE_STEPS):
    pts = []
    for i in range(1, n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


_TOKEN = re.compile(r"[MLCHVZQmlchvzq]|-?(?:\d+\.?\d*|\.\d+)(?:[eE]-?\d+)?")


def _svg_path_rings(d: str):
    """Absolute M/L/H/V/C/Q/Z path data -> list of closed point rings."""
    toks = _TOKEN.findall(d)
    rings, cur, cmd, i = [], [], None, 0
    pos = (0.0, 0.0)

    def num():
        nonlocal i
        v = float(toks[i])
        i += 1
        return v

    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd in "Zz":
                if len(cur) > 2:
                    rings.append(cur)
                cur = []
                continue
        if cmd == "M":
            if len(cur) > 2:
                rings.append(cur)
            pos = (num(), num())
            cur = [pos]
            cmd = "L"  # implicit lineto after moveto
        elif cmd == "L":
            pos = (num(), num())
            cur.append(pos)
        elif cmd == "H":
            pos = (num(), pos[1])
            cur.append(pos)
        elif cmd == "V":
            pos = (pos[0], num())
            cur.append(pos)
        elif cmd == "C":
            c1 = (num(), num())
            c2 = (num(), num())
            p = (num(), num())
            cur.extend(_bezier(pos, c1, c2, p))
            pos = p
        elif cmd == "Q":
            q = (num(), num())
            p = (num(), num())
            c1 = (pos[0] + 2 / 3 * (q[0] - pos[0]), pos[1] + 2 / 3 * (q[1] - pos[1]))
            c2 = (p[0] + 2 / 3 * (q[0] - p[0]), p[1] + 2 / 3 * (q[1] - p[1]))
            cur.extend(_bezier(pos, c1, c2, p))
            pos = p
        else:
            raise ValueError(f"unsupported path command {cmd!r}")
    if len(cur) > 2:
        rings.append(cur)
    return rings


def _rings_to_geometry(rings):
    """Nonzero-style fill for font/vector outlines: rings wound one way add, the other way cut."""
    add, cut = [], []
    for r in rings:
        poly = Polygon(r)
        if not poly.is_valid:
            poly = poly.buffer(0)
        if poly.is_empty or poly.area < 1e-9:
            continue
        signed = shapely.Polygon(r).exterior.is_ccw
        (add if signed else cut).append(poly)
    # the majority winding is the "outer" one
    if sum(p.area for p in cut) > sum(p.area for p in add):
        add, cut = cut, add
    geom = unary_union(add)
    if cut:
        geom = geom.difference(unary_union(cut))
    return geom


def _matrix(tf: str):
    a, b, c, d, e, f = (float(v) for v in re.findall(r"-?[\d.]+(?:e-?\d+)?", tf))
    return [a, c, b, d, e, f]  # shapely affine_transform order


@lru_cache(maxsize=1)
def raw_artwork():
    """The three artwork pieces in PDF points, y pointing UP, exactly as drawn in the PDF."""
    doc = pymupdf.open(PDF_PATH)
    svg = doc[PDF_PAGE].get_svg_image(text_as_path=True)
    page_h = doc[PDF_PAGE].rect.height

    glyphs = {m.group(1): m.group(2) for m in re.finditer(r'<path id="(font_[^"]+)" d="([^"]*)"', svg)}
    letters = []
    for m in re.finditer(r'<use [^>]*xlink:href="#([^"]+)" transform="(matrix\([^)]*\))"', svg):
        g = _rings_to_geometry(_svg_path_rings(glyphs[m.group(1)]))
        letters.append(affinity.affine_transform(g, _matrix(m.group(2))))
    bajada = unary_union(letters)

    drawings = []
    for m in re.finditer(r'<path transform="(matrix\([^)]*\))" d="([^"]*)"', svg):
        g = _rings_to_geometry(_svg_path_rings(m.group(2)))
        drawings.append(affinity.affine_transform(g, _matrix(m.group(1))))

    # flip SVG (y down) to y up
    flip = lambda g: affinity.affine_transform(g, [1, 0, 0, -1, 0, page_h])
    bajada = flip(bajada)
    drawings = [flip(g) for g in drawings]
    # the player is the tall drawing, "PADEL CLUB" the wide one
    drawings.sort(key=lambda g: (g.bounds[3] - g.bounds[1]) / (g.bounds[2] - g.bounds[0]))
    padel_club, player = drawings[0], drawings[-1]
    return {"player": player, "bajada": bajada, "padel_club": padel_club}


# --------------------------------------------------------------------------- print adaptation


def _polys(g):
    if g.is_empty:
        return []
    return list(g.geoms) if isinstance(g, MultiPolygon) else [g] if isinstance(g, Polygon) else [
        p for p in getattr(g, "geoms", []) if isinstance(p, Polygon)
    ]


def thicken(g, grow: float):
    """Grow every outline outwards by `grow` mm: each stroke gets 2*grow wider, shapes stay smooth."""
    if grow <= 0:
        return g
    return g.buffer(grow, join_style="round", quad_segs=8)


def open_gaps(g, min_gap: float):
    """Background gaps between strokes narrower than min_gap are widened to min_gap
    (cut into the artwork), so the green between white strokes still prints."""
    if min_gap <= 0:
        return g
    r = min_gap / 2
    narrow = g.buffer(r, quad_segs=8).buffer(-r, quad_segs=8).difference(g)
    # keep only real channels between strokes; tiny wedges in concave corners are not gaps
    narrow = unary_union([p for p in _polys(narrow) if p.area > 0.01 and p.length > 6 * min_gap])
    if narrow.is_empty:
        return g
    return g.difference(narrow.buffer(r * 0.6, quad_segs=8)).buffer(0)


def fill_holes_in(g, region):
    """Fill the holes of g that lie inside region (used for the player's racket head)."""
    out = []
    for p in _polys(g):
        keep = [i for i in p.interiors if not region.contains(Polygon(i))]
        out.append(Polygon(p.exterior, keep))
    return unary_union(out)


def min_gap_report(g, gap: float):
    """Area (mm2) of places where two parts of g come closer than `gap` (would merge when printed)."""
    closed = g.buffer(gap / 2).buffer(-gap / 2)
    return closed.difference(g).area


def scaled(g, mm_per_pt: float, mirror: bool = False):
    """Scale to mm and centre on the origin (bounding-box centre)."""
    minx, miny, maxx, maxy = g.bounds
    g = affinity.translate(g, -(minx + maxx) / 2, -(miny + maxy) / 2)
    g = affinity.scale(g, mm_per_pt * (-1 if mirror else 1), mm_per_pt, origin=(0, 0))
    return g


def _no_holes(g):
    return unary_union([Polygon(p.exterior) for p in _polys(g)])


def player_art(height_mm: float, grow: float, min_gap: float, mirror: bool, solid: bool = False, close_mm: float = 0.45):
    """The player silhouette. solid=True: one solid figure -- every inner gap (belt, sleeve, shoe and
    sock lines, the racket's holes) is filled, and narrow slits up to close_mm that open onto the
    outline are closed too."""
    raw = raw_artwork()["player"]
    minx, miny, maxx, maxy = raw.bounds
    h = maxy - miny
    if solid:
        g = scaled(_no_holes(raw), height_mm / h, mirror)
        r = close_mm / 2
        g = _no_holes(g.buffer(r, quad_segs=16).buffer(-r, quad_segs=16))
        return thicken(g, grow)
    # the racket head is the top-right part of the drawing (top 13 % of height, right half)
    racket = shapely.box((minx + maxx) / 2, maxy - 0.13 * h, maxx, maxy)
    filled = fill_holes_in(raw, racket)
    g = scaled(filled, height_mm / h, mirror)
    return open_gaps(thicken(g, grow), min_gap)


def wordmark_art(width_mm: float, grow: float, min_gap: float):
    """'Bajada' over 'PADEL CLUB', keeping the brand book layout, scaled to width_mm."""
    art = raw_artwork()
    both = unary_union([art["bajada"], art["padel_club"]])
    minx, miny, maxx, maxy = both.bounds
    g = scaled(both, width_mm / (maxx - minx))
    return open_gaps(thicken(g, grow), min_gap)


def to_rings(g):
    """shapely geometry -> [(outer_pts, [hole_pts, ...]), ...] for building CAD faces."""
    out = []
    for p in _polys(g):
        p = p.simplify(0.005)
        if p.area < 0.01:
            continue
        out.append((list(p.exterior.coords)[:-1], [list(i.coords)[:-1] for i in p.interiors if Polygon(i).area > 0.005]))
    return out


def min_stroke(g, share=0.01):
    """Thinnest stroke width (mm): the smallest w whose morphological opening removes more than
    `share` of the area."""
    A = g.area
    for i in range(5, 120):
        w = i / 100
        if A - g.buffer(-w / 2).buffer(w / 2).area > share * A:
            return w
    return 1.2


def counters(g):
    """The closed counters (holes) of g, e.g. the bowls of 'a', 'P', 'A', 'D', 'B'."""
    return unary_union([Polygon(i) for p in _polys(g) for i in p.interiors])


def bolden(g, grow, keep=0.03, min_counter=0.5):
    """Grow the strokes OUTWARDS by `grow` while keeping the counters open: a counter shrinks by
    at most `keep` per side, and is never left narrower than `min_counter` (re-cut at its centre)."""
    holes = counters(g)
    out = thicken(g, grow)
    if holes.is_empty:
        return out
    keep_holes = holes.buffer(-keep, quad_segs=8)
    # counters narrower than min_counter after that: open a min_counter wide core along their middle
    thin = holes.difference(holes.buffer(-min_counter / 2, quad_segs=8).buffer(min_counter / 2, quad_segs=8))
    core = unary_union([keep_holes, thin.intersection(holes).buffer(-0.001)])
    return out.difference(core).buffer(0)


def letter_spaced(g, min_gap):
    """Shift the separate letters of g apart (left to right) so neighbours are at least min_gap apart."""
    ps = sorted(_polys(g), key=lambda p: p.bounds[0])
    out, shift = [ps[0]], 0.0
    for prev, p in zip(ps, ps[1:]):
        gap = prev.distance(p)
        shift += max(0.0, min_gap - gap)
        out.append(affinity.translate(p, shift, 0))
    return unary_union(out)


def thicken_to(g, target, min_gap):
    """Grow the outlines so the thinnest stroke reaches `target` mm (outwards: counters stay open),
    keep gaps >= min_gap."""
    grow = max(0.0, (target - min_stroke(g)) / 2)
    return open_gaps(bolden(g, grow), min_gap)
