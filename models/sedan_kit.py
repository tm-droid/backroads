"""Extra modelling helpers for the first car: light upholstery, open sheets, ribbons, bolts."""
import math

import bpy
from mathutils import Matrix, Vector

from kit import MATS, finish, join, obj, smooth01, spline  # noqa: F401

T = Matrix.Translation


def R(deg, axis):
    return Matrix.Rotation(math.radians(deg), 4, axis)


def lines(h, r, n, extra=()):
    """Grid positions across -h..h: close together where the edge rounds, exact on `extra` (given as -1..1)."""
    keep = sorted({-h, -(h - 0.586 * r), -(h - r), h - r, h - 0.586 * r, h} | {e * h for e in extra})
    gap = 2 * (h - r) / max(1, n)
    for i in range(1, n):
        p = -(h - r) + gap * i
        if min(abs(p - k) for k in keep) > 0.45 * gap:
            keep.append(p)
    return sorted(keep)


def pad(name, w, d, t, r, material, frame, shape=None, nu=6, nv=6, us=(), vs=(), warp=None, bottom=False, angle=60):
    """Rounded upholstered block. Same idea as kit.cushion, but grid lines go only where they are needed."""
    h = Vector((w / 2, d / 2, t / 2))
    r = min(r, *(h * 0.98))
    X, Y = lines(h.x, r, nu, us), lines(h.y, r, nv, vs)
    Z = [h.z, h.z - 0.586 * r, h.z - r] + ([-(h.z - r), -(h.z - 0.586 * r), -h.z] if bottom else [-h.z])
    Z = sorted(set(round(z, 6) for z in Z), reverse=True)
    ids, v, f = {}, [], []

    def at(x, y, z):
        k = (round(x, 5), round(y, 5), round(z, 5))
        if k not in ids:
            p = Vector((x, y, z))
            low = -h.z if not bottom else -(h.z - r)
            c = Vector((max(-(h.x - r), min(h.x - r, x)), max(-(h.y - r), min(h.y - r, y)), max(low, min(h.z - r, z))))
            q = p - c
            p = c + q.normalized() * r if q.length > 1e-9 else p
            if shape:
                p.z += shape(p.x / h.x, p.y / h.y) * smooth01(-0.2, 0.8, p.z / h.z)
            if warp:
                p.x, p.y = warp(p.x, p.y)
            ids[k] = len(v)
            v.append(p)
        return ids[k]

    def face(*q):
        f.append(tuple(at(*p) for p in q))

    for a, b in zip(X, X[1:]):
        for c, e in zip(Y, Y[1:]):
            face((a, c, h.z), (b, c, h.z), (b, e, h.z), (a, e, h.z))
            if bottom:
                face((a, e, -h.z), (b, e, -h.z), (b, c, -h.z), (a, c, -h.z))
        for c, e in zip(Z, Z[1:]):
            face((a, -h.y, c), (a, -h.y, e), (b, -h.y, e), (b, -h.y, c))
            face((b, h.y, c), (b, h.y, e), (a, h.y, e), (a, h.y, c))
    for a, b in zip(Y, Y[1:]):
        for c, e in zip(Z, Z[1:]):
            face((-h.x, b, c), (-h.x, b, e), (-h.x, a, e), (-h.x, a, c))
            face((h.x, a, c), (h.x, a, e), (h.x, b, e), (h.x, b, c))
    f = [q for q in f if len(set(q)) == 4]
    return obj(name, v, f, material, frame, angle=angle, solid=-1)


def sheet(name, rows, material, toward, angle=60, frame=None, both=False):
    """Open surface through rows of points, facing the given direction."""
    n = len(rows[0])
    v = [Vector(p) for r in rows for p in r]
    f = [(a * n + i, a * n + i + 1, (a + 1) * n + i + 1, (a + 1) * n + i) for a in range(len(rows) - 1) for i in range(n - 1)]
    s = Vector((0, 0, 0))
    for a, b, c, d in f:
        s += (v[c] - v[a]).cross(v[d] - v[b])
    if s.dot(Vector(toward)) < 0:
        f = [q[::-1] for q in f]
    if both:
        m = len(v)
        v = v + [p.copy() for p in v]
        f = f + [tuple(m + i for i in q[::-1]) for q in f]
    ob = obj(name, v, f, material, frame, angle=angle, solid=-1)
    return ob


def cord(name, pts, radius, material, n=16, sides=4, frame=None, **k):
    """Thin piping, cable or stitch line."""
    from kit import tube

    return tube(name, pts, radius, material, frame, sides, n, angle=80, **k)


def flat_dots(name, frame, spots, r, material, sides=6):
    """Small flat holes: a disc of `sides` at each spot, no thickness."""
    v, f = [], []
    for x, y in spots:
        b = len(v)
        v += [(x + r * math.cos(2 * math.pi * i / sides), y + r * math.sin(2 * math.pi * i / sides), 0) for i in range(sides)]
        f.append(tuple(range(b, b + sides)))
    return obj(name, v, f, material, frame, solid=-1)


def spin(name, prof, frame, material, sides=32, angle=40, close=False):
    """Turn a profile of (radius, z) about local z."""
    v, f, ring = [], [], []
    for r, z in prof:
        if r < 1e-6:
            ring.append([len(v)] * sides)
            v.append((0, 0, z))
        else:
            ring.append(list(range(len(v), len(v) + sides)))
            v += [(r * math.cos(2 * math.pi * s / sides), r * math.sin(2 * math.pi * s / sides), z) for s in range(sides)]
    pairs = list(zip(ring, ring[1:])) + ([(ring[-1], ring[0])] if close else [])
    for a, b in pairs:
        for s in range(sides):
            t = (s + 1) % sides
            q = []
            for i in (a[s], a[t], b[t], b[s]):
                if i not in q:
                    q.append(i)
            if len(q) > 2:
                f.append(tuple(q))
    return obj(name, v, f, material, frame, angle=angle)


def paint_faces(ob, material, test):
    """Give the faces whose centre passes `test` another material."""
    from kit import slot

    i = slot(ob, material)
    for q in ob.data.polygons:
        if test(q.center):
            q.material_index = i
    return ob


def moving(ob, pivot, axis, axis_dir=None, parent=None, sweep=None, use=None):
    """Record how a part moves. finish() bakes positions, so the hinge is kept as properties.
    A positive turn about axis_dir always means: open, pressed, pulled up, steering right, or up the scale."""
    ob["pivot"] = tuple(float(c) for c in pivot)
    ob["axis"] = axis
    d = Vector(axis_dir) if axis_dir is not None else Vector([1.0 if a == axis else 0.0 for a in "xyz"])
    ob["axis_dir"] = tuple(round(float(c), 6) for c in d.normalized())
    if parent:
        ob["parent_part"] = parent
    if sweep:
        ob["sweep"] = float(sweep)
    if use:
        ob["use"] = use
    return ob


def usable(ob, name):
    """Mark a switch or handle the player can work."""
    ob["use"] = name
    return ob


def grid_text(name, body, size, frame, material, align="CENTER", res=1):
    """Flat lettering with few triangles."""
    c = bpy.data.curves.new(name, "FONT")
    c.body, c.size, c.align_x, c.align_y, c.resolution_u = body, size, align, "CENTER", res
    ob = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.transform(frame)
    me.materials.clear()
    me.materials.append(MATS[material])
    new = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(new)
    bpy.data.objects.remove(ob, do_unlink=True)
    return new


def block(name, size, frame, material, bevel=0.003, taper=1.0):
    """Box with one chamfer per edge, shaded as if round: 44 triangles."""
    h = [s / 2 for s in size]
    b = min(bevel, *(x * 0.9 for x in h))
    v, nor, ids = [], [], {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for ax in range(3):
                    s = (sx, sy, sz)
                    p = [s[i] * (h[i] if i == ax else h[i] - b) for i in range(3)]
                    if taper != 1 and sz > 0:
                        p[0], p[1] = p[0] * taper, p[1] * taper
                    ids[sx, sy, sz, ax] = len(v)
                    v.append(Vector(p))
                    nor.append(Vector([s[i] if i == ax else 0 for i in range(3)]))
    f = []
    for ax in range(3):
        o = [i for i in range(3) if i != ax]
        for s in (-1, 1):
            q = []
            for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k = [0, 0, 0]
                k[ax], k[o[0]], k[o[1]] = s, a, c
                q.append(ids[(*k, ax)])
            f.append(q)
    for ax in range(3):  # chamfers run along ax
        o = [i for i in range(3) if i != ax]
        for a in (-1, 1):
            for c in (-1, 1):
                k0, k1 = [0, 0, 0], [0, 0, 0]
                k0[ax], k1[ax] = -1, 1
                for k in (k0, k1):
                    k[o[0]], k[o[1]] = a, c
                f.append([ids[(*k0, o[0])], ids[(*k1, o[0])], ids[(*k1, o[1])], ids[(*k0, o[1])]])
    f += [[ids[sx, sy, sz, i] for i in range(3)] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    out = []
    for q in f:  # face outwards
        c = sum((v[i] for i in q), Vector())
        n = (v[q[1]] - v[q[0]]).cross(v[q[-1]] - v[q[0]])
        out.append(tuple(q) if n.dot(c) > 0 else tuple(q[::-1]))
    return with_normals(name, v, out, nor, material, frame)


def with_normals(name, v, f, nor, material, frame=None):
    """Mesh whose shading follows the given vertex normals, so few triangles still look smooth."""
    if frame is not None:
        flip = frame.to_3x3().determinant() < 0
        m = frame.to_3x3().inverted().transposed()
        v = [frame @ Vector(p) for p in v]
        nor = [(m @ Vector(n)).normalized() for n in nor]
        if flip:
            f = [tuple(q[::-1]) for q in f]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in v], [], [tuple(q) for q in f])
    me.materials.append(MATS[material])
    me.shade_smooth()
    me.normals_split_custom_set_from_vertices([tuple(n) for n in nor])
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def bolt(name, frame, r, h, material="Steel"):
    """Hex head."""
    v = [(r * math.cos(math.pi / 3 * i) * k, r * math.sin(math.pi / 3 * i) * k, z) for z, k in ((0, 1), (h, 0.86)) for i in range(6)]
    f = [(a * 6 + i, a * 6 + (i + 1) % 6, a * 6 + 6 + (i + 1) % 6, a * 6 + 6 + i) for a in range(1) for i in range(6)] + [tuple(range(6, 12))]
    return obj(name, v, f, material, frame, angle=30, solid=-1)


def aim(ob, target):
    """Turn a whole open sheet so that it looks towards a point. Its faces must already agree with each other."""
    t = Vector(target)
    s = sum(q.normal.dot(t - q.center) * q.area for q in ob.data.polygons)
    if s < 0:
        ob.data.flip_normals()
    return ob


def hoop(name, centre, u, w, R_, r, material, n=12, sides=4):
    """Ring of round bar in the plane of u and w."""
    c, u, w = Vector(centre), Vector(u).normalized(), Vector(w).normalized()
    k = u.cross(w)
    v = [c + (u * math.cos(a) + w * math.sin(a)) * (R_ + r * math.cos(b)) + k * r * math.sin(b) for a in (2 * math.pi * i / n for i in range(n)) for b in (2 * math.pi * j / sides for j in range(sides))]
    f = [(i * sides + j, ((i + 1) % n) * sides + j, ((i + 1) % n) * sides + (j + 1) % sides, i * sides + (j + 1) % sides) for i in range(n) for j in range(sides)]
    return obj(name, v, f, material, angle=80)
