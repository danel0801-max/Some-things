"""Build every part with build123d directly, without the cad engine, and write each part as STL
(one folder per print job) plus the assembly as STEP. Fallback for when `cad run` cannot start
its worker (happened 14.11.2026). Run with the cad kernel's Python:
    ~/.cache/cad/base/<hash>/bin/python3 src/export_direct.py <out folder>
then: ~/.venvs/print3d/bin/python src/make_print_files.py <out>/body <out>/plates <out>/block <out>/fitp [--sets N]
      ~/.venvs/print3d/bin/python src/make_print_files.py --eye-test <out>/eye
"""
import sys, time
from pathlib import Path
SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
import build123d as bd
import keychain as k, fit_test as ft, eye_test as et

OUT = Path(sys.argv[1]); OUT.mkdir(exist_ok=True)
t0 = time.time()
def save(group, parts):
    d = OUT / group; d.mkdir(exist_ok=True)
    for p in parts:
        bd.export_stl(p, str(d / f"{p.label}.stl"), tolerance=0.005, angular_tolerance=0.08)
    print(f"{group}: {[p.label for p in parts]}  {time.time()-t0:.0f}s", flush=True)

save("body", k.body_halves())
plates = []
for i, side in enumerate((2, 1)):
    for p in k.plate_parts(side):
        q = p.moved(bd.Location((i * (k.KEYCHAIN_W + k.HALVES_GAP), 0, 0))); q.label = p.label
        plates.append(q)
save("plates", plates)
save("block", [ft.block()])
save("fitp", ft.plates())
save("eye", et.halves())
asm = bd.Compound(children=[k.body_part()] + k.assembled_plates(), label="keychain_assembly")
bd.export_step(asm, str(OUT / "keychain_assembly.step"))
print("step done", f"{time.time()-t0:.0f}s")
