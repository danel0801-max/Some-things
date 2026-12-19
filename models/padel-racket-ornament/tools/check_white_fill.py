"""How well a sliced G-code fills the white inlay of the ornament, layer by layer.

    ~/.venvs/print3d/bin/python tools/check_white_fill.py <plate_1.gcode> [length=110] [white_tool=1]

Rebuilds the white extrusion of each layer from the G-code (segments widened by their LINE_WIDTH),
compares it with the white part's section at that height (placed like make_print_files.py: centred
on the 256 mm bed) and prints the unfilled area and the largest unfilled spots.
"""
import math
import re
import sys
from pathlib import Path

import numpy as np
import trimesh
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]


def white_sections(length, zs):
    stl = ROOT / "export" / "stl"
    b = trimesh.load(stl / f"bajada_ornament_{length}mm_body.stl")
    w = trimesh.load(stl / f"bajada_ornament_{length}mm_white.stl")
    allm = trimesh.util.concatenate([b, w])
    (x0, y0, _), (x1, y1, _) = allm.bounds
    dx, dy = 128 - (x0 + x1) / 2, 128 - (y0 + y1) / 2
    out = {}
    for z in zs:
        sec = w.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if sec is None:
            out[z] = Polygon()
            continue
        p2, T = sec.to_2D(to_2D=np.eye(4))
        g = unary_union([q.buffer(0) for q in p2.polygons_full])
        from shapely import affinity
        out[z] = affinity.translate(g, dx, dy)
    return out


def white_paths(gcode, white_tool):
    # the job starts with the filament loaded by the start G-code: the one the first T<n> switches away from
    first = next((int(l[1:]) for l in open(gcode) if re.match(r"^T\d+\s*$", l)), None)
    layers, z, width = {}, None, 0.42
    tool = (1 - first) if first in (0, 1) else None
    x = y = None
    for line in open(gcode):
        if line.startswith("; Z_HEIGHT:"):
            z = round(float(line.split(":")[1]), 2)
        elif line.startswith("; LINE_WIDTH:"):
            width = float(line.split(":")[1])
        elif re.match(r"^T\d+\s*$", line):
            tool = int(line[1:])
        elif re.match(r"^G[0-3][ \n]", line):
            mx = re.search(r"X([-\d.]+)", line)
            my = re.search(r"Y([-\d.]+)", line)
            me = re.search(r"E([-\d.]+)", line)
            nx = float(mx.group(1)) if mx else x
            ny = float(my.group(1)) if my else y
            pts = [(x, y), (nx, ny)]
            if line.startswith(("G2", "G3")) and x is not None:  # arc: centre at I, J from the start
                ci = float(re.search(r"I([-\d.]+)", line).group(1)) if "I" in line else 0.0
                cj = float(re.search(r"J([-\d.]+)", line).group(1)) if "J" in line else 0.0
                cx, cy = x + ci, y + cj
                r = math.hypot(x - cx, y - cy)
                a0, a1 = math.atan2(y - cy, x - cx), math.atan2(ny - cy, nx - cx)
                if line.startswith("G2"):  # clockwise
                    a1 = a1 - 2 * math.pi if a1 >= a0 else a1
                else:
                    a1 = a1 + 2 * math.pi if a1 <= a0 else a1
                n = max(2, int(abs(a1 - a0) * r / 0.2))
                pts = [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
            if me and float(me.group(1)) > 0 and x is not None and (nx, ny) != (x, y) and tool == white_tool and z is not None:
                layers.setdefault(z, []).append(LineString(pts).buffer(width / 2, cap_style=1))
            x, y = nx, ny
    return {z: unary_union(v) for z, v in layers.items()}


def main(gcode, length=110, white_tool=1):
    paths = white_paths(gcode, white_tool)
    zs = sorted(z for z in paths if z <= 0.8 + 1e-6 or z >= 7.0)
    secs = white_sections(length, [z - 0.1 for z in zs])
    for z in zs:
        target = secs[z - 0.1]
        if target.is_empty:
            continue
        miss = target.difference(paths[z].buffer(0.02))
        spots = sorted((p for p in getattr(miss, "geoms", [miss]) if p.area > 0.01), key=lambda p: -p.area)
        print(f"layer z={z:.1f}: white area {target.area:.1f} mm2, unfilled {miss.area:.2f} mm2 "
              f"({100 * miss.area / target.area:.1f}%), spots >0.01 mm2: {len(spots)}; largest: "
              + ", ".join(f"{p.area:.2f}@({p.centroid.x:.1f},{p.centroid.y:.1f})" for p in spots[:5]))


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], int(a[1]) if len(a) > 1 else 110, int(a[2]) if len(a) > 2 else 1)
