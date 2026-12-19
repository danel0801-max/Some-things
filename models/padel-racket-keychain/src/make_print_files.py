"""Print files for Bambu Studio (A1) from the 3MFs that `cad model export` writes.

Run with the check environment:
    ~/.venvs/print3d/bin/python src/make_print_files.py <body_halves.3mf> <face_plates.3mf> \
        <fit_block.3mf> <fit_plates.3mf>
(each source is a 3MF from `cad model export` or a folder of <part name>.stl files)

Writes into export/:
  1_test_body_nozzle04.3mf     fit test block            nozzle 0.4, layer 0.12, green (AMS slot 1)
  2_test_plates_nozzle02.3mf   three fit test plates     nozzle 0.2, layer 0.10, white (2) + green (1)
  3_body_A1_<n>halves_nozzle04.3mf   full A1 bed of body halves (both sides alternating), layer 0.12
  3_body_A1_<n>halves_nozzle02.3mf   the same for the 0.2 nozzle, layer 0.10
  4_plates_A1_<n>plates_nozzle02.3mf full A1 bed of face plates (sides 1 and 2 alternating)
  with --sets N instead: 3_body_<N>keychains_nozzle04.3mf / 4_plates_<N>keychains_nozzle02.3mf,
  a batch of N keychains in the middle of the bed; --plates-only writes just the plates file
  stl/<part>.stl               every part on its own, as it lies on the bed
  5_test_eye_hole_nozzle04.3mf screw-eye hole test (two comb halves), nozzle 0.4, layer 0.12, green
                               made with: make_print_files.py --eye-test <eye_test_halves.3mf>
Each object carries its layer height (per-object setting) and each part its AMS slot, so after
choosing the printer with the right nozzle in Bambu Studio the plate only needs slicing.
"""

import math
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "export"

NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}

SLOT_GREEN, SLOT_WHITE = 1, 2  # AMS lite slots
LAYER_BODY, LAYER_PLATE = 0.12, 0.10
LAYER_BODY_NOZZLE02 = 0.10  # body halves printed with the 0.2 nozzle instead (finer, ~2-3x slower)
# per-object slicer settings written into every object (Bambu Studio defaults in brackets):
#  arachne walls (classic): variable-width walls fill narrow strips such as the 1.4 mm flat of the
#    frame instead of leaving a dotted gap between two fixed-width walls
#  top_one_wall_type "not apply" ("all top"; was only_one_wall_top before Bambu Studio 2.x): top
#    surfaces keep all their walls, so narrow tops are walls, not stubs of
#    diagonal top infill
PRINT_SETTINGS = {"wall_generator": "arachne", "top_one_wall_type": "not apply"}

BED = 256.0
EDGE = 5.0  # keep this far from the bed edges
GAP = 4.0  # between parts
TOWER = 50.0  # back right corner kept free for the prime tower (multi-colour jobs only)


def read_cad_3mf(path):
    """{part name: trimesh} in the model's coordinates."""
    z = zipfile.ZipFile(path)
    root = ET.fromstring(z.read("3D/3dmodel.model"))
    objs = {}
    for o in root.iterfind(".//m:resources/m:object", NS):
        mesh = o.find("m:mesh", NS)
        name = o.get("name", "")
        if mesh is not None:
            v = np.array([[float(x.get(a)) for a in "xyz"] for x in mesh.iterfind("m:vertices/m:vertex", NS)])
            f = np.array([[int(t.get(a)) for a in ("v1", "v2", "v3")] for t in mesh.iterfind("m:triangles/m:triangle", NS)])
            objs[o.get("id")] = (name, trimesh.Trimesh(v, f, process=True))
        else:
            comps = [(c.get("objectid"), c.get("transform")) for c in o.iterfind("m:components/m:component", NS)]
            objs[o.get("id")] = (name, comps)

    def tf(s):
        if not s:
            return np.eye(4)
        a = [float(x) for x in s.split()]
        M = np.eye(4)
        M[:3, :3] = np.array(a[:9]).reshape(3, 3).T
        M[:3, 3] = a[9:12]
        return M

    out = {}

    def walk(oid, M):
        name, data = objs[oid]
        if isinstance(data, trimesh.Trimesh):
            m = data.copy()
            m.apply_transform(M)
            out[name] = trimesh.util.concatenate([out[name], m]) if name in out else m
        else:
            for cid, t in data:
                walk(cid, M @ tf(t))

    for item in root.iterfind(".//m:build/m:item", NS):
        walk(item.get("objectid"), tf(item.get("transform")))
    return out


def read_parts(path):
    """{part name: trimesh} from a cad 3MF, or from a folder of <part name>.stl files."""
    path = Path(path)
    if path.is_dir():
        return {f.stem: trimesh.load(f, process=True) for f in sorted(path.glob("*.stl"))}
    return read_cad_3mf(path)


def centred(parts):
    """[(name, mesh, slot)] of one object -> same, moved so the object sits on z = 0 centred at x = y = 0."""
    allm = trimesh.util.concatenate([m for _, m, _ in parts])
    (x0, y0, z0), (x1, y1, _) = allm.bounds
    t = [-(x0 + x1) / 2, -(y0 + y1) / 2, -z0]
    out = []
    for n, m, s in parts:
        m = m.copy()
        m.apply_translation(t)
        out.append((n, m, s))
    return out


def footprint(parts):
    """Outline of the object seen from above: union of its sections at several heights
    (the projection of tens of thousands of triangles made the polygon union fail)."""
    polys = []
    for _, m, _ in parts:
        z0, z1 = m.bounds[0][2], m.bounds[1][2]
        for f in (0.08, 0.2, 0.35, 0.5, 0.65, 0.8, 0.92):
            sec = m.section(plane_origin=[0, 0, z0 + f * (z1 - z0)], plane_normal=[0, 0, 1])
            if sec is None:
                continue
            p2, T = sec.to_2D(to_2D=np.eye(4))
            polys += [g.buffer(0) for g in p2.polygons_full]
    return unary_union(polys).buffer(0.05, quad_segs=4)


def mesh_xml(m, oid, name):
    vs = "\n".join(f'<vertex x="{x:.7f}" y="{y:.7f}" z="{z:.7f}"/>' for x, y, z in m.vertices)
    ts = "\n".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    return f'<object id="{oid}" name="{name}" type="model"><mesh><vertices>\n{vs}\n</vertices><triangles>\n{ts}\n</triangles></mesh></object>'


def write_3mf(path, templates, placements, layer, title, settings=PRINT_SETTINGS):
    """templates: {key: [(part name, mesh, AMS slot)]} centred objects.
    placements: [(key, x, y, angle_deg)]. Every placed object gets its own copy of the part list
    (shared meshes) and the per-object layer height."""
    res, build, cfg = [], [], []
    oid = 1
    mesh_ids = {}
    for key, parts in templates.items():
        ids = []
        for n, m, slot in parts:
            res.append(mesh_xml(m, oid, n))
            ids.append((oid, n, slot))
            oid += 1
        mesh_ids[key] = ids
    for i, (key, x, y, ang) in enumerate(placements):
        ids = mesh_ids[key]
        comps = "".join(f'<component objectid="{pid}"/>' for pid, _, _ in ids)
        name = f"{key}_{i + 1}"
        res.append(f'<object id="{oid}" name="{name}" type="model"><components>{comps}</components></object>')
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        build.append(f'<item objectid="{oid}" transform="{c:.6f} {s:.6f} 0 {-s:.6f} {c:.6f} 0 0 0 1 {x:.4f} {y:.4f} 0" printable="1"/>')
        parts_cfg = "".join(
            f'<part id="{pid}" subtype="normal_part"><metadata key="name" value="{pn}"/>'
            f'<metadata key="extruder" value="{slot}"/></part>'
            for pid, pn, slot in ids
        )
        cfg.append(
            f'<object id="{oid}"><metadata key="name" value="{name}"/>'
            f'<metadata key="extruder" value="{ids[0][2]}"/>'
            f'<metadata key="layer_height" value="{layer:.2f}"/>'
            + "".join(f'<metadata key="{k}" value="{v}"/>' for k, v in settings.items())
            + f"{parts_cfg}</object>"
        )
        oid += 1
    model = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n'
        f'<metadata name="Title">{title}</metadata>\n'
        "<resources>\n" + "\n".join(res) + "\n</resources>\n<build>\n" + "\n".join(build) + "\n</build>\n</model>\n"
    )
    config = '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + "\n".join(cfg) + "\n</config>\n"
    ct = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
        '<Default Extension="config" ContentType="text/xml"/></Types>'
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
        "</Relationships>"
    )
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", model)
        z.writestr("Metadata/model_settings.config", config)


def nest_layout(fp, tower):
    """Columns alternate up / down (rotated 180 deg), shifted to nest; returns [(x, y, angle)]."""
    fp = fp.buffer(GAP / 2, quad_segs=4).simplify(0.2)
    flip = affinity.rotate(fp, 180, origin=(0, 0))
    usable = box(EDGE, EDGE, BED - EDGE, BED - EDGE)
    if tower:
        usable = usable.difference(box(BED - EDGE - TOWER, BED - EDGE - TOWER, BED, BED))
    minx, miny, maxx, maxy = fp.bounds
    pitch_y = maxy - miny
    best_dx, best_dy = None, None
    for dy in np.arange(0, pitch_y, 0.5):
        col_flip = unary_union([affinity.translate(flip, 0, dy + k * pitch_y) for k in (-1, 0, 1)])
        for dx in np.arange(5, maxx - minx + 0.5, 0.25):
            if not fp.intersects(affinity.translate(col_flip, dx, 0)):
                if best_dx is None or dx < best_dx:
                    best_dx, best_dy = dx, dy
                break
    best = []
    for ox in np.arange(0, 2 * best_dx, 2.0):
        for oy in np.arange(0, pitch_y, 2.0):
            pl = []
            for col in range(-1, 30):
                up = col % 2 == 0
                for row in range(-2, 12):
                    x = ox + col * best_dx
                    y = oy + row * pitch_y + (0 if up else best_dy)
                    if usable.contains(affinity.translate(fp if up else flip, x, y)):
                        pl.append((x, y, 0 if up else 180))
            if len(pl) > len(best):
                best = pl
    return best


def alternate(layout, keys, count=None):
    """Give the positions to the templates in turn, so each kind gets the same count (drops one extra).
    count: use only this many positions, the ones closest to the bed centre (a smaller batch)."""
    if count:
        layout = sorted(layout, key=lambda p: (p[0] - BED / 2) ** 2 + (p[1] - BED / 2) ** 2)[:count]
        layout = sorted(layout, key=lambda p: (round(p[0]), p[1]))
    n = len(layout) - len(layout) % len(keys)
    return [(keys[i % len(keys)], x, y, a) for i, (x, y, a) in enumerate(layout[:n])]


def check(path):
    """Re-read a written 3MF: every object watertight, everything inside the bed."""
    parts = read_cad_3mf(path)
    allm = trimesh.util.concatenate(list(parts.values()))
    (x0, y0, z0), (x1, y1, z1) = allm.bounds
    ok = all(m.is_watertight for m in parts.values())
    inside = x0 >= 0 and y0 >= 0 and x1 <= BED and y1 <= BED and abs(z0) < 1e-6
    print(f"  {path.name}: parts {len(parts)}, watertight {ok}, on bed {inside}, "
          f"x {x0:.1f}..{x1:.1f} y {y0:.1f}..{y1:.1f} z {z0:.2f}..{z1:.2f}")
    return ok and inside


def main(body_src, plates_src, block_src, fit_plates_src, sets=None, plates_only=False):
    OUT.mkdir(exist_ok=True)
    (OUT / "stl").mkdir(exist_ok=True)
    body = read_parts(body_src)
    plates = read_parts(plates_src)
    block = read_parts(block_src)
    fitp = read_parts(fit_plates_src)
    for src in (body, plates, block, fitp):
        for n, m in src.items():
            m.export(OUT / "stl" / f"{n}.stl")

    halves = {
        "body_side2": centred([("body_green_half_side2", body["body_green_half_side2"], SLOT_GREEN)]),
        "body_side1": centred([("body_green_half_side1", body["body_green_half_side1"], SLOT_GREEN)]),
    }
    faces = {
        f"plate_side{s}": centred([
            (f"plate{s}_white", plates[f"plate{s}_white"], SLOT_WHITE),
            (f"plate{s}_relief_green", plates[f"plate{s}_relief_green"], SLOT_GREEN),
        ])
        for s in (2, 1)
    }
    test_block = {"fit_block": centred([("fit_block_green", block["fit_block_green"], SLOT_GREEN)])}
    fit_parts = []
    for n in sorted(fitp):
        fit_parts.append((n, fitp[n], SLOT_WHITE if n.endswith("_white") else SLOT_GREEN))
    test_plates = {"fit_plates": centred(fit_parts)}

    written = []
    n = 2 * sets if sets else None
    if not plates_only:
        written += write_tests_and_bodies(test_block, test_plates, halves, sets, n)
    written.append(write_plates(faces, sets, n))
    print("check:")
    return all(check(w) for w in written)


def write_tests_and_bodies(test_block, test_plates, halves, sets, n):
    written = []
    p = OUT / "1_test_body_nozzle04.3mf"
    write_3mf(p, test_block, [("fit_block", BED / 2, BED / 2, 0)], LAYER_BODY, "Bajada keychain - fit test block")
    written.append(p)
    p = OUT / "2_test_plates_nozzle02.3mf"
    write_3mf(p, test_plates, [("fit_plates", BED / 2, BED / 2, 0)], LAYER_PLATE, "Bajada keychain - fit test plates")
    written.append(p)

    lay = alternate(nest_layout(footprint(halves["body_side2"]), tower=False), ["body_side2", "body_side1"], n)
    for nz, layer in (("04", LAYER_BODY), ("02", LAYER_BODY_NOZZLE02)):
        if sets:
            p = OUT / f"3_body_{sets}keychains_nozzle{nz}.3mf"
        else:
            for old in OUT.glob(f"3_body_A1_*_nozzle{nz}.3mf"):
                old.unlink()
            p = OUT / f"3_body_A1_{len(lay)}halves_nozzle{nz}.3mf"
        write_3mf(p, halves, lay, layer, f"Bajada keychain - body halves (nozzle 0.{nz[1]})")
        written.append(p)
    print("body bed:", len(lay), "halves =", len(lay) // 2, "keychains")
    return written


def write_plates(faces, sets, n):
    lay = alternate(nest_layout(footprint(faces["plate_side2"]), tower=True), ["plate_side2", "plate_side1"], n)
    if sets:
        p = OUT / f"4_plates_{sets}keychains_nozzle02.3mf"
    else:
        for old in OUT.glob("4_plates_A1_*"):
            old.unlink()
        p = OUT / f"4_plates_A1_{len(lay)}plates_nozzle02.3mf"
    write_3mf(p, faces, lay, LAYER_PLATE, "Bajada keychain - face plates")
    print("plates bed:", len(lay), "plates =", len(lay) // 2, "keychains")
    return p


def eye_test(src):
    """5_test_eye_hole_nozzle04.3mf: both comb halves of eye_test.py, split faces down."""
    OUT.mkdir(exist_ok=True)
    (OUT / "stl").mkdir(exist_ok=True)
    parts = read_parts(src)
    for n, m in parts.items():
        m.export(OUT / "stl" / f"{n}.stl")
    allm = trimesh.util.concatenate(list(parts.values()))
    (x0, y0, z0), (x1, y1, _) = allm.bounds
    t = [-(x0 + x1) / 2, -(y0 + y1) / 2, -z0]
    tpl, place = {}, []
    for n in sorted(parts):
        m = parts[n].copy()
        m.apply_translation(t)
        cx, cy = m.bounds[:, :2].mean(axis=0)
        m.apply_translation([-cx, -cy, 0])
        tpl[n] = [(n, m, SLOT_GREEN)]
        place.append((n, BED / 2 + cx, BED / 2 + cy, 0))
    p = OUT / "5_test_eye_hole_nozzle04.3mf"
    write_3mf(p, tpl, place, LAYER_BODY, "Bajada keychain - screw eye hole test")
    return check(p)


if __name__ == "__main__":
    if "--eye-test" in sys.argv:
        sys.exit(0 if eye_test(sys.argv[sys.argv.index("--eye-test") + 1]) else 1)
    # make_print_files.py <body> <plates> <fit block> <fit plates> [--sets N] [--plates-only]
    sets = int(sys.argv[sys.argv.index("--sets") + 1]) if "--sets" in sys.argv else None
    ok = main(*sys.argv[1:5], sets=sets, plates_only="--plates-only" in sys.argv)
    sys.exit(0 if ok else 1)
