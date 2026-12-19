# /// script
# dependencies = ["pymupdf>=1.24", "shapely>=2"]
# ///
"""Bajada Padel Club keychain: a Nox AT10 Genius padel racket in miniature (outline and hole pattern
traced 1:1 from the product photo, see at10_ref.py), branded for the club.

Printed in two jobs to keep it fast and to keep colour changes to a minimum:
  1. BODY, nozzle 0.4, green only: two halves split at mid-thickness (frame, throat with the triangular
     hole, round wrapped handle with butt cap). Each half has a POCKET in its face for a face plate.
     The halves are glued, aligned by short pieces of 1.75 mm filament in DOWEL holes.
  2. FACE PLATES, nozzle 0.2: a white plate (PLATE_T) with the racket holes cut through it (the green
     pocket floor shows through = green dimples), and the branding raised RELIEF on top in green
     (one colour change per print). Side 1: the padel player; side 2: "Bajada" + "PADEL CLUB".
The handle is fully round: the flat neck blends smoothly into a round wrapped grip with a finishing tape
and a butt cap. The keychain hangs from a small screw eye in the cap.

Coordinates (assembly): mm; the head centre (widest point) is the origin, the head points to +Y, the
handle to -Y; side 1 face at z = 0, side 2 face at z = T, the split plane is z = T/2.
"""

import math
from functools import lru_cache
import sys
from pathlib import Path

import build123d as bd
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from cad import model

sys.path.insert(0, str(Path(__file__).parent))
import at10_ref as ref  # noqa: E402
import logo  # noqa: E402  (polygon -> ring helpers; artwork comes back with the branding step)

# ----------------------------------------------------------------- key dimensions
KEYCHAIN_W = 38.0  # width of the head; everything else follows the AT10 proportions
T = 4.6  # thickness of the racket (2 halves of 2.3)
EDGE_R = 0.8  # rounded outer edge on both faces
STEP = 0.04  # roundings built in fine steps (practically smooth: the slicer cuts them into its own
             # layers, 0.12 on the 0.4 nozzle or 0.10 on the 0.2 nozzle, without uneven ledges)
SEAM_CHAMFER = 0.4  # 45 deg chamfer on the outer edge of each half's glue face: no elephant-foot lip,
                    # the seam becomes an even V line round the rim, the throat hole and the handle
SEAM_STEP = 0.05

FRAME = 1.9  # green rim around the white face panel
BAND_LINE_W = 0.0  # green line between the face and the lower band (0 = one white panel)
PANEL_CORNER_R = 2.0  # rounding of the white panel's bottom corners
PANEL_BOTTOM_PX = 362.0  # the white panel reaches down to here (photo px), a little into the throat
HOLE_D_SCALE = 1.0  # 1.0 = hole size as on the AT10

# triangular through hole in the throat (like real rackets): every edge of it is the same distance
# THROAT_MARGIN from what is around it -- the flat top from the white panel, the two sides from the
# outer edges of the throat; the apex forms by itself where the throat gets narrower than 2 margins
THROAT_MARGIN = 3.4
THROAT_ROUND = 0.9  # corner rounding of the hole

# branding (green on the white face, laid OVER the full hole grid: dots it covers are simply hidden,
# the visible parts of partly covered dots stay)
# side 1 (z = 0 face): the padel player alone; side 2 (z = T face): "Bajada" across the widest part
# and "PADEL CLUB" in the lower band
PLAYER_H = 27.0
PLAYER_Y = -1.0
BAJADA_W = 32.0
BAJADA_BOLD = 0.12  # extra outward growth of "Bajada" (strokes get 2x this bolder)
BAJADA_Y = 0.5
PADEL_CLUB_W = 16.0  # (was 13: the letters closed up at that size)
PADEL_CLUB_SPACING = 0.75  # min gap between letters before thickening (they keep >= ~0.45 after)
ART_MIN_LINE = 0.4  # brand script/serif hairlines are thickened to this (0.2 nozzle)
RELIEF = 0.3  # the artwork stands this proud of the face (3 layers of 0.1 mm, green only)
ART_MIN_GAP = 0.3  # narrowest white gap kept inside the artwork
DOT_MIN_PIECE = 0.25  # visible bits of covered dots thinner than this are dropped
DOT_ART_GAP = 0.15  # dots end this far from the artwork outline (invisible: both are green tones)

# round handle
NECK_PX = 450.0  # the flat throat ends here (photo px) and starts swelling into the round grip
TRANSITION_L = 7.0  # length of the flat-to-round blend (long and smooth, tangent into the grip)
BLEND_SECTIONS = 12  # sections of the blend loft
BLEND_MARGIN = 0.04  # the blend starts this much fuller than the flat body (see handle_solid)
BLEND_LEAD = 2.5  # the blend starts this far above the neck, buried in the flat body
BLEND_BURY = 0.3  # ...this deep at its start (rises to +BLEND_MARGIN at the neck)
BLEND_SURFACE_L = 0.8  # it surfaces over this length...
BLEND_SURFACE_D = 0.1  # ...from this depth (about 10 deg)
BLEND_TUCK = 0.03  # ...and ends this much (per side) inside the grip cylinder
GRIP_D = 5.6  # across the flats of the wrapped grip (a little wider than the neck)
# grip section: "octagon" like a real padel grip (flat top facet: the halves print a clean flat top
# instead of a shallow dome that broke up into blobs between the wrap lines) or "round"
GRIP_SHAPE = "octagon"
GRIP_EDGE_R = 0.6  # rounding of the octagon's corners
GRIP_PITCH = 1.9  # advance of the tape per turn along the handle
GRIP_GROOVE_W = 0.6  # width of the tape overlap line (body is printed with the 0.4 nozzle)
GRIP_GROOVE_D = 0.3  # its depth
FINISH_TAPE_W = 1.0  # finishing tape band at the top of the wrap (two lines)
WRAP_ON_BLEND = 2.5  # the wrap climbs this far up onto the flat-to-round blend
CAP_D = 6.2  # butt cap, across the flats (same shape as the grip, a little bigger)
CAP_L = 1.6  # butt cap length

# screw eye in the cap (pilot hole on the handle axis, half in each half)
EYE_HOLE_D = 1.6  # for a ~2 mm self-tapping screw eye
EYE_HOLE_DEPTH = 8.0
EYE_ENTRY_CHAMFER = 0.3

# alignment dowels: short pieces of 1.75 mm filament, glued in
DOWEL_D = 1.85
DOWEL_DEPTH = 1.0  # into each half (2 mm long pieces of filament)
DOWELS_PX = [(204, 345), (364, 345)]  # photo px: lower band corners (the throat now has the hole)

GREEN = "#576857"  # brand green (Bajada brand book)
WHITE = "#FFFFFF"

S = KEYCHAIN_W / ref.WIDTH  # mm per photo pixel
_WIDEST_Y = max(ref.PROFILE, key=lambda p: p[1])[0]
ZC = T / 2  # split plane / handle axis height


def px(x, y):
    """photo pixel -> model mm (origin at the widest point of the head, +Y towards the head top)."""
    return ((x - ref.AXIS_X) * S, (_WIDEST_Y - y) * S)


def py(y):
    return px(ref.AXIS_X, y)[1]


# ----------------------------------------------------------------- 2D geometry


def full_outline_2d():
    left = [px(ref.AXIS_X - h, y) for y, h in ref.PROFILE]
    right = [px(ref.AXIS_X + h, y) for y, h in reversed(ref.PROFILE)]
    g = Polygon(left + right).buffer(0)
    return g.buffer(-0.6, quad_segs=8).buffer(0.6, quad_segs=8).buffer(0.8, quad_segs=8).buffer(-0.8, quad_segs=8)


def outline_2d():
    """Flat racket outline down to the neck; below it the handle is a round solid of its own."""
    return full_outline_2d().intersection(box(-50, py(NECK_PX) - 0.3, 50, 60))


def neck_width():
    cut = full_outline_2d().intersection(LineString([(-50, py(NECK_PX)), (50, py(NECK_PX))]))
    return cut.length


def handle_end_y():
    return py(ref.PROFILE[-1][0])


def panel_2d(outline):
    face = outline.buffer(-FRAME, quad_segs=16).intersection(box(-50, py(PANEL_BOTTOM_PX), 50, 50))
    face = face.buffer(-PANEL_CORNER_R, quad_segs=16).buffer(PANEL_CORNER_R, quad_segs=16)  # round the bottom corners
    if BAND_LINE_W <= 0:
        return face
    band = LineString([(-50, py(ref.BAND_TOP_Y)), (50, py(ref.BAND_TOP_Y))]).buffer(BAND_LINE_W / 2, cap_style="flat")
    return face.difference(band)


def plan_outline_2d():
    """The keychain's real outline seen from the face: the flat racket down to the neck, then the
    flat-to-round blend (a little narrower than the traced photo outline), then the grip."""
    y_a = py(NECK_PX)
    y_b = y_a - TRANSITION_L
    n = 40
    ys = [y_a - (y_a - y_b) * i / n for i in range(n + 1)]
    half = [blend_section(y)[0] / 2 for y in ys]
    blend = Polygon([(-h, y) for h, y in zip(half, ys)] + [(h, y) for h, y in reversed(list(zip(half, ys)))])
    return unary_union([outline_2d(), blend, box(-GRIP_D / 2, handle_end_y(), GRIP_D / 2, y_b)])


def throat_hole_2d():
    """Same distance THROAT_MARGIN from the white panel (top edge) and from both outer edges of the
    throat (sides); corners rounded by THROAT_ROUND."""
    y_top = py(PANEL_BOTTOM_PX) - THROAT_MARGIN
    g = plan_outline_2d().buffer(-THROAT_MARGIN, quad_segs=16).intersection(box(-50, -80, 50, y_top))
    g = unary_union([q for q in logo._polys(g) if q.area > 1.0])
    r = THROAT_ROUND
    return g.buffer(-r, quad_segs=16).buffer(r, quad_segs=16)


def dots_2d():
    r = ref.HOLE_D * S * HOLE_D_SCALE / 2
    return unary_union([Point(*px(x, y)).buffer(r, quad_segs=16) for x, y in ref.HOLES])


def _fit_width(g, w):
    minx, miny, maxx, maxy = g.bounds
    return logo.scaled(g, w / (maxx - minx))


def art_side1():
    # this face lies at z = 0, seen from below: mirrored in the model so it reads right
    g = logo.player_art(PLAYER_H, 0.0, ART_MIN_GAP, mirror=True, solid=True)
    return affinity.translate(g, 0, PLAYER_Y)


def art_side2():
    raw = logo.raw_artwork()
    # "PADEL CLUB" centred between the lowest row of dots and the bottom of the white panel
    band_y = (dots_2d().bounds[1] + py(PANEL_BOTTOM_PX)) / 2
    bajada = affinity.translate(_fit_width(raw["bajada"], BAJADA_W), 0, BAJADA_Y)
    # the brand font sets these letters very tight: space them out before thickening, or they merge
    club = logo.letter_spaced(_fit_width(raw["padel_club"], PADEL_CLUB_W), PADEL_CLUB_SPACING)
    club = affinity.translate(_fit_width(club, PADEL_CLUB_W), 0, band_y)
    bajada = logo.open_gaps(logo.bolden(logo.thicken_to(bajada, ART_MIN_LINE, ART_MIN_GAP), BAJADA_BOLD), ART_MIN_GAP)
    return unary_union([bajada, logo.thicken_to(club, ART_MIN_LINE, ART_MIN_GAP)])


def face_layers(panel, dots, art):
    """(white, dark) regions of one face: artwork on top of the full dot grid."""
    art = art.intersection(panel)
    # dots stop DOT_ART_GAP short of the artwork: the artwork is green too, so the gap is invisible,
    # but no dot edge runs tangent into the artwork outline (those slivers tear the mesh)
    dark = dots.difference(art.buffer(DOT_ART_GAP, quad_segs=8))
    dark = dark.buffer(-DOT_MIN_PIECE / 2, quad_segs=8).buffer(DOT_MIN_PIECE / 2, quad_segs=8)
    dark = unary_union([d for d in logo._polys(dark) if d.area > 0.05])
    white = panel.difference(art).difference(dark.buffer(0.001))
    white = white.buffer(-0.05, quad_segs=8).buffer(0.05, quad_segs=8)  # no hair-thin white slivers
    white = unary_union([w for w in logo._polys(white) if w.area > 0.02])
    return white, dark


# ----------------------------------------------------------------- 2D -> 3D helpers


def faces(g, z):
    out = []
    for outer, holes in logo.to_rings(g):
        w = bd.Wire.make_polygon([bd.Vector(x, y, z) for x, y in outer], close=True)
        hw = [bd.Wire.make_polygon([bd.Vector(x, y, z) for x, y in h], close=True) for h in holes]
        out.append(bd.Face(w, hw))
    return out


def slab(g, z0, z1):
    return [bd.extrude(f, amount=z1 - z0, dir=(0, 0, 1)) for f in faces(g, z0)]


def _one(x):
    return bd.Compound(list(x)) if isinstance(x, (bd.ShapeList, list, tuple)) else x


def union(solids):
    solids = [_one(x) for x in solids]
    s = solids[0]
    for o in solids[1:]:
        s = s.fuse(o)
    return s


def _inset(z):
    """Inset of the rounded edge at height z (round of EDGE_R on both faces)."""
    d = min(z, T - z)
    if d >= EDGE_R:
        return 0.0
    return EDGE_R - math.sqrt(max(EDGE_R**2 - (EDGE_R - d) ** 2, 0))


def body_solid(outline):
    """Flat racket, rounded edge on both faces, in layer-height steps."""
    parts, n = [], round(EDGE_R / STEP)
    for i in range(n):  # lower rounding
        z0 = i * STEP
        parts += slab(outline.buffer(-_inset(z0 + STEP / 2), quad_segs=16), z0, z0 + STEP)
    parts += slab(outline, EDGE_R, T - EDGE_R)
    for i in range(n):  # upper rounding
        z0 = T - EDGE_R + i * STEP
        parts += slab(outline.buffer(-_inset(z0 + STEP / 2), quad_segs=16), z0, z0 + STEP)
    return union(parts).clean()


def _ring_points(y, radius_fn, n=96):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = radius_fn(a)
        pts.append(bd.Vector(r * math.cos(a), y, ZC + r * math.sin(a)))
    return bd.Wire.make_polygon(pts, close=True)


def _section_radius(w, h, r, c):
    """Distance from the centre to a section along angle a. The section is a w x h rectangle whose
    corners are cut off by 45 deg chamfers (leg c in the inner core) and then rounded by r (the core
    grown by r): c = 0 -> rounded rectangle, c = 0 and r = w/2 = h/2 -> circle, c from
    grip_section() -> rounded regular octagon."""
    a_, b_ = max(w / 2 - r, 0.0), max(h / 2 - r, 0.0)
    c = max(0.0, min(c, a_, b_))
    segs = [((a_, 0.0), (a_, b_ - c)), ((a_, b_ - c), (a_ - c, b_)), ((a_ - c, b_), (0.0, b_))]

    def dist_core(x, z):  # first quadrant
        if x <= a_ and z <= b_ and x + z <= a_ + b_ - c:
            return 0.0
        best = 1e9
        for (x0, z0), (x1, z1) in segs:
            dx, dz = x1 - x0, z1 - z0
            l2 = dx * dx + dz * dz
            t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((x - x0) * dx + (z - z0) * dz) / l2))
            best = min(best, math.hypot(x - x0 - t * dx, z - z0 - t * dz))
        return best

    def f(a):
        cs, sn = abs(math.cos(a)), abs(math.sin(a))
        lo, hi = 0.0, math.hypot(w / 2, h / 2) + 1
        for _ in range(40):  # bisection on the ray
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if dist_core(mid * cs, mid * sn) <= r else (lo, mid)
        return lo

    return f


def grip_section(across_flats):
    """(w, h, r, c) of the grip section with this size across the flats (see _section_radius)."""
    f = across_flats
    if GRIP_SHAPE == "round":
        return f, f, f / 2, 0.0
    r = GRIP_EDGE_R
    # regular octagon: the 45 deg flats are as far from the axis as the others
    c = (f / 2 - r) * (2 - math.sqrt(2))
    return f, f, r, c


def grow(sec, d):
    """The section offset outward by d (inward for d < 0)."""
    w, h, r, c = sec
    return w + 2 * d, h + 2 * d, r + d, c


def _cyl_y(r, y0, y1):
    return bd.Cylinder(r, y1 - y0, rotation=(90, 0, 0)).moved(bd.Location((0, (y0 + y1) / 2, ZC)))


def _smooth(t):
    return t * t * (3 - 2 * t)


def _outline_width(y, _cache={}):
    if "g" not in _cache:
        _cache["g"] = full_outline_2d()
    return _cache["g"].intersection(LineString([(-50, y), (50, y)])).length


def section_wire(y, sec, pts=96):
    """Closed spline through the section (w, h, r, c) at height y, sampled at fixed polar angles
    (the same angles on every section, so the loft between sections stays smooth)."""
    w, h, r, c = sec
    r = max(0.05, min(r, w / 2 - 1e-3, h / 2 - 1e-3))
    f = _section_radius(w, h, r, c)
    ring = []
    for i in range(pts):
        a = 2 * math.pi * i / pts
        rr = f(a)
        ring.append(bd.Vector(rr * math.cos(a), y, ZC + rr * math.sin(a)))
    return bd.Wire([bd.Edge.make_spline(ring, periodic=True)])


def prism_y(sec, y0, y1, sec1=None):
    """The section swept straight along Y from y0 to y1 (tapering to sec1 if given)."""
    return bd.Solid.make_loft([section_wire(y0, sec), section_wire(y1, sec1 or sec)], ruled=True)


def blend_section(y):
    """Section (w, h, r, c) of the flat-to-grip blend at height y.
    The flat end is exactly the racket's own cross-section (flat faces, EDGE_R rounded edges), the
    round end is the grip circle; in between everything eases in and out, so the surface leaves the
    flat throat and enters the grip without a crease."""
    y_a = py(NECK_PX)
    t = min(max((y_a - y) / TRANSITION_L, 0.0), 1.0)
    s_ = _smooth(t)
    # +BLEND_MARGIN at the flat end, fading out: keeps the loft from coinciding with the flat body
    # (coincident surfaces make the union fail); invisible in print (under one 0.1 mm layer)
    m = BLEND_MARGIN * (1 - s_)
    if y > y_a:
        # above the neck the loft runs on BLEND_LEAD mm inside the flat body, sinking very gently to
        # BLEND_BURY below its surface: it surfaces at a grazing angle, so there is no visible lip
        # (and its end edge never lies on the body's wall, which tessellated with cracks)
        # it crosses the surface at ~10 deg (steep enough to sew cleanly, too shallow to show a lip)
        d = y - y_a
        if d <= BLEND_SURFACE_L:
            m = BLEND_MARGIN - (BLEND_MARGIN + BLEND_SURFACE_D) * d / BLEND_SURFACE_L
        else:
            u = min((d - BLEND_SURFACE_L) / (BLEND_LEAD - BLEND_SURFACE_L), 1.0)
            m = -BLEND_SURFACE_D - (BLEND_BURY - BLEND_SURFACE_D) * u
    gw, gh, gr, gc = grow(grip_section(GRIP_D), -BLEND_TUCK)  # ends a hair inside the grip
    w = (1 - s_) * _outline_width(y) + s_ * gw + m
    h = T + (gh - T) * s_ + m
    r = (1 - s_) * EDGE_R + s_ * gr
    return w, h, r, s_ * gc


def _blend_loft(y_from, y_to, inset=0.0, sections=BLEND_SECTIONS):
    wires = []
    for i in range(sections + 1):
        y = y_from - (y_from - y_to) * i / sections
        wires.append(section_wire(y, grow(blend_section(y), -inset)))
    return bd.Solid.make_loft(wires, ruled=False)


def handle_solid():
    """Flat throat -> long smooth blend -> wrapped grip -> butt cap.
    Along the blend the section widens/thickens from the flat racket (width of the traced outline,
    thickness T, boxy) to the grip section (GRIP_D, octagon or circle) with an ease-in-out, so the
    surface leaves the flat throat and enters the grip without a kink."""
    y_a = py(NECK_PX)
    y_b = y_a - TRANSITION_L
    y_end = handle_end_y()
    blend = _blend_loft(y_a + BLEND_LEAD, y_b, sections=BLEND_SECTIONS + 6)
    # the grip is an exact prism (the wrap grooves are cut into it) reaching 0.5 mm into the blend,
    # whose end is BLEND_TUCK thinner: no coincident surfaces, so the union is reliable
    gs = grip_section(GRIP_D)
    grip = prism_y(gs, y_end + CAP_L - 0.1, y_b)
    # it runs on 0.5 mm into the blend tapering, so its end edge lies well inside the blend
    # (a flat end exactly at the surface left a 0.03 mm ledge that tessellated with cracks)
    grip = grip.fuse(prism_y(gs, y_b - 0.01, y_b + 0.5, grow(gs, -0.4)))
    cap = cap_solid(y_end)
    return union([blend, grip, cap])


def cap_solid(y_end):
    """Butt cap: the grip section grown to CAP_D, its end edge rounded."""
    cap = prism_y(grow(grip_section(GRIP_D), (CAP_D - GRIP_D) / 2), y_end, y_end + CAP_L)
    return bd.fillet(cap.edges().sort_by(bd.Axis.Y)[0], 0.5)


def grip_cuts():
    """Helical overlap line around the grip + finishing tape + cap seam. The wrap climbs WRAP_ON_BLEND
    onto the blend; there the grooves follow the blend surface (cut down to an inset copy of it).
    Each turn is two tilted half-rings (upper half tilted one way, lower half the other) meeting at the
    split plane on the sides -> reads as a tape wound in a helix from every side."""
    R, d, g = GRIP_D / 2, GRIP_GROOVE_D, GRIP_GROOVE_W
    y_end = handle_end_y()
    y_b = py(NECK_PX) - TRANSITION_L  # where the round grip begins
    y_top = y_b + WRAP_ON_BLEND  # top line of the finishing tape
    y0 = y_end + CAP_L + 0.4
    y1 = y_top - FINISH_TAPE_W - 0.15
    delta = GRIP_PITCH / 4
    ang = math.degrees(math.atan2(2 * delta, GRIP_D))
    hz = R + 1.5
    W = GRIP_D + 5
    tools = []
    yk = y0 - GRIP_PITCH
    while yk < y1 + GRIP_PITCH:
        tools.append(bd.Box(W, g, hz, rotation=(0, 0, ang)).moved(bd.Location((0, yk, ZC + hz / 2))))
        tools.append(bd.Box(W, g, hz, rotation=(0, 0, -ang)).moved(bd.Location((0, yk + 2 * delta, ZC - hz / 2))))
        yk += GRIP_PITCH
    helix = _one(union(tools).intersect(bd.Box(W + 1, y1 - y0, 2 * hz).moved(bd.Location((0, (y0 + y1) / 2, ZC)))))
    rings = [bd.Box(W + 1, g, 2 * hz).moved(bd.Location((0, yy, ZC))) for yy in (y_top - FINISH_TAPE_W, y_top, y_end + CAP_L)]
    allt = _one(union([helix] + rings))
    # split the tools: on the grip they stop at an inset grip core, on the blend at an inset blend
    y_split = y_b + 0.25
    lower = _one(allt.intersect(bd.Box(W + 2, y_split - (y_end - 1), 2 * hz + 2).moved(bd.Location((0, (y_split + y_end - 1) / 2, ZC)))))
    upper = _one(allt.intersect(bd.Box(W + 2, (y_top + 1) - y_split, 2 * hz + 2).moved(bd.Location((0, (y_top + 1 + y_split) / 2, ZC)))))
    lower = lower.cut(prism_y(grow(grip_section(GRIP_D), -d), y_end - 1, y_split + 0.5))
    upper = upper.cut(_blend_loft(y_top + 1.5, y_split - 0.3, inset=d, sections=6))
    return _one(union([lower, upper]))


def eye_hole(y_end):
    """Pilot hole on the handle axis from the cap end (split in half by the split plane)."""
    r, L = EYE_HOLE_D / 2, EYE_HOLE_DEPTH + 1
    cyl = _cyl_y(r, y_end - 1, y_end - 1 + L)
    h = EYE_ENTRY_CHAMFER + 0.2
    cone = bd.Cone(r + EYE_ENTRY_CHAMFER + 0.2, r, h, rotation=(-90, 0, 0)).moved(
        bd.Location((0, y_end - 0.2 + h / 2, ZC))
    )
    return cyl.fuse(cone)


def midplane_plan_2d():
    """Plan of the whole body at the split plane (racket + blend + grip + cap, minus the throat hole)."""
    y_a = py(NECK_PX)
    y_b = y_a - TRANSITION_L
    y_end = handle_end_y()
    n = 70
    side = [(blend_section(y_a + BLEND_LEAD - (BLEND_LEAD + TRANSITION_L) * i / n)[0] / 2,
             y_a + BLEND_LEAD - (BLEND_LEAD + TRANSITION_L) * i / n) for i in range(n + 1)]
    side += [(GRIP_D / 2, y_b), (GRIP_D / 2, y_end + CAP_L), (CAP_D / 2, y_end + CAP_L), (CAP_D / 2, y_end)]
    handle = Polygon(side + [(-x, y) for x, y in reversed(side)]).buffer(0)
    return unary_union([outline_2d(), handle]).difference(throat_hole_2d())


def seam_groove():
    """Cutter for the SEAM_CHAMFER V groove round the split line (outer edge, throat hole, handle):
    thin rings around the mid-plane plan, the deeper the closer to the split plane."""
    plan = midplane_plan_2d()
    outer = plan.buffer(1.0, quad_segs=8)
    parts = []
    for i in range(round(SEAM_CHAMFER / SEAM_STEP)):
        dz0, dz1 = i * SEAM_STEP, (i + 1) * SEAM_STEP
        depth = SEAM_CHAMFER - (i + 0.5) * SEAM_STEP
        ring = outer.difference(plan.buffer(-depth, quad_segs=8))
        parts += slab(ring, ZC + dz0, ZC + dz1) + slab(ring, ZC - dz1, ZC - dz0)
    return union(parts)


def dowel_holes():
    return union(
        [bd.Cylinder(DOWEL_D / 2, 2 * DOWEL_DEPTH).moved(bd.Location((*px(x, y), ZC))) for x, y in DOWELS_PX]
    )


# face plates (white, 0.2 nozzle) glued into pockets of the green body (0.4 nozzle)
PLATE_T = 0.9  # plate thickness = pocket depth = depth of the green dimples (9 layers of 0.1)
                # (pocket floor at 1.4 mm above the split face: 7 layers of 0.2 on the body)
PLATE_CLEAR = 0.15  # gap per side between plate and pocket wall (tight glue fit, A1 start value)
HALVES_GAP = 8.0  # gap between parts on the print bed


@lru_cache(maxsize=None)
def face_geometry():
    """2D of both faces: (pocket, plate outline, (white base 1, relief 1), (white base 2, relief 2)).
    Side 1 is in assembly coordinates (seen from below, so the artwork is mirrored in x)."""
    outline = outline_2d()
    panel, dots = panel_2d(outline), dots_2d()
    plate = panel.buffer(-PLATE_CLEAR, quad_segs=16)
    out = []
    for art in (art_side1(), art_side2()):
        _white, holes = face_layers(panel, dots, art)  # holes = the visible parts of the racket holes
        base = plate.difference(holes.buffer(0.001))  # white under the branding: it is solid there
        relief = art.intersection(plate.buffer(-0.05))
        out.append((base, relief))
    return panel, plate, out[0], out[1]


@lru_cache(maxsize=None)
def body_part():
    """The green body: flat racket + handle, both face pockets, throat hole, wrap, eye and dowel holes."""
    pocket, _plate, _s1, _s2 = face_geometry()
    green = body_solid(outline_2d()).fuse(handle_solid())
    pockets = union(slab(pocket, -1.0, PLATE_T) + slab(pocket, T - PLATE_T, T + 1.0))
    green = green.cut(pockets).cut(grip_cuts()).cut(eye_hole(handle_end_y())).cut(dowel_holes())
    green = _one(green.cut(_one(slab(throat_hole_2d(), -1.0, T + 1.0))))
    if SEAM_CHAMFER > 0:
        green = _one(green.cut(seam_groove()))
    green.label, green.color = "body_green", GREEN
    return green


@lru_cache(maxsize=None)
def plate_parts(side):
    """(white base, green relief) of one face plate, as printed: base on the bed (z = 0..PLATE_T),
    relief on top, the face reading correctly from above."""
    _pocket, _plate, s1, s2 = face_geometry()
    base, relief = s2 if side == 2 else s1
    if side == 1:  # side 1 is mirrored in assembly coordinates (seen from below): mirror it back
        base = affinity.scale(base, -1, 1, origin=(0, 0))
        relief = affinity.scale(relief, -1, 1, origin=(0, 0))
    w = _one(slab(base, 0, PLATE_T))
    g = _one(slab(relief, PLATE_T, PLATE_T + RELIEF))
    w.label, w.color = f"plate{side}_white", WHITE
    g.label, g.color = f"plate{side}_relief_green", GREEN
    return w, g


def assembled_plates():
    """The plates in their pockets (assembly coordinates)."""
    out = []
    w2, g2 = plate_parts(2)
    for p in (w2, g2):
        q = p.moved(bd.Location((0, 0, T - PLATE_T)))
        q.label, q.color = p.label, p.color
        out.append(q)
    w1, g1 = plate_parts(1)
    for p in (w1, g1):  # turned over about Y: face down at z = 0, mirrored back as seen from below
        q = p.moved(bd.Location((0, 0, 0), (0, 1, 0), 180)).moved(bd.Location((0, 0, PLATE_T)))
        q.label, q.color = p.label, p.color
        out.append(q)
    return out


@model
def keychain_assembly():
    return bd.Compound(children=[body_part()] + assembled_plates(), label="keychain_assembly")


def body_halves():
    """Both green halves as they lie on the bed: split face down, pocket up, side by side."""
    plane = bd.Plane.XY.offset(ZC)
    part = body_part()
    up = _one(part.split(plane, keep=bd.Keep.TOP)).moved(bd.Location((0, 0, -ZC)))
    lo = _one(part.split(plane, keep=bd.Keep.BOTTOM))
    # lower half: turned over about the racket axis (Y), so its pocket is up
    lo = lo.moved(bd.Location((0, 0, 0), (0, 1, 0), 180)).moved(bd.Location((KEYCHAIN_W + HALVES_GAP, 0, ZC)))
    up.label, lo.label = "body_green_half_side2", "body_green_half_side1"
    up.color = lo.color = GREEN
    return [up, lo]


@model
def print_body_halves():
    """Print job 1: nozzle 0.4, green."""
    return bd.Compound(children=body_halves(), label="print_body_halves")


@model
def print_face_plates():
    """Print job 2: nozzle 0.2, white plate + green relief (one colour change)."""
    parts = []
    for i, side in enumerate((2, 1)):
        for p in plate_parts(side):
            q = p.moved(bd.Location((i * (KEYCHAIN_W + HALVES_GAP), 0, 0)))
            q.label, q.color = p.label, p.color
            parts.append(q)
    return bd.Compound(children=parts, label="print_face_plates")


if __name__ == "__main__":
    keychain_assembly()
    print_body_halves()
    print_face_plates()
