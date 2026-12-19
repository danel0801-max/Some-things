"""Print file for Bambu Studio (A1, nozzle 0.4) from the STL parts that simple.py writes.

    ~/.venvs/print3d/bin/python src/make_print_files.py export/parts --sets N
    python3 ../padel-racket-keychain/src/make_bambu_project.py export/<file>.3mf

Writes export/simple_<N>keychains_nozzle04.3mf: N keychains in the middle of the bed, each one object
of three parts -- green body (AMS slot 1) and the two white inlays (slot 2) -- with layer 0.12 and the
same per-object settings as the detailed version (arachne walls, no single top wall). The back right
corner stays free for the prime tower. make_bambu_project.py then turns it into a Bambu project
(A1 0.4 nozzle, 0.12mm Fine, Generic PETG green + white, plate type).
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "padel-racket-keychain" / "src"))
import make_print_files as mpf  # noqa: E402  (the detailed version's 3MF helpers)

LAYER = 0.12


def main(src, sets):
    parts = mpf.read_parts(src)
    obj = mpf.centred([
        ("keychain_green", parts["keychain_green"], mpf.SLOT_GREEN),
        ("branding_side1_white", parts["branding_side1_white"], mpf.SLOT_WHITE),
        ("branding_side2_white", parts["branding_side2_white"], mpf.SLOT_WHITE),
    ])
    lay = mpf.alternate(mpf.nest_layout(mpf.footprint(obj), tower=True), ["keychain"], sets)
    out = ROOT / "export"
    p = out / f"simple_{sets}keychains_nozzle04.3mf"
    mpf.write_3mf(p, {"keychain": obj}, lay, LAYER, f"Bajada keychain simple - {sets} pcs")
    print("keychains on the bed:", len(lay))
    return mpf.check(p)


if __name__ == "__main__":
    n = int(sys.argv[sys.argv.index("--sets") + 1]) if "--sets" in sys.argv else 2
    sys.exit(0 if main(sys.argv[1], n) else 1)
