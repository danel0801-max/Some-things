"""Bajada Padel Club keychain, SIMPLE version.

Same AT10 outline, hole grid and branding as the detailed version (../padel-racket-keychain), made
for fast production: ONE flat piece printed lying, nozzle 0.4, one job, nothing to glue.
  - green racket and handle; the face holes are green dimples;
  - the branding is WHITE and inlaid flush into both faces (side 1: the player, side 2: "Bajada" +
    "PADEL CLUB"), so it prints in the racket's own layers -- only the filament changes;
  - the handle is flat like on the printed keychains the client showed (reel, 16.11.2026): as thick
    as the racket, smooth, rounded long edges, narrowing below the throat and widening into a flared
    butt; the neck taper follows the traced AT10 outline. Being one piece with the racket it is as
    strong as the racket's own neck, and it lies flat on the bed (no supports, nothing cut off).
    It is wrapped like the detailed version: a helical tape line (tilted one way on the top face,
    the other way underneath, so it reads as a helix from every side), a finishing tape at the top
    and a cap line above the flared butt.
  - a lanyard hole through the flared butt (face to face, edges chamfered): a cord loop goes
    through it like the wrist strap of a real padel racket -- no screw eye needed.
The branding is adapted to the 0.4 nozzle: "Bajada" grown evenly and smoothed, "PADEL CLUB" set in
a sturdy face (fonts.py), the player solid apart from the gap between his bent arm and his body.
"""

import math
import sys
from pathlib import Path

import build123d as bd
import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

DETAILED = Path(__file__).resolve().parents[2] / "padel-racket-keychain" / "src"
sys.path.insert(0, str(DETAILED))
import keychain as k  # noqa: E402
import logo  # noqa: E402
import fonts  # noqa: E402

# ----------------------------------------------------------------- key dimensions
T = k.T  # 4.6, racket and handle thickness
INLAY_BOTTOM = 0.68  # white depth on side 1 (on the bed): first layer 0.2 + 4 x 0.12 -> opaque white
INLAY_TOP = 0.6  # white depth on side 2 (top): 5 layers of 0.12
DIMPLE = 0.6  # depth of the green face holes
DOT_ART_GAP = 0.2  # dimples stop this far from the white artwork
ART_MIN_LINE_04 = 0.6  # thinnest white line for the 0.4 nozzle
ART_MIN_GAP_04 = 0.45  # narrowest green gap inside the artwork
STEP = 0.04  # edge roundings are built in fine steps (practically smooth for the slicer)

# "PADEL CLUB": the brand face is a light serif with 0.14 mm hairlines (lumpy and ragged when thickened
# for the 0.4 nozzle); Avenir Next Condensed Bold gives strokes and green gaps >= ~0.55 mm at 3 mm
# capitals with the airy letter spacing of the brand line
PADEL_CLUB_FONT = "avenir_next_condensed_bold"
PADEL_CLUB_W = 23.0  # line width (mm)
PADEL_CLUB_CAP = 3.0  # capital height (mm)
PADEL_CLUB_GROW = 0.03  # even outward growth (plain offset: letter shapes stay exact)
# counters (the holes of P, A, D, B): the first print (16.11.2026) filled the B's 0.5 mm counters with
# white -- the 0.4 nozzle's white line is wider than that. Each counter is opened by COUNTER_OPEN
# (more for the smallest ones), so they are ~0.7 mm and more
COUNTER_OPEN = 0.10
COUNTER_OPEN_SMALL = 0.14  # for counters narrower than 0.6 mm (the A)
BAJADA_LINE = 0.6  # "Bajada": thinnest stroke after an even outward growth, then smoothed
ELBOW_GAP_AT = (0.78, 2.42)  # a point inside the arm-body opening of the player (figure coordinates)
# the player lies on the bed (side 1): his ankles, wrists and forearm were only ~1.0 mm wide, and in
# the first print (16.11.2026) one ankle came out only partly white -- in the first layers the white
# lines of such a narrow part do not fill it. The whole figure is grown evenly outwards by
# PLAYER_GROW and smoothed (growing only the thin parts left lumps along the outline)
PLAYER_GROW = 0.12
# the player's own racket (head ~3 x 3.3 mm, throat ~0.7 mm) is enlarged about his hand, so it stays
# in his hand and reads better at keychain size (figure coordinates, side 1 as modelled)
PLAYER_RACKET_SCALE = 1.25
PLAYER_RACKET_BOX = (-5.6, 9.55, -1.2, 13.0)  # head + throat (and the top of the hand)
PLAYER_RACKET_PIVOT = (-5.0, 9.55)  # the hand

# flat handle (below the neck taper of the traced outline)
HANDLE_TOP_Y = -32.5  # the traced AT10 outline is used down to here (width ~5.1 mm)
GRIP_W_LOW = 5.6  # the grip widens gently towards the butt...
FLARE_L = 5.0  # ...and flares over the last FLARE_L mm (room for the lanyard hole below the cap line)...
FLARE_W = 8.8  # ...towards this width (~7.0 mm after the corner rounding)
BUTT_ROUND = 1.4  # plan rounding of the butt's corners (soft)
HANDLE_EDGE_R = 2.0  # rounding of the handle's long edges: with 4.6 mm thickness the grip is nearly
                     # oval (1.4 looked boxy); the racket keeps k.EDGE_R = 0.8
# every bottom edge (side 1, on the bed) is round down to where the round gets steeper than
# BOTTOM_OVERHANG from vertical and a straight chamfer at that angle below: with 60 deg only the
# lowest ~0.27 mm (2 layers, right on the plate) are a chamfer and the bottom looks round like the top
# (the 45 deg version left a visible keel along the handle and the butt)
BOTTOM_OVERHANG = 60.0
ROUND_FROM_Y, ROUND_TO_Y = -27.0, -33.0  # the rounding grows from 0.8 to 1.4 between these heights
ROUND_BANDS = 8
# lanyard hole through the butt (vertical in print: comes out exactly round)
LANYARD_D = 2.2  # for a cord up to ~1.8 mm
LANYARD_FROM_END = 3.1  # hole centre from the butt end (~1.9 mm of wall around it)
LANYARD_CHAMFER = 0.25  # on both faces: smooth for the cord, no elephant-foot lip
# wrap (overgrip) on the flat handle
WRAP_PITCH = k.GRIP_PITCH  # 1.9: tape advance per turn
WRAP_GROOVE_W = k.GRIP_GROOVE_W  # 0.6 (0.4 nozzle)
WRAP_GROOVE_D = k.GRIP_GROOVE_D  # 0.3
WRAP_TOP_Y = -30.6  # top line of the finishing tape (the handle is ~5.9 mm wide here)
FINISH_TAPE_W = k.FINISH_TAPE_W  # 1.0: finishing tape band (two lines)

GREEN, WHITE = k.GREEN, k.WHITE


# ----------------------------------------------------------------- 2D
def keychain_plan_2d():
    """The whole keychain seen from the face: traced AT10 head, throat and neck taper, then the flat
    grip widening gently and flaring into the butt (corners rounded)."""
    y_end = k.handle_end_y()
    traced = k.full_outline_2d().intersection(box(-50, HANDLE_TOP_Y - 0.1, 50, 60))
    w_top = traced.intersection(box(-50, HANDLE_TOP_Y - 0.1, 50, HANDLE_TOP_Y)).bounds
    w_top = w_top[2] - w_top[0]
    y_f = y_end + FLARE_L

    def width(y):
        if y >= y_f:
            return w_top + (GRIP_W_LOW - w_top) * (HANDLE_TOP_Y - y) / (HANDLE_TOP_Y - y_f)
        t = (y_f - y) / FLARE_L
        return GRIP_W_LOW + (FLARE_W - GRIP_W_LOW) * t * t  # trumpet-like flare

    ys = np.linspace(HANDLE_TOP_Y, y_end, 160)
    grip = Polygon([(-width(y) / 2, y) for y in ys] + [(width(y) / 2, y) for y in ys[::-1]])
    plan = unary_union([traced, grip]).buffer(0)
    return plan.buffer(-BUTT_ROUND, quad_segs=16).buffer(BUTT_ROUND, quad_segs=16)


def club_band_y():
    return (k.dots_2d().bounds[1] + k.py(k.PANEL_BOTTOM_PX)) / 2


def _round_fit(poly):
    """Diameter of the largest circle that fits in poly."""
    lo, hi = 0.0, 3.0
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if not poly.buffer(-mid / 2).is_empty else (lo, mid)
    return lo


def padel_club_2d():
    g = fonts.text_2d("PADEL CLUB", fonts.FONTS[PADEL_CLUB_FONT], PADEL_CLUB_W, PADEL_CLUB_CAP)
    g = logo.thicken(g, PADEL_CLUB_GROW)
    opened = [c.buffer(COUNTER_OPEN_SMALL if _round_fit(c) < 0.6 else COUNTER_OPEN, quad_segs=8)
              for c in logo._polys(logo.counters(g))]
    g = g.difference(unary_union(opened)).buffer(0)
    return affinity.translate(g, 0, club_band_y())


def bajada_2d():
    """The brand script, grown evenly outwards (its counters stay open) and smoothed. The detailed
    model's thicken + open-gaps steps cut small notches into the outline: ragged at 0.4 nozzle size."""
    raw = k._fit_width(logo.raw_artwork()["bajada"], k.BAJADA_W)
    raw = affinity.translate(raw, 0, k.BAJADA_Y)
    g = logo.bolden(raw, max(0.0, (BAJADA_LINE - logo.min_stroke(raw)) / 2) + 0.02)
    r = 0.08  # smoothing: round off tiny steps on both sides of the outline
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def elbow_gap_2d():
    """The opening between the player's bent arm (hand on the hip) and his body. The solid figure
    fills every inner gap of the drawing (belt, sleeve lines...); this one is kept, without the thin
    slits that join it, and no narrower than ART_MIN_GAP_04 so the 0.4 nozzle leaves it open."""
    raw = logo.raw_artwork()["player"]
    s = k.PLAYER_H / (raw.bounds[3] - raw.bounds[1])
    figure = logo.scaled(raw, s, True)  # same scale and mirror as the solid figure
    solid = logo.player_art(k.PLAYER_H, 0.0, ART_MIN_GAP_04, mirror=True, solid=True)
    inside = Point(*ELBOW_GAP_AT)
    gaps = [p for p in logo._polys(solid.difference(figure)) if p.buffer(0.05).contains(inside)]
    r = ART_MIN_GAP_04 / 2
    opened = unary_union(gaps).buffer(-r, quad_segs=8).buffer(r, quad_segs=8)
    gap = unary_union([p for p in logo._polys(opened) if p.buffer(0.05).contains(inside)])
    return affinity.translate(gap, 0, k.PLAYER_Y)


def player_2d():
    """Solid player grown evenly by PLAYER_GROW and smoothed, the elbow opening cut back in."""
    g = k.art_side1()
    racket = g.intersection(box(*PLAYER_RACKET_BOX))
    big = affinity.scale(racket, PLAYER_RACKET_SCALE, PLAYER_RACKET_SCALE, origin=PLAYER_RACKET_PIVOT)
    g = unary_union([g, big]).buffer(0)
    g = logo.thicken(g, PLAYER_GROW)
    r = 0.08
    g = g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)
    return g.difference(elbow_gap_2d())


def art(side):
    if side == 2:
        a = unary_union([bajada_2d(), padel_club_2d()])
    else:
        a = player_2d()
    return a.intersection(keychain_plan_2d().buffer(-(k.EDGE_R + 0.6), quad_segs=8))


def dimples_2d(a):
    d = k.dots_2d().difference(a.buffer(DOT_ART_GAP, quad_segs=8))
    d = d.buffer(-0.15, quad_segs=8).buffer(0.15, quad_segs=8)
    return unary_union([p for p in logo._polys(d) if p.area > 0.08])


# ----------------------------------------------------------------- 3D
def _inset(z, r):
    """Inset of a rounded edge of radius r at height z (both faces)."""
    d = min(z, T - z)
    if d >= r:
        return 0.0
    return r - math.sqrt(max(r * r - (r - d) ** 2, 0.0))


def _bands():
    """(y_low, y_high, edge radius): the racket's EDGE_R above ROUND_FROM_Y, HANDLE_EDGE_R below
    ROUND_TO_Y, eased in between in ROUND_BANDS steps (~0.07 mm apart: invisible)."""
    out = [(ROUND_FROM_Y, 100.0, k.EDGE_R)]
    edges = np.linspace(ROUND_FROM_Y, ROUND_TO_Y, ROUND_BANDS + 1)
    for i in range(ROUND_BANDS):
        t = (i + 0.5) / ROUND_BANDS
        s = t * t * (3 - 2 * t)
        out.append((edges[i + 1], edges[i], k.EDGE_R + (HANDLE_EDGE_R - k.EDGE_R) * s))
    out.append((-100.0, ROUND_TO_Y, HANDLE_EDGE_R))
    return out


def body_solid(plan, shrink=0.0):
    """The flat keychain with rounded edges on both faces; the edge radius grows from the racket's to
    the handle's along the neck. Built as thin slabs: at each height the plan is inset band by band.
    shrink > 0: the same shape offset inwards by `shrink` everywhere (core for the wrap grooves)."""
    bands = [(y0, y1, max(r - shrink, 0.05)) for y0, y1, r in _bands()]
    plan = plan.buffer(-shrink, quad_segs=16) if shrink else plan
    z_lo, z_hi = shrink, T - shrink
    r_max = max(r for _, _, r in bands)
    n = round(r_max / STEP)
    parts = []

    def inset(z, r):
        lo, hi = z - z_lo, z_hi - z
        phi = math.radians(90.0 - BOTTOM_OVERHANG)  # where the round meets the chamfer
        z_c, i_c = r * (1 - math.cos(phi)), r * (1 - math.sin(phi))
        if lo < hi and lo < z_c:  # bottom edge, lowest part: straight chamfer at BOTTOM_OVERHANG
            return i_c + (z_c - lo) * math.tan(math.radians(BOTTOM_OVERHANG))
        d = min(lo, hi)
        return 0.0 if d >= r else r - math.sqrt(max(r * r - (r - d) ** 2, 0.0))

    def level(z):
        pieces = [plan.buffer(-inset(z, r), quad_segs=16).intersection(box(-60, y0, 60, y1)) for y0, y1, r in bands]
        return unary_union(pieces).buffer(0)

    for i in range(n):  # lower roundings (side 1 face, on the bed)
        z0 = z_lo + i * STEP
        parts += k.slab(level(z0 + STEP / 2), z0, z0 + STEP)
    parts += k.slab(plan, z_lo + r_max, z_hi - r_max)
    for i in range(n):  # upper roundings (side 2 face)
        z0 = z_hi - r_max + i * STEP
        parts += k.slab(level(z0 + STEP / 2), z0, z0 + STEP)
    return k.union(parts).clean()


def wrap_cuts(plan):
    """Helical tape line + finishing tape + cap line, WRAP_GROOVE_D deep into the handle surface.
    Each turn is two tilted bars: over the top half tilted one way, under the bottom half the other
    way and half a turn on, meeting on the sides -> a helix seen from every side."""
    y_end = plan.bounds[1]
    y_cap = y_end + FLARE_L  # cap line where the butt flare starts
    y0, y1 = y_cap + 0.45, WRAP_TOP_Y - FINISH_TAPE_W - 0.15
    w, g, d = GRIP_W_LOW, WRAP_GROOVE_W, WRAP_GROOVE_D
    delta = WRAP_PITCH / 4
    ang = math.degrees(math.atan2(2 * delta, w))
    hz, W = T, w + 6
    zc = T / 2
    tools = []
    yk = y0 - WRAP_PITCH
    while yk < y1 + WRAP_PITCH:
        tools.append(bd.Box(W, g, hz, rotation=(0, 0, ang)).moved(bd.Location((0, yk, zc + hz / 2))))
        tools.append(bd.Box(W, g, hz, rotation=(0, 0, -ang)).moved(bd.Location((0, yk + 2 * delta, zc - hz / 2))))
        yk += WRAP_PITCH
    helix = k._one(k.union(tools).intersect(bd.Box(W + 1, y1 - y0, 2 * hz).moved(bd.Location((0, (y0 + y1) / 2, zc)))))
    rings = [bd.Box(W + 4, g, 2 * hz).moved(bd.Location((0, yy, zc))) for yy in (WRAP_TOP_Y - FINISH_TAPE_W, WRAP_TOP_Y, y_cap)]
    tools = k._one(k.union([helix] + rings))
    # stop the tools at a core WRAP_GROOVE_D under the surface (only the handle part of the core)
    core_plan = plan.intersection(box(-60, y_end - 1, 60, WRAP_TOP_Y + 2))
    core = body_solid(core_plan, shrink=d)
    return k._one(tools.cut(core))


def lanyard_hole(plan):
    y = plan.bounds[1] + LANYARD_FROM_END
    r, c = LANYARD_D / 2, LANYARD_CHAMFER
    hole = bd.Cylinder(r, T + 2).moved(bd.Location((0, y, T / 2)))
    lo = bd.Cone(r + c + 0.2, r, c + 0.2).moved(bd.Location((0, y, (c + 0.2) / 2 - 0.2)))
    hi = bd.Cone(r, r + c + 0.2, c + 0.2).moved(bd.Location((0, y, T - (c + 0.2) / 2 + 0.2)))
    return k.union([hole, lo, hi])


def keychain_parts():
    """(green keychain, white side 1, white side 2), side 1 face at z = 0 (lies on the bed)."""
    plan = keychain_plan_2d()
    a1, a2 = art(1), art(2)
    body = body_solid(plan)
    cuts = k.slab(k.throat_hole_2d(), -1.0, T + 1.0)
    cuts += k.slab(dimples_2d(a1), -1.0, DIMPLE) + k.slab(dimples_2d(a2), T - DIMPLE, T + 1.0)
    cuts += k.slab(a1, -1.0, INLAY_BOTTOM) + k.slab(a2, T - INLAY_TOP, T + 1.0)
    green = k._one(body.cut(k.union(cuts)))
    green = k._one(green.cut(wrap_cuts(plan)))
    green = k._one(green.cut(lanyard_hole(plan)))
    w1 = k._one(k.slab(a1, 0.0, INLAY_BOTTOM))
    w2 = k._one(k.slab(a2, T - INLAY_TOP, T))
    green.label, w1.label, w2.label = "keychain_green", "branding_side1_white", "branding_side2_white"
    green.color, w1.color, w2.color = GREEN, WHITE, WHITE
    return green, w1, w2


if __name__ == "__main__":
    # export without the cad engine: STL per part (side 1 face on z = 0, as printed)
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "export" / "parts"
    out.mkdir(parents=True, exist_ok=True)
    for p in keychain_parts():
        bd.export_stl(p, str(out / f"{p.label}.stl"), tolerance=0.005, angular_tolerance=0.08)
        print("wrote", p.label, flush=True)
