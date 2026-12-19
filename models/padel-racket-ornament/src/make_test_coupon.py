"""Test print of the top face only: the player area of the 110 mm ornament, cut out as a thin plate.

    ~/.venvs/print3d/bin/python src/make_test_coupon.py
    python3 ../padel-racket-keychain/src/make_bambu_project.py --material pla \
        --process "0.20mm Standard @BBL A1" --colour "#FF6A13" --infill 10% --bottom-layers 5 \
        --flush-mult 1.5 export/test_top_face_overlap_15_40_nozzle04.3mf

Two coupons side by side, the top TEST_DEPTH mm of the ornament round the white player (MARGIN mm
round it), printed exactly like the ornament's top layers (same slow speeds, one white wall):
  left  -- infill/wall overlap TOP_OVERLAP in the top layers (the proposed setting)
  right -- the current 40 % everywhere; it has a corner cut off so the two can't be mixed up.
Writes export/test_top_face_overlap_15_40_nozzle04.3mf (plain 3MF; then make_bambu_project.py).
"""

import importlib.util
import re
import zipfile
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ornament_print", ROOT / "src" / "make_print_files.py")
op = importlib.util.module_from_spec(spec)
spec.loader.exec_module(op)
mpf = op.mpf

LENGTH = 110
TEST_DEPTH = 2.1  # the white inlay (0.8) and the dimples (1.0) are in the top 1 mm; 2.1 keeps the layer
#   boundaries where the ornament has them (its 7.5 mm prints as 7.4: the top white is 3 layers there too)
MARGIN = 3.0  # round the player
TOP_OVERLAP = "15%"  # proposed infill/wall overlap in the top layers (the bed face keeps 40 %)
MARK = 4.0  # corner cut of the 40 % coupon


def coupon(mark=False):
    stl = ROOT / "export" / "stl"
    b = trimesh.load(stl / f"bajada_ornament_{LENGTH}mm_body.stl")
    w = trimesh.load(stl / f"bajada_ornament_{LENGTH}mm_white.stl")
    t = b.bounds[1][2]
    top_w = w.slice_plane([0, 0, t - 1.5], [0, 0, 1])  # the player (the top white)
    (x0, y0, _), (x1, y1, _) = top_w.bounds
    x0, y0, x1, y1 = x0 - MARGIN, y0 - MARGIN, x1 + MARGIN, y1 + MARGIN
    z0 = t - TEST_DEPTH
    cut = trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, t + 1]])
    if mark:  # cut the front-left corner off (45 deg)
        wedge = trimesh.creation.box(extents=[MARK * 2, MARK * 2, 20])
        wedge.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 4, [0, 0, 1]))
        wedge.apply_translation([x0, y0, t])
        cut = cut.difference(wedge)
    parts = []
    for name, m, slot in (("body", b, 1), ("white", w, 2)):
        p = m.intersection(cut)
        p.apply_translation([0, 0, -z0])
        parts.append((name, p, slot))
    return mpf.centred(parts)


def add_top_overlap(path, object_index, value):
    """Add infill_wall_overlap to the top range of one object in Metadata/layer_config_ranges.xml."""
    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "Metadata/layer_config_ranges.xml":
                s = data.decode()
                obj = re.search(rf'<object id="{object_index}">(.*?)</object>', s, re.S)
                ranges = re.findall(r"<range .*?</range>", obj.group(1), re.S)
                top = ranges[-1]
                new = top.replace("</range>", f'<option opt_key="infill_wall_overlap">{value}</option></range>')
                s = s[:obj.start(1)] + obj.group(1).replace(top, new) + s[obj.end(1):]
                data = s.encode()
            zout.writestr(item, data)
    tmp.replace(path)


def main():
    a, b = coupon(), coupon(mark=True)
    for o in (a, b):
        for n, m, _ in o:
            assert m.is_watertight, n
    w = max(m.bounds[1][0] - m.bounds[0][0] for _, m, _ in a)
    gap = 10.0
    layout = [("overlap15", mpf.BED / 2 - (w + gap) / 2, mpf.BED / 2, 0),
              ("overlap40", mpf.BED / 2 + (w + gap) / 2, mpf.BED / 2, 0)]
    out = ROOT / "export" / "test_top_face_overlap_15_40_nozzle04.3mf"
    mpf.write_3mf(out, {"overlap15": a, "overlap40": b}, layout, op.LAYER,
                  "Ornament top face test: overlap 15 vs 40", settings=op.SETTINGS)
    op.add_part_settings(out)
    op.add_first_layer_order(out)
    op.add_slow_layers(out, TEST_DEPTH)
    add_top_overlap(out, 1, TOP_OVERLAP)  # object 1 = the left coupon
    mpf.check(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
