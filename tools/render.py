"""Product renders of a model with Blender (Cycles), one template for every model in the project.

Usage (headless):
    blender -b -P tools/render.py -- --input model.glb --out models/<name>/renders --name <name>
        [--views front,three_quarter,side,back,top,detail] [--orient stand|flat]
        [--detail X,Y,Z,SIZE] [--detail-turn DEG] [--detail-dir X,Y,Z]
        [--samples 128] [--res 1600x1600] [--finish petg|pla|matte]

  --input   GLB (preferred: keeps the part colours), 3MF or STL of the model, model units mm, +Z up.
            Get a GLB from a text-to-cad model with
            `cad model export <id> model.glb --tolerance 0.01 --angle 8`.
  --orient  stand: the model's +Y becomes up and its +Z face looks at the front camera
                   (right for flat things like keychains, badges, coasters standing on edge);
            flat:  as modelled, lying on the ground (+Z up).
  --detail  close-up: FX,FY,FZ,FS -- the target as fractions (0..1) of the placed model's bounding box
            along world X (left-right), Y (front-back), Z (up), and the framed size as a fraction of
            the model's largest dimension. Example, the lower quarter of a standing part: 0.5,0.5,0.15,0.35
  --detail-turn, --detail-dir  where the close-up looks from: the model's turn about the vertical axis
            (default -35) and the camera direction (default 0.35,-1,0.5); e.g. the back face: 145, or
            looking down onto the top edge: 0 and 0.2,-0.6,1.
  --finish  surface look: petg (satin-glossy, default), pla (slightly matte), matte.

Writes <out>/<name>_<view>.png for every view.
Scene: light grey seamless studio sweep (floor curving into a back wall), a soft key light, a fill, a rim light and a
dim environment; Cycles with GPU (Metal) when available, denoised; AgX view transform.
"""

import math
import sys

import bpy
from mathutils import Matrix, Vector

# ----------------------------------------------------------------- arguments


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    a = {
        "input": None,
        "out": ".",
        "name": "model",
        "views": "front,three_quarter,side,detail",
        "orient": "stand",
        "detail": None,
        "samples": 128,
        "res": "1600x1600",
        "finish": "petg",
        "detail_turn": None,
        "detail_dir": None,
    }
    i = 0
    while i < len(argv):
        k = argv[i].lstrip("-").replace("-", "_")
        a[k] = argv[i + 1]
        i += 2
    if not a["input"]:
        raise SystemExit("render.py: --input is required")
    a["samples"] = int(a["samples"])
    a["res"] = tuple(int(v) for v in a["res"].lower().split("x"))
    a["views"] = [v.strip() for v in a["views"].split(",") if v.strip()]
    if a["detail"]:
        a["detail"] = [float(v) for v in a["detail"].split(",")]
    if a["detail_turn"] is not None:
        a["detail_turn"] = float(a["detail_turn"])
    if a["detail_dir"]:
        a["detail_dir"] = tuple(float(v) for v in a["detail_dir"].split(","))
    return a


FINISH = {  # roughness, specular IOR level, coat
    "petg": (0.28, 0.5, 0.15),
    "pla": (0.42, 0.45, 0.0),
    "matte": (0.7, 0.3, 0.0),
}
BG = (0.93, 0.93, 0.92)  # studio grey

# ----------------------------------------------------------------- scene


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_model(path):
    before = set(bpy.data.objects)
    p = path.lower()
    if p.endswith((".glb", ".gltf")):
        bpy.ops.import_scene.gltf(filepath=path)
    elif p.endswith(".stl"):
        bpy.ops.wm.stl_import(filepath=path)
    elif p.endswith(".3mf"):
        bpy.ops.wm.threemf_import(filepath=path) if hasattr(bpy.ops.wm, "threemf_import") else bpy.ops.import_mesh.threemf(filepath=path)
    else:
        raise SystemExit(f"render.py: unsupported input {path}")
    new = [o for o in bpy.data.objects if o not in before]
    objs = [o for o in new if o.type == "MESH"]
    if not objs:
        raise SystemExit("render.py: nothing imported")
    return objs, new


def world_bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi, pts


def _axis_rotation(src_long, src_thin, dst_long, dst_thin):
    """Rotation taking unit axis src_long -> dst_long and src_thin -> dst_thin (right-handed)."""
    e = [Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))]
    a1, a2 = e[src_long], e[src_thin]
    b1, b2 = dst_long, dst_thin
    A = Matrix((a1, a2, a1.cross(a2))).transposed()
    B = Matrix((b1, b2, b1.cross(b2))).transposed()
    return (B @ A.inverted()).to_4x4()


def place(objs, orient, everything):
    """Group under an empty, normalise the size to 1, orient from the bounding box, put it on the floor.
    stand: the longest axis goes up, the thinnest faces the front camera (-Y), wider end up.
    flat:  the thinnest axis goes up, the longest points away from the camera (+Y), wider end away."""
    root = bpy.data.objects.new("model_root", None)
    bpy.context.scene.collection.objects.link(root)
    for o in everything:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    lo, hi, _ = world_bbox(objs)
    ext = hi - lo
    order = sorted(range(3), key=lambda i: ext[i])
    thin, longest = order[0], order[2]
    if orient == "stand":
        R = _axis_rotation(longest, thin, Vector((0, 0, 1)), Vector((0, -1, 0)))
    else:
        R = _axis_rotation(longest, thin, Vector((0, 1, 0)), Vector((0, 0, 1)))
    k = 1.0 / max(ext)
    root.matrix_world = R @ Matrix.Scale(k, 4)
    bpy.context.view_layer.update()
    # wider end first: compare the spread across of the two halves along the long axis
    up = Vector((0, 0, 1)) if orient == "stand" else Vector((0, 1, 0))
    across = Vector((1, 0, 0))
    verts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    mid = sum(v.dot(up) for v in verts) / len(verts)
    hi_half = [v.dot(across) for v in verts if v.dot(up) > mid]
    lo_half = [v.dot(across) for v in verts if v.dot(up) <= mid]
    if hi_half and lo_half and (max(lo_half) - min(lo_half)) > (max(hi_half) - min(hi_half)):
        flip = Matrix.Rotation(math.pi, 4, Vector((0, 1, 0)) if orient == "stand" else Vector((0, 0, 1)))
        root.matrix_world = flip @ root.matrix_world
        bpy.context.view_layer.update()
    lo, hi, _ = world_bbox(objs)
    c = (lo + hi) / 2
    root.matrix_world = Matrix.Translation(-Vector((c.x, c.y, lo.z))) @ root.matrix_world
    bpy.context.view_layer.update()
    return root


def plastic_materials(objs, finish):
    rough, spec, coat = FINISH[finish]
    seen = set()
    for o in objs:
        if not o.data.materials:
            m = bpy.data.materials.new("plastic")
            m.use_nodes = True
            o.data.materials.append(m)
        for m in o.data.materials:
            if m is None or m.name in seen:
                continue
            seen.add(m.name)
            m.use_nodes = True
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b is None:
                continue
            b.inputs["Roughness"].default_value = rough
            if "Specular IOR Level" in b.inputs:
                b.inputs["Specular IOR Level"].default_value = spec
            if "Coat Weight" in b.inputs:
                b.inputs["Coat Weight"].default_value = coat
                b.inputs["Coat Roughness"].default_value = 0.2
            if "Metallic" in b.inputs:
                b.inputs["Metallic"].default_value = 0.0
        for poly in o.data.polygons:
            poly.use_smooth = False  # printed parts: keep crisp facets on flat faces
        # smooth the curved surfaces only
        mod = o.modifiers.new("smooth_by_angle", "EDGE_SPLIT")
        mod.split_angle = math.radians(35)
        for poly in o.data.polygons:
            poly.use_smooth = True


def studio(size):
    sc = bpy.context.scene
    world = bpy.data.worlds.new("studio")
    sc.world = world
    world.use_nodes = True
    bgn = world.node_tree.nodes["Background"]
    bgn.inputs["Color"].default_value = (*BG, 1)
    bgn.inputs["Strength"].default_value = 0.45

    # seamless studio sweep: floor curving up into a back wall, so no horizon line shows
    import bmesh

    k0 = size
    prof = [(y * k0, 0.0) for y in (-12, -6, -3, -1.5)]
    rr, y0 = 2.5 * k0, 1.0 * k0
    for i in range(0, 17):
        t = math.radians(90 * i / 16)
        prof.append((y0 + rr * math.sin(t), rr - rr * math.cos(t)))
    prof += [(y0 + rr, z * k0) for z in (4, 8, 14)]
    me = bpy.data.meshes.new("sweep")
    bm = bmesh.new()
    W = 15 * k0
    left = [bm.verts.new((-W, y, z)) for y, z in prof]
    right = [bm.verts.new((W, y, z)) for y, z in prof]
    for i in range(len(prof) - 1):
        bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))
    bm.to_mesh(me)
    bm.free()
    floor = bpy.data.objects.new("floor", me)
    bpy.context.scene.collection.objects.link(floor)
    for poly in me.polygons:
        poly.use_smooth = True
    fm = bpy.data.materials.new("floor")
    fm.use_nodes = True
    fb = fm.node_tree.nodes["Principled BSDF"]
    fb.inputs["Base Color"].default_value = (*BG, 1)
    fb.inputs["Roughness"].default_value = 0.85
    floor.data.materials.append(fm)

    def area(name, loc, energy, s, color=(1, 1, 1)):
        bpy.ops.object.light_add(type="AREA", location=loc)
        L = bpy.context.object
        L.name = name
        L.data.energy = energy
        L.data.size = s
        L.data.color = color
        d = Vector((0, 0, size * 0.4)) - Vector(loc)
        L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

    k = size
    area("key", (-1.6 * k, -2.0 * k, 2.4 * k), 70 * k * k, 1.4 * k)
    area("fill", (2.2 * k, -1.4 * k, 1.2 * k), 25 * k * k, 2.0 * k, (0.95, 0.97, 1.0))
    area("rim", (0.8 * k, 2.2 * k, 2.0 * k), 60 * k * k, 1.0 * k)


def setup_render(a):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = a["samples"]
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = a["res"]
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        sc.cycles.device = "GPU"
    except Exception:
        sc.cycles.device = "CPU"


def camera():
    cam = bpy.data.cameras.new("cam")
    cam.lens = 85
    cam.sensor_width = 36
    obj = bpy.data.objects.new("cam", cam)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.scene.camera = obj
    return obj


def frame(cam, target, direction, pts, margin=0.12):
    """Put the camera along `direction` from `target` so every point in `pts` fits the frame."""
    d = Vector(direction).normalized()
    rot = (-d).to_track_quat("-Z", "Y")
    cam.rotation_euler = rot.to_euler()
    R = rot.to_matrix()
    right, up, fwd = R.col[0], R.col[1], -R.col[2]
    sc = bpy.context.scene
    aspect = sc.render.resolution_x / sc.render.resolution_y
    fov_h = 2 * math.atan(cam.data.sensor_width / 2 / cam.data.lens)
    fov_v = 2 * math.atan(math.tan(fov_h / 2) / aspect)
    th, tv = math.tan(fov_h / 2) * (1 - margin), math.tan(fov_v / 2) * (1 - margin)
    dist = 0.0
    for p in pts:
        q = p - target
        x, y, z = q.dot(right), q.dot(up), q.dot(fwd)
        dist = max(dist, abs(x) / th - z, abs(y) / tv - z)
    cam.location = target - fwd * dist
    cam.data.clip_start = dist / 1000
    cam.data.clip_end = dist * 100


# view: (turn of the model about the vertical axis in degrees, camera direction from the model).
# The camera always looks towards the studio wall; the model turns instead, so no backdrop edge shows.
VIEWS = {
    "front": (0, (0, -1, 0.03)),
    "three_quarter": (-35, (0, -1, 0.6)),
    "side": (-90, (0, -1, 0.03)),
    "back": (180, (0, -1, 0.03)),
    "top": (0, (0, -0.35, 1)),
    "detail": (-35, (0.35, -1, 0.5)),
    "three_quarter_back": (145, (0, -1, 0.6)),
}


def turn(root, base, objs, deg):
    """Turn the model about the vertical axis through its centre (from its base placement)."""
    root.matrix_world = base
    bpy.context.view_layer.update()
    lo, hi, _ = world_bbox(objs)
    c = (lo + hi) / 2
    R = Matrix.Translation((c.x, c.y, 0)) @ Matrix.Rotation(math.radians(deg), 4, "Z") @ Matrix.Translation((-c.x, -c.y, 0))
    root.matrix_world = R @ base
    bpy.context.view_layer.update()


def main():
    a = parse_args()
    reset()
    objs, everything = import_model(a["input"])
    root = place(objs, a["orient"], everything)
    base = root.matrix_world.copy()
    lo, hi, _ = world_bbox(objs)
    plastic_materials(objs, a["finish"])
    studio(max(hi - lo))
    setup_render(a)
    cam = camera()
    sc = bpy.context.scene
    for v in a["views"]:
        if v not in VIEWS or (v == "detail" and not a["detail"]):
            continue
        deg, direction = VIEWS[v]
        if v == "detail":
            deg = a["detail_turn"] if a["detail_turn"] is not None else deg
            direction = a["detail_dir"] or direction
        if v == "detail":
            # target as fractions of the unturned bounding box, then turned with the model
            fx, fy, fz, fs = a["detail"]
            root.matrix_world = base
            bpy.context.view_layer.update()
            ext = hi - lo
            t_local = Vector((lo.x + fx * ext.x, lo.y + fy * ext.y, lo.z + fz * ext.z))
            t_model = base.inverted() @ t_local
            turn(root, base, objs, deg)
            t = root.matrix_world @ t_model
            s = fs * max(ext)
            box = [t + Vector((dx, dy, dz)) * s / 2 for dx in (-1, 1) for dy in (-1, 1) for dz in (-1, 1)]
            frame(cam, t, direction, box, margin=0.0)
        else:
            turn(root, base, objs, deg)
            l2, h2, pts = world_bbox(objs)
            frame(cam, (l2 + h2) / 2, direction, pts)
        sc.render.filepath = f"{a['out'].rstrip('/')}/{a['name']}_{v}.png"
        bpy.ops.render.render(write_still=True)
        print("render.py: wrote", sc.render.filepath)


main()
