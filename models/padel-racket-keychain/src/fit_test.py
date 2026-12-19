# /// script
# dependencies = ["pymupdf>=1.24", "shapely>=2"]
# ///
"""Fit test for the face plates (print this first, ~10-15 min per part).

  - green block (nozzle 0.4, same settings as the body): three identical pockets, PLATE_T deep, with
    the same rounded corners as the real pocket; 1, 2, 3 small marks next to them;
  - three white plates (nozzle 0.2, same settings as the face plates) with clearance 0.10 / 0.15 / 0.20
    mm per side, marked with 1, 2, 3 small holes; each has one racket-size hole and a short green relief
    bar on top (checks the hole, the relief and the one colour change).
Pick the plate that goes in by finger pressure without play; if it is not the 0.15 one, set
keychain.PLATE_CLEAR to its value.
"""

import sys
from pathlib import Path

import build123d as bd
from shapely.geometry import Point, box

from cad import model

sys.path.insert(0, str(Path(__file__).parent))
import keychain as k  # noqa: E402

POCKET_W, POCKET_H, POCKET_R = 7.0, 8.0, 2.0
CLEARANCES = (0.10, 0.15, 0.20)
BLOCK_H = k.ZC  # the same height as a body half
PITCH = 10.0
CHAMFER = 0.4  # bottom chamfer against elephant foot


def rrect(cx, cy, w, h, r):
    return box(cx - w / 2 + r, cy - h / 2 + r, cx + w / 2 - r, cy + h / 2 - r).buffer(r, quad_segs=16)


def block():
    n = len(CLEARANCES)
    W, H = n * PITCH + 2, 14.0
    g = box(-W / 2, -H / 2, W / 2, H / 2).buffer(-1.0).buffer(1.0, quad_segs=8)
    # bottom chamfer in 0.1 mm steps, then the full outline
    parts = []
    steps = round(CHAMFER / 0.1)
    for i in range(steps):
        parts += k.slab(g.buffer(-(CHAMFER - i * 0.1), quad_segs=8), i * 0.1, (i + 1) * 0.1)
    parts += k.slab(g, CHAMFER, BLOCK_H)
    b = k.union(parts)
    cuts = []
    for i in range(n):
        cx = (i - (n - 1) / 2) * PITCH
        cuts += k.slab(rrect(cx, 1.0, POCKET_W, POCKET_H, POCKET_R), BLOCK_H - k.PLATE_T, BLOCK_H + 1)
        for j in range(i + 1):  # 1, 2, 3 marks below each pocket
            cuts += k.slab(Point(cx + (j - i / 2) * 1.6, -4.6).buffer(0.5, quad_segs=12), BLOCK_H - 0.4, BLOCK_H + 1)
    b = k._one(b.cut(k.union(cuts)))
    b.label, b.color = "fit_block_green", k.GREEN
    return b


def plates():
    out = []
    n = len(CLEARANCES)
    for i, c in enumerate(CLEARANCES):
        cx = (i - (n - 1) / 2) * PITCH
        p = rrect(cx, 0, POCKET_W - 2 * c, POCKET_H - 2 * c, max(POCKET_R - c, 0.1))
        hole = Point(cx, 1.6).buffer(k.ref.HOLE_D * k.S / 2, quad_segs=16)
        marks = [Point(cx + (j - i / 2) * 1.3, -2.6).buffer(0.4, quad_segs=12) for j in range(i + 1)]
        base = p.difference(hole)
        for m in marks:
            base = base.difference(m)
        w = k._one(k.slab(base, 0, k.PLATE_T))
        g = k._one(k.slab(box(cx - 2.0, -0.6, cx + 2.0, -0.6 + 0.6), k.PLATE_T, k.PLATE_T + k.RELIEF))
        w.label, w.color = f"fit_plate_{c:.2f}_white", k.WHITE
        g.label, g.color = f"fit_plate_{c:.2f}_relief_green", k.GREEN
        out += [w, g]
    return out


@model
def fit_test_block():
    """Nozzle 0.4, green."""
    return bd.Compound(children=[block()], label="fit_test_block")


@model
def fit_test_plates():
    """Nozzle 0.2, white + green relief."""
    return bd.Compound(children=plates(), label="fit_test_plates")


if __name__ == "__main__":
    fit_test_block()
    fit_test_plates()
