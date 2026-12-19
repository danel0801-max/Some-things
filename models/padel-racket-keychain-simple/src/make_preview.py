"""Coloured GLB preview from the exported STL parts (for the 3D viewer and tools/render.py).

Colours go in as glTF material base colours, which glTF defines in LINEAR light: the brand sRGB
values are converted, otherwise every viewer shows them much paler (#576857 came out as ~#AEB5AE).

    ~/.venvs/print3d/bin/python src/make_preview.py <folder with STL parts> <out.glb>
Parts whose name contains "white" are white, the rest brand green.
"""

import sys
from pathlib import Path

import numpy as np
import trimesh

GREEN = "#576857"  # Bajada brand green
WHITE = "#F6F6F3"  # white PETG


def srgb_to_linear(hex_colour):
    c = np.array([int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def material(hex_colour, name):
    return trimesh.visual.material.PBRMaterial(
        name=name, baseColorFactor=list(srgb_to_linear(hex_colour)) + [1.0], metallicFactor=0.0, roughnessFactor=0.45
    )


def main(src, out):
    scene = trimesh.Scene()
    for f in sorted(Path(src).glob("*.stl")):
        m = trimesh.load(f, process=True)
        white = "white" in f.stem
        m.visual = trimesh.visual.TextureVisuals(material=material(WHITE if white else GREEN, "white" if white else "green"))
        scene.add_geometry(m, node_name=f.stem, geom_name=f.stem)
    scene.export(out)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
