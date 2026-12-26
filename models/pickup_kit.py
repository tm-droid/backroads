"""Light mesh tools for the pickup. Every part keeps its own corner normals, so one bevel strip reads as a round
edge and panels cut from the same surface share one unbroken reflection. Metres, x right, y forward, z up."""
import math

import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

from kit import MATS, spline

T = Matrix.Translation
V = Vector


def R(deg, axis):
    return Matrix.Rotation(math.radians(deg), 4, axis)


def step(a, b, x):
    """0 before a, 1 after b, eased between."""
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


class Mesh:
    """Points, faces, one material per face, one normal per face corner."""

    def __init__(self):
        self.v, self.f, self.m, self.n = [], [], [], []

    def add(self, *others):
        for o in others:
            if isinstance(o, (list, tuple)):
                self.add(*o)
                continue
            b = len(self.v)
            self.v += o.v
            self.f += [tuple(b + i for i in q) for q in o.f]
            self.m += o.m
            self.n += o.n
        return self

    def moved(self, m):
        r = m.to_3x3().inverted().transposed()
        o = Mesh()
        o.v = [m @ p for p in self.v]
        o.f, o.m = list(self.f), list(self.m)
        o.n = [[(r @ n).normalized() for n in c] for c in self.n]
        if m.to_3x3().determinant() < 0:
            o.f = [q[::-1] for q in o.f]
            o.n = [c[::-1] for c in o.n]
        return o

    def mirrored(self):
        return self.moved(Matrix.Scale(-1, 4, (1, 0, 0)))

    def flipped(self):
        o = Mesh()
        o.v, o.m = list(self.v), list(self.m)
        o.f = [q[::-1] for q in self.f]
        o.n = [[-n for n in c[::-1]] for c in self.n]
        return o

    def recolour(self, pick):
        """pick(centre of face, old material) gives the new material."""
        self.m = [pick(sum((self.v[i] for i in q), V((0, 0, 0))) / len(q), m) for q, m in zip(self.f, self.m)]
        return self


def area_normal(p):
    n = V((0, 0, 0))
    for a, b in zip(p, p[1:] + p[:1]):
        n += a.cross(b)
    return n / 2


def soft(verts, faces, mats, angle=50):
    """Corner normals weighted by face size: big faces stay flat and narrow bevels take up the turn."""
    o = Mesh()
    o.v = [V(p) for p in verts]
    limit = math.cos(math.radians(angle))
    around, info = {}, []
    if isinstance(mats, str):
        mats = [mats] * len(faces)
    for q, m in zip(faces, mats):
        q = [i for k, i in enumerate(q) if (o.v[i] - o.v[q[k - 1]]).length > 1e-6]
        if len(q) < 3:
            continue
        n = area_normal([o.v[i] for i in q])
        if n.length < 1e-10:
            continue
        info.append((q, m, n, n.normalized()))
        for i in q:
            around.setdefault(tuple(round(c, 5) for c in o.v[i]), []).append(len(info) - 1)
    for q, m, n, u in info:
        c = []
        for i in q:
            s = V((0, 0, 0))
            for k in around[tuple(round(c, 5) for c in o.v[i])]:
                if info[k][3].dot(u) > limit:
                    s += info[k][2]
            c.append(s.normalized() if s.length > 1e-12 else u)
        o.f.append(tuple(q))
        o.m.append(m)
        o.n.append(c)
    return o


def facing(mesh, want):
    """Turn faces so their normals point the way want(point) says."""
    for i, q in enumerate(mesh.f):
        c = sum((mesh.v[k] for k in q), V((0, 0, 0))) / len(q)
        if mesh.n[i][0].dot(want(c)) < 0:
            mesh.f[i] = q[::-1]
            mesh.n[i] = [-n for n in mesh.n[i][::-1]]
    return mesh


def outward(verts, faces):
    """Wind a closed or nearly closed shell so it faces out, by the sign of its volume."""
    vol = 0
    c = sum((V(p) for p in verts), V((0, 0, 0))) / len(verts)
    for q in faces:
        for k in range(1, len(q) - 1):
            a, b, d = (V(verts[i]) - c for i in (q[0], q[k], q[k + 1]))
            vol += a.dot(b.cross(d))
    return [tuple(q[::-1]) for q in faces] if vol < 0 else faces


# ---------------------------------------------------------------- shapes
def box(size, frame, mat, c=0.003, skip=""):
    """Box with one bevel strip. skip leaves out hidden sides, e.g. "-z-y"."""
    h = [s / 2 for s in size]
    c = min(c, min(h) * 0.9)
    skips = [skip[i : i + 2] for i in range(0, len(skip), 2)]
    v, idx, f = [], {}, []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for ax in range(3):
                    s = (sx, sy, sz)
                    idx[s, ax] = len(v)
                    v.append(tuple(s[k] * (h[k] - (0 if k == ax else c)) for k in range(3)))
    for ax in range(3):
        a, b = [k for k in range(3) if k != ax]
        for s in (-1, 1):
            if ("-" if s < 0 else "+") + "xyz"[ax] in skips:
                continue
            q = []
            for da, db in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k = [0, 0, 0]
                k[ax], k[a], k[b] = s, da, db
                q.append(idx[tuple(k), ax])
            f.append(tuple(q))
    if c > 0:
        for ax in range(3):
            a, b = [k for k in range(3) if k != ax]
            for da in (-1, 1):
                for db in (-1, 1):
                    k0, k1 = [0, 0, 0], [0, 0, 0]
                    k0[a] = k1[a] = da
                    k0[b] = k1[b] = db
                    k0[ax], k1[ax] = -1, 1
                    f.append((idx[tuple(k0), a], idx[tuple(k1), a], idx[tuple(k1), b], idx[tuple(k0), b]))
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    f.append(tuple(idx[(sx, sy, sz), k] for k in range(3)))
    fixed = []
    for q in f:
        n = area_normal([V(v[i]) for i in q])
        mid = sum((V(v[i]) for i in q), V((0, 0, 0)))
        fixed.append(q if n.dot(mid) > 0 else q[::-1])
    return soft(v, fixed, mat).moved(frame if isinstance(frame, Matrix) else T(frame))


def loft(loops, mat, closed=True, caps=True, angle=50, frame=None):
    """Skin through loops of equal length. mat may be a name or mat(loop index, point index)."""
    n = len(loops[0])
    v = [V(p) for l in loops for p in l]
    f, m = [], []
    name = mat if callable(mat) else lambda a, i: mat
    for a in range(len(loops) - 1):
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            f.append((a * n + i, a * n + j, (a + 1) * n + j, (a + 1) * n + i))
            m.append(name(a, i))
    if caps and closed:
        f += [tuple(range(n - 1, -1, -1)), tuple(range(len(v) - n, len(v)))]
        m += [name(0, 0), name(len(loops) - 2, 0)]
    if closed:
        w = outward(v, f)
        f = w
    o = soft(v, f, m, angle)
    return o.moved(frame) if frame else o


def sheet(grid, mat, want, angle=60):
    """Open surface from rows of points, facing want (a direction or a function of position)."""
    o = loft(grid, mat, closed=False, angle=angle)
    w = want if callable(want) else lambda p: V(want)
    mid = sum(sum(n[0].dot(w(o.v[q[0]])) for q, n in [(q, n)]) for q, n in zip(o.f, o.n))
    return o if mid > 0 else o.flipped()


def tube(pts, r, mat, sides=8, n=0, caps=True, frame=None, smooth=True, flat=1.0):
    """Round bar. n samples along a smooth path, or straight between the points when n is 0."""
    path = spline(pts, n) if n else [V(p) for p in pts]
    n = len(path)
    if isinstance(r, (list, tuple)):
        rad = [q.x for q in spline([(a, 0, 0) for a in r], n)] if len(r) != n else list(r)
    else:
        rad = [r] * n
    loops, side = [], None
    for i, p in enumerate(path):
        d = path[min(i + 1, n - 1)] - path[max(i - 1, 0)]
        d = d.normalized() if d.length > 1e-9 else V((0, 0, 1))
        side = side - d * side.dot(d) if side else d.orthogonal()
        side = side.normalized() if side.length > 1e-6 else d.orthogonal().normalized()
        up = d.cross(side)
        k = 1.0
        if 0 < i < n - 1 and not smooth:
            a, b = (p - path[i - 1]).normalized(), (path[i + 1] - p).normalized()
            k = 1 / max(0.5, math.sqrt((1 + a.dot(b)) / 2))
        loops.append([p + (side * math.cos(t) * k + up * math.sin(t) * flat) * rad[i] for t in (2 * math.pi * s / sides for s in range(sides))])
    return loft(loops, mat, caps=caps, frame=frame, angle=62)


def lathe(prof, frame, mat, sides=24, angle=40, start=0.0, sweep=360.0):
    """Turn (radius, height) points about local z. mat may be a list, one per step of the profile."""
    full = sweep >= 360
    cnt = sides if full else sides + 1
    v, f, m = [], [], []
    for s in range(cnt):
        a = math.radians(start + sweep * s / sides)
        v += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof]
    n = len(prof)
    for s in range(sides):
        t = (s + 1) % cnt
        for i in range(n - 1):
            f.append((s * n + i, t * n + i, t * n + i + 1, s * n + i + 1))
            m.append(mat if isinstance(mat, str) else mat[i])
    return soft(v, f, m, angle).moved(frame if isinstance(frame, Matrix) else T(frame))


def rounded(pts, r, seg=4):
    """Round the corners of a polygon. r is one radius or one per corner."""
    out, n = [], len(pts)
    rs = r if isinstance(r, (list, tuple)) else [r] * n
    for i in range(n):
        p, a, b = V(pts[i]), V(pts[i - 1]), V(pts[(i + 1) % n])
        if rs[i] <= 0:
            out.append(tuple(p))
            continue
        d0, d1 = (a - p), (b - p)
        ang = d0.angle(d1)
        cut = min(rs[i] / math.tan(ang / 2), d0.length * 0.49, d1.length * 0.49)
        q0, q1 = p + d0.normalized() * cut, p + d1.normalized() * cut
        for k in range(seg + 1):
            t = k / seg
            # A quadratic curve is close enough to an arc at these sizes.
            out.append(tuple(q0 * (1 - t) ** 2 + p * 2 * t * (1 - t) + q1 * t * t))
    return out


def rrect(w, h, r, seg=3):
    return rounded([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r, seg)


def plate(outline, depth, frame, mat, c=0.002, back=False):
    """Flat shape with a bevelled front edge, front face at local z = depth."""
    n = len(outline)
    p = [V((a, b, 0)) for a, b, *_ in outline]
    if sum(a.x * b.y - b.x * a.y for a, b in zip(p, p[1:] + p[:1])) < 0:
        p.reverse()
    ins = inset(p, c)
    up = V((0, 0, 1))
    v = p + [q + up * (depth - c) for q in p] + [q + up * depth for q in ins]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    f += [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)]
    f.append(tuple(range(2 * n, 3 * n)))
    if back:
        f.append(tuple(range(n - 1, -1, -1)))
    return soft(v, f, mat).moved(frame if isinstance(frame, Matrix) else T(frame))


def inset(p, c):
    n, out = len(p), []
    for i in range(n):
        a, b = (p[i] - p[i - 1]), (p[(i + 1) % n] - p[i])
        a = a.normalized() if a.length > 1e-9 else b.normalized()
        b = b.normalized() if b.length > 1e-9 else a
        na, nb = V((-a.y, a.x, 0)), V((-b.y, b.x, 0))
        out.append(p[i] + (na + nb) * (c / max(0.35, 1 + na.dot(nb))))
    return out


def ring(outer, inner, depth, frame, mat, c=0.002, deep=0.0, inside=None):
    """Frame between two outlines with the same number of points. deep takes the inner wall further back."""
    n = len(outer)
    o, i = [V((*q[:2], 0)) for q in outer], [V((*q[:2], 0)) for q in inner]
    up = V((0, 0, 1))
    oi, io = inset(o, c), inset(i, -c)
    rows = [o, [q + up * (depth - c) for q in o], [q + up * depth for q in oi], [q + up * depth for q in io], [q + up * (depth - c) for q in i], [q - up * deep for q in i]]
    v = [p for r in rows for p in r]
    f = [(r * n + k, r * n + (k + 1) % n, (r + 1) * n + (k + 1) % n, (r + 1) * n + k) for r in range(5) for k in range(n)]
    m = [inside or mat if r == 4 else mat for r in range(5) for _ in range(n)]
    return soft(v, f, m).moved(frame if isinstance(frame, Matrix) else T(frame))


def prism(prof, x0, x1, mat, c=0.003, angle=50):
    """(y, z) outline pulled along x with bevelled ends."""
    p = [V((a, b, 0)) for a, b in prof]
    if sum(a.x * b.y - b.x * a.y for a, b in zip(p, p[1:] + p[:1])) < 0:
        p.reverse()
    i = inset(p, c)
    loops = [[(x, q.x, q.y) for q in l] for x, l in ((x0, i), (x0 + c, p), (x1 - c, p), (x1, i))]
    return loft(loops, mat, angle=angle)


def strip(path, normals, prof, mat, loop=False, angle=50, caps=False):
    """Pull a small open profile (across, up) along a path lying on a surface with the given normals."""
    n, rows = len(path), []
    for i in range(n):
        a = path[i - 1] if loop or i else path[0]
        b = path[(i + 1) % n] if loop or i < n - 1 else path[-1]
        t = (b - a).normalized()
        k = 1.0
        if 0 < i < n - 1 or loop:
            u, w = path[i] - path[i - 1], path[(i + 1) % n] - path[i]
            if u.length > 1e-9 and w.length > 1e-9:
                k = 1 / max(0.6, math.sqrt(max(0.0, (1 + u.normalized().dot(w.normalized())) / 2)))
        s = t.cross(normals[i]).normalized()
        rows.append([path[i] + s * x * k + normals[i] * y for x, y in prof])
    if loop:
        rows.append(rows[0])
    o = loft(rows, mat, closed=False, angle=angle)
    # The middle of the profile is the crown, so it must look along the surface normal.
    score = sum(area_normal([o.v[i] for i in q]).dot(normals[min(n - 1, k // (len(prof) - 1))]) for k, q in enumerate(o.f)) if len(o.f) == (len(rows) - 1) * (len(prof) - 1) else 1
    o = o if score >= 0 else o.flipped()
    if caps and not loop:
        for r, d in ((rows[0], path[0] - path[1]), (rows[-1], path[-1] - path[-2])):
            o.add(facing(soft(r, [tuple(range(len(r)))], mat), lambda p, d=d: d))
    return o


# ---------------------------------------------------------------- pressed panels
def inside(p, poly):
    c, (x, y) = False, p
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def normal_at(surf, u, v, e=0.0012):
    du = surf(u + e, v) - surf(u - e, v)
    dv = surf(u, v + e) - surf(u, v - e)
    return du.cross(dv).normalized()


def panel(surf, outline, mat, holes=(), rows=(), cols=(), lines=(), hem=(0.003, 0.02), hole_hem=None, want=None, keep=None, lift=0.0, flip=None):
    """Cut a sheet-metal panel from surf(u, v). rows and cols are grid lines that follow the bends, lines are extra
    creases. Edges roll over by hem[0] and turn in by hem[1]; the roll adds hem[0] outside the outline.
    mat may be mat(u, v). keep(u, v) = True leaves an edge raw. want is a rough outward direction."""
    outline = [tuple(p[:2]) for p in outline]
    holes = [[tuple(p[:2]) for p in h] for h in holes]
    us, vs = [p[0] for p in outline], [p[1] for p in outline]
    u0, u1, v0, v1 = min(us) - 0.01, max(us) + 0.01, min(vs) - 0.01, max(vs) + 0.01
    pts, edges = [], []

    def path(p, close):
        b = len(pts)
        pts.extend(V(q) for q in p)
        edges.extend((b + i, b + i + 1) for i in range(len(p) - 1))
        if close:
            edges.append((b + len(p) - 1, b))

    path(outline, True)
    for h in holes:
        path(h, True)
    for r in rows:
        if v0 + 0.01 < r < v1 - 0.01:
            path([(u0, r), (u1, r)], False)
    for c in cols:
        if u0 + 0.01 < c < u1 - 0.01:
            path([(c, v0), (c, v1)], False)
    for l in lines:
        path([tuple(p[:2]) for p in l], False)
    co, _, tri, *_ = delaunay_2d_cdt(pts, edges, [], 0, 2e-5)
    good = []
    for t in tri:
        c = (co[t[0]] + co[t[1]] + co[t[2]]) / 3
        if inside(c, outline) and not any(inside(c, h) for h in holes):
            a = (co[t[1]] - co[t[0]]).cross(co[t[2]] - co[t[0]])
            good.append(tuple(t) if a > 0 else tuple(t[::-1]))
    o = Mesh()
    P, N = {}, {}
    for t in good:
        for i in t:
            if i not in P:
                N[i] = normal_at(surf, *co[i])
                P[i] = surf(*co[i])
    if flip is None:
        s = sum((N[i] for i in N), V((0, 0, 0)))
        flip = want is not None and s.dot(V(want)) < 0
    if flip:
        N = {i: -n for i, n in N.items()}
    if lift:
        P = {i: p + N[i] * lift for i, p in P.items()}
    name = mat if callable(mat) else lambda u, v: mat

    def face(p, n, m):
        b = len(o.v)
        # Drop slivers with no area.
        if area_normal(p).length < 1e-10:
            return
        if area_normal(p).dot(sum(n, V((0, 0, 0)))) < 0:
            p, n = p[::-1], n[::-1]
        o.v.extend(p)
        o.f.append(tuple(range(b, b + len(p))))
        o.n.append(list(n))
        o.m.append(m)

    edge = {}
    for t in good:
        c = (co[t[0]] + co[t[1]] + co[t[2]]) / 3
        face([P[i] for i in t], [N[i] for i in t], name(c.x, c.y))
        for a, b in zip(t, t[1:] + t[:1]):
            edge[a, b] = name(c.x, c.y)
    rim = {a: b for a, b in edge if (b, a) not in edge}
    back = {b: a for a, b in rim.items()}

    def out(a, b):
        e = P[b] - P[a]
        n = N[a] + N[b]
        return (e.cross(n) if not flip else n.cross(e)).normalized()

    for a, b in rim.items():
        if a not in back or b not in rim:
            continue
        mid = (co[a] + co[b]) / 2
        if keep and keep(mid.x, mid.y):
            continue
        h = hem
        if hole_hem and not any(near(co[a], s, t) and near(co[b], s, t) for s, t in zip(outline, outline[1:] + outline[:1])):
            h = hole_hem
        q = []
        for i in (a, b):
            m0, m1 = out(back[i], i), out(i, rim[i])
            raw0 = keep and keep(*((co[back[i]] + co[i]) / 2))
            raw1 = keep and keep(*((co[rim[i]] + co[i]) / 2))
            m = m1 if raw0 else m0 if raw1 else (m0 + m1) / max(0.4, 1 + m0.dot(m1))
            q.append((P[i], N[i], P[i] + m * h[0] - N[i] * h[0], m.normalized(), P[i] + m * h[0] - N[i] * h[1]))
        (p0, n0, r0, m0, d0), (p1, n1, r1, m1, d1) = q
        face([p0, p1, r1, r0], [n0, n1, m1, m0], edge[a, b])
        if h[1] > h[0]:
            face([r0, r1, d1, d0], [m0, m1, m1, m0], edge[a, b])
    return o


def near(p, a, b, e=2e-4):
    a, b = V(a), V(b)
    d = b - a
    t = max(0, min(1, (p - a).dot(d) / max(1e-12, d.dot(d))))
    return (a + d * t - p).length < e


# ---------------------------------------------------------------- lettering and output
def text(body, size, frame, mat, align="CENTER", depth=0.0, res=1, bold=0.0):
    c = bpy.data.curves.new("t", "FONT")
    c.body, c.size, c.align_x, c.align_y, c.resolution_u, c.extrude, c.offset = body, size, align, "CENTER", res, depth, bold
    ob = bpy.data.objects.new("t", c)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v = [p.co.copy() for p in me.vertices]
    f = [tuple(p.vertices) for p in me.polygons]
    ob.to_mesh_clear()
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(c)
    f = [q for q in f if area_normal([v[i] for i in q]).z > -1e-12]  # the back is never seen
    return soft(v, f, mat, 20).moved(frame)


def emit(name, *parts, pivot=None, axis=None, axis_dir=None, **props):
    """Write parts out as one object. A positive turn about axis_dir is always the useful one: opening, pressing,
    steering right, up the scale. Extra keywords become custom properties."""
    o = Mesh().add(*parts)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in o.v], [], o.f)
    names = list(dict.fromkeys(o.m))
    for m in names:
        me.materials.append(MATS[m])
    me.polygons.foreach_set("material_index", [names.index(m) for m in o.m])
    me.polygons.foreach_set("use_smooth", [True] * len(o.f))
    me.normals_split_custom_set([tuple(n) for c in o.n for n in c])
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if pivot is not None:
        ob["pivot"] = tuple(float(c) for c in pivot)
        ob["axis"] = axis or "x"
    if axis_dir is not None:
        ob["axis_dir"] = tuple(float(c) for c in V(axis_dir).normalized())
    for k, val in props.items():
        ob[k] = val
    return ob


def both(o):
    """A part and its mirror image."""
    return Mesh().add(o, o.mirrored())


def bolt(p, d, r=0.008, h=0.006, mat="Steel"):
    """Six-sided bolt head at p facing d."""
    m = V(d).to_track_quat("Z", "Y").to_matrix().to_4x4()
    return lathe([(r, 0), (r, h), (0, h)], T(p) @ m, mat, 6, 30)


def look(p, d, up=(0, 0, 1)):
    """Frame at p with local z along d and local y as near to up as it can be."""
    z = V(d).normalized()
    x = V(up).cross(z).normalized()
    y = z.cross(x)
    m = Matrix((x, y, z)).transposed().to_4x4()
    return T(p) @ m
