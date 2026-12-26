"""The sedan's outer skin as one smooth mathematical surface, and a mesher that cuts panels from it.

Inside is negative, outside positive. Every panel takes its shading straight from the surface, so reflections run
unbroken across panel gaps and do not depend on how the triangles fall."""
import math

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from cabin import REAR, SCREEN
from sedan_kit import with_normals

AXLE = 1.335
WHEEL_R = 0.317
ARCH_C, ARCH_R = 0.325, 0.362


# ------------------------------------------------------------------ small maths
def smax(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.maximum(a, b) + h * h * h * k / 6


def smin(a, b, k):
    return -smax(-a, -b, k)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def curve(pts):
    """Smooth height curve through (position, value) points."""
    pts = sorted(pts)
    X, Y = np.array([p[0] for p in pts]), np.array([p[1] for p in pts])
    m = np.gradient(Y, X)

    def at(x):
        x = np.clip(x, X[0], X[-1])
        i = np.clip(np.searchsorted(X, x) - 1, 0, len(X) - 2)
        h = X[i + 1] - X[i]
        t = (x - X[i]) / h
        return (2 * t**3 - 3 * t**2 + 1) * Y[i] + (t**3 - 2 * t**2 + t) * h * m[i] + (-2 * t**3 + 3 * t**2) * Y[i + 1] + (t**3 - t**2) * h * m[i + 1]

    return at


# ------------------------------------------------------------------ the shape
DECK = curve([(2.40, 0.690), (2.20, 0.762), (2.0, 0.820), (1.7, 0.880), (1.4, 0.913), (1.15, 0.931), (0.9, 0.953), (0.5, 0.982), (-1.5, 1.000), (-1.85, 1.004), (-2.1, 1.001), (-2.3, 0.996), (-2.45, 0.990)])


def crease(y):
    """Height of the line pressed along the car's flank."""
    return 0.874 - 0.020 * y


def width(y, z):
    def low(z):
        a = 0.868 - 0.018 * (np.maximum(z - 0.58, 0) / 0.30) ** 2 - 0.045 * (np.maximum(0.58 - z, 0) / 0.38) ** 2
        return a - 1.2 * np.maximum(0.275 - z, 0) ** 1.5

    zc = crease(y)
    q = z - zc
    w = smin(low(z), low(zc) - 0.50 * q - 1.6 * np.maximum(q, 0) ** 2, 0.010)
    w = w - 0.0095 * (np.abs(y) / AXLE) ** 3.6
    r = np.hypot(np.abs(y) - AXLE, z - ARCH_C)
    return w + 0.011 * (1 - step(ARCH_R, 0.475, r)) * step(0.15, 0.35, z)


def top(x, y):
    x = np.abs(x)
    fr = step(0.7, 1.1, y)
    crown = (0.038 * fr + 0.020 * (1 - fr)) * (x / 0.75) ** 2
    ridge = 0.40 + 0.17 * step(2.25, 1.05, y)  # raised middle of the bonnet, its edges running back to the pillars
    return DECK(y) - crown + 0.011 * fr * step(ridge + 0.035, ridge - 0.035, x)


def lower(p):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    side = x - width(y, z)
    f = smax(side, (z - top(x, y)) / np.sqrt(1.03), 0.075 + 0.05 * step(0.8, 1.8, y))
    front = (y - (2.236 - 0.085 * (x / 0.78) ** 2 - 0.03 * (x / 0.80) ** 6 - 0.24 * (z - 0.66))) / 1.03
    back = -(y + (2.338 - 0.062 * (x / 0.78) ** 2 - 0.03 * (x / 0.80) ** 6 - 0.09 * (0.95 - z)))
    f = smax(f, front, 0.13)
    return smax(f, back, 0.10)


def house(p):
    """The cabin above the waist: glass line, roof, front and rear screens."""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    u = np.clip((z - 0.955) / 0.39, -0.3, 1.2)
    w = 0.750 - 0.372 * (z - 0.955) + 0.012 * 4 * u * (1 - u) - 0.012 * ((y + 0.35) / 1.3) ** 2
    f = smax((x - w) / 1.067, z - (1.421 - 0.031 * ((y + 0.42) / 0.80) ** 2 - 0.034 * (x / 0.60) ** 2), 0.115)
    (y0, z0), (y1, z1) = SCREEN["foot"], SCREEN["head"]
    t = (z - z0) / (z1 - z0)
    ws = y - (y0 + (y1 - y0) * t + 0.018 * 1.44 * np.sin(np.pi * np.clip(t, 0, 1)) - SCREEN["bow"] * (x / 0.70) ** 2)
    f = smax(f, ws / 1.753 - 0.008, 0.045)
    (y0, z0), (y1, z1) = REAR["foot"], REAR["head"]
    t = (z - z0) / (z1 - z0)
    bk = (y0 + (y1 - y0) * t - 0.018 * 1.205 * np.sin(np.pi * np.clip(t, 0, 1)) + REAR["bow"] * (x / 0.70) ** 2) - y
    f = smax(f, bk / 1.566 - 0.008, 0.060)
    return np.maximum(f, 0.86 - z)  # nothing below the waist


def body(p):
    return smin(lower(p), house(p), 0.055)


def bumper(p):
    """Front and rear bumpers share the flank and stand proud at the ends."""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    side = x - width(y, z) - 0.003
    low = np.maximum(0.40 - z, 0)
    front = y - (2.292 - 0.098 * (x / 0.78) ** 2 - 0.035 * (x / 0.80) ** 6 - 0.55 * low**1.5)
    back = -(y + (2.412 - 0.070 * (x / 0.78) ** 2 - 0.035 * (x / 0.80) ** 6 - 0.55 * low**1.5))
    f = smax(smax(side, front, 0.15), back, 0.12)
    return smax(f, z - np.where(y > 0, 0.590, 0.612), 0.030)


def gradient(sdf, p, e=2e-4):
    g = np.empty_like(p)
    for i in range(3):
        d = np.zeros(3)
        d[i] = e
        g[:, i] = sdf(p + d) - sdf(p - d)
    return g / np.linalg.norm(g, axis=1)[:, None]


def cast(sdf, o, d, far=1.9, n=90):
    """First crossing from inside to outside along each ray. Sampled from the far end inwards."""
    o, d = np.atleast_2d(o).astype(float), np.atleast_2d(d).astype(float)
    ts = np.linspace(far, 0.0, n)
    hi, lo = np.full(len(o), far), np.full(len(o), np.nan)
    for t in ts:
        open_ = np.isnan(lo)
        if not open_.any():
            break
        inside = np.zeros(len(o), bool)
        inside[open_] = sdf(o[open_] + d[open_] * t) < 0
        lo[inside] = t
        hi[open_ & ~inside] = t
    if np.isnan(lo).any():
        raise ValueError("ray missed the body from " + str(o[np.isnan(lo)][0]) + " towards " + str(d[np.isnan(lo)][0]))
    for _ in range(26):
        m = (lo + hi) / 2
        ins = sdf(o + d * m[:, None]) < 0
        lo, hi = np.where(ins, m, lo), np.where(ins, hi, m)
    return o + d * lo[:, None]


def on_side(pts, sdf=body):
    """(y, z) pairs dropped onto the right flank."""
    a = np.array(pts, float)
    return cast(sdf, np.column_stack([np.full(len(a), 0.05), a]), np.tile([1.0, 0, 0], (len(a), 1)))


def on_top(pts, sdf=body):
    """(x, y) pairs dropped onto bonnet, roof or boot."""
    a = np.array(pts, float)
    return cast(sdf, np.column_stack([a, np.full(len(a), 0.55)]), np.tile([0, 0, 1.0], (len(a), 1)))


def around(z, y0, sdf=body, front=True, corner=12, face=5):
    """Points at one height from the flank (starting at y0), round the corner, to the middle of the nose or tail."""
    s, py = (1, 1.78) if front else (-1, -1.92)
    a = on_side([(y, z) for y in np.linspace(y0, py, max(2, int(abs(py - y0) / 0.09) + 2))], sdf)
    t = np.radians(np.linspace(0, 82, corner + 1)[1:])
    o = np.tile([0.35, py, z], (corner, 1))
    b = cast(sdf, o, np.column_stack([np.cos(t), s * np.sin(t), np.zeros(corner)]))
    c = (on_front if front else on_rear)([(x, z) for x in np.linspace(b[-1][0], 0, face + 1)[1:]], sdf)
    if s * y0 > s * py:  # starts on the corner itself
        b = b[s * b[:, 1] > s * y0 + 0.012]
        a = a[:1]
    return np.vstack([a, b, c])


def between(a, b, across, along, sdf=body):
    """Rows of points running from seam a to seam b, both sampled at the same fractions of their length."""
    out = []
    a, b = np.asarray(a, float), np.asarray(b, float)

    def at(p, t):
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        return np.array([np.interp(t * d[-1], d, p[:, i]) for i in range(3)])

    for t in along:
        p, q = at(a, t), at(b, t)
        out += [p + (q - p) * s for s in across]
    return snap(np.array(out), sdf)


def drape(ys, upper, lower_, across, sdf=body):
    """Columns straight across the car at each y, from one seam to another (each given as points with y falling or rising)."""
    def at(q, y):
        q = np.asarray(q, float)
        q = q[np.argsort(q[:, 1])]
        return np.column_stack([np.interp(y, q[:, 1], q[:, i]) if i != 1 else y for i in range(3)])

    a, b = snap(at(upper, ys), sdf), snap(at(lower_, ys), sdf)
    return np.vstack([snap(a + (b - a) * s, sdf) for s in across])


def shoulder(y):
    """The crease, or a line just below the shoulder where the wing dips lower than the crease."""
    return np.minimum(crease(y) - 0.001, DECK(y) - 0.055)


def crease_line(y0, y1, n=30):
    y = np.linspace(y0, y1, n)
    return on_side(np.column_stack([y, shoulder(y)]))


def flow(us, offs, sdf=body):
    """Rows below the crease: every column u gets a point at each height under it."""
    us = np.asarray(us, float)
    return SIDE.lift(np.array([(u, h + o) for o in offs for u, h in zip(us, shoulder(us))]), sdf)


def on_front(pts, sdf=body):
    a = np.array(pts, float)
    return cast(sdf, np.column_stack([a[:, 0], np.full(len(a), 1.4), a[:, 1]]), np.tile([0, 1.0, 0], (len(a), 1)))


def on_rear(pts, sdf=body):
    a = np.array(pts, float)
    return cast(sdf, np.column_stack([a[:, 0], np.full(len(a), -1.4), a[:, 1]]), np.tile([0, -1.0, 0], (len(a), 1)))


def snap(p, sdf=body):
    """Nearest point on the skin for points already close to it."""
    p = np.atleast_2d(np.asarray(p, float)).copy()
    for _ in range(12):
        g = gradient(sdf, p)
        e = 2e-4
        slope = (sdf(p + g * e) - sdf(p - g * e)) / (2 * e)
        p -= g * (sdf(p) / slope)[:, None]
    return p


# ------------------------------------------------------------------ charts: flat maps of the skin
class Chart:
    """Rays leave a flat window square on; past the window's edge they fan out, so the map wraps round corners."""

    def __init__(self, n, eu, ev, base, cu, cv, k=0.45):
        self.n, self.eu, self.ev = (np.array(a, float) for a in (n, eu, ev))
        self.base, self.cu, self.cv, self.k = base, cu, cv, k

    def rays(self, uv):
        u, v = uv[:, 0], uv[:, 1]
        uc, vc = np.clip(u, *self.cu), np.clip(v, *self.cv)
        du, dv = (u - uc) / self.k, (v - vc) / self.k
        o = self.n * self.base + uc[:, None] * self.eu + vc[:, None] * self.ev
        d = np.cos(dv)[:, None] * (np.cos(du)[:, None] * self.n + np.sin(du)[:, None] * self.eu) + np.sin(dv)[:, None] * self.ev
        return o, d

    def lift(self, uv, sdf):
        return cast(sdf, *self.rays(np.asarray(uv, float)))

    def flat(self, p):
        p = np.asarray(p, float)
        u, v, n = p @ self.eu, p @ self.ev, p @ self.n - self.base
        uc, vc = np.clip(u, *self.cu), np.clip(v, *self.cv)
        ru, rv = u - uc, v - vc
        return np.column_stack([uc + np.arctan2(ru, n) * self.k, vc + np.arctan2(rv, np.hypot(n, ru)) * self.k])


SIDE = Chart((1, 0, 0), (0, 1, 0), (0, 0, 1), 0.35, (-1.92, 1.78), (0.1, 0.80))
BUMP = Chart((1, 0, 0), (0, 1, 0), (0, 0, 1), 0.35, (-1.92, 1.78), (0.30, 0.45), 0.35)  # flank and ends of the bumpers
NOSE = Chart((0, 1, 0), (1, 0, 0), (0, 0, 1), 1.70, (-0.50, 0.50), (0.30, 0.45), 0.35)  # front bumper, arch to arch
TAIL = Chart((0, -1, 0), (1, 0, 0), (0, 0, 1), 1.80, (-0.50, 0.50), (0.30, 0.45), 0.35)
TOP = Chart((0, 0, 1), (1, 0, 0), (0, 1, 0), 0.45, (-0.55, 0.55), (-2.0, 1.90))
FRONT = Chart((0, 1, 0), (1, 0, 0), (0, 0, 1), 1.70, (-0.50, 0.50), (0.25, 0.66))
BACK = Chart((0, -1, 0), (1, 0, 0), (0, 0, 1), 1.85, (-0.50, 0.50), (0.25, 0.86))


# ------------------------------------------------------------------ outlines
def line(pts, gap=0.05):
    """Points along a polyline, no further apart than gap (2D or 3D)."""
    pts = [np.array(p, float) for p in pts]
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.ceil(np.linalg.norm(b - a) / gap)))
        out += [a + (b - a) * i / n for i in range(1, n + 1)]
    return np.array(out)


def bend(pts, n):
    """Smooth curve through points (2D or 3D), n samples."""
    from kit import spline

    q = [Vector((*p, 0)) if len(p) == 2 else Vector(p) for p in pts]
    return np.array([tuple(s)[: len(pts[0])] for s in spline(q, n)])


def arc(cx, cy, r, a0, a1, n):
    return np.array([(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / (n - 1))), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / (n - 1)))) for i in range(n)])


def ring(pts, radii=0.0, gap=0.05, turns=4):
    """Closed 2D outline with rounded corners. radii: one number, or one for each point."""
    P = [np.array(p, float) for p in pts]
    n = len(P)
    rr = [radii] * n if np.isscalar(radii) else list(radii)
    out = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        if rr[i] <= 0:
            out.append(b)
            continue
        ua, uc = a - b, c - b
        la, lc = np.linalg.norm(ua), np.linalg.norm(uc)
        ua, uc = ua / la, uc / lc
        ang = math.acos(max(-1, min(1, float(ua @ uc))))
        d = min(rr[i] / math.tan(ang / 2), la * 0.48, lc * 0.48)
        s, e = b + ua * d, b + uc * d
        for k in range(turns + 1):
            t = k / turns
            w = math.sin(ang / 2)  # rational curve: a true circle arc
            q = ((1 - t) ** 2 * s + 2 * t * (1 - t) * w * b + t * t * e) / ((1 - t) ** 2 + 2 * t * (1 - t) * w + t * t)
            out.append(q)
    return line(out + [out[0]], gap)[:-1]


def grow(loop, chart, d, sdf=body):
    """A closed 3D loop moved outwards (d > 0) or inwards along the skin."""
    uv = dedupe(chart.flat(np.asarray(loop, float)))
    if area(uv) < 0:
        uv = uv[::-1]
    return chart.lift(inset(uv, -d), sdf)


def flip(p):
    """Mirror points to the other side of the car."""
    return np.asarray(p, float) * np.array([-1, 1, 1])


def dedupe(p, tol=1e-4):
    keep = [p[0]]
    for q in p[1:]:
        if np.linalg.norm(q - keep[-1]) > tol:
            keep.append(q)
    if np.linalg.norm(keep[0] - keep[-1]) < tol:
        keep.pop()
    return np.array(keep)


def area(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def inset(p, d):
    """Move a closed outline inwards (left of travel) by d."""
    e = np.roll(p, -1, 0) - p
    e /= np.linalg.norm(e, axis=1)[:, None]
    n1 = np.column_stack([-e[:, 1], e[:, 0]])
    n0 = np.roll(n1, 1, 0)
    m = n0 + n1
    k = np.maximum(np.sum(m * m, axis=1) / 2, 0.35)
    return p + m / k[:, None] * d


def inset3(P, sdf, d, turn):
    """Move a closed 3D seam inwards along the skin by a true distance. turn: +1 if the loop runs anticlockwise seen from outside."""
    e = np.roll(P, -1, 0) - P
    e /= np.linalg.norm(e, axis=1)[:, None]
    n = gradient(sdf, P)
    a = np.cross(n, e) * turn
    b = np.cross(n, np.roll(e, 1, 0)) * turn
    a /= np.linalg.norm(a, axis=1)[:, None]
    b /= np.linalg.norm(b, axis=1)[:, None]
    m = a + b
    k = np.maximum(np.sum(m * m, axis=1) / 2, 0.35)
    return snap(P + m / k[:, None] * d, sdf)


def inside(p, poly):
    x, y = p[:, 0], p[:, 1]
    r = np.zeros(len(p), bool)
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        hit = (a[1] > y) != (b[1] > y)
        if b[1] != a[1]:
            r ^= hit & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0])
    return r


def near(p, poly):
    """Distance from points to an outline."""
    best = np.full(len(p), 1e9)
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        ab = b - a
        t = np.clip(((p - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
        best = np.minimum(best, np.linalg.norm(p - (a + t[:, None] * ab), axis=1))
    return best


def fill(outer, holes, inner):
    """Triangles of a flat region with holes, using the given inner points."""
    pts, faces = [], []
    for lp in (outer, *holes):
        b = len(pts)
        pts += [Vector((float(q[0]), float(q[1]))) for q in lp]
        faces.append(list(range(b, b + len(lp))))
    pts += [Vector((float(q[0]), float(q[1]))) for q in inner]
    edges = [(f[i], f[(i + 1) % len(f)]) for f in faces for i in range(len(f))]
    v, _, f, src, *_ = delaunay_2d_cdt(pts, edges, [], 0, 1e-7)
    P = np.array([tuple(q) for q in v])
    c = np.array([P[list(t)].mean(0) for t in f])
    ok = inside(c, outer)
    for h in holes:
        ok &= ~inside(c, h)
    tri = [tuple(t) for t, k in zip(f, ok) if k]
    remap = {i: s[0] for i, s in enumerate(src) if s}
    if len(remap) != len(P):
        raise ValueError(f"an outline crosses itself near {[tuple(np.round(P[i], 3)) for i in range(len(P)) if i not in remap][:4]}")
    out = []
    for t in tri:
        t = tuple(remap[i] for i in t)
        q = np.array([pts[i] for i in t])
        s = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0])
        if abs(s) > 1e-10:
            out.append(t if s > 0 else t[::-1])
    return out


def settle(tri, uv, p, n, passes=6):
    """Swap the shared side of neighbouring triangles wherever the other diagonal lies closer to the curved skin."""
    tri = [list(t) for t in tri]
    bulge = lambda a, b: abs(float((n[a] - n[b]) @ (p[a] - p[b])))  # noqa: E731
    side = lambda a, b, c: (uv[b][0] - uv[a][0]) * (uv[c][1] - uv[a][1]) - (uv[b][1] - uv[a][1]) * (uv[c][0] - uv[a][0])  # noqa: E731
    for _ in range(passes):
        edge, done, swaps = {}, set(), 0
        for k, t in enumerate(tri):
            for i in range(3):
                edge.setdefault(frozenset((t[i], t[(i + 1) % 3])), []).append(k)
        for e, ks in edge.items():
            if len(ks) != 2 or done & set(ks):
                continue
            a, b = e
            t0, t1 = tri[ks[0]], tri[ks[1]]
            c, d = next(i for i in t0 if i not in e), next(i for i in t1 if i not in e)
            if t0[(t0.index(a) + 1) % 3] != b:
                a, b = b, a  # a to b runs anticlockwise in the first triangle
            s0, s1, whole = side(c, a, d), side(c, d, b), side(a, b, c) + side(b, a, d)
            if min(s0, s1) < 0.12 * whole or bulge(c, d) > 0.85 * bulge(a, b):
                continue
            tri[ks[0]], tri[ks[1]] = [c, a, d], [c, d, b]
            done.update(ks)
            swaps += 1
        if not swaps:
            break
    return [tuple(t) for t in tri]


# ------------------------------------------------------------------ panels
def panel(name, chart, outline, material, sdf=body, holes=(), grid=(0.09, 0.06), rows=(), cols=(), pts=None, gap=0.0020, hem=0.0018, deep=0.018, lift=0.0, back=None, side=None, lip=0.0, lip_if=None, rim=True, lip_back=None):
    """Cut a panel from the skin.
    outline, holes: closed loops of 3D points near the skin (seams, before the gap is taken off).
    rows, cols: functions v(u) or u(v) that place a line of vertices along a crease.
    pts: 3D points laid along the panel's flow, used instead of the grid.
    lip: flange turned outwards at the foot of the edge, under the next panel; lip_if(points) picks where.   lift: stand proud of the skin.
    rim=False leaves the outer edge flat, for parts whose edge is buried in another.
    lip_back: also draw the edge and flange from behind above this height, where it shows inside the cabin.
    deep: how far the turned edge goes in; below zero it is turned up instead.   back: material of an inner face closing the panel off.
    side: material of the turned edge.   Returns the object, built on the right (x > 0) unless it spans the car."""
    side = side or material
    e3 = chart.n @ np.cross(chart.eu, chart.ev)
    loops3, flush3, flush = [], [], []
    for i, lp in enumerate((outline, *holes)):
        q = dedupe(snap(np.asarray(lp, float), sdf), 1e-3)
        ccw = area(chart.flat(q)) > 0
        if ccw == (i > 0):
            q = q[::-1]
        turn_ = 1 if e3 > 0 else -1  # outline runs anticlockwise in the map; holes the other way
        loops3.append(inset3(q, sdf, gap, turn_) if gap else q)
        flush3.append(inset3(loops3[-1], sdf, hem, turn_))
        flush.append(chart.flat(flush3[-1]))
    lo, hi = flush[0].min(0), flush[0].max(0)
    cand = []
    nu, nv = max(1, round((hi[0] - lo[0]) / grid[0])), max(1, round((hi[1] - lo[1]) / grid[1]))
    us = lo[0] + (np.arange(nu) + 0.5) * (hi[0] - lo[0]) / nu
    vs = lo[1] + (np.arange(nv) + 0.5) * (hi[1] - lo[1]) / nv
    lines_ = [np.column_stack([us, np.array([fn(u) for u in us])]) for fn in rows]
    base = np.array([(u, v) for v in vs for u in us])
    for l in lines_:
        at = np.interp(base[:, 0], l[:, 0], l[:, 1])
        base = base[np.abs(base[:, 1] - at) > 0.3 * grid[1]]
    posts = [np.column_stack([np.array([fn(v) for v in vs]), vs]) for fn in cols]
    for l in posts:
        at = np.interp(base[:, 1], l[:, 1], l[:, 0])
        base = base[np.abs(base[:, 0] - at) > 0.3 * grid[0]]
    cand = np.vstack([base, *lines_, *posts])
    if pts is not None:
        cand = chart.flat(snap(np.vstack([np.asarray(q, float).reshape(-1, 3) for q in pts]), sdf))
    tight = 0.005 if pts is not None else 0.35 * min(grid)
    keep_ = inside(cand, flush[0]) & (near(cand, flush[0]) > tight)
    for h in flush[1:]:
        keep_ &= ~inside(cand, h) & (near(cand, h) > tight)
    cand = cand[keep_]
    tri = fill(flush[0], flush[1:], cand)
    p = np.vstack([*flush3, chart.lift(cand, sdf)]) if len(cand) else np.vstack(flush3)
    n = gradient(sdf, p)
    if len(cand):
        tri = settle(tri, np.vstack([*flush, cand]), p, n)
    v, nor, f, mats = [p + n * lift], [n], [t for t in tri], [0] * len(tri)
    # keep winding outwards
    a, b, c = (p[[t[i] for t in tri]] for i in range(3))
    if np.sum(np.cross(b - a, c - a) * n[[t[0] for t in tri]]) < 0:
        f = [t[::-1] for t in f]
        turn = True
    else:
        turn = False
    base_i = len(p)
    inner = []  # turned edges drawn from their other side too
    ofs = 0
    inner_loops = []
    for k, q in enumerate(loops3):
        m = len(q)
        if k == 0 and not rim:
            ofs += m
            continue
        qn = gradient(sdf, q)
        g = p[ofs : ofs + m]
        out = q - g
        out -= qn * np.sum(out * qn, axis=1)[:, None]
        out /= np.maximum(np.linalg.norm(out, axis=1), 1e-9)[:, None]
        r1 = q + qn * (lift - hem)
        r2 = q + qn * (lift - max(deep, hem * 1.5))
        if deep < 0:
            r1, r2, out = q + qn * (lift + hem), q + qn * (lift - deep), -out
        v += [r1, r2]
        nor += [out, out]
        for i in range(m):
            j = (i + 1) % m
            for A, B in ((ofs, base_i), (base_i, base_i + m)):
                quad = (A + i, B + i, B + j, A + j)
                f.append(quad if not turn else quad[::-1])
                mats.append(1 if A != ofs else 0)
                if lip_back is not None and A != ofs and q[i][2] > lip_back:
                    inner.append(quad if turn else quad[::-1])
        inner_loops.append((base_i + m, m))
        base_i += 2 * m
        ofs += m
        if lip:
            on = np.ones(m, bool) if lip_if is None else lip_if(q)
            r3 = r2 + out * lip
            v += [r2.copy(), r3]
            nor += [qn, qn]
            for i in range(m):
                j = (i + 1) % m
                if on[i] and on[j]:
                    quad = (base_i + i, base_i + m + i, base_i + m + j, base_i + j)
                    f.append(quad if not turn else quad[::-1])
                    mats.append(1)
            base_i += 2 * m
            if lip_back is not None:
                v += [r2.copy(), r3.copy()]
                nor += [-qn, -qn]
                for i in range(m):
                    j = (i + 1) % m
                    if on[i] and on[j] and q[i][2] > lip_back:
                        quad = (base_i + i, base_i + m + i, base_i + m + j, base_i + j)
                        f.append(quad[::-1] if not turn else quad)
                        mats.append(1)
                base_i += 2 * m
    V, N = np.vstack(v), np.vstack(nor)
    if inner:
        ids = sorted({i for q in inner for i in q})
        at = {i: len(V) + k for k, i in enumerate(ids)}
        V, N = np.vstack([V, V[ids]]), np.vstack([N, -N[ids]])
        f += [tuple(at[i] for i in q) for q in inner]
        mats += [1] * len(inner)
    if back:
        flat = [chart.flat(q) for q in loops3]
        sub = fill(flat[0], flat[1:], [])
        idx = [s + i for s, m in inner_loops for i in range(m)]
        pin = V[idx]
        ni = -np.vstack([gradient(sdf, q) for q in loops3])
        b0 = len(V)
        V, N = np.vstack([V, pin]), np.vstack([N, ni])
        for t in sub:
            t = tuple(b0 + i for i in t)
            f.append(t[::-1] if not turn else t)
            mats.append(2)
    ob = with_normals(name, V, f, N, material)
    if side != material or back:
        from kit import slot

        ids = [0, slot(ob, side), slot(ob, back) if back else 0]
        for q, m in zip(ob.data.polygons, mats):
            q.material_index = ids[m]
    return ob


def mirrored(ob, name):
    """The same part on the left of the car."""
    import bpy

    me = ob.data.copy()
    n = [Vector((-l.vector.x, l.vector.y, l.vector.z)) for l in me.corner_normals]
    order = []
    for q in me.polygons:
        order.append([n[i] for i in q.loop_indices])
    for v in me.vertices:
        v.co.x = -v.co.x
    me.flip_normals()
    flat = [None] * len(me.loops)
    for q, o in zip(me.polygons, order):
        # flipping keeps the first corner and reverses the rest
        for i, k in zip(q.loop_indices, [o[0]] + o[:0:-1]):
            flat[i] = k
    me.normals_split_custom_set([tuple(k) for k in flat])
    new = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(new)
    return new
