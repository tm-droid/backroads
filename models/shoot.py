"""Quick look at a .blend: blender -b x.blend -P shoot.py -- outdir name:cx,cy,cz:tx,ty,tz[:fov] ..."""
import math
import sys

import bpy
from mathutils import Vector

out, *shots = sys.argv[sys.argv.index("--") + 1 :]
s = bpy.context.scene
s.render.engine = "BLENDER_EEVEE"
s.eevee.taa_render_samples = 24
s.eevee.use_raytracing = True
s.eevee.use_shadows = True
s.render.resolution_x, s.render.resolution_y = 1280, 760
s.view_settings.view_transform = "AgX"
w = bpy.data.worlds.new("w")
s.world = w
w.use_nodes = True
nt = w.node_tree
bg = nt.nodes["Background"]
co, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(co.outputs["Generated"], sep.inputs[0])
nt.links.new(sep.outputs["Z"], ramp.inputs[0])
nt.links.new(ramp.outputs[0], bg.inputs[0])
e = ramp.color_ramp.elements
e[0].position, e[0].color = 0.0, (0.10, 0.11, 0.09, 1)
e[1].position, e[1].color = 0.5, (0.35, 0.55, 0.95, 1)
h = ramp.color_ramp.elements.new(0.03)
h.color = (0.85, 0.88, 0.92, 1)
bg.inputs[1].default_value = 1.3
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.data.angle, sun.data.color = 4.0, 0.01, (1, 0.93, 0.82)
sun.rotation_euler = Vector((0.55, -0.45, -0.62)).to_track_quat("-Z", "Y").to_euler()
s.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.clip_start = 0.02
s.collection.objects.link(cam)
s.camera = cam
for a in shots:
    n, c, t, *f = a.split(":")
    c, t = Vector(map(float, c.split(","))), Vector(map(float, t.split(",")))
    cam.location, cam.rotation_euler = c, (t - c).to_track_quat("-Z", "Y").to_euler()
    cam.data.angle = math.radians(float(f[0]) if f else 60)
    s.render.filepath = f"{out}/{n}.png"
    bpy.ops.render.render(write_still=True)
