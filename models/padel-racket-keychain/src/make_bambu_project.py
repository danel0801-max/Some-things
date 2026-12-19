"""Turn the print files from make_print_files.py into native Bambu Studio projects.

A plain 3MF opens in Bambu Studio with the part -> filament numbers and per-object settings, but the
project keeps whatever printer and filament list happen to be open (often one filament only -> the
plates print in one colour). Here Bambu Studio's own command line loads each file together with the
right A1 printer (nozzle from the file name), process, Generic PETG filaments (green = 1, white = 2,
with their colours) and re-saves it as a Bambu project; then the plate type is written in.

    python3 src/make_bambu_project.py [--bed "Textured PEI Plate"] [--material pla] [--colour "#RRGGBB"]
        [--process "0.20mm Standard @BBL A1"] [--infill 10%] [--bottom-layers 5]
        [--temps 220,210] [--retract ,1.0] [--flush-mult 1.5] [--max-flow ,8] export/<file>.3mf ...
        (--temps / --retract / --max-flow [mm3/s]: per filament, empty = the profile's value)

Each file is replaced by its project version. System presets inherit from one another; the command
line does not resolve that, so they are flattened here first.
"""

import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

BAMBU = Path("/Applications/BambuStudio.app/Contents/MacOS/BambuStudio")
PROFILES = Path("/Applications/BambuStudio.app/Contents/Resources/profiles/BBL")
BED = "Textured PEI Plate"  # or "High Temp Plate" (smooth PEI), "Cool Plate", "Engineering Plate"
FILAMENTS = [("#576857", "green"), ("#FFFFFF", "white")]  # filament 1, filament 2
PRESETS = {
    "04": ("Bambu Lab A1 0.4 nozzle", "0.12mm Fine @BBL A1"),
    "02": ("Bambu Lab A1 0.2 nozzle", "0.10mm Standard @BBL A1 0.2 nozzle"),
}
FILAMENT = {  # (material, nozzle) -> Bambu system filament preset
    ("petg", "04"): "Generic PETG @BBL A1", ("petg", "02"): "Generic PETG @BBL A1 0.2 nozzle",
    ("pla", "04"): "Generic PLA @BBL A1", ("pla", "02"): "Generic PLA @BBL A1 0.2 nozzle",
    ("bambu_pla_basic", "04"): "Bambu PLA Basic @BBL A1", ("bambu_pla_basic", "02"): "Bambu PLA Basic @BBL A1 0.2 nozzle",
}
TOWER_XY = (208, 208)  # front-left corner of the prime tower (35 mm wide); default (15, 220) is back left
# the same process changes make_print_files.py writes per object, here for the whole project
PROCESS = {"wall_generator": "arachne", "top_one_wall_type": "not apply"}


def _index():
    idx = {}
    for sub in ("machine", "process", "filament"):
        for f in (PROFILES / sub).glob("*.json"):
            try:
                d = json.loads(f.read_text())
            except (ValueError, UnicodeDecodeError):
                continue
            if "name" in d:
                idx[(sub, d["name"])] = d
    return idx


def flat(idx, sub, name):
    d = idx[(sub, name)]
    out = flat(idx, sub, d["inherits"]) if d.get("inherits") else {}
    out = dict(out)
    out.update(d)
    out.pop("inherits", None)
    return out


def filaments_used(path):
    cfg = zipfile.ZipFile(path).read("Metadata/model_settings.config").decode()
    nums = [int(x) for x in __import__("re").findall(r'key="extruder" value="(\d+)"', cfg)]
    return max(nums) if nums else 1


def convert(path, idx, bed=BED, material="petg", colour=None, process=None, infill=None, bottom_layers=None,
            temps=None, retracts=None, flush_mult=None, mvs=None):
    path = Path(path)
    nz = "02" if "nozzle02" in path.name else "04"
    machine, process = PRESETS[nz][0], process or PRESETS[nz][1]
    filament = FILAMENT[(material, nz)]
    n = filaments_used(path)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "machine.json").write_text(json.dumps(flat(idx, "machine", machine)))
        proc = flat(idx, "process", process)
        proc.update(PROCESS)
        if infill:
            proc["sparse_infill_density"] = infill
        if bottom_layers:
            proc["bottom_shell_layers"] = str(bottom_layers)
        (tmp / "process.json").write_text(json.dumps(proc))
        fils = []
        for i in range(n):
            f = flat(idx, "filament", filament)
            f["filament_colour"] = [colour if (colour and i == 0) else FILAMENTS[i][0]]
            if temps and i < len(temps) and temps[i]:
                f["nozzle_temperature"] = f["nozzle_temperature_initial_layer"] = [str(temps[i])]
            if retracts and i < len(retracts) and retracts[i]:
                f["filament_retraction_length"] = [str(retracts[i])]
            if mvs and i < len(mvs) and mvs[i]:
                f["filament_max_volumetric_speed"] = [str(mvs[i])]
            fp = tmp / f"filament{i + 1}.json"
            fp.write_text(json.dumps(f))
            fils.append(str(fp))
        out = tmp / "out"
        out.mkdir()
        cmd = [str(BAMBU), "--datadir", str(tmp / "data"), "--outputdir", str(out), "--arrange", "0",
               "--orient", "0", "--load-settings", f"{tmp / 'machine.json'};{tmp / 'process.json'}",
               "--load-filaments", ";".join(fils), "--export-3mf", path.name, str(path)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        res = json.loads((out / "result.json").read_text()) if (out / "result.json").exists() else {}
        if r.returncode != 0 or res.get("return_code") != 0:
            raise RuntimeError(f"{path.name}: Bambu Studio CLI failed: {res or r.stderr[-500:]}")
        # write the plate type into the project settings, keep everything else as Bambu wrote it
        src = zipfile.ZipFile(out / path.name)
        ps = json.loads(src.read("Metadata/project_settings.config"))
        ps["curr_bed_type"] = bed
        if flush_mult:
            ps["flush_multiplier"] = [str(flush_mult)]
        if n > 1:  # prime tower into the back right corner, which the layouts keep free
            ps["wipe_tower_x"], ps["wipe_tower_y"] = [str(TOWER_XY[0])], [str(TOWER_XY[1])]
        tmp_zip = tmp / "final.3mf"
        with zipfile.ZipFile(tmp_zip, "w", zipfile.ZIP_DEFLATED) as dst:
            for item in src.infolist():
                data = src.read(item.filename)
                if item.filename == "Metadata/project_settings.config":
                    data = json.dumps(ps, indent=4).encode()
                dst.writestr(item, data)
        path.write_bytes(tmp_zip.read_bytes())
    return nz, n, ps


def main(argv):
    opts = {"--bed": BED, "--material": "petg", "--colour": None, "--process": None, "--infill": None,
            "--bottom-layers": None, "--temps": None, "--retract": None, "--flush-mult": None,
            "--max-flow": None}
    for key in list(opts):
        if key in argv:
            i = argv.index(key)
            opts[key] = argv[i + 1]
            argv = argv[:i] + argv[i + 2:]
    idx = _index()
    for f in argv:
        nz, n, ps = convert(f, idx, opts["--bed"], opts["--material"].lower(), opts["--colour"], opts["--process"],
                            opts["--infill"], opts["--bottom-layers"],
                            opts["--temps"].split(",") if opts["--temps"] else None,
                            opts["--retract"].split(",") if opts["--retract"] else None, opts["--flush-mult"],
                            opts["--max-flow"].split(",") if opts["--max-flow"] else None)
        print(f"{Path(f).name}: {ps['printer_settings_id']} | {ps['print_settings_id']} | "
              f"{n} x {ps['filament_settings_id'][0]} {ps['filament_colour']} | bed {ps['curr_bed_type']} | "
              f"prime tower {ps.get('enable_prime_tower')} | flush x{ps.get('flush_multiplier')} | "
              f"retract {ps.get('filament_retraction_length')} | max flow {ps.get('filament_max_volumetric_speed')} | "
              f"temps {ps.get('nozzle_temperature')} | infill {ps.get('sparse_infill_density')} | bottom layers {ps.get('bottom_shell_layers')}")


if __name__ == "__main__":
    main(sys.argv[1:])
