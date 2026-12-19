# /// script
# dependencies = ["pymupdf>=1.24", "shapely>=2"]
# ///
"""Screw-eye hole test (nozzle 0.4, green, same settings as the body halves, ~10-15 min).

The screw eye ("винт-глазок 1,4 x 0,7 см") has no published thread diameter, so the pilot hole is
found by trying it: a comb of SIZES teeth, each one the real handle end (butt cap CAP_D x CAP_L,
grip GRIP_D, same section as the keychain's grip) with the real pilot hole on its axis, EYE_HOLE_DEPTH deep, with the real entry chamfer.
Like the body it is printed as two halves split through the hole axis (split face down) and glued,
aligned by two DOWEL holes, so the hole comes out exactly as it will in the keychain.
The bar carries dice pips 1..SIZES on its outer face: 1 pip = SIZES[0], 2 pips = SIZES[1], ...
Half B is the mirror of half A, so turned over onto A every tooth meets its own pair.
Pick the hole the eye screws into by hand with clear resistance, sits firm and does not split the
seam, then set keychain.EYE_HOLE_D to it.
"""

import sys
from pathlib import Path

import build123d as bd

from cad import model

sys.path.insert(0, str(Path(__file__).parent))
import keychain as k  # noqa: E402

SIZES = (1.0, 1.2, 1.4, 1.6, 1.8, 2.0)  # pilot hole diameters to try
PITCH = 8.0  # tooth spacing (cap 6.2 + gap)
TOOTH_L = 12.0  # from the cap end to the bar (hole 8 deep + solid behind it)
BAR_D = 6.0  # depth of the bar the teeth hang from
BAR_H = k.GRIP_D / 2 + 0.2  # bar height per half: a little above the grip (the grip's flat top facet
                              # level with the bar top left a zero-thickness sliver)
BAR_END = 3.5  # bar runs on this far past the outer teeth (room for the dowels)
PIP_D, PIP_PITCH, PIP_DEPTH = 0.9, 1.6, 0.4
DICE = {
    1: [(0, 0)],
    2: [(-1, -1), (1, 1)],
    3: [(-1, -1), (0, 0), (1, 1)],
    4: [(-1, -1), (-1, 1), (1, -1), (1, 1)],
    5: [(-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1)],
    6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)],
}


def cyl_y(r, x, y0, y1):
    """Cylinder on an axis along Y through (x, *, 0)."""
    return bd.Cylinder(r, y1 - y0, rotation=(90, 0, 0)).moved(bd.Location((x, (y0 + y1) / 2, 0)))


def tooth_x(i):
    return (i - (len(SIZES) - 1) / 2) * PITCH


def pilot(d, x):
    """keychain.eye_hole with diameter d, cap end at y = 0."""
    r, L = d / 2, k.EYE_HOLE_DEPTH + 1
    cyl = cyl_y(r, x, -1, -1 + L)
    h = k.EYE_ENTRY_CHAMFER + 0.2
    cone = bd.Cone(r + k.EYE_ENTRY_CHAMFER + 0.2, r, h, rotation=(-90, 0, 0)).moved(bd.Location((x, -0.2 + h / 2, 0)))
    return cyl.fuse(cone)


def half_a():
    w = (len(SIZES) - 1) * PITCH + 2 * BAR_END + k.CAP_D
    bar = bd.Box(w, BAR_D, 2 * BAR_H).moved(bd.Location((0, TOOTH_L + BAR_D / 2 - 0.2, 0)))
    bar = bd.fillet(bar.edges().filter_by(bd.Axis.Z), 1.0)
    solids = [bar]
    for i in range(len(SIZES)):
        x = tooth_x(i)
        at = bd.Location((x, 0, -k.ZC))  # keychain builds the handle on z = ZC
        cap = k.cap_solid(0.0).moved(at)
        grip = k.prism_y(k.grip_section(k.GRIP_D), k.CAP_L - 0.1, TOOTH_L).moved(at)
        solids += [cap, grip]
    full = k.union(solids)
    cuts = [pilot(d, tooth_x(i)) for i, d in enumerate(SIZES)]
    xd = w / 2 - 2.0
    yb = TOOTH_L + BAR_D / 2 - 0.2
    cuts += [bd.Cylinder(k.DOWEL_D / 2, 2 * k.DOWEL_DEPTH).moved(bd.Location((sx * xd, yb, 0))) for sx in (-1, 1)]
    for i in range(len(SIZES)):
        for px, py in DICE[i + 1]:
            cuts.append(
                bd.Cylinder(PIP_D / 2, 2 * PIP_DEPTH).moved(
                    bd.Location((tooth_x(i) + px * PIP_PITCH, yb + py * PIP_PITCH, BAR_H))
                )
            )
    full = full.cut(k.union(cuts))
    half = k._one(full.split(bd.Plane.XY, keep=bd.Keep.TOP))
    return half


def halves():
    a = half_a()
    b = a.mirror(bd.Plane.YZ).moved(bd.Location((0, -(TOOTH_L + BAR_D + 6.0), 0)))
    a.label, b.label = "eye_test_half_a", "eye_test_half_b"
    a.color = b.color = k.GREEN
    return [a, b]


@model
def eye_test_halves():
    """Nozzle 0.4, green; split faces down."""
    return bd.Compound(children=halves(), label="eye_test_halves")


if __name__ == "__main__":
    eye_test_halves()
