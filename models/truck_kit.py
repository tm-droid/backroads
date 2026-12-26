"""What the school bus and the box truck share: colours, sign-writer's block letters, truck wheels, round lamps,
rounded body shells, a one-piece nose with wings, and a driver. Built on the pickup's mesh tools. These two are only
ever other people's traffic, so they are made light from the start and go straight to export.py."""
import math

import bpy

from kit import MATS, mat, tris
from pickup_kit import *  # noqa: F403
from pickup_kit import area_normal
from pickup_kit import emit as put

UP, FWD, BACK = V((0, 0, 1)), V((0, 1, 0)), V((0, -1, 0))


def paints(**own):
    """Every colour used. Names in Look.luau with a shine or a glow stay a mesh of their own, the rest are merged."""
    mat("PaintLower", own["body"], 0.42, coat=0.1)
    if "cab" in own:
        mat("Paint", own["cab"], 0.40, coat=0.1)
    mat("WindowGlass", (40, 47, 50), 0.06, alpha=0.45)
    mat("Mirror", (170, 182, 190), 0.05, metal=1)
    mat("LampHead", (214, 216, 214), 0.08)
    mat("LampTail", (124, 14, 14), 0.12)
    mat("LampBrake", (150, 16, 16), 0.12)
    mat("LampInd", (214, 104, 18), 0.12)
    mat("LampAmber", (206, 104, 22), 0.15)  # small markers, for the game to light at night
    mat("RoofWhite", (226, 226, 220), 0.5)
    mat("BodyInk", (18, 18, 19), 0.5)
    mat("RailBlack", (24, 24, 25), 0.55)
    mat("TrimBlack", (20, 20, 21), 0.5)
    mat("Seal", (13, 13, 14), 0.8)
    mat("Underbody", (30, 28, 27), 0.9)
    mat("Deep", (9, 9, 9), 0.95)
    mat("FrameSteel", (40, 38, 37), 0.8)
    mat("AxleRust", (62, 47, 38), 0.95)
    mat("Tyre", (27, 27, 28), 0.85)
    mat("TyreSide", (43, 42, 41), 0.85)
    mat("Groove", (10, 10, 10), 0.95)
    mat("WheelPaint", (196, 193, 184), 0.55)
    mat("WheelDirt", (124, 114, 100), 0.8)
    mat("Hub", (74, 62, 52), 0.85)
    mat("Nut", (112, 104, 96), 0.7)
    mat("Alu", (176, 178, 178), 0.38, metal=1)
    mat("Steel", (140, 141, 145), 0.38, metal=1)
    mat("Pipe", (92, 74, 60), 0.7, metal=0.6)
    mat("PlateWhite", (232, 232, 224), 0.5)
    mat("PlateGreen", (24, 74, 48), 0.5)
    mat("ReverseLens", (206, 208, 206), 0.2)
    mat("ReflectorRed", (176, 22, 20), 0.3)
    mat("SeatDark", (52, 58, 54), 0.7)
    mat("SeatEdge", (40, 44, 42), 0.7)
    mat("Liner", (150, 154, 146), 0.8)
    mat("FloorDark", (34, 33, 32), 0.9)
    mat("DashDark", (32, 31, 31), 0.7)
    mat("Jacket", (58, 66, 84), 0.9)
    mat("Skin", (178, 134, 110), 0.7)
    mat("Cap", (70, 40, 36), 0.9)


def emit(name, *parts, shade=None, **k):
    """As the pickup's. shade(point, normal) sets how bright each corner is, instead of the exporter working it out."""
    ob = put(name, *parts, **k)
    if shade:
        me = ob.data
        tone = me.color_attributes.new("Shade", "FLOAT_COLOR", "POINT")
        n = [V((0, 0, 0)) for _ in me.vertices]
        for l in me.loops:
            n[l.vertex_index] += me.corner_normals[l.index].vector
        for i, v in enumerate(me.vertices):
            s = max(0.0, min(1.0, shade(v.co, n[i])))
            tone.data[i].color = (s, s, s, 1)
    return ob


def wrap(outdir, name):
    for m in MATS.values():
        m.use_backface_culling = m.name not in ("PaintLower", "Paint")  # as the game draws them
    total = sum(tris(o) for o in bpy.data.objects)
    print(name.upper(), "objects", len(bpy.data.objects), "triangles", total)
    print("HEAVIEST", [(o.name, tris(o)) for o in sorted(bpy.data.objects, key=lambda o: -tris(o))[:16]])
    lo = [min(v.co[i] for o in bpy.data.objects for v in o.data.vertices) for i in range(3)]
    hi = [max(v.co[i] for o in bpy.data.objects for v in o.data.vertices) for i in range(3)]
    print("SIZE", *(f"{a}: {l:.3f} to {h:.3f} = {h - l:.3f} m" for a, l, h in zip("xyz", lo, hi)))
    bpy.ops.wm.save_as_mainfile(filepath=f"{outdir}/{name}.blend")


# ---------------------------------------------------------------- letters
S_, C_ = 0.165, 0.15  # stroke width and cut corner, for a letter 1 high


def strokes(ch, w, cut=C_):
    """Middle lines of a letter's strokes: (closed, points). Boxy with cut corners, as painted by hand from a stencil."""
    l, r, b, t = S_ / 2, w - S_ / 2, S_ / 2, 1 - S_ / 2
    m, x, c = 0.5, w / 2, cut
    c = max(c, 1e-4)
    loop = [(l + c, b), (r - c, b), (r, b + c), (r, t - c), (r - c, t), (l + c, t), (l, t - c), (l, b + c)]
    low, high = [(l, b), (r - c, b), (r, b + c), (r, m - c * 0.8), (r - c * 0.8, m), (l, m)], [(l, m), (r - c * 0.8, m), (r, m + c * 0.8), (r, t - c), (r - c, t), (l, t)]
    cee = [(r, t - 0.24), (r, t - c), (r - c, t), (l + c, t), (l, t - c), (l, b + c), (l + c, b), (r - c, b), (r, b + c)]
    return {
        "O": [(1, loop)], "0": [(1, loop)], "D": [(1, [(l, b), (r - c, b), (r, b + c), (r, t - c), (r - c, t), (l, t)])],
        "B": [(1, low), (0, high + [(l, m)])], "P": [(0, high), (0, [(l, 0), (l, 1)])], "R": [(0, high), (0, [(l, 0), (l, 1)]), (0, [(x, m), (r, m - 0.17), (r, 0)])],
        "C": [(0, cee + [(r, b + 0.24)])], "G": [(0, cee + [(r, m - 0.02), (x, m - 0.02)])],
        "S": [(0, [(r, t - 0.2), (r, t - c), (r - c, t), (l + c, t), (l, t - c), (l, m + c), (l + c, m), (r - c, m), (r, m - c), (r, b + c), (r - c, b), (l + c, b), (l, b + c), (l, b + 0.2)])],
        "U": [(0, [(l, 1), (l, b + c), (l + c, b), (r - c, b), (r, b + c), (r, 1)])], "I": [(0, [(x, 0), (x, 1)])], "1": [(0, [(x, 0), (x, 1)]), (0, [(x, t), (x - 0.2, t - 0.12)])],
        "H": [(0, [(l, 0), (l, 1)]), (0, [(r, 0), (r, 1)]), (0, [(l, m), (r, m)])], "L": [(0, [(l, 1), (l, b), (w, b)])], "T": [(0, [(0, t), (w, t)]), (0, [(x, 0), (x, t)])],
        "E": [(0, [(w, t), (l, t), (l, b), (w, b)]), (0, [(l, m), (r, m)])], "F": [(0, [(w, t), (l, t), (l, 0)]), (0, [(l, m), (r, m)])],
        "A": [(0, [(l, 0), (l, t - c), (l + c, t), (r - c, t), (r, t - c), (r, 0)]), (0, [(l, 0.36), (r, 0.36)])],
        "N": [(0, [(l, 0), (l, 1)]), (0, [(r, 0), (r, 1)]), (0, [(l, 0.98), (r, 0.02)])], "M": [(0, [(l, 0), (l, 1)]), (0, [(r, 0), (r, 1)]), (0, [(l, 0.96), (x, 0.34), (r, 0.96)])],
        "Y": [(0, [(l, 1), (l, 0.62), (x, 0.42), (r, 0.62), (r, 1)]), (0, [(x, 0), (x, 0.42)])], "K": [(0, [(l, 0), (l, 1)]), (0, [(r, 1), (l, 0.42)]), (0, [(x, 0.6), (r, 0)])],
        "-": [(0, [(0.04, m), (w - 0.04, m)])], ".": [(0, [(0, b), (S_, b)])],
        "2": [(0, [(l, t - 0.2), (l, t - c), (l + c, t), (r - c, t), (r, t - c), (r, m + 0.05), (l, b + 0.12), (l, b), (w, b)])], "3": [(0, [(l, t), (r - c, t), (r, t - c), (r, m + c), (r - c, m), (r, m - c), (r, b + c), (r - c, b), (l, b)])],
        "4": [(0, [(r - 0.08, 0), (r - 0.08, t), (l, 0.32), (w, 0.32)])], "5": [(0, [(r, t), (l, t), (l, m + 0.04), (r - c, m + 0.04), (r, m - c), (r, b + c), (r - c, b), (l, b)])],
        "6": [(0, [(r, t), (l + c, t), (l, t - c), (l, b + c), (l + c, b), (r - c, b), (r, b + c), (r, m - c), (r - c, m), (l, m)])], "7": [(0, [(0, t), (r, t), (x - 0.04, 0)])],
        "8": [(1, loop), (0, [(l, m), (r, m)])], "9": [(0, [(l, b), (r - c, b), (r, b + c), (r, t - c), (r - c, t), (l + c, t), (l, t - c), (l, m + c), (l + c, m), (r, m)])],
    }[ch]


WIDE = {"I": 0.24, "1": 0.36, ".": 0.20, "-": 0.42, "M": 0.74, "E": 0.50, "F": 0.50, "L": 0.48, " ": 0.40}


def letters(body, high, frame, mat_, width=0.58, gap=0.16, align=0.0, stretch=1.0, cut=C_):
    """Flat painted letters. align: 0 centred, -1 starts at the frame, 1 ends there. stretch widens them.
    cut=0 gives square corners, for print too small to tell."""
    o, pen = Mesh(), 0.0
    for ch in body:
        w = WIDE.get(ch, width)
        if ch != " ":
            for closed, p in strokes(ch, w, cut):
                p = [V((*q, 0)) for i, q in enumerate(p) if not i or (V(q) - V(p[i - 1])).length > 0.01]
                n = len(p)
                rows = []
                for i in range(n):
                    a = p[i] - p[i - 1] if closed or i else p[1] - p[0]
                    b = p[(i + 1) % n] - p[i] if closed or i < n - 1 else a
                    a, b = a.normalized(), b.normalized()
                    s = V((-a.y - b.y, a.x + b.x, 0)) / max(0.5, 1 + a.dot(b)) * S_ / 2
                    rows.append((p[i] + s, p[i] - s))
                for i in range(n if closed else n - 1):
                    q = [rows[i][0], rows[i][1], rows[(i + 1) % n][1], rows[(i + 1) % n][0]]
                    k = len(o.v)
                    o.v += [V(((v.x + pen) * stretch, v.y, 0)) for v in q]
                    o.f.append((k, k + 1, k + 2, k + 3))
                    o.m.append(mat_)
                    o.n.append([UP.copy()] * 4)
        pen += w + gap
    long = (pen - gap) * stretch
    f = frame @ Matrix.Scale(high, 4) @ T((-(1 + align) / 2 * long, -0.5, 0))
    return o.moved(f)


# ---------------------------------------------------------------- shells
def skin(P, N, mat_):
    """Rows of points with a true normal at each. mat_ may be mat_(row, column)."""
    o = Mesh()
    for j in range(len(P) - 1):
        for i in range(len(P[0]) - 1):
            ids = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            p, n = [V(P[a][b]) for a, b in ids], [V(N[a][b]) for a, b in ids]
            a = area_normal(p)
            if a.length < 1e-10:
                continue
            if a.dot(sum(n, V((0, 0, 0)))) < 0:
                p, n = p[::-1], n[::-1]
            k = len(o.v)
            o.v += p
            o.f.append((k, k + 1, k + 2, k + 3))
            o.n.append(n)
            o.m.append(mat_(j, i) if callable(mat_) else mat_)
    return o


def across(line, i, sharp=None):
    """Outward direction of a left-to-right outline of (x, z) points."""
    a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
    d = V((b[0] - a[0], 0, b[1] - a[1])).normalized()
    return V((-d.z, 0, d.x))


def corner(line, norms, face, r, way, mat_, seg=3):
    """Rounded edge between a body's sides and roof (an outline of (x, z)) and its front (way 1) or back (way -1).
    face(x, z) is where that end stands. Gives the mesh, the first row and the outline left for the flat end."""
    P, N = [], []
    for k in range(seg + 1):
        a = math.pi / 2 * k / seg
        row, nor = [], []
        for (x, z), n in zip(line, norms):
            d = r * (1 - math.cos(a))
            x, z = x - n.x * d, z - n.z * d
            e = 0.004
            f = V((-(face(x + e, z) - face(x - e, z)) / (2 * e), 1, -(face(x, z + e) - face(x, z - e)) / (2 * e))).normalized() * way
            row.append((x, face(x, z) - way * r * (1 - math.sin(a)), z))
            nor.append((n * math.cos(a) + f * math.sin(a)).normalized())
        P.append(row)
        N.append(nor)
    return skin(P, N, mat_), P[0], [(x, z) for x, _, z in P[-1]]


def rect(cx, cz, w, h, r=0.0, seg=2):
    q = rrect(w, h, r, seg) if r else [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    return [(cx + a, cz + b) for a, b in q]


def on_side(s, y, z, x):
    """Frame on a body side, z outwards, letters upright: s -1 left, 1 right."""
    return look((s * x, y, z), (s, 0, 0))


def face_of(points, frame, mat_):
    """One flat face in a frame's x and y."""
    v = [frame @ V((a, b, 0)) for a, b in points]
    n = (frame.to_3x3() @ UP).normalized()
    o = Mesh()
    o.v, o.f, o.m, o.n = v, [tuple(range(len(v)))], [mat_], [[n.copy() for _ in v]]
    if area_normal(v).dot(n) < 0:
        o.v = v[::-1]
    return o


def outline_of(w, h, frame, mat_, t=0.006):
    """Thin lines round an oblong: a flap's shut line."""
    return [quad(a, b, frame @ T((x, y, 0.0025)), mat_) for a, b, x, y in ((w, t, 0, h / 2), (w, t, 0, -h / 2), (t, h, -w / 2, 0), (t, h, w / 2, 0))]


def quad(w, h, frame, mat_):
    return face_of(rect(0, 0, w, h), frame, mat_)


def rivets(points, d, mat_, r=0.0095, h=0.005, n=3):
    """Small domes of n faces each."""
    m = V(d).to_track_quat("Z", "Y").to_matrix().to_4x4()
    o = Mesh()
    ring_ = [V((math.cos(t) * r, math.sin(t) * r, 0)) for t in (0.5 + math.tau * i / n for i in range(n))]
    for p in points:
        k, f = len(o.v), T(p) @ m
        o.v += [f @ q for q in ring_] + [f @ V((0, 0, h))]
        for i in range(n):
            j = (i + 1) % n
            o.f.append((k + i, k + j, k + n))
            o.n.append([(m.to_3x3() @ (ring_[q] / r * 0.6 + V((0, 0, 0.8)))).normalized() for q in (i, j)] + [m.to_3x3() @ UP])
            o.m.append(mat_)
    return o


def between(a, b, n):
    a, b = V(a), V(b)
    return [a.lerp(b, (i + 0.5) / n) for i in range(n)]


def ribbed_strip(path, normals, high, out, mat_, ribs=3, caps=False):
    """Pressed black rail with ribs along it."""
    p = [(-high / 2, 0.0)]
    for i in range(ribs):
        c = -high / 2 + high * (i + 0.5) / ribs
        k = high / ribs
        p += [(c - k * 0.32, out), (c + k * 0.32, out)]
        if i < ribs - 1:
            p.append((c + k * 0.5, out * 0.35))
    p.append((high / 2, 0.0))
    return strip([V(q) for q in path], [V(n) for n in normals], p, mat_, caps=caps, angle=30)


def lamp(frame, r, mat_, sides=12, high=0.028, bezel="TrimBlack", rim=0.012):
    """Round lens standing in a dark ring. Gives the ring and the lens apart."""
    ring_ = lathe([(r + rim, 0), (r * 0.98, 0.014)], frame, bezel, sides, 40)
    return ring_, lathe([(r, 0.008), (r * 0.74, high * 0.80), (0, high)], frame, mat_, sides, 70)


def dish(f, r, deep=0.034, sides=10):
    """Round convex mirror with its shell, facing local z."""
    return [lathe([(0, -deep), (r * 0.85, -deep * 0.55), (r, 0.002)], f, "TrimBlack", sides, 60), lathe([(r, 0.002), (r * 0.55, r * 0.17), (0, r * 0.24)], f, "Mirror", sides, 80)]


def marker(f, w, h, high, mat_):
    """Small oblong lamp with sloping sides."""
    a, b = rect(0, 0, w, h), rect(0, 0, w * 0.78, h * 0.62)
    v = [V((*p, 0)) for p in a] + [V((*p, high)) for p in b]
    q = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4, 5, 6, 7)]
    return facing(soft(v, q, mat_, 30), lambda p: V((p.x, p.y, 0.02))).moved(f)


def head_lens(frame, w, h, round_=False):
    """Sealed beam: a fluted lens a little in front of its bright bowl, darker towards the bulb by its shading."""
    if round_:
        return lathe([(w / 2, 0), (w * 0.44, 0.014), (w * 0.27, 0.023), (w * 0.12, 0.027), (0, 0.027)], frame, "LampHead", 14, 50)
    k = [(1.0, 0.0), (0.94, 0.010), (0.55, 0.016), (0.2, 0.018)]
    loops = [[(a * s, b * s, z) for a, b in rrect(w, h, 0.012, 1)] for s, z in k]
    n = len(loops[0])
    v = [V(p) for l in loops for p in l]
    f = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(loops) - 1) for i in range(n)]
    f.append(tuple(range(len(v) - n, len(v))))
    return facing(soft(v, f, "LampHead", 60), lambda p: UP).moved(frame)


def beam_shade(centres, r):
    """Bright rim, darker bowl, bright bulb."""
    def f(p, n):
        d = min((p - V(c)).length for c in centres) / r
        return 0.90 if d < 0.36 else 0.55 if d < 0.70 else 0.78 if d < 0.95 else 0.95

    return f


# ---------------------------------------------------------------- nose
class Nose:
    """One-piece tilting bonnet and wings. Widths and heights are given at the back and at the front."""

    def __init__(self, back, front, axle, hub, arch, wing, bonnet, crown, flank, low, r=0.055, bow=0.05, lean=0.0, wing_r=(0.16, 0.13), taper=0.75):
        self.back, self.front, self.axle, self.hub, self.arch = back, front, axle, hub, arch
        self.wing, self.bonnet, self.crown, self.flank, self.low = wing, bonnet, crown, flank, low
        self.r, self.bow, self.lean, self.wing_r, self.taper = r, bow, lean, wing_r, taper

    def at(self, pair, y, k=1.0):
        t = max(0.0, min(1.0, (y - self.back) / (self.front - self.back)))
        return pair[0] + (pair[1] - pair[0]) * t**k

    def x(self, y):  # the wing's flank, drawn in towards the front
        t = max(0.0, (y - (self.back + (self.front - self.back) * self.taper * 0.6)) / (self.front - self.back))
        return self.wing[0] + (self.wing[1] - self.wing[0]) * min(1, t / (1 - self.taper * 0.6)) ** 2

    def half(self, y):
        """Right-hand outline from the top of the flank to the centre line."""
        w, b, h, z = self.x(y), self.at(self.bonnet, y), self.at(self.crown, y, 1.6), self.at(self.flank, y) if isinstance(self.flank, tuple) else self.flank
        rx, rz = self.wing_r
        rz = min(rz, h - z - 0.06)
        p = [(w - rx * (1 - math.cos(a)), z + rz * math.sin(a)) for a in (0, 0.4, 0.85, 1.25)]
        v = z + rz
        mid = (w - rx + b) / 2
        p += [(mid + 0.01, v + 0.004), (b + 0.022, v + 0.012)]
        side = h - v
        p += [(b + 0.002, v + side * 0.22), (b - 0.022, v + side * 0.72), (b - 0.048, v + side * 0.93), (b - 0.10, h - 0.002), (b * 0.45, h + 0.018), (0.0, h + 0.024)]
        return p

    def line(self, y):
        h = self.half(y)
        return [(-a, b) for a, b in h] + [(a, b) for a, b in reversed(h[:-1])]

    def face(self, x, z):
        return self.front - self.bow * (x / self.wing[1]) ** 2 - self.lean * max(0.0, z - 1.0)

    def build(self, mat_, rows=()):
        """Skin of top, flanks with their arches, and the rounded front edge. Returns it and the front's outline."""
        o = []
        yr = self.front - self.r - self.bow
        ys = [self.back + (yr - 0.10 - self.back) * i / 3 for i in range(4)]
        P, N = [], []
        ghost = lambda y: [(-self.x(y), self.half(y)[0][1] - 0.1)] + self.line(y) + [(self.x(y), self.half(y)[0][1] - 0.1)]  # noqa: E731
        for y in ys:
            l, a, b = ghost(y), ghost(y - 0.05), ghost(y + 0.05)
            row, nor = [], []
            for i in range(1, len(l) - 1):
                u = V((l[i + 1][0] - l[i - 1][0], 0, l[i + 1][1] - l[i - 1][1]))
                w = V((b[i][0] - a[i][0], 0.1, b[i][1] - a[i][1]))
                n = u.cross(w).normalized()
                row.append((l[i][0], y, l[i][1]))
                nor.append(n if n.z > 0 or n.x * l[i][0] > 0 else -n)
            P.append(row)
            N.append(nor)
        # The front edge, with the wing sides carried on below it
        l = self.line(yr)
        zs = [self.low, 0.95] if self.low < 0.9 else [self.low]
        zs = [z for z in zs if z < l[0][1] - 0.05]
        whole = [(l[0][0], z) for z in zs] + l + [(l[-1][0], z) for z in reversed(zs)]
        g = [across(whole, i) for i in range(len(whole))]
        for i in range(len(zs) + 1):
            g[i], g[-1 - i] = V((-1, 0, 0)), V((1, 0, 0))
        edge, first, rest = corner(whole, g, self.face, self.r, 1, mat_, 2)
        o.append(edge)
        k = len(zs)
        P.append(first[k : len(first) - k])
        N.append(g[k : len(g) - k])
        o.append(skin(P, N, mat_))
        # Flanks
        top = l[0][1]
        q = [(self.back, self.low - 0.02)]
        a0 = math.asin((self.low - 0.02 - self.hub) / self.arch)
        n = 12
        arc = [(self.axle - self.arch * math.cos(a0 + (math.pi - 2 * a0) * i / n), self.hub + self.arch * math.sin(a0 + (math.pi - 2 * a0) * i / n)) for i in range(n + 1)]
        ye = lambda z: self.face(self.wing[1], z) - self.r  # noqa: E731
        q += arc + [(ye(self.low), self.low - 0.02)] + [(ye(z), z) for z in zs[1:]] + [(ye(top), top), (yr - 0.10, self.half(yr - 0.10)[0][1]), (self.back, self.half(self.back)[0][1])]
        q = [p for i, p in enumerate(q) if i == 0 or (V(p) - V(q[i - 1])).length > 1e-4]
        f = panel(lambda y, z: V((self.x(y), y, z)), q, mat_, rows=[0.95, *rows], cols=ys[1:], want=(1, 0, 0), hem=(0, 0))
        lip = strip([V((self.x(y) , y, z)) for y, z in arc], [V((1, 0, 0))] * len(arc), [(-0.026, 0.0), (0.002, 0.014), (0.006, -0.03)], mat_, angle=40)
        o += [f, f.mirrored(), lip, lip.mirrored()]
        self.arc = arc
        return o, rest

    def well(self):
        """Dark liners over the front wheels and the dark mass between them."""
        o = []
        xi = 0.56
        a = [(y, z) for y, z in self.arc]
        a = [(a[0][0], 0.46)] + a + [(a[-1][0], 0.46)]
        o.append(sheet([[(xi, y, z) for y, z in a], [(self.x(y) - 0.012, y, z) for y, z in a]], "Deep", lambda p: V((0, self.axle - p.y, self.hub - p.z)), 60))
        o.append(face_of(a, Matrix(((0, 0, 1, xi), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), "Deep"))
        o += [q.mirrored() for q in o]
        return o


# ---------------------------------------------------------------- wheels
def tyre(r, w, rim, sides=24, twin=""):
    """Outer side towards local +z. The grooves are painted, not cut. A twin leaves out the side its partner hides."""
    h, b, x, top = w / 2, w / 2 - 0.036, w / 2 - 0.046, r + 0.0005
    out = [(rim, b), (rim + 0.018, b + 0.022), (rim + (r - rim) * 0.55, h), (r - 0.022, h - 0.014)]
    if twin == "inner":
        prof = [(r - 0.03, h - 0.008), (r, x), (top, x * 0.16), (top, -x * 0.16), (r, -x), (rim + 0.01, -h + 0.02)]
        return lathe(prof, Matrix(), ["Tyre", "Tyre", "Groove", "Tyre", "Tyre"], sides, 40)
    if twin:  # in the shade of the arch: one step less
        out = [(rim, b + 0.008), *out[2:]]
    prof = [*out, (r, x), (top, x * 0.47), (top, x * 0.32), (top, -x * 0.32), (top, -x * 0.47), (r, -x)]
    mats = ["TyreSide"] * (len(out) - 1) + ["Tyre"] * 2 + ["Groove", "Tyre", "Groove", "Tyre"]
    prof.append((r - 0.035, -h + 0.006) if twin else (rim + 0.03, -h + 0.012))
    return lathe(prof, Matrix(), mats + ["Tyre"], sides, 40)


def disc_wheel(rim, lip, deep, studs=10, holes=10, sides=18, nut=((0.0165, 0), (0.0120, 0.026), (0, 0.030))):
    """Steel disc wheel. lip: how far out the edge stands, deep: where the bolted face stands. Outside is +z."""
    face, bend, edge = rim * 0.62, rim * 0.86, min(lip, deep) - 0.040
    o = [lathe([(rim + 0.004, lip - 0.004), (rim - 0.006, lip + 0.005), (rim - 0.018, lip - 0.022), (bend, edge), (face, deep), (rim * 0.30, deep)], Matrix(), ["WheelPaint", "WheelPaint", "WheelDirt", "WheelPaint", "WheelPaint"], sides, 28)]
    slope = V((bend - face, 0, edge - deep)).normalized()  # hand holes lie on the slope
    out = V((-slope.z, 0, slope.x))
    mid = V(((bend + face) / 2, 0, (edge + deep) / 2)) * 1.0
    m = Matrix((V((0, 1, 0)), slope, out)).transposed().to_4x4()
    long = (V((bend, 0, edge)) - V((face, 0, deep))).length * 0.34
    for i in range(holes):
        a = [(math.cos(t) * 0.031 * rim / 0.286, math.sin(t) * long) for t in (math.pi / 3 * k for k in range(6))]
        o.append(face_of(a, R(360 / holes * i, "Z") @ T(mid * 0.985 + out * 0.006) @ m, "Deep"))
    for i in range(studs):
        o.append(lathe(list(nut), R(360 / studs * (i + 0.5), "Z") @ T((rim * 0.48, 0, deep)), "Nut", 4, 30))
    return o


def front_wheel(r, w, rim, studs=10, holes=10):
    lip, deep = w / 2 - 0.034, w / 2 - 0.046
    o = [tyre(r, w, rim)] + disc_wheel(rim, lip, deep, studs, holes)
    o.append(lathe([(rim * 0.32, deep), (rim * 0.30, deep + 0.034), (rim * 0.225, deep + 0.042), (rim * 0.205, deep + 0.086), (0, deep + 0.092)], Matrix(), ["Hub"] * 2 + ["Nut"] * 2, 10, 35))
    o.append(lathe([(0, -0.06), (rim + 0.03, -w / 2 + 0.014)], Matrix(), "Deep", 10).flipped())
    return Mesh().add(o)


def rear_wheel(r, w, rim, gap, studs=10, holes=10):
    """Both twins: the outer one's middle is at 0, the inner one's at -gap."""
    lip, deep = w / 2 - 0.034, -0.030
    o = [tyre(r, w, rim, twin="outer"), tyre(r, w, rim, twin="inner").moved(T((0, 0, -gap)))] + disc_wheel(rim, lip, deep, studs, holes, nut=((0.0165, 0), (0, 0.034)))
    o.append(lathe([(rim * 0.34, deep), (rim * 0.33, w / 2 - 0.066), (rim * 0.26, w / 2 - 0.056), (rim * 0.24, w / 2 - 0.040), (0, w / 2 - 0.036)], Matrix(), ["Hub"] * 2 + ["Nut"] * 2, 10, 35))
    o.append(lathe([(r * 0.86, -w / 2 + 0.03), (r * 0.86, w / 2 - gap - 0.03)], Matrix(), "Deep", 14))  # nothing shows between the twins
    o.append(lathe([(0.09, -gap - w / 2 + 0.03), (rim, -gap - w / 2 + 0.04)], Matrix(), "Deep", 10).flipped())
    return Mesh().add(o)


def put_wheels(r, w, rim, gap, front, back, front_x, rear_x, **k):
    for tag, y, x, wheel in (("F", front, front_x, front_wheel(r, w, rim, **k)), ("R", back, rear_x, rear_wheel(r, w, rim, gap, **k))):
        for s, side in ((-1, "L"), (1, "R")):
            m = R(-90, "Y") if s < 0 else R(90, "Y")
            q = wheel.moved(T((s * x, y, r)) @ R(11 if s < 0 else 29, "X") @ m)
            c = V((s * x, y, r))

            def tone(p, n, c=c, s=s):  # the dish of a rear wheel is shaded, the tyre's shoulder is not
                rr = V((0, p.y - c.y, p.z - c.z)).length
                deep_ = (p.x - c.x) * s
                return 1.0 if rr > rim * 0.97 else max(0.45, min(1.0, 0.62 + 3.6 * deep_)) if tag == "R" else 0.92

            emit(f"Wheel_{tag}{side}", q, pivot=(s * x, y, r), axis="x", axis_dir=(-1, 0, 0), shade=tone)


# ---------------------------------------------------------------- odds and ends
def county_plate(f, number, foot=""):
    """The same county plate as our other vehicles, in the lighter letters."""
    w, h = 0.305, 0.153
    o = [box((w, h, 0.004), f, "PlateWhite", 0, "-z")]
    o.append(quad(w - 0.012, 0.026, f @ T((0, 0.056, 0.0040)), "PlateGreen"))
    if foot:
        o.append(letters("CORBIN COUNTY", 0.015, f @ T((0, 0.056, 0.0060)), "PlateWhite", stretch=1.25, cut=0))
    o.append(letters(f"BR {number}", 0.074, f @ T((0, -0.012, 0.0046)), "PlateGreen", stretch=0.78))
    return o


def driver(seat, wheel, lean=0.0):
    """Somebody at the wheel, for behind dark glass. seat: where they sit, wheel: middle of the steering wheel."""
    p = V(seat)
    o = []
    ring_ = lambda y, z, a, b, n=6: [p + V((math.cos(t) * a, y + math.sin(t) * b, z)) for t in (2 * math.pi * i / n for i in range(n))]  # noqa: E731
    o.append(loft([ring_(0.01, 0.0, 0.20, 0.15), ring_(-0.03, 0.42, 0.23, 0.13), ring_(-0.03, 0.53, 0.17, 0.10), ring_(-0.02, 0.58, 0.065, 0.065)], "Jacket", caps=False, angle=70))
    o.append(loft([ring_(-0.010, 0.56, 0.055, 0.06, 8), ring_(0.0, 0.625, 0.060, 0.075, 8), ring_(0.012, 0.69, 0.078, 0.098, 8), ring_(0.012, 0.76, 0.080, 0.104, 8)], "Skin", caps=False, angle=80))
    o.append(loft([ring_(0.010, 0.745, 0.086, 0.110, 8), ring_(0.008, 0.80, 0.084, 0.106, 8), ring_(0.004, 0.84, 0.050, 0.066, 8)], "Cap", angle=70))
    o.append(box((0.13, 0.10, 0.010), T(p + V((0, 0.145, 0.752))) @ R(-8, "X"), "Cap", 0))
    w = V(wheel)
    for s in (-1, 1):
        hand = w + V((s * 0.17, -0.02, 0.05))
        o.append(tube([p + V((s * 0.215, -0.02, 0.47)), p + V((s * 0.28, 0.12, 0.24)), hand - V((0, 0.05, 0.0))], [0.062, 0.050, 0.034], "Jacket", 5, caps=False, smooth=False))
        o.append(box((0.055, 0.075, 0.065), T(hand), "Skin", 0))
    return o


def steering_wheel(c, r, tilt):
    f = T(c) @ R(tilt, "X")
    ring_ = [f @ V((math.cos(a) * r, math.sin(a) * r, 0)) for a in (2 * math.pi * i / 12 for i in range(13))]
    o = [tube(ring_, 0.014, "Seal", 3, caps=False)]
    o.append(box((r * 1.9, 0.035, 0.014), f, "Seal", 0))
    o.append(tube([f @ V((0, 0, 0.02)), f @ V((0, 0, -0.45))], 0.030, "Seal", 4, caps=False, smooth=False))
    return o


def wiper(a, b, d, blade):
    """Arm from a to b with a blade along the vector blade, on glass facing d."""
    a, b, d, blade = V(a), V(b), V(d).normalized(), V(blade)
    return [tube([a, a + d * 0.030, b + d * 0.022], 0.0075, "TrimBlack", 3, smooth=False), tube([b - blade / 2 + d * 0.010, b + blade / 2 + d * 0.010], 0.0085, "Seal", 3, caps=False, smooth=False), lathe([(0.020, -0.01), (0, 0.028)], look(a, d), "TrimBlack", 6)]


def hatch(x, y, z, w, d, mat_="RoofWhite"):
    return [box((w, d, 0.075), T((x, y, z + 0.022)), mat_, 0.022, "-z"), box((w + 0.05, d + 0.05, 0.03), T((x, y, z - 0.004)), "Alu", 0, "-z")]
