"""A light copy of a finished vehicle, for traffic and for cars far away.
blender -b sedan.blend -P models/low.py -- sedan_low.blend [triangles]
Keeps only what can be seen from outside, closes the cabin behind dark glass, joins it by material and thins it out."""
import math
import re
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index("--") + 1 :]
out, budget = args[0], int(args[1]) if len(args) > 1 else 9000

DIRS = []
for i in range(60):  # directions out into the open, a little below level at the lowest
    z = -0.12 + 1.10 * (i + 0.5) / 60
    z = min(z, 0.995)
    a = i * 2.399963
    r = math.sqrt(1 - z * z)
    DIRS.append(Vector((r * math.cos(a), r * math.sin(a), z)))

obs = [o for o in bpy.data.objects if o.type == "MESH" and not o.get("solid")]


def lens(o):  # the lamps behind clear covers are what shows
    return o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(("Lens", "GlassLens"))


obs = [o for o in obs if not lens(o)]
verts, faces = [], []
for o in obs:
    b = len(verts)
    verts += [o.matrix_world @ v.co for v in o.data.vertices]
    faces += [tuple(b + i for i in p.vertices) for p in o.data.polygons]
tree = BVHTree.FromPolygons(verts, faces)


def seen(c, n):
    for d in DIRS:
        if d.dot(n) > 0.04 and tree.ray_cast(c + n * 0.002 + d * 0.0005, d)[0] is None:
            return True
    return False


def spots(c, corners):
    """The middle of a face, then near its corners: a panel half under a trim strip still shows."""
    yield c
    for q in corners:
        yield c.lerp(q, 0.85)


def alpha(m):
    b = m.node_tree.nodes.get("Principled BSDF") if m and m.node_tree else None
    return b.inputs["Alpha"].default_value if b else 1


dark = bpy.data.materials.new("GlassDark")
dark.use_nodes = True
b = dark.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.012, 0.016, 0.02, 1)
b.inputs["Roughness"].default_value = 0.08

ALIAS = {"LampHigh": "LampHead", "LampPark": "LampHead"}
KEEP = ("Paint", "Lamp", "GlassDark")
groups = {}
for o in obs:
    wheel = re.match(r"(Wheel_[FR][LR])", o.name)
    wheel = wheel.group(1) if wheel else None
    me = o.data
    mats = me.materials
    for p in me.polygons:
        c, n = o.matrix_world @ p.center, (o.matrix_world.to_3x3() @ p.normal).normalized()
        mat = mats[p.material_index] if len(mats) else None
        if not mat or p.area < 1.2e-6 or not (wheel and mat.name.startswith(("Tyre", "Rubber")) or any(seen(q, n) for q in spots(c, [o.matrix_world @ me.vertices[i].co for i in p.vertices]))):
            continue
        if alpha(mat) < 0.9 and not mat.name.startswith("Lamp"):
            mat = dark
        name = ALIAS.get(mat.name, mat.name)
        if not name.startswith(KEEP) or name in ("LampRed", "LampGreen", "LampPlate", "LampReverse", "PaintDark"):
            name = "Low" + mat.name  # a name the exporter doesn't know is merged with the other plain ones
            if name not in bpy.data.materials:
                mat.copy().name = name
        g = groups.setdefault((wheel, name), {"v": {}, "f": [], "s": [], "pivot": o.get("pivot") if wheel else None})
        row = []
        for i in p.vertices:
            q = o.matrix_world @ me.vertices[i].co
            k = tuple(round(x, 4) for x in q)
            row.append(g["v"].setdefault(k, len(g["v"])))
        if len(set(row)) == len(row):
            g["f"].append(row)
            g["s"].append(p.use_smooth)
        if wheel and g["pivot"] is None:
            g["pivot"] = o.get("pivot")
pivots = {o.name.split(".")[0]: tuple(o["pivot"]) for o in obs if "pivot" in o and o.name.startswith("Wheel_")}
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

total = sum(len(f) - 2 for g in groups.values() for f in g["f"])
made = 0
for (wheel, name), g in groups.items():
    label = f"{wheel}.{name}" if wheel else name
    me = bpy.data.meshes.new(label)
    me.from_pydata(list(g["v"]), [], g["f"])
    me.polygons.foreach_set("use_smooth", g["s"])
    me.materials.append(bpy.data.materials[name])
    me.set_sharp_from_angle(angle=math.radians(38))
    o = bpy.data.objects.new(label, me)
    bpy.context.collection.objects.link(o)
    tris = sum(len(f) - 2 for f in g["f"])
    share = budget / total * (0.8 if wheel else 1.25 if name.startswith(("Paint", "Lamp")) else 0.9)
    if share < 1 and tris > 60:
        m = o.modifiers.new("thin", "DECIMATE")
        m.ratio = max(share, 40 / tris)
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.modifier_apply(modifier="thin")
        o.select_set(False)
    if wheel:
        o["pivot"], o["axis"] = pivots[wheel], "x"
    o.data.calc_loop_triangles()
    made += len(o.data.loop_triangles)
print("LOW", total, "seen,", made, "kept in", len(groups), "pieces")
bpy.ops.wm.save_as_mainfile(filepath=out)
