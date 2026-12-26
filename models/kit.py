"""Modelling helpers. Metres, x right, y forward, z up. Parts are real meshes with modifiers applied."""
import math

import bpy
from mathutils import Matrix, Vector

MATS = {}


def mat(name, color, rough=0.6, metal=0.0, grain=0.0, scale=900.0, emit=0.0, alpha=1.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    col = tuple((c / 255) ** 2.2 for c in color) + (1,)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    if grain:
        n = nt.nodes.new("ShaderNodeTexVoronoi")
        n.inputs["Scale"].default_value = scale
        co = nt.nodes.new("ShaderNodeTexCoord")
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = grain
        bump.inputs["Distance"].default_value = 0.0006
        nt.links.new(co.outputs["Object"], n.inputs["Vector"])
        nt.links.new(n.outputs["Distance"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    MATS[name] = m
    return m


def smooth01(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def bump(x, centre, half, soft):
    """1 inside centre +- half, easing to 0 over soft."""
    return 1 - smooth01(half - soft, half + soft, abs(x - centre))


def spline(pts, n):
    """Catmull-Rom through pts, n samples."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    segs = len(p) - 3
    for i in range(n):
        t = i / (n - 1) * segs
        k = min(int(t), segs - 1)
        t -= k
        a, b, c, d = p[k : k + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return out


def face_frame(loc, tilt=0.0, yaw=0.0):
    """Local z points at the driver (backwards, tipped up by tilt degrees), local y up, local x right."""
    t = math.radians(tilt)
    m = Matrix(((1, 0, 0), (0, math.sin(t), -math.cos(t)), (0, math.cos(t), math.sin(t)))).to_4x4()
    return Matrix.Translation(loc) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ m


def finish(ob, angle=32):
    """Bake modifiers and transforms, smooth everything except real edges."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    me.transform(ob.matrix_world)
    if ob.matrix_world.determinant() < 0:
        me.flip_normals()
    ob.modifiers.clear()
    ob.data = me
    ob.matrix_world = Matrix()
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(angle))
    return ob


def obj(name, verts, faces, material, frame=None, bevel=0.0, seg=2, subsurf=0, cuts=(), angle=32, solid=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.materials.append(MATS[material])
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(me)
    if solid >= 0:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    if frame is not None:
        ob.matrix_world = frame
    if solid > 0:
        s = ob.modifiers.new("t", "SOLIDIFY")
        s.thickness = solid
    if subsurf:
        s = ob.modifiers.new("s", "SUBSURF")
        s.levels = s.render_levels = subsurf
    for c in cuts:
        b = ob.modifiers.new("cut", "BOOLEAN")
        b.operation = "DIFFERENCE"
        b.solver = "EXACT"
        b.object = c
    if bevel:
        b = ob.modifiers.new("b", "BEVEL")
        b.width = bevel
        b.segments = seg
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(35)
        b.use_clamp_overlap = True
    finish(ob, angle)
    for c in cuts:
        bpy.data.objects.remove(c, do_unlink=True)
    return ob


def box(name, size, frame, material, bevel=0.003, seg=3, cuts=(), taper=1.0):
    x, y, z = (s / 2 for s in size)
    v = [(sx * x * (taper if sz > 0 else 1), sy * y * (taper if sz > 0 else 1), sz * z) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return obj(name, v, f, material, frame, bevel, seg, cuts=cuts)


def prism(name, profile, x0, x1, material, bevel=0.006, seg=3, cuts=(), frame=None):
    n = len(profile)
    v = [(x0, y, z) for y, z in profile] + [(x1, y, z) for y, z in profile]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return obj(name, v, f, material, frame, bevel, seg, cuts=cuts)


def loft(name, loops, material, closed=True, caps=True, **k):
    n = len(loops[0])
    v = [p for l in loops for p in l]
    f = []
    for a in range(len(loops) - 1):
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            f.append((a * n + i, a * n + j, (a + 1) * n + j, (a + 1) * n + i))
    if caps and closed:
        f += [tuple(range(n - 1, -1, -1)), tuple(range(len(v) - n, len(v)))]
    return obj(name, v, f, material, **k)


def tube(name, pts, radius, material, frame=None, sides=12, n=24, flat=1.0, **k):
    """Round bar along a smooth path; radius may be a list to taper it."""
    path = spline(pts, n)
    rad = spline([(r, 0, 0) for r in radius], n) if isinstance(radius, (list, tuple)) else [Vector((radius, 0, 0))] * n
    loops, side = [], None
    for i, p in enumerate(path):
        d = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        side = (side - d * side.dot(d)).normalized() if side else d.orthogonal().normalized()
        up = d.cross(side)
        r = rad[i].x
        loops.append([p + side * math.cos(a) * r + up * math.sin(a) * r * flat for a in (2 * math.pi * s / sides for s in range(sides))])
    return loft(name, loops, material, frame=frame, **k)


def disc(name, radius, depth, frame, material, sides=40, bevel=0.0015, inner=0.0, seg=2, cuts=()):
    prof = [(inner, 0), (radius, 0), (radius, depth), (inner, depth)]
    v, f = [], []
    for s in range(sides):
        a = 2 * math.pi * s / sides
        v += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof]
    for s in range(sides):
        t = (s + 1) % sides
        rng = range(4) if inner else (1,)
        f += [(s * 4 + i, t * 4 + i, t * 4 + (i + 1) % 4, s * 4 + (i + 1) % 4) for i in rng]
    if not inner:
        f += [tuple(s * 4 + 1 for s in range(sides)), tuple(s * 4 + 2 for s in range(sides))]
        keep = [i for i in range(len(v)) if i % 4 in (1, 2)]
        m = {o: i for i, o in enumerate(keep)}
        v, f = [v[i] for i in keep], [tuple(m[i] for i in q) for q in f]
    return obj(name, v, f, material, frame, bevel, seg, cuts=cuts)


def slot(ob, material):
    """Index of a material on a part, added if missing (cuts add their own slots, so never assume)."""
    names = [m.name for m in ob.data.materials]
    if material not in names:
        ob.data.materials.append(MATS[material])
        return len(names)
    return names.index(material)


def cushion(name, w, d, t, r, material, frame, shape=None, n=30, warp=None):
    """Rounded, upholstered block (w across, d along, t thick). shape(u, v) lifts the top, u and v in -1..1."""
    h = Vector((w / 2, d / 2, t / 2))
    r = min(r, *(h * 0.98))
    ids, v, f = {}, [], []

    def at(i, j, k):
        if (i, j, k) not in ids:
            # Sample closer together near the edges, where the rounding is.
            e = lambda a: math.sin((a / n * 2 - 1) * math.pi / 2)
            p = Vector((e(i) * h.x, e(j) * h.y, e(k) * h.z))
            c = Vector([max(-(h[a] - r), min(h[a] - r, p[a])) for a in range(3)])
            q = p - c
            p = c + q.normalized() * r if q.length > 1e-9 else p
            if shape:
                p.z += shape(p.x / h.x, p.y / h.y) * smooth01(-0.2, 0.8, p.z / h.z)
            if warp:
                p.x, p.y = warp(p.x, p.y)
            ids[i, j, k] = len(v)
            v.append(p)
        return ids[i, j, k]

    for a in range(n):
        for b in range(n):
            for s in (0, n):
                f.append((at(a, b, s), at(a + 1, b, s), at(a + 1, b + 1, s), at(a, b + 1, s)))
                f.append((at(a, s, b), at(a + 1, s, b), at(a + 1, s, b + 1), at(a, s, b + 1)))
                f.append((at(s, a, b), at(s, a + 1, b), at(s, a + 1, b + 1), at(s, a, b + 1)))
    return obj(name, v, f, material, frame, angle=60)


def text(name, body, size, frame, material, align="CENTER"):
    c = bpy.data.curves.new(name, "FONT")
    c.body, c.size, c.align_x, c.align_y, c.resolution_u = body, size, align, "CENTER", 3
    ob = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(ob)
    ob.matrix_world = frame
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.transform(frame)
    me.materials.clear()
    me.materials.append(MATS[material])
    new = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(new)
    bpy.data.objects.remove(ob, do_unlink=True)
    return new


def join(name, obs):
    obs = [o for o in obs if o]
    with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs):
        bpy.ops.object.join()
    obs[0].name = name
    return obs[0]


def tris(ob):
    ob.data.calc_loop_triangles()
    return len(ob.data.loop_triangles)
