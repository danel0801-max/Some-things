"""Bajada Padel Club -- Christmas tree ornament, made from the simple keychain
(../padel-racket-keychain-simple): same outline, proportions, flat wrapped handle with its flared
butt, hole grid and branding.

Brief 23.11.2026, revised twice the same day:
  - size: overall length LENGTH (100-120 mm), thickness THICKNESS (7-8 mm) as separate parameters.
    The whole design is built at its original size with thickness THICKNESS / scale and then scaled
    uniformly, so every detail (edge roundings, wrap, holes, branding) keeps its proportions;
  - TWO colours (AMS lite): body in the brand colour, branding in WHITE, inlaid INLAY deep flush with
    both faces (side 1 the player, side 2 "Bajada" with "PADEL CLUB" right under it);
  - "Bajada" strokes no thinner than MIN_LINE at the smallest size MIN_SIZE_LEN; "PADEL CLUB" small
    (CLUB_CAP at MIN_SIZE_LEN) and thin (CLUB_STEM) directly below "Bajada", so the holes still show
    around it; the letters and the player have a thin body-colour outline LETTER_HALO where they
    meet a dimple ("PADEL CLUB" everywhere: CLUB_HALO, a frame round the word);
  - the holes: exactly the keychain's grid, all of them, as DIMPLES DIMPLE_DEPTH deep on both faces
    (not through). Each face is on its own: a dimple is cut exactly where that face's branding does
    not cover the hole; the other face keeps its whole dimple there. Only crescents / slivers thinner
    than MIN_FEATURE (unprintable) are left flat / opened;
  - hanging: a short hidden channel for fishing line at the very top of the head, at mid-thickness:
    one round arc (radius ~6 mm) whose ends leave the rim square to it, so the two openings on the
    top of the rim (OPENING_SPAN apart) are round; their edge is rounded by MOUTH_ROUND. Never on a
    face. Push the line in one end, it follows the arc and comes out of the other; tie a loop: the
    racket hangs straight, handle down. Round section, no supports;
  - the handle is solid: no lanyard hole.
Printed flat, the lettering face on the bed (TEXT_ON_BED; before: side 1, the player): the bottom edges are round with a short chamfer at the
plate (no elephant foot), the top edges round.

    ~/.cache/cad/base/<hash>/bin/python3 src/ornament.py [100 110 120]
writes export/stl/bajada_ornament_<L>mm_body.stl and ..._white.stl
"""

import json
import math
import sys
import types
from pathlib import Path

# the brand-book PDF reader is only needed to trace the artwork, which is frozen in branding_2d.json
sys.modules.setdefault("pymupdf", types.ModuleType("pymupdf"))

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "padel-racket-keychain-simple" / "src"))
import simple as sm  # noqa: E402  (also puts the detailed version's src on the path)

import build123d as bd  # noqa: E402
from shapely import affinity, wkt  # noqa: E402
from shapely.geometry import LineString, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

k, logo, fonts = sm.k, sm.logo, sm.fonts

# ----------------------------------------------------------------- parameters (real mm)
LENGTH = 110.0  # overall length, head top to butt end: 100 / 110 / 120
THICKNESS = {100: 7.0, 110: 7.5, 120: 8.0}  # per length (7-8 mm); any other length: 7.5
INLAY = 0.8  # white depth, both faces: 4 layers of 0.2 -> opaque white over the body colour
DIMPLE_DEPTH = 1.0  # racket holes, both faces (5 layers of 0.2)
CONE_DIMPLES = False  # side 1 (on the bed): True = 45 deg cone dimples (no bridge over the dimple);
#   the user prefers the straight dimples (their bridge printed fine)
CONE_STEP = 0.2  # cone dimples narrow by this much per layer of this height
MIN_SIZE_LEN = 100.0  # the branding is sized for this (smallest) length: larger ones only get bolder
MIN_LINE = 0.8  # thinnest white stroke at MIN_SIZE_LEN (0.4 nozzle)
MIN_GAP = 0.6  # thinnest body-colour gap between white strokes at MIN_SIZE_LEN
MIN_FEATURE = 0.4  # one nozzle width: thinner dimple crescents / body slivers by the branding go
MIN_DIMPLE_AREA = 0.3  # mm2 at MIN_SIZE_LEN: smaller bits of a dimple (< 6 % of one) are left flat
CLUB_CAP = 4.0  # "PADEL CLUB" capital height at MIN_SIZE_LEN (was 3.4: on the print its counters closed);
#   the largest that keeps the word's 0.8 mm frame clear of the dimples round it (limit: the side ones)
CLUB_STEM = 0.7  # "PADEL CLUB" stroke width at MIN_SIZE_LEN: a little bolder than before (0.65), the
#   counters (A, D, B) still a little larger than before (0.8 would close them to 0.54 mm)
CLUB_FONT_STEM = 0.78  # the font's own stroke at CLUB_CAP (measured on the L)
WRAP_OVERLAP = 0.15  # the top and bottom halves of the wrap groove overlap this much at mid-thickness
PLAYER_SHIFT = 1.5  # the player moved this far to the viewer's left (at MIN_SIZE_LEN): his visual
#   centre sits on the axis, and the fewest dimple bits are cut off round him
LETTER_HALO = 0.45  # thin body-colour outline round the letters and the player: dimples stop short...
PLAYER_HALO = 0.8  # round the player (side 1, on the bed) two nozzle lines: a 0.45 mm ring was one
#   line squeezed between white and a dimple and did not print on the first layer
HALO_KEEP, HALO_MIN_W = 0.5, 0.6  # ...where at least half of the dimple piece, 0.6 mm wide, is left
CLUB_HALO = 0.45  # "PADEL CLUB": this outline everywhere, also where it leaves a dimple small or none
TEXT_ON_BED = True  # print the lettering face on the bed (the plate gives small letters crisp edges;
#   on the top face "PADEL CLUB" came out lumpy, its counters closed) and the player on top
LETTER_HALO_BED = 0.8  # the letters' outline on the bed face: two lines (one 0.45 line tore there)
CLUB_MIN_PIECE = 0.4  # bits of a dimple against the word smaller than this share of a hole: left flat
CLUB_W = 27.0  # "PADEL CLUB" line width at MIN_SIZE_LEN ("Bajada" is ~49)
CLUB_FONT = "avenir_next_condensed_bold"
LETTER_SMOOTH = 0.5  # "Bajada": V notches in the outline narrower than about this are filled
CLUB_GAP = 0.9  # from the lowest point of "Bajada" (the j) to the top of "PADEL CLUB": centres the
#   word between the dimple rows above and below it
OPENING_SPAN = 11.0  # line channel: its two round openings on the top of the rim, centre to centre
LINE_D = 2.5  # round channel (line up to ~0.8 mm; a little room for the top of the hole to sag)
MOUTH_ROUND = 0.4  # the edge of both openings is rounded off by this much


def branding():
    d = json.loads((HERE / "branding_2d.json").read_text())
    return wkt.loads(d["side1"]), wkt.loads(d["side2"])


def thickness_for(length):
    return THICKNESS.get(int(round(length)), 7.5)


def design_length():
    b = sm.keychain_plan_2d().bounds
    return b[3] - b[1]


def _s0():
    return MIN_SIZE_LEN / design_length()


def _smooth(g, r=0.08):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def _opening(g, w):
    return g.buffer(-w / 2, quad_segs=8).buffer(w / 2, quad_segs=8)


def _fill_notches(g, r):
    """Fill the small V notches in the outline (where script strokes join): bits that a closing of
    radius r adds, if they are small; the gaps between strokes are long and stay open."""
    add = g.buffer(r, quad_segs=8).buffer(-r, quad_segs=8).difference(g)
    small = [p for p in logo._polys(add) if p.area < 0.6 * r * r and p.length < 8 * r]
    return unary_union([g] + small).buffer(0)


def _bold_to(g, line):
    """Grow strokes outwards (counters stay open) until the thinnest is `line` (design mm)."""
    grow = max(0.0, (line - logo.min_stroke(g)) / 2) + 0.02
    return _smooth(logo.bolden(g, grow))


def side2_art():
    """'Bajada' (frozen keychain shape, made bolder) and a small 'PADEL CLUB' right below it."""
    s = _s0()
    line, gap = MIN_LINE / s, MIN_GAP / s
    _, a2 = branding()
    bajada = _bold_to(a2.difference(box(-50, -17, 50, -12.5)), line)
    bajada = _fill_notches(bajada, LETTER_SMOOTH / s)  # the little notches where strokes join
    thin = (CLUB_FONT_STEM - CLUB_STEM) / 2 / s  # the font's own strokes, thinned evenly
    club = fonts.text_2d("PADEL CLUB", fonts.FONTS[CLUB_FONT], CLUB_W / s, CLUB_CAP / s + 2 * thin)
    club = logo.letter_spaced(club, gap - 2 * thin)  # letters at least MIN_GAP apart once thinned
    club = _smooth(club.buffer(-thin, quad_segs=8), 0.04 / s)
    club = affinity.translate(club, -(club.bounds[0] + club.bounds[2]) / 2, 0)
    top = bajada.bounds[1] - CLUB_GAP / s
    club = affinity.translate(club, 0, top - club.bounds[3])
    return bajada, club


def face_dimples(art, holes, plan, halo=0.0):
    """The dimples of one face (design mm): each hole where that face's branding does not cover it.
    With a halo (real mm) a dimple piece stops that far short of the branding (a thin body-colour
    outline round the letters), unless that would leave less than HALO_KEEP of the piece or a strip
    narrower than HALO_MIN_W (in a letter's counter, between two letters): there the dimple runs up
    to the letter, so no visible part of a hole is lost. Only what the 0.4 nozzle cannot print is
    left out: crescents thinner than MIN_FEATURE stay flat, body slivers thinner than that between a
    dimple and the branding go to the dimple, crumbs under MIN_DIMPLE_AREA stay flat."""
    s0 = _s0()
    w = MIN_FEATURE / s0
    near = art.buffer(halo / s0, quad_segs=8) if halo else None
    pieces = []
    for p in logo._polys(_opening(holes.difference(art), w)):
        if near is not None and p.intersects(near):
            q = _opening(p.difference(near), w)
            if q.area >= HALO_KEEP * p.area and sm._round_fit(q) >= HALO_MIN_W / s0:
                p = q
        pieces.append(p)
    shown = unary_union(pieces)
    touched = unary_union([h for h in holes.geoms if h.intersects(art)])
    body = plan.difference(art).difference(shown)
    slivers = body.difference(_opening(body, w)).intersection(touched)  # never outside the hole
    slivers = [q for q in logo._polys(slivers) if q.area > 0.2 * w * w]  # skip buffer round-off crumbs
    d = unary_union([shown] + slivers).difference(art).buffer(0)
    # crumbs of a dimple squeezed between strokes read as specks of dirt, not as a hole: left flat
    return unary_union([q for q in logo._polys(d) if q.area > MIN_DIMPLE_AREA / s0 ** 2])


def arch(plan, s):
    """The line channel's centre line in design mm: one circular arc under the top of the head from
    one opening to the other. The openings sit on the top of the rim OPENING_SPAN apart and the arc
    leaves the rim square to its surface there, so both openings are round. Returns (centre,
    radius, [(opening point, outward normal of the rim) for left and right])."""
    ext = plan.exterior
    out = []
    for sgn in (-1, 1):
        x = sgn * OPENING_SPAN / 2 / s
        hit = ext.intersection(LineString([(x, 0.0), (x, 100.0)]))
        pts = [hit] if hit.geom_type == "Point" else list(hit.geoms)
        p = max(pts, key=lambda q: q.y)
        m, h = ext.project(p), 0.3 / s
        a, b = ext.interpolate(m - h), ext.interpolate(m + h)
        tx, ty = b.x - a.x, b.y - a.y
        ln = math.hypot(tx, ty)
        n = (ty / ln, -tx / ln)
        if n[1] < 0:
            n = (-n[0], -n[1])  # outwards = up at the top of the head
        out.append(((p.x, p.y), n))
    (pr, nr) = out[1]
    # circle tangent to the right normal at the right opening, centre on the axis (symmetric)
    R = pr[0] / nr[1]  # centre = p + R * (-n_y, n_x) lies on x = 0
    c = (0.0, pr[1] + R * nr[0])
    return c, R, out


def line_channel(plan, s, t):
    """The channel as a solid (design mm): round section LINE_D swept along the arc at mid-thickness,
    a short straight bit out through the rim at both ends, the edge of both openings rounded by
    MOUTH_ROUND (a small fillet all round: no slot, no bowl)."""
    r, zc, f = LINE_D / 2 / s, t / 2, MOUTH_ROUND / s
    c, R, out = arch(plan, s)
    (pl, nl), (pr, nr) = out
    v = lambda q: bd.Vector(q[0], q[1], zc)  # noqa: E731
    ext = 1.5 / s
    fl, fr = (pl[0] + nl[0] * ext, pl[1] + nl[1] * ext), (pr[0] + nr[0] * ext, pr[1] + nr[1] * ext)
    path = bd.Wire([bd.Edge.make_line(v(fl), v(pl)),
                    bd.Edge.make_three_point_arc(v(pl), v((0.0, c[1] - R)), v(pr)),
                    bd.Edge.make_line(v(pr), v(fr))])
    d0 = (v(pl) - v(fl)).normalized()
    solid = bd.sweep(bd.Face(bd.Wire.make_circle(r, bd.Plane(origin=v(fl), z_dir=d0))), path=path)
    # fillet of the opening's edge: a quarter circle from the hole wall (radius r, f deep) out to the
    # rim surface (radius r + f), revolved about the opening's axis
    prof = [(0.0, -f - 0.3 / s), (r, -f - 0.3 / s)]
    prof += [(r + f - f * math.cos(math.radians(a)), -f + f * math.sin(math.radians(a))) for a in range(0, 91, 6)]
    prof += [(r + f + 0.4 / s, 0.15 / s), (r + f + 0.4 / s, ext), (0.0, ext)]
    for q, n in out:
        pln = bd.Plane(origin=v(q), x_dir=(0, 0, 1), z_dir=(-n[1], n[0], 0.0))  # x: radial, y: axis
        face = bd.Face(bd.Wire.make_polygon([pln.from_local_coords((x, y)) for x, y in prof], close=True))
        solid = solid.fuse(bd.revolve(face, bd.Axis(v(q), (n[0], n[1], 0.0)), 360))
    return solid


def core_solid(plan, shrink, eps=0.01):
    """simple.body_solid(plan, shrink) with its thin slabs overlapping by eps: the union of slabs that
    only touch left zero-thickness seams in the core, and the wrap tool minus the core then cut a
    hairline slit through the handle at that height (z = rounding / middle band boundary)."""
    bands = [(y0, y1, max(r - shrink, 0.05)) for y0, y1, r in sm._bands()]
    plan = plan.buffer(-shrink, quad_segs=16)
    z_lo, z_hi = shrink, sm.T - shrink
    r_max = max(r for _, _, r in bands)
    n = round(r_max / sm.STEP)

    def inset(z, r):
        lo, hi = z - z_lo, z_hi - z
        phi = math.radians(90.0 - sm.BOTTOM_OVERHANG)
        z_c, i_c = r * (1 - math.cos(phi)), r * (1 - math.sin(phi))
        if lo < hi and lo < z_c:
            return i_c + (z_c - lo) * math.tan(math.radians(sm.BOTTOM_OVERHANG))
        d = min(lo, hi)
        return 0.0 if d >= r else r - math.sqrt(max(r * r - (r - d) ** 2, 0.0))

    def level(z):
        return unary_union([plan.buffer(-inset(z, r), quad_segs=16).intersection(box(-60, y0, 60, y1))
                            for y0, y1, r in bands]).buffer(0)

    parts = []
    for i in range(n):
        z0 = z_lo + i * sm.STEP
        parts += k.slab(level(z0 + sm.STEP / 2), z0 - eps, z0 + sm.STEP + eps)
    parts += k.slab(plan, z_lo + r_max - eps, z_hi - r_max + eps)
    for i in range(n):
        z0 = z_hi - r_max + i * sm.STEP
        parts += k.slab(level(z0 + sm.STEP / 2), z0 - eps, z0 + sm.STEP + eps)
    return k.union(parts).clean()


def wrap_cuts(plan):
    """The handle's tape wrap: helical groove + finishing tape + cap line, as in the keychain
    (simple.wrap_cuts), but each half-turn is laid between the handle's REAL sides at that height of
    the handle: the top half runs from the left side at yk - d to the right side at yk + d, the bottom
    half from the right side at yk + d to the left at yk + 3d (d = pitch / 4), so the two halves meet on
    the side at mid-thickness in the same point. The keychain tilted all bars for one fixed width and the
    handle narrows towards the butt: the halves met with a small step on every turn (dark dashes along
    the side in print). The halves also overlap WRAP_OVERLAP across mid-thickness."""
    t = sm.T
    y_end = plan.bounds[1]
    y_cap = y_end + sm.FLARE_L
    y0, y1 = y_cap + 0.45, sm.WRAP_TOP_Y - sm.FINISH_TAPE_W - 0.15
    g, d = sm.WRAP_GROOVE_W, sm.WRAP_GROOVE_D
    q = sm.WRAP_PITCH / 4
    zc, ov = t / 2, WRAP_OVERLAP / _s0()

    def side(y, sgn):
        hit = plan.intersection(LineString([(-60, y), (60, y)]))
        return hit.bounds[2] if sgn > 0 else hit.bounds[0]

    def bar(pa, pb, z0, z1):
        (xa, ya), (xb, yb) = pa, pb
        L = math.hypot(xb - xa, yb - ya)
        ux, uy = (xb - xa) / L, (yb - ya) / L
        ext = 3.0  # carry the bar on past both sides
        line = LineString([(xa - ux * ext, ya - uy * ext), (xb + ux * ext, yb + uy * ext)])
        return k.slab(line.buffer(g / 2, cap_style="flat"), z0, z1)

    tools = []
    yk = y0 - sm.WRAP_PITCH
    while yk < y1 + sm.WRAP_PITCH:
        left_a, right, left_b = (side(yk - q, -1), yk - q), (side(yk + q, 1), yk + q), (side(yk + 3 * q, -1), yk + 3 * q)
        tools += bar(left_a, right, zc - ov, t + 1.0)  # top half
        tools += bar(right, left_b, -1.0, zc + ov)  # bottom half
        yk += sm.WRAP_PITCH
    helix = k._one(k.union(tools).intersect(bd.Box(60, y1 - y0, 2 * t + 4).moved(bd.Location((0, (y0 + y1) / 2, zc)))))
    rings = [bd.Box(60, g, 2 * t + 4).moved(bd.Location((0, yy, zc)))
             for yy in (sm.WRAP_TOP_Y - sm.FINISH_TAPE_W, sm.WRAP_TOP_Y, y_cap)]
    tools = k._one(k.union([helix] + rings))
    core_plan = plan.intersection(box(-60, y_end - 1, 60, sm.WRAP_TOP_Y + 2))
    core = core_solid(core_plan, d)
    return k._one(tools.cut(core))


def _club_frame(h, club, holes, halo):
    """'PADEL CLUB' always gets its full outline, narrow places included (a frame round the word)."""
    s0 = _s0()
    h = _opening(h.difference(club.buffer(halo / s0, quad_segs=8)), MIN_FEATURE / s0)
    hole_area = holes.geoms[0].area
    word = club.buffer(halo / s0 + 0.05 / s0, quad_segs=8)
    return unary_union([q for q in logo._polys(h) if q.area > MIN_DIMPLE_AREA / s0 ** 2
                        and not (q.intersects(word) and q.area < CLUB_MIN_PIECE * hole_area)])


def _mirror(g):
    return affinity.scale(g, -1, 1, origin=(0, 0))


def layout(plan):
    """2D layout (design mm): white of the bed face (z = 0), white of the top face, dimples of the
    bed face, of the top face. The bed face is seen from below, i.e. mirrored."""
    a1, _ = branding()
    # side 1 is seen mirrored (from below): +x in the model is the viewer's left on that face
    a1 = affinity.translate(a1, PLAYER_SHIFT / _s0(), 0)
    bajada, club = side2_art()
    holes = k.dots_2d()
    if TEXT_ON_BED:  # same faces, the ornament turned over: both drawings mirrored about the axis
        a1, bajada, club = _mirror(a1), _mirror(bajada), _mirror(club)
    a2 = unary_union([bajada, club])
    halo2 = LETTER_HALO_BED if TEXT_ON_BED else LETTER_HALO
    h2 = _club_frame(face_dimples(a2, holes, plan, halo2), club, holes,
                     LETTER_HALO_BED if TEXT_ON_BED else CLUB_HALO)
    h1 = face_dimples(a1, holes, plan, PLAYER_HALO)
    return (a2, a1, h2, h1) if TEXT_ON_BED else (a1, a2, h1, h2)


def parts(length=LENGTH, thickness=None):
    """(body, white) as printed: side 1 face on z = 0, real mm."""
    thickness = thickness or thickness_for(length)
    s = length / design_length()
    t = thickness / s  # design-space thickness: becomes `thickness` after scaling by s
    sm.T = t
    plan = sm.keychain_plan_2d()
    w1, w2, h1, h2 = layout(plan)
    di, dd = INLAY / s, DIMPLE_DEPTH / s
    white = k.union(k.slab(w1, 0.0, di) + k.slab(w2, t - di, t))
    body = sm.body_solid(plan)
    cuts = k.slab(k.throat_hole_2d(), -1.0, t + 1.0)
    # below the white the dimples keep EPS off the branding: where a dimple edge only touches the
    # branding outline in a point, the solid would get edges shared by four faces (not manifold)
    eps = 0.02
    d2 = h2.difference(w2.buffer(eps, quad_segs=8))
    cuts += k.slab(d2, t - dd, t + 1.0)
    cuts += k.slab(unary_union([w2, h2]), t - di, t + 1.0)
    # side 1 lies on the bed: its dimples are cones (45 deg walls, in CONE_STEP layers) instead of
    # cylinders. A cylinder's ceiling was a bridge over air (sagging strands in every dimple) and its
    # rim on the plate squished into the hole (a ring round each dimple); the cone needs no bridge and
    # gives the rim a 45 deg chamfer
    n = max(1, round(DIMPLE_DEPTH / CONE_STEP)) if CONE_DIMPLES else 1
    hs = dd / n
    if n == 1:  # straight dimples: full depth, kept EPS off the white below the inlay (as side 2)
        cuts += k.slab(h1.difference(w1.buffer(eps, quad_segs=8)), -1.0, dd)
        hs = di
    cuts += k.slab(unary_union([w1, h1]), -1.0, min(hs, di))  # first layer(s): full dimple, touching the white
    for i in range(1, n):
        ring = h1.buffer(-i * hs, quad_segs=12).difference(w1.buffer(eps, quad_segs=8))
        if not ring.is_empty:
            cuts += k.slab(ring, i * hs, (i + 1) * hs)
    if hs < di:
        cuts += k.slab(w1, hs, di)
    body = k._one(body.cut(k.union(cuts)))
    body = k._one(body.cut(wrap_cuts(plan)))
    body = k._one(body.cut(line_channel(plan, s, t)))
    name = f"bajada_ornament_{int(round(length))}mm"
    body, white = body.scale(s), k._one(white).scale(s)
    body.label, white.label = f"{name}_body", f"{name}_white"
    return body, white


if __name__ == "__main__":
    lengths = [float(a) for a in sys.argv[1:]] or [100.0, 110.0, 120.0]
    d = HERE.parent / "export" / "stl"
    d.mkdir(parents=True, exist_ok=True)
    for L in lengths:
        for o in parts(L):
            bd.export_stl(o, str(d / f"{o.label}.stl"), tolerance=0.01, angular_tolerance=0.1)
            bb = o.bounding_box()
            print(f"wrote {o.label}: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.2f} mm, "
                  f"volume {o.volume:.0f} mm3", flush=True)
