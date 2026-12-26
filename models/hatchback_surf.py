"""The hatchback's outer skin as one smooth surface. The mesher that cuts panels from it is the sedan's."""
import math

import numpy as np
from mathutils import Vector

import sedan_surf as base
from sedan_surf import Chart, arc, area, bend, cast, curve, dedupe, fill, flip, gradient, line, mirrored, ring, smax, smin, step  # noqa: F401

AXLE = 1.210
TRACK = 0.700  # wheel centre plane from the middle
WHEEL_R = 0.289
ARCH_C, ARCH_R = 0.302, 0.334

# Glass planes: (y, z) on the centre line, half widths, and how far the ends sweep back
SCREEN = {"foot": (0.980, 0.868), "head": (0.385, 1.318), "w0": 0.668, "w1": 0.545, "bow": 0.075}
REAR = {"foot": (-1.752, 0.880), "head": (-1.435, 1.322), "w0": 0.592, "w1": 0.494, "bow": 0.050}

DECK = curve([(2.08, 0.640), (1.93, 0.690), (1.78, 0.735), (1.52, 0.793), (1.26, 0.838), (1.05, 0.869), (0.85, 0.894), (0.5, 0.915), (-0.4, 0.932), (-1.2, 0.944), (-1.55, 0.940), (-1.70, 0.918), (-1.85, 0.880)])


def swage(y):
    """Height of the pressed step along the flank."""
    return 0.703 - 0.012 * y


def width(y, z, line_=True):
    w = 0.806 - 0.030 * (np.maximum(z - 0.54, 0) / 0.36) ** 2 - 0.030 * (np.maximum(0.54 - z, 0) / 0.36) ** 2 - 1.1 * np.maximum(0.262 - z, 0) ** 1.5
    w = w - 0.012 * (np.abs(y) / AXLE) ** 3.4
    r = np.hypot(np.abs(y) - AXLE, z - ARCH_C)
    k = swage(y)
    fade = 1 - step(1.42, 1.66, np.abs(y))
    if line_:  # the skin stands 7 mm further out below the line, with a crisp turn at the top
        w = w - 0.0105 * fade * step(ARCH_R + 0.095, ARCH_R + 0.24, r) * step(k - 0.009, k + 0.002, z) * (1 - 0.35 * step(k + 0.02, k + 0.17, z))
    return w + 0.014 * (1 - step(ARCH_R + 0.012, ARCH_R + 0.085, r)) * step(0.15, 0.32, z)


def top(x, y):
    x = np.abs(x)
    fr = step(0.6, 1.0, y)
    crown = (0.034 * fr + 0.018 * (1 - fr)) * (x / 0.70) ** 2
    edge = 0.30 + 0.10 * step(1.85, 1.0, y)  # shallow dish pressed into the middle of the bonnet
    return DECK(y) - crown - 0.0075 * fr * step(edge + 0.022, edge - 0.022, x) * step(1.835, 1.70, y)


def lower(p, line_=True):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    side = x - width(y, z, line_)
    f = smax(side, (z - top(x, y)) / np.sqrt(1.03), 0.085 + 0.04 * step(0.8, 1.6, y))
    front = (y - (1.897 - 0.070 * (x / 0.72) ** 2 - 0.030 * (x / 0.74) ** 6 - 0.20 * (z - 0.62))) / 1.02
    back = -(y + (1.800 - 0.045 * (x / 0.72) ** 2 - 0.026 * (x / 0.74) ** 6 - 0.16 * np.maximum(z - 0.70, 0)))
    f = smax(f, front, 0.105)
    return smax(f, back, 0.085)


def shell(p):
    """The cabin as a wedge that runs on down through the body."""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    u = np.clip((z - 0.925) / 0.39, -0.3, 1.2)
    w = 0.722 - 0.355 * (z - 0.925) + 0.011 * 4 * u * (1 - u) - 0.014 * ((y + 0.25) / 1.2) ** 2
    f = smax((x - w) / 1.061, z - (1.388 - 0.026 * ((y + 0.40) / 0.80) ** 2 - 0.030 * (x / 0.58) ** 2), 0.105)
    (y0, z0), (y1, z1) = SCREEN["foot"], SCREEN["head"]
    t = (z - z0) / (z1 - z0)
    ws = y - (y0 + (y1 - y0) * t + 0.018 * 1.32 * np.sin(np.pi * np.clip(t, 0, 1)) - SCREEN["bow"] * (x / 0.70) ** 2)
    f = smax(f, ws / 1.658 - 0.008, 0.045)
    (y0, z0), (y1, z1) = REAR["foot"], REAR["head"]
    t = (z - z0) / (z1 - z0)
    bk = (y0 + (y1 - y0) * t - 0.018 * 0.72 * np.sin(np.pi * np.clip(t, 0, 1)) + REAR["bow"] * (x / 0.70) ** 2) - y
    f = smax(f, bk / 1.231 - 0.008, 0.045)
    return f


def house(p):
    """The cabin above the waist: side glass, roof, windscreen and tailgate glass."""
    return np.maximum(shell(p), 0.83 - p[:, 2])


def waist(p):
    """The cabin again, but fading out below the waist, so that no step is left in the skin where it ends."""
    return smax(shell(p), 0.845 - p[:, 2], 0.040)


def body(p):
    return smin(lower(p), waist(p), 0.050)


def plain(p):
    """The skin without its pressed line: lamps sit in this one."""
    return smin(lower(p, False), waist(p), 0.050)


def bumper(p):
    """Unpainted mouldings, front and rear, that stand proud of the wings and wrap to the arches."""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    side = x - width(y, z, False) - 0.010
    low = np.maximum(0.36 - z, 0)
    front = y - (1.972 - 0.088 * (x / 0.72) ** 2 - 0.036 * (x / 0.74) ** 6 - 0.50 * low**1.4)
    back = -(y + (1.888 - 0.066 * (x / 0.72) ** 2 - 0.034 * (x / 0.74) ** 6 - 0.50 * low**1.4))
    f = smax(smax(side, front, 0.13), back, 0.11)
    return smax(f, z - np.where(y > 0, 0.572, 0.590), 0.026)


# ------------------------------------------------------------------ points on the skin
def on_side(pts, sdf=body):
    return base.on_side(pts, sdf)


def on_top(pts, sdf=body):
    return base.on_top(pts, sdf)


def on_front(pts, sdf=body):
    return base.cast(sdf, np.column_stack([np.array(pts, float)[:, 0], np.full(len(pts), 1.25), np.array(pts, float)[:, 1]]), np.tile([0, 1.0, 0], (len(pts), 1)))


def on_rear(pts, sdf=body):
    a = np.array(pts, float)
    return base.cast(sdf, np.column_stack([a[:, 0], np.full(len(a), -1.20), a[:, 1]]), np.tile([0, -1.0, 0], (len(a), 1)))


def snap(p, sdf=body):
    return base.snap(p, sdf)


def grow(loop, chart, d, sdf=body):
    return base.grow(loop, chart, d, sdf)


def around(z, y0, sdf=body, front=True, corner=12, face=5):
    """Points at one height from the flank at y0, round the corner, to the middle of the nose or tail."""
    s, py = (1, 1.44) if front else (-1, -1.40)
    a = on_side([(y, z) for y in np.linspace(y0, py, max(2, int(abs(py - y0) / 0.09) + 2))], sdf)
    t = np.radians(np.linspace(0, 82, corner + 1)[1:])
    b = cast(sdf, np.tile([0.33, py, z], (corner, 1)), np.column_stack([np.cos(t), s * np.sin(t), np.zeros(corner)]))
    c = (on_front if front else on_rear)([(x, z) for x in np.linspace(b[-1][0], 0, face + 1)[1:]], sdf)
    if s * y0 > s * py:
        b = b[s * b[:, 1] > s * y0 + 0.012]
        a = a[:1]
    return np.vstack([a, b, c])


def drape(ys, upper, lower_, across, sdf=body):
    return base.drape(ys, upper, lower_, across, sdf)


SIDE = Chart((1, 0, 0), (0, 1, 0), (0, 0, 1), 0.33, (-1.36, 1.44), (0.1, 0.78))
NOSE = Chart((0, 1, 0), (1, 0, 0), (0, 0, 1), 1.40, (-0.46, 0.46), (0.28, 0.44), 0.35)  # front bumper, arch to arch
TAIL = Chart((0, -1, 0), (1, 0, 0), (0, 0, 1), 1.34, (-0.46, 0.46), (0.28, 0.44), 0.35)
TOP = Chart((0, 0, 1), (1, 0, 0), (0, 1, 0), 0.45, (-0.50, 0.50), (-1.15, 1.58))
FRONT = Chart((0, 1, 0), (1, 0, 0), (0, 0, 1), 1.36, (-0.46, 0.46), (0.25, 0.62))
BACK = Chart((0, -1, 0), (1, 0, 0), (0, 0, 1), 1.34, (-0.46, 0.46), (0.25, 0.80))
_c, _s = math.cos(math.radians(25)), math.sin(math.radians(25))
GATE = Chart((0, -_c, _s), (1, 0, 0), (0, _s, _c), 1.50, (-0.46, 0.46), (-0.40, 0.70))


def on_gate(uv, sdf=body):
    """(x, height along the tailgate's own slope) dropped onto it."""
    return GATE.lift(np.array(uv, float), sdf)


def panel(name, chart, outline, material, sdf=body, **k):
    return base.panel(name, chart, outline, material, sdf=sdf, **k)


def flank(us, offs, sdf=body):
    """Rows that follow the pressed line at the given heights above or below it."""
    us = np.asarray(us, float)
    return SIDE.lift(np.array([(u, swage(u) + o) for o in offs for u in us]), sdf)


def lip_rows(axle, radii, a0, a1, n):
    """Points on circles round a wheel, along the flare of its arch."""
    out = []
    for r in radii:
        for a in np.radians(np.linspace(a0, a1, n)):
            out.append((axle + r * math.cos(a), ARCH_C + r * math.sin(a)))
    return on_side(out)


def screen_point(u, t, S=None, wide=0.0):
    """Point on the windscreen (or tailgate glass): u -1..1 across, t 0..1 up."""
    S = S or SCREEN
    (y0, z0), (y1, z1) = S["foot"], S["head"]
    s = 1 if y0 > y1 else -1
    x = (S["w0"] + wide + (S["w1"] - S["w0"]) * t) * u
    return Vector((x, y0 + (y1 - y0) * t - s * S["bow"] * (x / 0.70) ** 2, z0 + (z1 - z0) * t))
