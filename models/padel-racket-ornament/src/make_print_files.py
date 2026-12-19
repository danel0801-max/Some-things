"""Print files for the ornament (Bambu A1 + AMS lite, nozzle 0.4, Bambu PLA Basic, two colours).

    ~/.venvs/print3d/bin/python src/make_print_files.py [--length 110] [--pcs 1] [--name orange]
    python3 ../padel-racket-keychain/src/make_bambu_project.py --material bambu_pla_basic \
        --process "0.20mm Standard @BBL A1" --colour "#FF6A13" --infill 10% --bottom-layers 5 --flush-mult 1.5 export/<file>.3mf

Reads export/stl/bajada_ornament_<L>mm_body.stl and ..._white.stl and writes
export/bajada_ornament_<L>mm_<name>_<N>pc_nozzle04.3mf: N ornaments (1 = in the middle of the bed),
each one object of two parts: body -> filament 1 (the body colour), white inlays -> filament 2.
Layer LAYER, sparse infill INFILL, player side on the bed (as modelled).
"""

import argparse
import sys
from pathlib import Path

import trimesh

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "padel-racket-keychain" / "src"))
import make_print_files as mpf  # noqa: E402  (3MF writer and nesting of the keychain project)

LAYER = 0.20  # white inlay 0.8 mm and dimples 1.0 mm are whole layers
INFILL = "10%"  # keeps the 110 mm ornament at about 15 g
BOTTOM_LAYERS = 5  # the white inlay is 4 layers: with the profile's 3 bottom layers its 4th layer
#   became 10% sparse infill (40% of it empty, orange showing through); 5 makes all of it solid
# white fill checked from the sliced G-code (tools/check_white_fill.py): the solid fill reaching 40% into
# the walls closes the dotted gaps along them; no elephant-foot compensation, which shrank the first layer
# of both the white and the orange part and left a hairline gap round the figure on the visible face
# (the body has its own chamfer at the plate)
SETTINGS = dict(mpf.PRINT_SETTINGS, sparse_infill_density=INFILL, bottom_shell_layers=str(BOTTOM_LAYERS),
                infill_wall_overlap="40%", top_bottom_infill_wall_overlap="40%", elefant_foot_compensation="0",
                # keep travel inside the part (fewer hairs and scratches across the finished top)
                reduce_crossing_wall="1")
# no ironing: it smeared the white letters on the top face and added ~14 min.
# Instead the faces are printed slowly: the bottom and top SLOW_ZONE mm (the 0.8 mm white inlay + a layer,
# the dimples) get SLOW_SPEEDS through a height-range modifier; the core prints at the profile's speed.
# At 80 mm/s solid fill the flow is ~6.7 mm3/s, under what the white needs, so no filament flow caps.
SLOW_ZONE = 1.0
SLOW_SPEEDS = {"outer_wall_speed": "60", "inner_wall_speed": "80", "internal_solid_infill_speed": "80",
               "top_surface_speed": "60", "gap_infill_speed": "50", "sparse_infill_speed": "100",
               "bridge_speed": "30"}
# per part: the white inlay is walled in by the body, so one wall is enough; with two, small or round
# white bits (the j's dot, stroke joins) kept an unfilled hole in the middle
PART_SETTINGS = {"white": {"wall_loops": "1"}}


def add_part_settings(path):
    """Write PART_SETTINGS into the 3MF's part entries (Bambu reads per-part overrides there)."""
    import re
    import zipfile
    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "Metadata/model_settings.config":
                s = data.decode()
                for part, kv in PART_SETTINGS.items():
                    extra = "".join(f'<metadata key="{k}" value="{v}"/>' for k, v in kv.items())
                    s = re.sub(rf'(<metadata key="name" value="{part}"/>)', rf"\1{extra}", s)
                data = s.encode()
            zout.writestr(item, data)
    tmp.replace(path)


def add_slow_layers(path, height):
    """Height-range modifiers (Metadata/layer_config_ranges.xml) with SLOW_SPEEDS for the bottom and top
    SLOW_ZONE mm of every object."""
    import re
    import zipfile
    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(path) as zin:
        cfg = zin.read("Metadata/model_settings.config").decode()
        # numbered 1..N in the order of the objects (not their 3MF resource ids)
        ids = range(1, len(re.findall(r'<object id="(\d+)">', cfg)) + 1)
        opts = "".join(f'<option opt_key="{k}">{v}</option>' for k, v in SLOW_SPEEDS.items())
        rng = lambda a, b: (f'<range min_z="{a:.3f}" max_z="{b:.3f}"><option opt_key="extruder">0</option>'
                            f'<option opt_key="layer_height">{LAYER:.2f}</option>{opts}</range>')
        xml = ('<?xml version="1.0" encoding="utf-8"?>\n<objects>\n' + "".join(
            f'<object id="{i}">{rng(0, SLOW_ZONE)}{rng(height - SLOW_ZONE, height)}</object>\n' for i in ids)
            + "</objects>\n")
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                zout.writestr(item, zin.read(item.filename))
            zout.writestr("Metadata/layer_config_ranges.xml", xml)
    tmp.replace(path)


def add_first_layer_order(path):
    """Plate setting: first layer prints filament 1 (body) before filament 2 (white). With the white first
    its travels between the islands of the figure ran over the bare plate and the oozed hairs stayed on
    the visible face; printed second, they lie on the orange first layer and get covered."""
    import re
    import zipfile
    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "Metadata/model_settings.config":
                s = data.decode()
                inst = "".join(f'<model_instance><metadata key="object_id" value="{i}"/>'
                               f'<metadata key="instance_id" value="0"/></model_instance>'
                               for i in re.findall(r'<object id="(\d+)">', s))
                s = s.replace("</config>", '<plate><metadata key="plater_id" value="1"/>'
                              '<metadata key="first_layer_sequence_choice" value="Customize"/>'
                              f'<metadata key="first_layer_print_sequence" value="1 2"/>{inst}</plate>\n</config>')
                data = s.encode()
            zout.writestr(item, data)
    tmp.replace(path)


def ornament_parts(length):
    stl = ROOT / "export" / "stl"
    name = f"bajada_ornament_{length}mm"
    body = trimesh.load(stl / f"{name}_body.stl", process=True)
    white = trimesh.load(stl / f"{name}_white.stl", process=True)
    return mpf.centred([("body", body, 1), ("white", white, 2)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--length", type=int, default=110)
    ap.add_argument("--pcs", type=int, default=1)
    ap.add_argument("--name", default="orange", help="colour name used in the file name")
    a = ap.parse_args()
    obj = ornament_parts(a.length)
    if a.pcs == 1:
        layout = [("ornament", mpf.BED / 2, mpf.BED / 2, 0)]
    else:
        layout = mpf.alternate(mpf.nest_layout(mpf.footprint(obj), tower=True), ["ornament"], a.pcs)
    out = ROOT / "export" / f"bajada_ornament_{a.length}mm_{a.name}_{len(layout)}pc_nozzle04.3mf"
    mpf.write_3mf(out, {"ornament": obj}, layout, LAYER, f"Bajada ornament {a.length} mm {a.name} - {len(layout)} pc",
                  settings=SETTINGS)
    add_part_settings(out)
    add_first_layer_order(out)
    add_slow_layers(out, float(max(p[1].bounds[1][2] for p in obj)))
    mpf.check(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
