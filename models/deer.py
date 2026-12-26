"""White-tailed deer in their October coats, modelled from measurements: a doe and an eight-point buck.
blender -b --factory-startup --python-exit-code 3 -P models/deer.py -- <out folder> [Doe|Buck]
Writes for each: <name>_walk.blend (one part to each limb, hinged, as in people.py) and <name>_t.rgba, 512 x 512.

The animal is one smooth shape, a field that is negative inside: tubes along the bones with muscles melted in. Each limb
is a net of rings thrown from its own bone onto that shape, so the net follows its neighbour's skin a little way and then
dives under it. The shading comes from the shape and not from the net, and the coat is painted by place on the animal, so
neither shows where one limb ends and the next begins. Left and right share one half of the picture."""
import math
import os
import sys

import bpy
import numpy as np

SIDE = 512
PI = math.pi


# ---------------------------------------------------------------- shapes
def spline(rows, n):
    """A smooth curve through the rows, evenly spaced along the bone."""
    r = np.array(rows, float)
    p = np.vstack([2 * r[0] - r[1], r, 2 * r[-1] - r[-2]])
    t = np.linspace(0, len(r) - 1, 400)
    i = np.minimum(t.astype(int), len(r) - 2)
    f = (t - i)[:, None]
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    out = 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f**2 + (3 * b - a - 3 * c + d) * f**3)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(out[:, :2], axis=0).T))]
    u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, out[:, k]) for k in range(out.shape[1])], 1)


class Tube:
    """Rows of (y, z, x, front, back, half width) along a bone. 'Front' is the side on the left of someone walking along
    the bone's picture: the back line of the body, the nape, the front of a leg. ends: how far the round ends reach.
    e: 2 is an ellipse, more is squarer. tap: narrower towards the front side."""

    def __init__(self, rows, ends=(None, None), e=2.0, tap=0.0, n=56):
        self.r = spline(rows, n)
        self.e, self.tap = e, tap
        self.len = np.hypot(*np.diff(self.r[:, :2], axis=0).T).sum()
        t = np.gradient(self.r[:, :2], axis=0)
        self.t = t / np.linalg.norm(t, axis=1)[:, None]
        self.ends = [x or float(min(self.r[i, 3:6])) for x, i in zip(ends, (0, -1))]

    def at(self, u):
        """Middle, direction and front of the bone at a share u of its length."""
        k = np.linspace(0, 1, len(self.r))
        row = np.array([np.interp(u, k, self.r[:, i]) for i in range(6)])
        t = np.array([np.interp(u, k, self.t[:, i]) for i in range(2)])
        t /= np.linalg.norm(t)
        return np.array([row[2], row[0], row[1]]), np.array([0, *t]), np.array([0, -t[1], t[0]]), row

    def __call__(self, p):
        q = p[:, 1:]
        a, ab = self.r[:-1, :2], np.diff(self.r[:, :2], axis=0)
        f = ((q[:, None] - a[None]) * ab[None]).sum(2) / (ab**2).sum(1)[None]
        c = np.clip(f, 0, 1)
        gap = q[:, None] - (a[None] + ab[None] * c[..., None])
        i = (gap**2).sum(2).argmin(1)
        m = np.arange(len(q))
        c, g = c[m, i][:, None], gap[m, i]
        row = self.r[i] * (1 - c) + self.r[i + 1] * c
        t = self.t[i] * (1 - c) + self.t[i + 1] * c
        t /= np.linalg.norm(t, axis=1)[:, None]
        up = g[:, 1] * t[:, 0] - g[:, 0] * t[:, 1]
        along = (g * t).sum(1)
        x = p[:, 0] - row[:, 2]
        v = up / np.where(up > 0, row[:, 3], row[:, 4])
        wide = row[:, 5] * (1 - self.tap * np.clip(v, -1, 1))
        end = np.where(along < 0, self.ends[0], self.ends[1])
        k = (np.abs(x / wide) ** self.e + np.abs(v) ** self.e + np.abs(along / end) ** self.e) ** (1 / self.e)
        far = np.sqrt(x**2 + up**2 + along**2)
        return np.where(k > 1e-4, far * (1 - 1 / np.maximum(k, 1e-4)), -np.minimum(wide, row[:, 4]))


def ball(c, r, tilt=0.0):
    """An egg: centre, half sizes, leaning by tilt degrees about x."""
    c, r, a = np.array(c, float), np.array(r, float), math.radians(tilt)

    def f(p):
        d = p - c
        y, z = d[:, 1] * math.cos(a) + d[:, 2] * math.sin(a), d[:, 2] * math.cos(a) - d[:, 1] * math.sin(a)
        q = np.stack([d[:, 0], y, z], 1)
        k = np.linalg.norm(q / r, axis=1)
        return np.linalg.norm(q, axis=1) * (1 - 1 / np.maximum(k, 1e-3))

    return f


def melt(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k / 4


def dent(a, b, k):
    """Take b out of a, softly."""
    return -melt(-a, b, k)


def slope(f, p, h=0.0015):
    g = np.stack([f(p + d) - f(p - d) for d in np.eye(3) * h], 1)
    return g / np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- the two animals
class Deer:
    def __init__(self, name):
        self.name, buck = name, name == "Buck"
        self.buck = buck
        s = self.s = 1.13 if buck else 1.0  # 1.00 m against 0.885 m at the shoulder
        fat = np.array([1, 1, 1, 1.22, 1.30, 1.32]) if buck else np.ones(6)  # a buck's neck swells for the rut
        low = 0.012 if buck else 0

        def tube(rows, ends=(None, None), scale=None, **k):
            r = np.array(rows, float) * s
            return Tube(r if scale is None else r * scale, [x and x * s for x in ends], **k)

        def egg(c, r, tilt=0):
            return ball(np.array(c) * s, np.array(r) * s, tilt)

        # Trunk, from the rump to the breast: heights of back and belly, then half width
        trunk = [(-0.350, 0.858, 0.660, 0.086), (-0.28, 0.879, 0.605, 0.103), (-0.16, 0.873, 0.565, 0.112), (-0.02, 0.862, 0.522 - low, 0.127), (0.09, 0.865, 0.493 - low, 0.130), (0.19, 0.880, 0.480 - low, 0.117), (0.275, 0.862, 0.522 - low, 0.096)]
        trunk = Tube([[s * y, s * 0.68, 0, s * (t - 0.68), s * (0.68 - b), s * w] for y, t, b, w in trunk], (0.122 * s, 0.132 * s), e=2.15, tap=0.14)
        breast = egg((0, 0.318, 0.610), (0.050, 0.078, 0.090), 32)
        self.trunk = lambda p: melt(trunk(p), breast(p), 0.11 * s)
        self.spine = trunk
        neck = np.array([(0.245, 0.705, 0, 0.135, 0.165, 0.082), (0.325, 0.795, 0, 0.100, 0.130, 0.067), (0.395, 0.895, 0, 0.073, 0.090, 0.052), (0.447, 1.000, 0, 0.060, 0.067, 0.045), (0.483, 1.080, 0, 0.056, 0.056, 0.0435), (0.500, 1.118, 0, 0.053, 0.052, 0.042)])
        fade = np.array([0.35, 0.8, 1, 0.9, 0.55, 0.3])[:, None]
        self.neck = tube(neck * (1 + (fat - 1) * fade), (0.10, None))

        # Where the neck meets the trunk both wear the same skin. The trunk keeps a round stub under it, and the neck ends
        # behind in a round of the same middle, so that it can swing down to graze without lifting off the withers
        def collar(p, ahead, behind):
            """How far out of that round a place is: wider on the breast than at the nape, and open towards the head for the
            neck's own skin, towards the back for the trunk's."""
            dy, dz = p[:, 1] - 0.262 * s, p[:, 2] - 0.715 * s
            far = np.maximum(np.hypot(dy, dz), 1e-6)
            to_head, to_nape = (dy * 0.60 + dz * 0.80) / far, (dz * 0.60 - dy * 0.80) / far
            edge = to_head - 0.15 - 0.45 * smooth(-0.2, 0.5, to_nape)
            return far - s * (0.175 + 0.045 * smooth(0.1, -0.7, to_nape) * smooth(0.6, 0.25, to_head) + ahead * np.maximum(edge, 0) + behind * np.maximum(-edge, 0)), to_head

        self.nape = lambda p: melt(self.trunk(p), self.neck(p), 0.10 * s)
        self.withers = lambda p: np.minimum(self.trunk(p), np.maximum(self.nape(p), collar(p, 0, 0.7)[0] - 0.004 * s))

        def neck_reach(p):
            out, to_head = collar(p, 0.8, 0)
            return np.maximum(self.neck(p) - s * (-0.022 + 0.122 * smooth(-0.25, 0.30, to_head)), out)  # slim where it is buried

        self.neck_reach = neck_reach
        self.hip_reach = lambda p: np.where(p[:, 2] > 0.715 * s, np.hypot(p[:, 1] + 0.320 * s, p[:, 2] - 0.715 * s) - 0.148 * s, -1)

        # Head: along the skull from the back of it (s = 0) to the nose, and up from that line
        h = self.h = 1.09 if buck else 1.0
        pitch = math.radians(-27)
        self.o = np.array([0, 0.487, 1.118]) * s
        self.hy = np.array([0, math.cos(pitch), math.sin(pitch)])
        self.hz = np.array([0, -math.sin(pitch), math.cos(pitch)])

        def skull(x, a, u):
            return self.o + h * (np.array([x, 0, 0]) + a * self.hy + u * self.hz)

        self.skull = skull
        head = [(0.012, 0.036, 0.050, 0.045), (0.038, 0.053, 0.063, 0.055), (0.068, 0.062, 0.070, 0.060), (0.095, 0.060, 0.070, 0.0605), (0.125, 0.053, 0.063, 0.057), (0.155, 0.045, 0.053, 0.049), (0.185, 0.0385, 0.045, 0.0415), (0.215, 0.034, 0.039, 0.037), (0.245, 0.0315, 0.038, 0.0355), (0.270, 0.0290, 0.036, 0.0345), (0.287, 0.0250, 0.030, 0.0310)]
        self.bone = Tube([[*skull(0, a, 0)[1:], 0, u * h, d * h, w * h] for a, u, d, w in head], (0.036 * h, 0.018 * h), e=2.3, tap=0.10)
        deg = math.degrees(pitch)
        nose = ball(skull(0, 0.285, 0.007), np.array([0.0240, 0.019, 0.019]) * h, deg)
        chin = ball(skull(0, 0.262, -0.024), np.array([0.021, 0.024, 0.014]) * h, deg)
        cheek = ball(skull(0.030, 0.075, -0.030), np.array([0.030, 0.050, 0.038]) * h, deg)
        brow = ball(skull(0.044, 0.112, 0.034), np.array([0.018, 0.030, 0.012]) * h, deg - 10)
        socket = ball(skull(0.074, 0.128, 0.014), np.array([0.016, 0.022, 0.014]) * h, deg - 14)
        groove = ball(skull(0.054, 0.170, -0.002), np.array([0.013, 0.042, 0.013]) * h, deg)
        self.eye = skull(0.0425, 0.124, 0.0155)

        def head(p):
            f = melt(self.bone(p), nose(p), 0.018 * h)
            f = melt(melt(f, chin(p), 0.016 * h), cheek(p), 0.03 * h)
            f = dent(dent(f, socket(p), 0.016 * h), groove(p), 0.03 * h)
            return melt(f, brow(p), 0.018 * h)

        self.head = head
        self.tail = tube([(-0.445, 0.802, 0, 0.022, 0.024, 0.027), (-0.478, 0.755, 0, 0.018, 0.022, 0.039), (-0.492, 0.685, 0, 0.017, 0.021, 0.049), (-0.491, 0.615, 0, 0.014, 0.017, 0.045), (-0.482, 0.550, 0, 0.006, 0.008, 0.013)])

        # Legs, right side. Rows: y, z, x, forward, backward, half width
        self.fore = tube([(0.225, 0.735, 0.058, 0.075, 0.075, 0.040), (0.247, 0.655, 0.073, 0.095, 0.095, 0.050), (0.254, 0.575, 0.079, 0.082, 0.088, 0.047), (0.246, 0.500, 0.079, 0.054, 0.066, 0.040), (0.240, 0.430, 0.076, 0.039, 0.046, 0.031), (0.239, 0.360, 0.073, 0.0285, 0.031, 0.0235), (0.242, 0.300, 0.071, 0.0255, 0.0255, 0.0225)], (0.06, None))
        self.shin = tube([(0.242, 0.312, 0.071, 0.0225, 0.0215, 0.0200), (0.243, 0.288, 0.071, 0.0265, 0.0265, 0.0236), (0.242, 0.262, 0.071, 0.0225, 0.0250, 0.0210), (0.240, 0.235, 0.071, 0.0175, 0.0205, 0.0165), (0.237, 0.170, 0.070, 0.0145, 0.0170, 0.0130), (0.236, 0.125, 0.070, 0.0155, 0.0190, 0.0145), (0.236, 0.098, 0.070, 0.0170, 0.0210, 0.0165)], (0.010, None))
        self.toe = tube([(0.236, 0.110, 0.070, 0.0140, 0.0180, 0.0140), (0.2375, 0.096, 0.070, 0.0176, 0.0214, 0.0172), (0.243, 0.076, 0.070, 0.0155, 0.0180, 0.0165), (0.254, 0.050, 0.070, 0.0180, 0.0190, 0.0190), (0.262, 0.026, 0.070, 0.0200, 0.0200, 0.0205)], (0.008, 0.006))
        thigh = tube([(-0.335, 0.770, 0.056, 0.100, 0.105, 0.055), (-0.322, 0.700, 0.069, 0.130, 0.135, 0.064), (-0.290, 0.630, 0.076, 0.116, 0.120, 0.061), (-0.246, 0.575, 0.080, 0.072, 0.085, 0.050)], (0.07, 0.036))
        ham = egg((0.064, -0.390, 0.690), (0.046, 0.066, 0.100), -14)
        self.thigh = lambda p: melt(thigh(p), ham(p), 0.05 * s)
        self.femur = thigh
        self.gaskin = tube([(-0.228, 0.605, 0.077, 0.060, 0.155, 0.051), (-0.268, 0.525, 0.081, 0.060, 0.122, 0.044), (-0.326, 0.442, 0.083, 0.044, 0.069, 0.032), (-0.388, 0.374, 0.082, 0.030, 0.041, 0.024), (-0.422, 0.342, 0.081, 0.026, 0.030, 0.022)], (0.030, None))
        cannon = tube([(-0.414, 0.356, 0.081, 0.0220, 0.0250, 0.0195), (-0.421, 0.334, 0.081, 0.0268, 0.0300, 0.0232), (-0.427, 0.305, 0.081, 0.0225, 0.0270, 0.0205), (-0.426, 0.245, 0.080, 0.0180, 0.0195, 0.0155), (-0.417, 0.165, 0.079, 0.0155, 0.0170, 0.0135), (-0.407, 0.107, 0.078, 0.0180, 0.0230, 0.0170), (-0.396, 0.078, 0.078, 0.0160, 0.0185, 0.0165), (-0.383, 0.050, 0.078, 0.0180, 0.0195, 0.0190), (-0.374, 0.026, 0.078, 0.0200, 0.0200, 0.0205)], (0.012, 0.006))
        heel = egg((0.081, -0.446, 0.346), (0.0130, 0.0135, 0.0220), 14)  # the point of the hock
        self.cannon = lambda p: melt(cannon(p), heel(p), 0.028 * s)
        self.metatarsal = cannon

        def whole(p):
            q = np.c_[np.abs(p[:, 0]), p[:, 1:]]
            f = melt(self.trunk(q), self.neck(q), 0.10 * s)
            f = melt(f, self.head(q), 0.024 * s)
            f = melt(melt(f, self.fore(q), 0.055 * s), self.thigh(q), 0.055 * s)
            for g in (self.shin, self.toe, self.gaskin, self.cannon, self.tail):
                f = np.minimum(f, g(q))
            return f

        self.whole = whole
        self.pivots = {
            "Neck": ((0, 0.262, 0.715), "Body"), "Head": ((0, 0.492, 1.100), "Neck"), "Tail": ((0, -0.447, 0.800), "Body"),
            "Fore": ((0.072, 0.243, 0.680), "Body"), "ForeLow": ((0.071, 0.243, 0.294), "Fore"), "ForeFoot": ((0.070, 0.236, 0.100), "ForeLow"),
            "Hind": ((0.066, -0.320, 0.715), "Body"), "HindLow": ((0.080, -0.232, 0.575), "Hind"), "HindFoot": ((0.081, -0.421, 0.340), "HindLow")}  # fmt: skip


# ---------------------------------------------------------------- nets
class Net:
    """Everything that belongs to one limb: corners, faces, places on the picture, normals."""

    def __init__(self):
        self.v, self.n, self.f, self.uv, self.shade, self.mat = [], [], [], [], [], []

    def add(self, v, faces, uvs, normals=None, crisp=None, mat=0):
        """normals: one to a corner of the net, or None to take them from the faces, split where they turn more than crisp."""
        v = np.asarray(v, float)
        tri = np.array([(f[0], f[i], f[i + 1]) for f in faces for i in range(1, len(f) - 1)])
        a, b, c = (v[tri[:, i]] for i in range(3))
        if np.einsum("ij,ij->", a, np.cross(b, c)) - np.einsum("ij,ij->", v.mean(0)[None].repeat(len(a), 0), np.cross(b - a, c - a)) < 0:
            faces, uvs = [f[::-1] for f in faces], [u[::-1] for u in uvs]
        base = len(self.v)
        self.v += list(v)
        if normals is None:
            fn = []
            for f in faces:
                p = v[list(f)]
                fn.append(sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)))
            unit = [x / max(1e-12, np.linalg.norm(x)) for x in fn]
            near = {}
            for i, f in enumerate(faces):
                for j in f:
                    near.setdefault(j, []).append(i)
            lim = math.cos(math.radians(crisp))
            corner = [[sum(fn[k] for k in near[j] if unit[k] @ unit[i] >= lim - 1e-6) for j in f] for i, f in enumerate(faces)]
        else:
            corner = [[normals[j] for j in f] for f in faces]
        for f, u, n in zip(faces, uvs, corner):
            self.f.append([base + j for j in f])
            self.uv.append(u)
            self.n.append([x / max(1e-12, np.linalg.norm(x)) for x in n])
            self.mat.append(mat)
        return base

    def mirrored(self):
        o = Net()
        flip = np.array([-1, 1, 1])
        o.v = [p * flip for p in self.v]
        o.f, o.uv = [f[::-1] for f in self.f], [u[::-1] for u in self.uv]
        o.n = [[x * flip for x in n][::-1] for n in self.n]
        o.mat, o.shade = list(self.mat), list(self.shade)
        return o


class Sheet:
    """The picture: charts packed in rows, and what is painted on each."""

    def __init__(self):
        self.size, self.spot, self.paint = {}, {}, {}

    def pack(self):
        x = y = tall = 0
        for k, (w, h) in sorted(self.size.items(), key=lambda i: -i[1][1]):
            if x + w > SIDE:
                x, y, tall = 0, y + tall, 0
            self.spot[k] = (x, y, w, h)
            x, tall = x + w, max(tall, h)
        print("PICTURE rows used", y + tall, "of", SIDE)
        assert y + tall <= SIDE, "the picture is full"

    def uv(self, k, u, v):
        x, y, w, h = self.spot[k]
        return ((x + 3 + u * (w - 6)) / SIDE, 1 - (y + 3 + v * (h - 6)) / SIDE)


def throw(field, start, way, far):
    """Where rays that begin inside the shape come out of it."""
    n = 110
    t = np.linspace(0, far, n)
    pts = start[:, None] + way[:, None] * t[None, :, None]
    f = field(pts.reshape(-1, 3)).reshape(len(start), n)
    out = f > 0
    assert out.any(1).all(), "a ray never left the shape"
    i = np.maximum(out.argmax(1), 1)
    a, b = t[i - 1], t[i]
    for _ in range(14):
        m = (a + b) / 2
        o = field(start + way * m[:, None]) > 0
        a, b = np.where(o, a, m), np.where(o, m, b)
    return start + way * a[:, None]


def rings(tube, field, us, sides, caps, half, far, turn=0.0):
    """A grid of points: rows along the bone with a fan of rows round each end. half: only the right side, back line to belly."""
    starts, ways = [], []
    cols = sides // 2 + 1 if half else sides + 1
    ang = np.linspace(0, PI if half else 2 * PI, cols) + (0 if half else turn)

    def row(u, tip):
        c, t, n, _ = tube.at(u)
        for a in ang:
            r = np.array([math.sin(a), 0, 0]) + n * math.cos(a)
            starts.append(c)
            ways.append(r * math.cos(tip) + t * math.sin(tip))

    for i in range(caps[0]):
        row(us[0], -PI / 2 * (1 - i / caps[0]))
    for u in us:
        row(u, 0)
    for i in range(caps[1]):
        row(us[-1], PI / 2 * (i + 1) / caps[1])
    p = throw(field, np.array(starts), np.array(ways), far).reshape(-1, cols, 3)
    p[0], p[-1] = p[0].mean(0), p[-1].mean(0)
    if half:
        p[:, (0, -1), 0] = 0
        p[(0, -1), :, 0] = 0
    return p


def lay(net, sheet, chart, p, normals, half):
    """Turn a grid into faces. Its first and last rows are points."""
    R, C = p.shape[:2]
    step = np.linalg.norm(np.diff(p, axis=0), axis=2).mean(1)
    u = np.r_[0, np.cumsum(step)] / step.sum()
    v = np.linspace(0, 1, C)
    verts, norms, index = [], [], {}

    def corner(r, c, side):
        if half:
            key = (r, 0 if r in (0, R - 1) else c, side if 0 < c < C - 1 and 0 < r < R - 1 else 0)
        else:
            key = (r, 0 if r in (0, R - 1) else c % (C - 1), 0)
        if key not in index:
            index[key] = len(verts)
            m = np.array([-1 if key[2] else 1, 1, 1])
            verts.append(p[r, key[1]] * m)
            norms.append(normals[r, key[1]] * m)
        return index[key]

    faces, uvs = [], []
    for side in (0, 1) if half else (0,):
        for r in range(R - 1):
            for c in range(C - 1):
                q = [(r, c), (r, c + 1), (r + 1, c + 1), (r + 1, c)]
                if r == 0:
                    q = [(r, c + 0.5), (r + 1, c + 1), (r + 1, c)]
                elif r == R - 2:
                    q = [(r, c), (r, c + 1), (r + 1, c + 0.5)]
                f = [corner(a, int(b), side) for a, b in q]
                w = [sheet.uv(chart, u[a], b / (C - 1)) for a, b in q]
                if len(q) == 4:  # cut the square along its shorter diagonal
                    s = [verts[i] for i in f]
                    if np.linalg.norm(s[0] - s[2]) > np.linalg.norm(s[1] - s[3]):
                        f, w = f[1:] + f[:1], w[1:] + w[:1]
                    tris = [([f[0], f[1], f[2]], [w[0], w[1], w[2]]), ([f[0], f[2], f[3]], [w[0], w[2], w[3]])]
                else:
                    tris = [(f, w)]
                for f, w in tris:
                    faces.append(f[::-1] if side else f)
                    uvs.append(w[::-1] if side else w)
    net.add(verts, faces, uvs, norms)
    return u, v


# ---------------------------------------------------------------- the coat
def lin(r, g, b):
    return np.array([r, g, b]) / 255.0


def hashed(i):
    i = i.astype(np.int64)
    h = (i[..., 0] * 73856093) ^ (i[..., 1] * 19349663) ^ (i[..., 2] * 83492791)
    h = (h ^ (h >> 13)) * 1274126177 & 0x7FFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def cloudy(p, size):
    """Soft noise in space."""
    q = p / size
    i = np.floor(q)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = 0
    for c in range(8):
        d = np.array([c & 1, c >> 1 & 1, c >> 2])
        out = out + np.prod(np.where(d, f, 1 - f), -1) * hashed(i + d)
    return out


def hairs(p, way, size, long):
    """Noise smeared along the lie of the hair."""
    t = np.linspace(-1, 1, 9)
    return sum(hashed(np.floor((p + way * long * k) / size)) * (1 - 0.6 * abs(k)) for k in t) / (1 - 0.6 * abs(t)).sum()


def over(c, tone, a):
    a = np.clip(a, 0, 1)[..., None]
    return c * (1 - a) + tone * a


BACK, FLANK, LOW = lin(84, 69, 56), lin(126, 106, 86), lin(152, 131, 108)
LEG, WHITE, DARK, HOOF = lin(148, 118, 88), lin(228, 222, 210), lin(48, 38, 32), lin(36, 31, 28)


def coat(d, p, n):
    """Colour of the animal at places p with outward normals n. Everything is measured on the doe and scaled."""
    p = np.c_[np.abs(p[:, 0]), p[:, 1:]]
    n = np.c_[np.abs(n[:, 0]), n[:, 1:]]
    x, y, z = (p / d.s).T
    rel = (p - d.o) / d.h
    a, u = rel @ d.hy, rel @ d.hz  # along the skull, and up from it
    hx = p[:, 0] / d.h
    head = smooth(0.90, 0.99, z) * smooth(-0.03, 0.03, a)
    c = np.repeat(FLANK[None], len(p), 0)
    c = over(c, BACK, smooth(0.70, 0.90, z) * (1 - head) * 0.75)
    c = over(c, BACK * 0.80, np.exp(-((x / 0.022) ** 2)) * smooth(0.3, 0.8, n[:, 2]) * 0.6 * (1 - head))
    c = over(c, LOW, smooth(0.66, 0.52, z) * 0.75)
    c = over(c, LEG, smooth(0.50, 0.40, z))
    c = over(c, LEG * 0.90, smooth(0.20, 0.08, z) * 0.5)
    front = smooth(0.30, 0.42, y) * (1 - head)
    c = over(c, lin(134, 117, 98), front * smooth(0.2, -0.7, n[:, 2]) * 0.8)  # greyer down the throat
    # White below: belly, inside the legs, between the hams, throat
    wob = (cloudy(p, 0.03 * d.s) - 0.5) * 0.02
    line = 0.505 + 0.075 * smooth(0.10, -0.22, y) + wob
    belly = smooth(0.85, 0.55, n[:, 0]) * smooth(line + 0.018, line - 0.008, z) * smooth(-0.30, -0.22, y) * smooth(0.215, 0.165, y) * smooth(0.40, 0.44, z)
    c = over(c, WHITE, belly * 0.95)
    skin = d.trunk(p)
    out = smooth(0.35, 0.75, n[:, 0])
    g = (d.thigh(p) - skin) / d.s
    m = out * smooth(-0.33, -0.27, y) * smooth(0.86, 0.80, z)
    g2 = (d.fore(p) - skin) / d.s
    m2 = out * smooth(0.23, 0.17, y) * smooth(0.80, 0.70, z)
    line = m * (0.20 * np.exp(-(((g - 0.016) / 0.011) ** 2)) - 0.13 * np.exp(-(((g + 0.010) / 0.012) ** 2)))
    line = line + m2 * (0.15 * np.exp(-(((g2 - 0.016) / 0.012) ** 2)) - 0.09 * np.exp(-(((g2 + 0.010) / 0.014) ** 2)))
    c = c * (1 - line)[:, None]
    return c, dict(x=x, y=y, z=z, a=a, u=u, hx=hx, head=head, wob=wob, p=p)


def limb_white(c, k, raw):
    """The pale inside of the legs and the white between the hams. raw: normals with their true left and right."""
    z, y = k["z"], k["y"]
    inside = smooth(-0.30, -0.80, raw[:, 0])
    c = over(c, WHITE, inside * smooth(0.30, 0.42, z) * smooth(0.62, 0.56, z) * 0.9)
    c = over(c, lin(186, 164, 136), inside * smooth(0.45, 0.30, z) * 0.55)
    return over(c, WHITE, smooth(0.30, 0.75, np.maximum(-raw[:, 1], -raw[:, 2])) * smooth(0.012, -0.010, k["x"] + k["wob"] * 0.6 - 0.040 - 0.22 * np.clip(0.74 - z, 0, 0.2)) * smooth(-0.22, -0.32, y) * smooth(0.46, 0.54, z) * smooth(0.83, 0.79, z))


def face(d, c, k):
    a, u, hx, head, wob = k["a"], k["u"], k["hx"], k["head"], k["wob"] * 0.4
    on = head
    c = over(c, lin(128, 108, 88), on * 0.85)
    c = over(c, lin(150, 132, 112), on * smooth(0.01, -0.03, u) * smooth(0.03, 0.08, a) * 0.8)  # cheeks
    c = over(c, lin(92, 72, 56), on * smooth(0.020, 0.045, u) * smooth(0.17, 0.10, a) * 0.75)  # crown
    c = over(c, lin(80, 68, 60), on * np.exp(-((hx / 0.017) ** 2)) * smooth(0.0, 0.02, u) * smooth(0.09, 0.15, a) * 0.8)  # the dark blaze down the bridge
    e = (k["p"] - d.eye) / d.h
    ea, eu = e @ d.hy, e @ d.hz
    r = np.sqrt((ea / 0.031) ** 2 + (eu / 0.0235) ** 2)
    side = on * smooth(0.020, 0.030, hx)
    c = over(c, lin(188, 172, 150), side * smooth(1.10, 0.75, r + wob * 8) * 0.9)
    c = over(c, DARK * 0.7, side * smooth(0.80, 0.62, np.sqrt((ea / 0.0275) ** 2 + (eu / 0.0225) ** 2)))
    c = over(c, DARK, side * np.exp(-(((ea - 0.027) / 0.010) ** 2) - ((eu + 0.010) / 0.0045) ** 2) * 0.75)  # tear duct
    # Throat patch: high on the throat, behind the jaw; then chin and the band behind the nose
    thick = 1.22 if d.buck else 1.0  # the patch goes round the swollen neck
    bib = np.sqrt(((a - 0.040) / 0.058) ** 2 + ((u + 0.088 * (0.6 + 0.4 * thick)) / (0.044 * thick)) ** 2 + (hx / (0.052 * thick)) ** 2)
    c = over(c, WHITE, smooth(1.18, 0.78, bib + wob * 12) * 0.95)
    c = over(c, WHITE, on * smooth(-0.014, -0.022, u + wob) * smooth(0.155, 0.20, a))
    c = over(c, WHITE, on * np.exp(-(((a - 0.266 + 0.25 * np.maximum(u, 0)) / 0.0090) ** 2)) * smooth(-0.02, 0.0, u) * smooth(0.006, 0.020, hx) * 0.9)
    c = over(c, DARK, on * smooth(0.0, 1.0, np.exp(-(((u + 0.0150 + 0.10 * (0.27 - a)) / 0.0026) ** 2))) * smooth(0.205, 0.225, a) * smooth(0.292, 0.285, a) * 0.85)  # mouth
    c = over(c, DARK, on * np.exp(-(((a - 0.236) / 0.010) ** 2) - ((u + 0.026) / 0.009) ** 2) * 0.6)
    pad = smooth(0.2815, 0.2850, a + 0.02 * u - 1.1 * np.maximum(hx - 0.011, 0)) * smooth(-0.011, -0.007, u - 0.25 * np.maximum(hx - 0.008, 0))
    c = over(c, lin(34, 31, 31), on * pad)
    nostril = np.exp(-(((hx - 0.0165) / 0.0060) ** 2) - ((u - 0.004 - 0.3 * (hx - 0.0165)) / 0.0050) ** 2) * smooth(0.279, 0.285, a)
    return over(c, lin(4, 4, 4), on * nostril), pad * on


def lie(k, raw):
    """Which way the hair lies: back along the trunk, down the legs, away from the nose."""
    n = len(raw)
    w = np.tile([0.0, -1.0, -0.35], (n, 1))
    legs = smooth(0.58, 0.44, k["z"])[:, None]
    w = w * (1 - legs) + np.array([0, -0.15, -1.0]) * legs
    up = (smooth(0.30, 0.42, k["y"]) * smooth(0.6, 0.8, k["z"]))[:, None]
    w = w * (1 - up) + np.array([0, -0.45, -0.9]) * up
    w = w - raw * (w * raw).sum(1)[:, None]
    return w / np.maximum(np.linalg.norm(w, axis=1), 1e-6)[:, None]


def fur(d, c, k, raw, still):
    p, w = k["p"], lie(k, raw)
    fine = hairs(p, w, 0.0030 * d.s, 0.008 * d.s) - 0.5
    tuft = hairs(p, w, 0.008 * d.s, 0.018 * d.s) - 0.5
    soft = cloudy(p, 0.07 * d.s) - 0.5
    trunk = smooth(0.36, 0.55, k["z"]) * (1 - 0.6 * k["head"])
    m = 1 + (fine * (0.50 + 0.22 * trunk) + tuft * (0.08 + 0.16 * trunk) + soft * 0.20)
    m = m * (1 - still) + still
    out = c * np.clip(m, 0.45, 1.5)[:, None]
    warm = np.clip(fine * 0.35, -0.08, 0.08)[:, None] * np.array([1.0, 0.55, 0.1]) * 0.5
    return out + warm * c


# ---------------------------------------------------------------- putting one together
def build(name):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    d = Deer(name)
    s = d.s
    nets = {}
    sheet = Sheet()
    # Size on the picture of each piece, in dots
    sheet.size = {"trunk": (300, 172), "thigh": (150, 172), "neck": (152, 118), "head": (236, 136), "fore": (170, 112), "gaskin": (118, 92), "cannon": (134, 62), "shin": (106, 58), "toe": (52, 54), "tail": (92, 50), "ear": (92, 54), "earin": (92, 54), "hoof": (24, 30), "eye": (12, 12)}
    if d.buck:
        sheet.size["antler"] = (112, 30)
    sheet.pack()
    inf = lambda f, g, m: lambda p: np.maximum(f(p), g(p) - m)  # keep within m of its own bone
    R = lambda *a: np.array(a)

    def limb(part, chart, tube, own, parent, k, us, sides, caps, half=False, far=0.36, reach=0.85, lift=0.0008, turn=0.0, clip=None):
        """own: the limb's shape. parent: what it grows out of, melting into it over k metres."""
        whole = (lambda p: melt(own(p), parent(p), k * s) - lift) if parent else own
        field = inf(whole, own, k * reach * s) if parent else own
        if clip:
            inner = field
            field = lambda p: np.maximum(inner(p), clip(p))
        p = rings(tube, field, us, sides, caps, half, far * s, turn)
        q = p.reshape(-1, 3)
        under = np.abs(whole(q)) > 0.004 * s  # the buried end takes the light of its own shape, for when it is turned out
        n = np.where(under[:, None], slope(tube, q), slope(whole, q)).reshape(p.shape)
        net = nets.setdefault(part, Net())
        u, v = lay(net, sheet, chart, p, n, half)
        sheet.paint[chart] = (u, v, p, n)

    limb("Body", "trunk", d.spine, d.withers, None, 0, R(0, 0.15, 0.31, 0.47, 0.63, 0.78, 0.90, 1), 16, (3, 4), half=True)
    limb("Neck", "neck", d.neck, lambda p: d.nape(p) - 0.0008 * s, None, 0, R(0.02, 0.17, 0.32, 0.50, 0.75, 1.0), 14, (3, 1), half=True, clip=d.neck_reach)
    limb("Head", "head", d.bone, d.head, d.neck, 0.024, R(0.0, 0.13, 0.26, 0.37, 0.455, 0.54, 0.66, 0.79, 0.90, 1.0), 14, (2, 3), half=True)
    limb("Tail", "tail", d.tail, d.tail, d.trunk, 0.018, R(0.06, 0.26, 0.52, 0.78, 1.0), 8, (1, 1), half=True)
    seam = PI  # the join of a leg's chart runs down the back of it
    limb("RightFore", "fore", d.fore, d.fore, d.trunk, 0.055, R(0.02, 0.20, 0.38, 0.54, 0.76, 1.0), 9, (2, 1), turn=seam)
    limb("RightForeLow", "shin", d.shin, d.shin, d.fore, 0.005, R(0.0, 0.11, 0.26, 0.42, 0.75, 1.0), 8, (1, 1), turn=seam)
    limb("RightForeFoot", "toe", d.toe, d.toe, d.shin, 0.004, R(0.0, 0.18, 0.55, 1.0), 8, (1, 1), turn=seam)
    limb("RightHind", "thigh", d.femur, d.thigh, d.trunk, 0.055, R(0.0, 0.25, 0.5, 0.75, 1.0), 11, (2, 1), turn=seam, clip=d.hip_reach)
    limb("RightHindLow", "gaskin", d.gaskin, d.gaskin, d.thigh, 0.065, R(0.02, 0.24, 0.48, 0.72, 1.0), 10, (2, 1), turn=seam)
    limb("RightHindFoot", "cannon", d.metatarsal, d.cannon, d.gaskin, 0.006, R(0.0, 0.08, 0.17, 0.35, 0.70, 0.83, 1.0), 8, (1, 1), turn=seam)

    for part, y in (("RightForeFoot", 0.258), ("RightHindFoot", -0.378)):
        hooves(nets[part], sheet, d, y, 0.070 if y > 0 else 0.078)
    head = nets["Head"]
    eyes(head, sheet, d)
    if d.buck:
        antlers(head, sheet, d)
    ear = ears(nets, sheet, d)
    for part in [k for k in nets if k.startswith("Right")]:
        nets[part.replace("Right", "Left")] = nets[part].mirrored()

    # How much sky each corner sees, from the shape of the whole animal: the game multiplies the picture by it
    for part, net in nets.items():
        v = np.array(net.v)
        n = np.zeros_like(v)
        for f, m in zip(net.f, net.n):
            for i, x in zip(f, m):
                n[i] += x
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        lost = sum(w * np.clip(1 - d.whole(v + n * t * s) / (t * s), 0, 1.4) for t, w in ((0.03, 0.20), (0.08, 0.22), (0.16, 0.18)))
        lost += 0.10 * smooth(0.1, -0.9, n[:, 2])
        shade = np.clip(1 - lost, 0.5, 1)
        hidden = d.whole(v) < -0.006 * s
        near = {}
        for f in net.f:
            for i in f:
                near.setdefault(i, set()).update(f)
        if "Ear" in part:
            hidden[:] = False
            shade[:] = 0.97
        for _ in range(8):  # corners under a neighbour's skin take after those in the open
            for i in np.flatnonzero(hidden):
                ok = [j for j in near[i] if not hidden[j]]
                if ok:
                    shade[i], hidden[i] = shade[ok].mean(), False
        net.shade = shade

    colour = picture(d, sheet, ear)
    save(d, nets, colour)


def hooves(net, sheet, d, y, x):
    """Two toes and two dewclaws. The horn is crisp, so its normals come from its faces."""
    s = d.s
    ground = [(-0.0105, -0.020), (0.010, -0.022), (0.0135, 0.010), (0.006, 0.042), (-0.003, 0.049), (-0.0085, 0.016)]  # out, forward
    for side in (-1, 1):
        rows = []
        for z, wide, long, on in ((0.0, 1.0, 1.0, 0.0), (0.010, 0.98, 0.95, -0.001), (0.036, 0.80, 0.56, -0.004)):
            row = []
            for gx, gy in ground:
                top = z - (0.010 if z > 0.02 and gy < 0 else 0) + (0.003 if z == 0 and gy > 0.04 else 0)
                row.append((side * (0.0108 + gx * wide * 0.80), gy * long * 0.88 + on, top))
            rows.append(row)
        v = [(x + a, y + b, c) for r in rows for a, b, c in r]
        n = len(ground)
        faces = [[r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i] for r in range(2) for i in range(n)]
        faces += [list(range(n))[::-1], list(range(2 * n, 3 * n))]
        if side < 0:
            faces = [f[::-1] for f in faces]
        uvs = [[sheet.uv("hoof", 0.1 + 0.8 * ((i % n) / n), 1 - v[i][2] / 0.045) for i in f] for f in faces]
        net.add(np.array(v) * s, faces, uvs, None, 38)
        # Dewclaw, behind the fetlock
        a = 0.092 if y > 0 else 0.094
        b = 0.2190 if y > 0 else -0.4215
        c = np.array([x + side * 0.010, b, a])
        v = [c + np.array(q) for q in ((-0.006, 0.008, 0.007), (0.006, 0.008, 0.007), (0, 0.007, -0.010), (side * 0.001, -0.0045, -0.007))]
        faces = [[0, 1, 2], [0, 3, 1], [1, 3, 2], [2, 3, 0]]
        net.add(np.array(v) * s, faces, [[sheet.uv("hoof", 0.5, 0.6)] * 3 for _ in faces], None, 130)


def eyes(net, sheet, d):
    """Dark, wet and a little proud of the socket. Their own material, so that headlights can find them."""
    r = 0.0205 * d.h
    for side in (1, -1):
        c = d.eye * np.array([side, 1, 1])
        out = np.array([side * 0.93, 0.30, 0.12])
        out /= np.linalg.norm(out)
        a = np.cross(out, (0, 0, 1))
        a /= np.linalg.norm(a)
        b = np.cross(out, a)
        v = [c + out * r]
        for t in (45, 95):
            for i in range(8):
                w = 2 * PI * i / 8
                v.append(c + r * (out * math.cos(math.radians(t)) + (a * math.cos(w) + b * math.sin(w) * 0.92) * math.sin(math.radians(t))))
        v.append(c - out * r * 0.4)
        ring = lambda k, i: 1 + 8 * k + i % 8
        faces = [[0, ring(0, i), ring(0, i + 1)] for i in range(8)]
        faces += [[ring(k, i), ring(k + 1, i), ring(k + 1, i + 1), ring(k, i + 1)] for k in range(1) for i in range(8)]
        faces += [[ring(1, i + 1), ring(1, i), 17] for i in range(8)]
        v = np.array(v)
        net.add(v, faces, [[sheet.uv("eye", 0.5, 0.5)] * len(f) for f in faces], (v - c) / r, mat=1)


def pipe(net, sheet, path, radii, sides, base_u, top_u, squash=1.0):
    """A bent, tapering rod: a beam or a tine, ending in a point."""
    path = np.array(path)
    t = np.gradient(path, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    side = np.cross(t[0], (0.3, 1, 0.2))
    v = [path[0] - t[0] * radii[0] * 0.5]
    for c, w, r in zip(path[:-1], t, radii):
        side = side - w * (side @ w)
        side /= np.linalg.norm(side)
        up = np.cross(w, side)
        v += [c + r * (side * math.cos(2 * PI * i / sides) + up * squash * math.sin(2 * PI * i / sides)) for i in range(sides)]
    v.append(path[-1])
    n, last = len(path) - 1, len(v) - 1
    ring = lambda k, i: 1 + sides * k + i % sides
    faces, uvs = [], []
    place = lambda k, i: sheet.uv("antler", base_u + (top_u - base_u) * k / n, i / sides)
    for i in range(sides):
        faces.append([0, ring(0, i + 1), ring(0, i)])
        uvs.append([place(0, i)] * 3)
        for k in range(n - 1):
            faces.append([ring(k, i), ring(k, i + 1), ring(k + 1, i + 1), ring(k + 1, i)])
            uvs.append([place(k, i), place(k, i + 1), place(k + 1, i + 1), place(k + 1, i)])
        faces.append([ring(n - 1, i), ring(n - 1, i + 1), last])
        uvs.append([place(n - 1, i), place(n - 1, i + 1), place(n, i)])
    net.add(v, faces, uvs, None, 80)


def antlers(net, sheet, d):
    """Four points a side: brow tine, two standing tines, and the end of the beam. A little uneven, as real ones are."""
    def bend(pts, n):
        p = np.array(pts, float)
        q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
        out = []
        for t in np.linspace(0, len(p) - 1, n):
            i = min(int(t), len(p) - 2)
            f = t - i
            a, b, c, e = q[i : i + 4]
            out.append(0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - e) * f * f + (3 * b - a - 3 * c + e) * f**3))
        return np.array(out)

    base = d.skull(0.027, 0.064, 0.050)
    for side, k in ((1, 1.0), (-1, 0.955)):
        m = np.array([side, 1, 1])
        # out, forward, up from the skull
        beam = bend([(0, 0.004, -0.012), (0.008, -0.012, 0.034), (0.040, -0.050, 0.092), (0.118, -0.062, 0.152), (0.190, -0.005, 0.205), (0.205, 0.085, 0.240), (0.165, 0.175, 0.262), (0.110, 0.232, 0.285)], 13) * k
        fat = [0.0185, 0.0165, 0.0145, 0.0140, 0.0138, 0.0135, 0.0130, 0.0122, 0.0112, 0.0098, 0.0080, 0.0058]
        pipe(net, sheet, [(base + q) * m for q in beam], fat, 7, 0.0, 1.0)
        for i, top, r in ((2.0, (0.004, 0.030, 0.088), 0.0085), (6.3, (-0.018, 0.012, 0.205 if side > 0 else 0.190), 0.0110), (8.6, (-0.022, 0.030, 0.150), 0.0098)):
            j = int(i)
            root = beam[j] + (beam[j + 1] - beam[j]) * (i - j)
            tip = np.array(top) * k
            lean = np.array([0.012, -0.012, 0]) * np.linalg.norm(tip) / 0.2
            path = [root, root + tip * 0.33 + lean, root + tip * 0.68 + lean * 0.8, root + tip]
            pipe(net, sheet, [(base + q) * m for q in path], [r, r * 0.82, r * 0.52], 5, 0.45, 1.0)


def ears(nets, sheet, d):
    """A cupped leaf, rolled nearly shut at the root. The inside and the outside each have their chart."""
    h = d.h
    root = d.skull(0.035, 0.026, 0.028) if d.buck else d.skull(0.040, 0.030, 0.040)
    along = np.array([0.88, -0.24, 0.42] if d.buck else [0.66, -0.10, 0.74])  # a buck carries them lower, clear of the antlers
    along /= np.linalg.norm(along)
    ahead = np.array([0.42, 0.90, 0.05])  # where the opening looks
    ahead -= along * (ahead @ along)
    ahead /= np.linalg.norm(ahead)
    across = np.cross(along, ahead)
    ts = np.array([-0.10, 0.10, 0.28, 0.50, 0.72, 0.89])
    wide = np.interp(ts, [-0.1, 0.0, 0.12, 0.3, 0.5, 0.7, 0.85, 0.95, 1], [0.017, 0.019, 0.026, 0.039, 0.044, 0.036, 0.021, 0.008, 0])
    roll = np.interp(ts, [-0.1, 0.1, 0.35, 0.6, 1.0], [2.75, 2.25, 1.45, 1.0, 0.7])  # half angle of the arc
    size, C = 0.172 * h, 6
    tip = root + along * size - ahead * 0.006 * h
    grids = []
    for skin in (0.0, 0.0042):
        rows = []
        for t, w, r in zip(ts, wide, roll):
            rad = w * h / math.sin(min(r, PI / 2)) if r < PI / 2 else w * h
            mid = root + along * size * t - ahead * (0.018 * h * math.sin(PI * max(t, 0)) * 0.4)
            row = []
            for i in range(C):
                a = r * (2 * i / (C - 1) - 1)
                q = rad - skin * h
                row.append(mid + across * math.sin(a) * q + ahead * (rad * 0.55 - math.cos(a) * q))
            rows.append(row)
        rows.append([tip] * C)
        grids.append(np.array(rows))
    outer, inner = grids
    R = len(ts) + 1
    v, index, faces, uvs = [], {}, [], []

    def corner(g, r, c):
        key = ("e", r, c) if c in (0, C - 1) and r < R - 1 else ("t",) if r == R - 1 else (g, r, c)
        if key not in index:
            index[key] = len(v)
            v.append(grids[g][r, c])
        return index[key]

    us = np.r_[0, np.cumsum(np.diff(np.r_[ts, 1.0]))]
    us /= us[-1]
    for g, chart in ((0, "ear"), (1, "earin")):
        for r in range(R - 1):
            for c in range(C - 1):
                q = [(r, c), (r, c + 1), (r + 1, c + 1), (r + 1, c)] if r < R - 2 else [(r, c), (r, c + 1), (r + 1, c + 0.5)]
                f = [corner(g, a, int(b)) for a, b in q]
                w = [sheet.uv(chart, us[a], b / (C - 1)) for a, b in q]
                for t in ([0, 1, 2], [0, 2, 3])[: len(f) - 2]:  # both skins cut the same way, or they cross at the rim
                    t = t if g else t[::-1]
                    faces.append([f[i] for i in t])
                    uvs.append([w[i] for i in t])
    lid = [corner(0, 0, c) for c in range(C)] + [corner(1, 0, c) for c in range(C - 2, 0, -1)]
    faces.append(lid)
    uvs.append([sheet.uv("ear", 0, 0.5)] * len(lid))
    net = nets["RightEar"] = Net()
    net.add(v, faces, uvs, None, 75)
    d.pivots["Ear"] = (tuple((root + along * 0.01 * h) / d.s), "Head")
    d.along = along
    return us, np.linspace(0, 1, C), outer, inner


def picture(d, sheet, ear):
    """Paint every chart from where its dots are on the animal."""
    out = np.ones((SIDE, SIDE, 4), np.float32)
    out[..., :3] = FLANK

    def dots(k):
        x, y, w, h = sheet.spot[k]
        u = np.clip((np.arange(w) + 0.5 - 3) / (w - 6), 0, 1)
        v = np.clip((np.arange(h) + 0.5 - 3) / (h - 6), 0, 1)
        return (x, y, w, h), *np.meshgrid(u, v)

    def grid(us, vs, g, u, v):
        """Places on the flat faces of a grid."""
        i = np.clip(np.searchsorted(us, u, "right") - 1, 0, len(us) - 2)
        j = np.clip(np.searchsorted(vs, v, "right") - 1, 0, len(vs) - 2)
        a = ((u - us[i]) / (us[i + 1] - us[i]))[..., None]
        b = ((v - vs[j]) / (vs[j + 1] - vs[j]))[..., None]
        q = (g[i, j] * (1 - a) + g[i + 1, j] * a) * (1 - b) + (g[i, j + 1] * (1 - a) + g[i + 1, j + 1] * a) * b
        return q.reshape(-1, 3)

    for chart, (us, vs, p, n) in sheet.paint.items():
        (x, y, w, h), u, v = dots(chart)
        q, m = grid(us, vs, p, u, v), grid(us, vs, n, u, v)
        m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
        c, k = coat(d, q, m)
        c = limb_white(c, k, m)
        c, pad = face(d, c, k)
        if chart == "tail":
            z = k["z"]
            c = over(np.repeat(lin(98, 76, 58)[None], len(q), 0), lin(44, 34, 28), smooth(0.72, 0.60, z) * 0.85)
            c = over(c, WHITE * 1.05, smooth(-0.25, 0.05, m[:, 1] * 0.93 - m[:, 2] * 0.1 + k["wob"] * 4))
            c = over(c, WHITE, np.maximum(smooth(0.585, 0.560, z + k["wob"]), smooth(0.0, 0.008, (k["y"] + 0.446) * 0.8 - (z - 0.80) * 0.6) * smooth(-0.47, -0.46, k["y"])))
        if chart == "cannon":  # tan tuft inside the hock, pale one on the outside of the shank
            t = np.exp(-(((k["z"] - 0.325) / 0.022) ** 2)) * smooth(0.1, -0.6, m[:, 0])
            c = over(c, lin(92, 62, 40), t * 0.8)
            c = over(c, lin(196, 178, 150), np.exp(-(((k["z"] - 0.215) / 0.016) ** 2)) * smooth(0.5, 0.9, m[:, 0]) * smooth(0.2, -0.3, m[:, 1]) * 0.6)
        if chart in ("cannon", "toe"):
            c = over(c, HOOF * 1.3, smooth(0.042, 0.032, k["z"]) * 0.9)
            c = over(c, lin(196, 180, 156), np.exp(-(((k["z"] - 0.050) / 0.008) ** 2)) * 0.35)
        c = fur(d, c, k, m, pad)
        out[y : y + h, x : x + w, :3] = c.reshape(h, w, 3)
    us, vs, outer, inner = ear
    for chart, g in (("ear", outer), ("earin", inner)):
        (x, y, w, h), u, v = dots(chart)
        q = grid(us, vs, g, u, v)
        t, e = u.ravel(), np.abs(v.ravel() * 2 - 1)
        streak = hairs(q, d.along[None] * 1.0, 0.0028, 0.012) - 0.5
        if chart == "ear":
            c = over(np.repeat(lin(114, 96, 80)[None], len(q), 0), lin(66, 54, 45), np.maximum(smooth(0.70, 1.0, t), smooth(0.80, 1.0, e) * smooth(0.2, 0.5, t)) * 0.8)
        else:
            c = np.repeat(lin(124, 108, 98)[None], len(q), 0)
            c = over(c, WHITE, smooth(0.25, 0.85, e + streak * 0.9) * smooth(1.0, 0.72, t) * 0.95)
            c = over(c, WHITE, smooth(0.42, 0.12, t + streak * 0.3) * 0.8)
            c = over(c, lin(58, 46, 40), np.maximum(smooth(0.90, 1.0, e), smooth(0.84, 0.97, t)) * smooth(0.35, 0.6, t) * 0.75)
        c = c * (1 + streak * 0.6)[:, None]
        out[y : y + h, x : x + w, :3] = c.reshape(h, w, 3)
    (x, y, w, h), u, v = dots("hoof")
    ridge = 1 + 0.25 * (hashed(np.stack([np.zeros_like(u), np.zeros_like(u), np.floor(v * 24)], -1)) - 0.5)
    out[y : y + h, x : x + w, :3] = HOOF * ridge[..., None]
    (x, y, w, h), u, v = dots("eye")
    out[y : y + h, x : x + w, :3] = lin(14, 10, 8)
    if d.buck:
        (x, y, w, h), u, v = dots("antler")
        c = over(np.broadcast_to(lin(96, 68, 44), (*u.shape, 3)).copy(), lin(158, 130, 96), smooth(0.05, 0.45, u))
        c = over(c, lin(214, 198, 168), smooth(0.60, 0.95, u))
        groove = hashed(np.stack([np.floor(v * 22), np.floor(u * 9 + v * 3), np.zeros_like(u)], -1)) - 0.5
        speck = hashed(np.stack([np.floor(u * 100), np.floor(v * 26), np.ones_like(u)], -1)) - 0.5
        c = c * (1 + groove * 0.40 * (1 - 0.6 * u) + speck * 0.45 * smooth(0.30, 0.0, u))[..., None]
        out[y : y + h, x : x + w, :3] = c
    return np.clip(out, 0, 1)


def save(d, nets, colour):
    name = d.name
    (colour * 255 + 0.5).astype(np.uint8).tofile(os.path.join(OUT, name.lower() + "_t.rgba"))
    img = bpy.data.images.new(name, SIDE, SIDE, alpha=True)
    img.pixels.foreach_set(colour[::-1].astype(np.float32).ravel())
    img.pack()
    body, eye = bpy.data.materials.new(name + "Body"), bpy.data.materials.new("DeerEye")
    for m in (body, eye):
        m.use_nodes = True
        m["tile"] = 1.0  # tells export.py to keep the material's own name
    b = body.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Specular IOR Level"].default_value = 0.2
    t = body.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = img
    a = body.node_tree.nodes.new("ShaderNodeVertexColor")
    a.layer_name = "Shade"
    x = body.node_tree.nodes.new("ShaderNodeVectorMath")
    x.operation = "MULTIPLY"
    body.node_tree.links.new(t.outputs[0], x.inputs[0])
    body.node_tree.links.new(a.outputs[0], x.inputs[1])
    body.node_tree.links.new(x.outputs[0], b.inputs["Base Color"])
    e = eye.node_tree.nodes["Principled BSDF"]
    e.inputs["Base Color"].default_value = (0.006, 0.004, 0.003, 1)
    e.inputs["Roughness"].default_value = 0.08
    total = 0
    for part, net in nets.items():
        me = bpy.data.meshes.new(part)
        me.from_pydata([tuple(p) for p in net.v], [], net.f)
        layer = me.uv_layers.new(name="Card")
        i, normals = 0, []
        for p, f, u, n in zip(me.polygons, net.f, net.uv, net.n):
            assert list(p.vertices) == list(f)
            p.use_smooth = True
            for q, m in zip(u, n):
                layer.data[i].uv = q
                normals.append(tuple(m))
                i += 1
        shade = me.color_attributes.new("Shade", "FLOAT_COLOR", "POINT")
        for i, x in enumerate(net.shade):
            shade.data[i].color = (x, x, x, 1)
        me.materials.append(body)
        if 1 in net.mat:
            me.materials.append(eye)
            for p, m in zip(me.polygons, net.mat):
                p.material_index = m
        me.normals_split_custom_set(normals)
        me.update()
        o = bpy.data.objects.new(part, me)
        bpy.context.scene.collection.objects.link(o)
        side = "Left" if part.startswith("Left") else "Right" if part.startswith("Right") else ""
        hinge = d.pivots.get(part[len(side) :])
        if hinge:
            flip = -1 if side == "Left" else 1
            c, up = hinge
            o["pivot"] = tuple(float(q * d.s * k) for q, k in zip(c, (flip, 1, 1)))
            o["axis"] = "x"
            if part.endswith("Ear"):  # an ear turns about its own length
                o["axis_dir"] = tuple(float(q * k) for q, k in zip(d.along, (flip, 1, 1)))
            o["parent_part"] = up if up in ("Body", "Neck", "Head") else side + up
        me.calc_loop_triangles()
        total += len(me.loop_triangles)
        print("PIECE", part, len(me.loop_triangles), [round(q, 4) for q in o.get("pivot", ())], o.get("parent_part", ""))
    pts = np.array([p for n in nets.values() for p in n.v])
    top = max(p[2] for p in nets["Body"].v if 0.1 * d.s < p[1] < 0.25 * d.s)
    print("DONE", name, "triangles", total, "shoulder", round(float(top), 3), "low", pts[:, 2].min().round(4), "size", np.ptp(pts, axis=0).round(3))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name.lower() + "_walk.blend"), check_existing=False)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :]
    OUT = args[0]
    os.makedirs(OUT, exist_ok=True)
    for who in args[1:] or ("Doe", "Buck"):
        build(who)
