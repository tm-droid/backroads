"""Turn or slide moving parts to check pivots: blender -b pickup.blend -P pickup_pose.py -- out.blend Bonnet=55 hide=Roof
Parts whose parent_part is moved go with it."""
import math
import sys

import bpy
from mathutils import Matrix, Vector

out, *jobs = sys.argv[sys.argv.index("--") + 1 :]


def axis(o):
    if "axis_dir" in o:
        return Vector(o["axis_dir"]).normalized()
    return Vector({"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[o["axis"]])


def moves_with(o, name):
    p = o.get("parent_part", "")
    return o.name == name or p == name or o.name.startswith(name + ".") or (p and moves_with(bpy.data.objects[p], name))


for j in jobs:
    name, val = j.split("=")
    if name == "hide":
        for o in list(bpy.data.objects):
            if o.name.startswith(val):
                bpy.data.objects.remove(o, do_unlink=True)
        continue
    lead = bpy.data.objects[name]
    p, a, x = lead.matrix_world @ Vector(lead["pivot"]), axis(lead), float(val)
    if lead.get("move") == "slide":
        m = Matrix.Translation(a * x)
    else:
        m = Matrix.Translation(p) @ Matrix.Rotation(math.radians(x), 4, a) @ Matrix.Translation(-p)
    for o in bpy.data.objects:
        if moves_with(o, name):
            o.matrix_world = m @ o.matrix_world
bpy.ops.wm.save_as_mainfile(filepath=out)
