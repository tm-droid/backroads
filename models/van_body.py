"""The van's outer panels, doors, glass, roof and shut faces."""
import math
import random

from van_kit import *  # noqa: F403
from van_shape import *  # noqa: F403

LEFT = (-1, 0, 0.1)
COLS = [2.1, 1.95, 1.8, 1.7, 1.6, 1.45, 1.33, -0.5, -1.0, -1.3, -1.7, -2.05, -2.20, -2.34, -2.40, -2.46]
BENDS = [U1, U1 - 0.030, U1 - 0.060, U1 - 0.090, U2]


def band(c, grow, lo, n=22):
    return arch(c, lo, lo, grow, n)


def wings():
    e = JOIN - 0.0025
    out = [(e, 1.268), (e, 0.605)] + arch(AXLE_F, 0.605, 0.455) + [(DOOR_F + 0.0055, 0.455), (DOOR_F + 0.0055, 1.300), (1.30, 1.300), (1.42, 1.282), (1.52, 1.272), (1.62, 1.268)]
    lines = [band(AXLE_F, 1.075, 0.55), band(AXLE_F, 1.12, 0.55)]
    rows = ROWS[1:] + [1.02, 1.06, 1.14, 1.23, 1.262]
    p = panel(side, out, "Paint", rows=rows, cols=COLS[:7] + [2.0, 2.2, 1.25], lines=lines, want=LEFT, hem=(0.0025, 0.030))
    return emit("Wing", both(p))


def nose_panel():
    ps = [0.2, 0.4, 0.6, 0.72, 0.80, 0.83, 0.86, 0.885, 0.91, 0.935, 0.96, 0.98]
    e = PMAX - 0.0025
    out = [(-e, 1.024), (e, 1.024), (e, 1.268), (-e, 1.268)]
    p = panel(nose, out, "Paint", rows=[1.05, 1.08, 1.12, 1.16, 1.20, 1.235], cols=[0.0] + ps + [-q for q in ps], want=(0, 1, 0.4), hem=(0.0025, 0.026))
    # Lower valance, half hidden by the bumper
    low = panel(lambda q, z: face(q, z, 0.006 + 0.30 * max(0, 0.66 - z)), [(-e, 0.600), (e, 0.600), (e, 0.728), (-e, 0.728)], "Paint", rows=[0.66], cols=[0.0] + ps + [-q for q in ps], want=(0, 1, 0), hem=(0.0025, 0.026))
    return emit("NosePanel", p, low)


def scuttle_y(x):
    """Back edge of the bonnet."""
    return 1.668 - 0.105 * (abs(x) / 0.80) ** 2.2


def nose_edge(x):
    """Front edge of the bonnet: just behind the nose panel."""
    x = abs(x)
    lim = inner(NOSE_X0).x
    if x <= lim:
        return NOSE_Y - 0.060 * (x / NOSE_X0) ** 2 - 0.112 - 0.005
    a, b = inner(NOSE_X0), inner(PMAX)
    return a.y + (b.y - a.y) * min(1, (x - a.x) / (b.x - a.x)) - 0.005


def bonnet_panel():
    ys = [1.56, 1.75, 1.95, 2.12, 2.236]
    xe = lambda y: bonnet_edge(max(y, 1.60)) if y > 1.60 else bonnet_edge(1.60)  # noqa: E731
    front = [i * 0.1 for i in range(8)]
    right = [(xe(y), max(y, scuttle_y(xe(y)))) for y in ys]
    out = right + [(x, nose_edge(x)) for x in reversed(front)] + [(-x, nose_edge(x)) for x in front[1:]] + [(-a, b) for a, b in reversed(right)]
    out += [(-x, scuttle_y(x)) for x in reversed(front)] + [(x, scuttle_y(x)) for x in front[1:]]
    surf = lambda x, y: V((x, y, top(x, y)))  # noqa: E731
    xs = [s * a for a in (0.300, 0.310, 0.320, 0.330, 0.15, 0.50, 0.68) for s in (-1, 1)] + [0]
    skin = panel(surf, out, "Paint", rows=[1.75, 1.85, 1.95, 2.02, 2.08, 2.14, 2.20], cols=xs, want=(0, 0, 1), hem=(0.0025, 0.024))
    shrink = [(x * 0.982, 1.95 + (y - 1.95) * 0.965) for x, y in out]
    back_ = panel(lambda x, y: surf(x, y) - V((0, 0, 0.020)), shrink, "Paint", rows=[1.85, 2.08], cols=[-0.4, 0, 0.4], want=(0, 0, -1), hem=(0.001, 0.001))
    ribs = []
    for a, b in (((-0.66, 1.64), (0.66, 1.64)), ((-0.70, 1.66), (-0.66, 2.18)), ((0.70, 1.66), (0.66, 2.18)), ((-0.66, 2.20), (0.66, 2.20)), ((-0.36, 1.66), (-0.20, 2.18)), ((0.36, 1.66), (0.20, 2.18))):
        path = [surf(a[0] + (b[0] - a[0]) * i / 3, a[1] + (b[1] - a[1]) * i / 3) - V((0, 0, 0.021)) for i in range(4)]
        ribs.append(hat(path, [V((0, 0, -1))] * 4, 0.055, 0.015, "Paint"))
    latch = [box((0.08, 0.03, 0.03), T((0, 2.245, top(0, 2.245) - 0.045)), "Steel", 0.003), tube([(0, 2.245, 1.05), (0, 2.245, 1.015), (0, 2.267, 1.010), (0, 2.267, 1.035)], 0.005, "Steel", 6, smooth=False)]
    pad = grid(lambda x, y: surf(x, y) - V((0, 0, 0.0375)), [-0.5, -0.25, 0, 0.25, 0.5], [1.72, 1.85, 1.97, 2.08], "Insulation", (0, 0, -1))
    emit("Bonnet", skin, back_, ribs, latch, pad, pivot=(0, 1.60, 1.225), axis="x", open_deg=55)


def cowl():
    """Black louvred scuttle between bonnet and glass, with the washer jets."""
    def surf(x, t):
        a = V((x, scuttle_y(x) - 0.006, top(x, scuttle_y(x)) - 0.004))
        b = screen(max(-1, min(1, x / 0.845)), 0) + V((0, 0.002, -0.004))
        return a.lerp(b, t)

    xs = [-0.80, -0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6, 0.80]
    o = [panel(surf, [(x, 0.0) for x in xs] + [(x, 1.0) for x in reversed(xs)], "PlasticBlack", cols=xs[1:-1], want=(0, 0, 1), hem=(0.002, 0.012))]
    for i in range(46):  # louvres
        x = -0.72 + i * 0.032
        if min(abs(x + 0.58), abs(x - 0.06), abs(x - 0.30), abs(x + 0.30)) < 0.03:
            continue
        p, q = surf(x, 0.16), surf(x, 0.80)
        n = V((0, 0.25, 1)).normalized()
        w = V((0.0065, 0, 0))
        o.append(flat([p - w + n * 0.0012, q - w + n * 0.0012, q + w + n * 0.0012, p + w + n * 0.0012], "Void", n))
    for s in (-1, 1):
        p = surf(s * 0.30, 0.35)
        o.append(box((0.024, 0.020, 0.010), T(p + V((0, 0, 0.005))) @ R(-12, "X"), "PlasticBlack", 0.003, "-z"))
        o.append(box((0.006, 0.002, 0.003), T(p + V((0, -0.0105, 0.007))), "Steel", 0))
    under = sheet([[(x, y - 0.10 * (abs(x) / 0.8) ** 2, z) for x in (-0.86, -0.4, 0, 0.4, 0.86)] for y, z in ((1.665, 1.215), (1.655, 1.150), (1.50, 1.150))], "Void", (0, 0.4, 1))
    # Corner pieces close the seam between wing, pillar and glass
    emit("Cowl", o, under)


def quarter_outline(front, z0=0.472):
    """Side panel from its front edge back to the rear door opening, as (u, z)."""
    e = U3 + 0.0
    tops = 1.918
    return [(front, tops), (front, z0)] + arch(AXLE_R, z0, z0) + [(-2.45, z0), (U1, z0 + 0.012), (U2, z0 + 0.05), (e, z0 + 0.06), (e, tops)]


LAMP_X, LAMP_Z, LAMP_W, LAMP_H = 0.8285, 1.120, 0.112, 0.390


def side_panels():
    lamp = [(tail_u(-(-x), z + LAMP_Z), z + LAMP_Z) for x, z in ((a + LAMP_X, b) for a, b in rrect(LAMP_W, LAMP_H, 0.014, 2))]
    lines = [band(AXLE_R, 1.075, 0.50), band(AXLE_R, 1.12, 0.50)]
    seam = pressed(-1.02, -2.36)
    kw = dict(cols=COLS[7:] + BENDS, want=(-1, -0.5, 0), hem=(0.0025, 0.022), hole_hem=(0.002, 0.024))
    surf = lambda u, z: tail(u, z) + V((0.0045 * dished(u, z, -1.02, -2.36), 0, 0))  # noqa: E731
    slot = [(a, b) for a, b in rounded([(-0.845, 0.944), (-2.235, 0.944), (-2.235, 0.986), (-0.845, 0.986)], 0.008, 2)]
    right = panel(surf, quarter_outline(SLIDE_B - 0.0055), "Paint", holes=[lamp, slot], rows=ROWS + UPPER, lines=lines + seam, **kw).mirrored()
    fuel = [(a - 0.560, b + 0.800) for a, b in rrect(0.180, 0.170, 0.024, 3)]
    seam2 = pressed(0.02, -1.10) + seam
    surf2 = lambda u, z: tail(u, z) + V((0.0045 * max(dished(u, z, -1.02 - 0.18, -2.36), dished(u, z, 0.10, -1.02)), 0, 0))  # noqa: E731
    seam2 = pressed(0.10, -1.02) + pressed(-1.20, -2.36)
    left = panel(surf2, quarter_outline(DOOR_B - 0.0055), "Paint", holes=[lamp, fuel], rows=ROWS + UPPER, lines=lines + seam2, **kw)
    # Fuel flap, its cup and cap
    door = panel(side, [(a * 0.955 - 0.560, b * 0.95 + 0.800) for a, b in rrect(0.180, 0.170, 0.024, 3)], "Paint", want=LEFT, hem=(0.002, 0.012))
    emit("FuelDoor", door, box((0.010, 0.030, 0.014), T((-0.990, -0.632, 0.800)), "Paint", 0.003), pivot=(-0.985, -0.468, 0.800), axis="z", axis_dir=(0, 0, 1), open_deg=-110)
    cup = [box((0.004, 0.20, 0.19), T((-0.935, -0.560, 0.800)), "Paint", 0), lathe([(0.044, 0), (0.044, 0.008), (0.036, 0.010), (0.034, 0.022), (0, 0.023)], look((-0.934, -0.560, 0.800), (-1, 0, 0)), "PlasticBlack", 14), box((0.012, 0.052, 0.010), T((-0.962, -0.560, 0.800)), "PlasticBlack", 0.003)]
    # Steel channel the sliding door runs in
    y0, y1 = -0.835, -2.245
    xf = lambda y: flank(y, 0.965)  # noqa: E731
    prof = lambda y: [(xf(y) - 0.012, 0.990), (xf(y) - 0.050, 0.990), (xf(y) - 0.050, 0.940), (xf(y) - 0.012, 0.940)]  # noqa: E731
    track = sheet([[(x, y, z) for x, z in prof(y)] for y in (y0, -1.3, -1.8, y1)], "Track", lambda p: V((1, 0, (0.965 - p.z) * 20)), 20)
    lip = [box((0.004, abs(y1 - y0), 0.007), T(((xf(y0) + xf(y1)) / 2 - 0.022, (y0 + y1) / 2, z)), "Steel", 0) for z in (0.948, 0.982)]
    end = flat([(xf(y1) - 0.012, y1, 0.990), (xf(y1) - 0.05, y1, 0.990), (xf(y1) - 0.05, y1, 0.940), (xf(y1) - 0.012, y1, 0.940)], "Track", (0, 1, 0))
    stop = box((0.026, 0.030, 0.030), T((xf(y1) - 0.034, y1 + 0.02, 0.965)), "Rubber", 0.005)
    emit("BodySideL", left, cup)
    emit("BodySideR", right, track, lip, end, stop)
    # Sills under the doors
    s = lambda y0, y1: panel(lambda y, z: side(y, z) + V((0.004 + 0.3 * max(0, 0.50 - z), 0, 0)), [(y0, 0.452), (y1, 0.452), (y1, 0.5285), (y0, 0.5285)], "Paint", rows=[0.50], want=LEFT, hem=(0.003, 0.03))  # noqa: E731
    emit("Sill", s(DOOR_F + 0.03, DOOR_B - 0.0055), s(DOOR_F + 0.03, SLIDE_B - 0.0055).mirrored())


def dished(y, z, a, b):
    """1 inside a large pressed panel above the waist, easing to 0 over a soft edge."""
    d = min(min(a - y, y - b), min(z - 1.13, 1.835 - z))
    return step(0.0, 0.016, d)


def pressed(a, b):
    """The crease lines of that pressing."""
    out = []
    for g in (0.0, 0.008, 0.016):
        out.append([(a - g, 1.13 + g), (b + g, 1.13 + g), (b + g, 1.835 - g), (a - g, 1.835 - g), (a - g, 1.13 + g)])
    return out


def roof_panel():
    a = [0, 0.13, 0.268, 0.29, 0.342, 0.364, 0.45, 0.585, 0.606, 0.658, 0.680, 0.76, 0.83, 0.885, 0.93, 0.965, 0.988, 1.0]
    a = [-q for q in a[:0:-1]] + a
    a = sorted(set(a) | {0.026, 0.048, -0.026, -0.048} - {0.0})
    ys = [1.0]
    back_ = [-2.575, -2.570, -2.552, -2.520, -2.46, -2.40, -2.32, -1.0, 0.22, 0.32]
    rows = []
    for y in back_:
        rows.append([roof(q, y) for q in a])
    for k in (0.20, 0.45, 0.66, 0.82, 0.93, 1.0):  # lines that follow the bowed front edge
        rows.append([roof(q, 0.32 + (roof_front(q) - 0.32) * k) for q in a])
    skin = sheet(rows, "Paint", (0, 0, 1), 80)
    # Rain gutter from the foot of the pillar, up over the doors and along to the tail
    path = [side(y, s) + V((-0.010, 0.006, 0.0)) for y, s in ((0.905, 1.835), (0.862, 1.890))]
    path += [V((-0.834, y, 1.918)) for y in (0.80, 0.4, -0.4, -1.4, -2.3)] + [V((-0.830, -2.50, 1.918)), V((-0.812, -2.560, 1.918))]
    n = [V((-0.7, 0.0, 0.7)).normalized()] * len(path)
    gutter = strip(path, n, [(-0.012, -0.010), (-0.013, 0.010), (-0.009, 0.010), (-0.005, 0.0), (0.004, 0.0), (0.008, 0.012), (0.012, 0.012), (0.012, -0.012)], "Paint", caps=True)
    lip = strip([V((x, -2.578 - 0.004 * (1 - (x / 0.8) ** 2), 1.925)) for x in (-0.80, -0.4, 0, 0.4, 0.80)], [V((0, -0.8, 0.6)).normalized()] * 5, [(-0.010, -0.012), (-0.010, 0.010), (-0.004, 0.012), (0.004, 0.012), (0.010, 0.010), (0.010, -0.012)], "Paint", caps=True)
    us = [-1, -0.96, -0.9, -0.8, -0.65, -0.45, -0.22, 0, 0.22, 0.45, 0.65, 0.8, 0.9, 0.96, 1]  # the glass has the same points, so its seal stays under this edge
    front = strip([screen(u, 1.0) + V((0, 0.0, 0.006)) for u in us], [V((0, 0.7, 0.7)).normalized()] * len(us), [(-0.006, -0.010), (-0.005, 0.006), (0.010, 0.006), (0.016, -0.010)], "Paint")
    emit("Roof", skin, both(gutter), lip, front)


def slope(t):
    """Front edge of the door above the waist, foot (t = 0) to gutter (t = 1)."""
    return DOOR_F + 0.005 + (0.862 - DOOR_F) * t, WAIST + (1.893 - WAIST) * t


def pillars():
    """Windscreen pillars: broad at the foot, running up into the gutter."""
    def surf(q, t):
        y, s = slope(t)
        a = side(y, s)
        b = screen(-1, t) + V((-0.002, 0, 0.002))
        c = V((a.x + 0.012 + 0.012 * t, b.y - 0.018, (a.z + b.z) / 2 + 0.010))
        return a * (1 - q) ** 2 + c * 2 * q * (1 - q) + b * q * q

    qs = [0, 0.08, 0.25, 0.42, 0.58, 0.72, 0.86, 1.0]
    p = grid(surf, qs, [-0.06, 0.0, 0.15, 0.35, 0.55, 0.75, 0.90, 1.02], "Paint", (-1, 0.6, 0.2))
    ts = [-0.06, 0.2, 0.5, 0.8, 1.02]
    # Turned edges by the door and under the glass
    p.add(sheet([[surf(0, t) for t in ts], [surf(0, t) + V((0.030, 0.004, 0)) for t in ts]], "Paint", (0, -1, -0.3)))
    emit("PillarAOut", both(p))


def windscreen():
    us = [-1, -0.96, -0.9, -0.8, -0.65, -0.45, -0.22, 0, 0.22, 0.45, 0.65, 0.8, 0.9, 0.96, 1]
    ts = [0, 0.25, 0.5, 0.75, 1]
    glass = grid(screen, us, ts, "Glass", (0, 1, 0.8))
    inner_ = grid(lambda u, t: screen(u, t) + V((0, -0.005, -0.004)), us, ts, "Glass", (0, -1, -0.8))
    loop = [screen(u, 0) for u in us] + [screen(1, t) for t in ts[1:]] + [screen(u, 1) for u in us[-2::-1]] + [screen(-1, t) for t in ts[-2:0:-1]]
    nrm = [V((0.45 * p.x, 0.72, 0.66)).normalized() for p in loop]
    seal = strip(loop, nrm, [(-0.014, -0.010), (-0.014, 0.003), (-0.006, 0.0065), (0.006, 0.0065), (0.014, 0.002), (0.014, -0.010)], "Rubber", loop=True)
    band_ = grid(lambda u, t: screen(u, t) + V((0, 0.001, 0.001)), us, [0.89, 0.99], "GlassTint", (0, 1, 0.8))
    emit("Windscreen", glass, inner_)
    emit("WindscreenSeal", seal)
    emit("SunBand", band_)


def liners():
    o = []
    for c, deep, zl in ((AXLE_F, 0.560, 0.46), (AXLE_R, 0.655, 0.46)):
        prof = arch(c, zl, zl, 1.012, 14)
        skin = [-side(y, z).x - 0.010 for y, z in prof]
        rows = [[(-min(x, k), y, z) for k, (y, z) in zip(skin, prof)] for x in (0.99, 0.90, deep)]
        o.append(sheet(rows, "Underbody", lambda p, c=c: V((0, c - p.y, HUB - p.z))))
        wall = [(-deep, y, z) for y, z in (prof if c < 0 else arch(c, 0.56, 0.56, 1.012, 14))]
        o.append(flat(wall, "Underbody", (-1, 0, 0)))
    emit("WheelLiner", both(Mesh().add(o)))


# ---------------------------------------------------------------- doors
def shrink(out, c, d):
    c = V(c)
    return [tuple(V(p) + (c - V(p)).normalized() * d) for p in out]


FRONT_DOOR = rounded([(DOOR_F, 0.535), (DOOR_F, WAIST), (0.862, 1.893), (DOOR_B, 1.893), (DOOR_B, 0.535)], [0.05, 0.05, 0.045, 0.040, 0.030], 3)
WINDOW = rounded([(1.120, 1.288), (0.836, 1.838), (0.318, 1.838), (0.318, 1.288)], [0.030, 0.050, 0.045, 0.030], 3)


def follow(out, zs):
    """Give long uprights points of their own at these heights, so they follow the lean-in of the body."""
    o = []
    for a, b in zip(out, out[1:] + out[:1]):
        o.append(a)
        if abs(b[1] - a[1]) > 0.4:
            for z in zs if b[1] > a[1] else zs[::-1]:
                if min(a[1], b[1]) + 0.05 < z < max(a[1], b[1]) - 0.05:
                    o.append((a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]), z))
    return o


def inboard(y, s):
    """Inner face of a side door: upright below the waist, following the glass above."""
    k = step(1.05, 1.27, s)
    return V((-(0.885 * (1 - k) + (flank(y, s) - 0.045) * k), y, s))


def front_door():
    """Left front door shell, before trim: skin, inner frame, window rubbers."""
    pull = [(a + 0.355, b + 1.100) for a, b in rrect(0.150, 0.058, 0.012, 2)]
    skin = panel(side, FRONT_DOOR, "Paint", holes=[WINDOW, pull], rows=ROWS + [WAIST, 1.48, 1.66], cols=[0.55, 0.9], want=LEFT, hem=(0.0025, 0.036), hole_hem=(0.002, 0.018))
    shell = panel(inboard, shrink(FRONT_DOOR, (0.68, 1.15), 0.010), "Paint", holes=[WINDOW], rows=[1.05, 1.10, 1.15, 1.20, 1.27, 1.48, 1.66], want=(1, 0, 0), hem=(0.0025, 0.062), hole_hem=(0.002, 0.024))
    edge = follow(WINDOW, (1.48, 1.66))
    a = strip([side(y, s) + V((0.004, 0, 0)) for y, s in edge], [V((-0.95, 0, 0.3)).normalized()] * len(edge), [(-0.011, -0.010), (-0.011, 0.003), (-0.003, 0.006), (0.007, 0.004), (0.007, -0.010)], "Rubber", loop=True)
    b = strip([inboard(y, s) - V((0.004, 0, 0)) for y, s in edge], [V((0.95, 0, -0.3)).normalized()] * len(edge), [(-0.008, -0.010), (-0.008, 0.002), (0.004, 0.003), (0.006, -0.010)], "Rubber", loop=True)
    return Mesh().add(skin, shell, a, b)


SLIDE_DOOR = rounded([(SLIDE_F, 0.535), (SLIDE_F, 1.893), (SLIDE_B, 1.893), (SLIDE_B, 0.535)], [0.035, 0.040, 0.040, 0.035], 3)
SLIDE_DIR = V((0.115, -1.0, 0.0))  # right side: out as it goes back
SLIDE_RUN = 1.05


def slide_frame(y, s):
    """Pressed inner frame of the sliding door: deep recesses above and below a waist bar."""
    p = inboard(y, s)
    a = min(SLIDE_F - 0.10 - y, y - SLIDE_B - 0.10)
    lo = step(0, 0.022, min(a, s - 0.66, 1.015 - s))
    hi = step(0, 0.022, min(a, s - 1.20, 1.80 - s))
    p.x -= 0.020 * max(lo, hi)
    return p


def sliding_door():
    mid = (SLIDE_F + SLIDE_B) / 2
    pull = [(a + 0.085, b + 1.100) for a, b in rrect(0.150, 0.058, 0.012, 2)]
    seam = pressed(SLIDE_F - 0.075, SLIDE_B + 0.075)
    skin = panel(lambda y, z: side(y, z) + V((0.0045 * dished(y, z, SLIDE_F - 0.075, SLIDE_B + 0.075), 0, 0)), SLIDE_DOOR, "Paint", holes=[pull], rows=ROWS + UPPER, cols=[mid], lines=seam, want=LEFT, hem=(0.0025, 0.036), hole_hem=(0.002, 0.018))
    lines = []
    for lo, hi in ((0.66, 1.015), (1.20, 1.80)):
        for g in (0.0, 0.011, 0.022):
            y0, y1 = SLIDE_B + 0.10 + g, SLIDE_F - 0.10 - g
            lines.append([(y0, lo + g), (y1, lo + g), (y1, hi - g), (y0, hi - g), (y0, lo + g)])
    ports = [[(a + mid + d, b + 0.835) for a, b in oval(0.20, 0.17)] for d in (-0.24, 0.24)] + [[(a + mid, b + 1.108) for a, b in oval(0.16, 0.055, 3)]]
    frame = panel(slide_frame, shrink(SLIDE_DOOR, (mid, 1.2), 0.010), "Paint", holes=ports, rows=[1.05, 1.12, 1.27, 1.45, 1.65], lines=lines, want=(1, 0, 0), hem=(0.0025, 0.058), hole_hem=(0.003, 0.018))
    dark = grid(lambda y, s: side(y, s) + V((0.020, 0, 0)), [SLIDE_B + 0.05, SLIDE_F - 0.05], [0.60, 0.76, 0.9, 1.05, 1.19], "Void", (1, 0, 0))
    return Mesh().add(skin, frame, dark)


BACK_DOOR = rounded([(0.0035, 0.612), (0.745, 0.612), (0.745, 1.890), (0.0035, 1.890)], [0.012, 0.045, 0.060, 0.012], 3)
BACK_WIN = rounded([(0.105, 1.300), (0.655, 1.300), (0.655, 1.795), (0.105, 1.795)], 0.060, 4)


def back_skin(x, z):
    """Outside of a rear door: flat, with the pressed frame round the glass and a panel for the plate."""
    p = back(x, z)
    p.y += 0.004 * (step(CHANNEL[0], CHANNEL[1], z) - step(CHANNEL[2], CHANNEL[3], z))
    return p


def back_inner(x, z):
    k = step(0, 0.022, min(x - 0.10, 0.665 - x, z - 0.70, 1.165 - z))
    p = back(x, z)
    return V((x, p.y + 0.052 - 0.018 * k, z))


def back_door(pull=False):
    """Right rear door without its fittings (mirror it for the left)."""
    n = (0, -1, 0.1)
    skin = panel(back_skin, BACK_DOOR, "Paint", holes=[BACK_WIN] + ([[(a + 0.108, b + 1.105) for a, b in rrect(0.150, 0.058, 0.012, 2)]] if pull else []), rows=[CHANNEL[0], CHANNEL[1], CHANNEL[2], CHANNEL[3], 1.10, 1.2, 1.45, 1.65], cols=[0.35], want=n, hem=(0.0025, 0.034), hole_hem=(0.003, 0.016))
    lines = [[(0.10 + g, 0.70 + g), (0.665 - g, 0.70 + g), (0.665 - g, 1.165 - g), (0.10 + g, 1.165 - g), (0.10 + g, 0.70 + g)] for g in (0, 0.011, 0.022)]
    ports = [[(a + x, b + z) for a, b in oval(w, h, 3)] for x, z, w, h in ((0.235, 1.03, 0.13, 0.13), (0.50, 1.03, 0.17, 0.10), (0.255, 0.82, 0.18, 0.11), (0.52, 0.82, 0.12, 0.11))]
    frame = panel(back_inner, shrink(BACK_DOOR, (0.37, 1.25), 0.010), "Paint", holes=[BACK_WIN] + ports, rows=[1.2, 1.45, 1.65], lines=lines, want=(0, 1, 0), hem=(0.0025, 0.030), hole_hem=(0.003, 0.016))
    dark = sheet([[back(x, z) + V((0, 0.014, 0)) for x in (0.08, 0.68)] for z in (0.68, 1.18)], "Void", (0, 1, 0))
    path = [back(x, z) + V((0, -0.001, 0)) for x, z in BACK_WIN]
    seal = strip(path, [V((0, -1, 0.09)).normalized()] * len(path), [(-0.016, -0.018), (-0.016, 0.004), (-0.006, 0.008), (0.006, 0.007), (0.013, 0.002), (0.013, -0.018)], "Rubber", loop=True)
    path = [back(x, z) + V((0, 0.053, 0)) for x, z in BACK_WIN]
    seal2 = strip(path, [V((0, 1, -0.09)).normalized()] * len(path), [(-0.010, -0.010), (-0.010, 0.003), (0.006, 0.003), (0.010, -0.010)], "Rubber", loop=True)
    mid = back(0.38, 1.547)
    reveal = sheet([[back(x, z) + V((0, d, 0)) for x, z in BACK_WIN + BACK_WIN[:1]] for d in (0.008, 0.046)], "Paint", lambda p: V((mid.x - p.x, 0, mid.z - p.z)))
    pane = [back(x, z) + V((0, 0.010, 0)) for x, z in BACK_WIN]
    glass = Mesh().add(flat(pane, "Glass", (0, -1, 0)), flat([p + V((0, 0.004, 0)) for p in pane], "Glass", (0, 1, 0)))
    return Mesh().add(skin, frame, dark, seal, seal2, reveal), glass


# ---------------------------------------------------------------- shut faces
def around(surf, loop, d, prof, mat="Paint", seal=None, closed=True):
    """Rabbet round a door opening. prof lists (depth along d, distance in towards the middle); seal is one such point."""
    d = V(d)
    a = [surf(*p) for p in loop]
    mid = sum(a, V((0, 0, 0))) / len(a)

    def at(p, depth, in_):
        q = mid - p
        q -= d * q.dot(d)
        return p + d * depth + q.normalized() * in_

    rows = [[at(p, *k) for p in a] for k in prof]
    if closed:
        rows = [r + r[:1] for r in rows]
    o = []
    for r0, r1, k0, k1 in zip(rows, rows[1:], prof, prof[1:]):
        out = -d if abs(k1[0] - k0[0]) < 1e-6 else None
        o.append(sheet([r0, r1], mat, (lambda p, out=out: out) if out else (lambda p: mid - p), 60))
    if seal:
        o.append(tube([at(p, *seal) for p in a + a[:1]], 0.0095, "Rubber", 3, smooth=False, caps=False))
    return o


def frames():
    """Openings behind the doors, posts and steps: what shows when a door is open."""
    grown = lambda out, c, d: follow(shrink(out, c, -d), (1.36, 1.62))  # noqa: E731
    o = []
    door = grown(FRONT_DOOR, (0.68, 1.15), 0.004)
    f = Mesh().add(around(side, door, (1, 0, 0), [(0.012, 0), (0.106, 0), (0.106, 0.036), (0.138, 0.036)], seal=(0.100, 0.022)))
    o.append(both(f))
    slide = grown(SLIDE_DOOR, (-0.30, 1.2), 0.004)
    o.append(Mesh().add(around(side, slide, (1, 0, 0), [(0.012, 0), (0.106, 0), (0.106, 0.036), (0.138, 0.036)], seal=(0.100, 0.022))).mirrored())
    # Rear opening
    tailo = [(0.0, 0.606)] + [(x * 1.006, z) for x, z in grown(BACK_DOOR, (0.0, 1.25), 0.005) if x > 0.2] + [(0.0, 1.897)]
    tailo = tailo + [(-x, z) for x, z in reversed(tailo[1:-1])]
    o += around(back, tailo, (0, 1, 0), [(0.012, 0), (0.062, 0), (0.062, 0.030), (0.092, 0.030)], seal=(0.056, 0.018))
    # Dark fillers standing in the shut lines so that no daylight shows
    def filler(surf, loop, c, inward, w=0.016, closed=True):
        c = V(c)
        rows = []
        for q in loop + loop[: int(closed)]:
            d = (V(q) - c).normalized() * w
            rows.append([surf(q[0] + k * d.x, q[1] + k * d.y) + V(inward) * 0.034 for k in (-1, 1)])
        return [sheet(rows, "Rubber", V(inward) * -k) for k in (1, -1)]

    o.append(both(Mesh().add(filler(side, door, (0.68, 1.15), (1, 0, 0)))))
    o.append(Mesh().add(filler(side, slide, (-0.30, 1.2), (1, 0, 0))).mirrored())
    o.append(both(Mesh().add(filler(back, [(0.0, 0.609)] + [(x, z) for x, z in grown(BACK_DOOR, (0.37, 1.25), 0.003) if x > 0.2] + [(0.0, 1.893)], (0.37, 1.25), (0, 1, 0), 0.014, False))))
    # Hinge post, with the hinges and check strap of each front door
    h = [box((0.100, 0.034, 0.64), T((-0.880, 1.226, 0.89)), "Paint", 0.008)]
    for z in (0.70, 1.12):
        h.append(cyl((-0.945, 1.212, z - 0.045), (-0.945, 1.212, z + 0.045), 0.009, "Steel", 8))
        h.append(box((0.045, 0.045, 0.062), T((-0.922, 1.222, z)), "Paint", 0.003))
    h.append(box((0.020, 0.018, 0.045), T((-0.900, DOOR_B - 0.012, 1.00)), "Steel", 0.004))  # striker
    h.append(box((0.10, 0.93, 0.010), T((-0.895, 0.72, 0.570)), "Steel", 0.002))  # tread plate
    for i in range(3):
        h.append(box((0.070, 0.86, 0.003), T((-0.875, 0.72, 0.576)) @ T((-0.028 + i * 0.028, 0, 0)) @ Matrix.Scale(0.12, 4, (1, 0, 0)), "Steel", 0, "-z"))
    o.append(both(Mesh().add(h)))
    post = [[side(y, z) + V((k, 0, 0)) for y, k in ((0.279, 0.138), (0.200, 0.138))] for z in (0.60, 0.95, 1.10, 1.36, 1.62, 1.90)]
    o.append(both(sheet(post, "Paint", (1, 0, 0))))
    # Step well at the sliding door
    y0, y1 = SLIDE_B + 0.02, SLIDE_F - 0.02
    o.append(box((0.235, y1 - y0, 0.010), T((0.845, (y0 + y1) / 2, 0.560)), "Steel", 0.002))
    o.append(flat([(0.728, y0, 0.560), (0.728, y1, 0.560), (0.728, y1, 0.662), (0.728, y0, 0.662)], "Paint", (1, 0, 0)))
    for i in range(6):
        o.append(box((0.006, y1 - y0 - 0.06, 0.004), T((0.760 + i * 0.030, (y0 + y1) / 2, 0.566)), "Rubber", 0, "-z"))
    # Panel under the rear doors, between them and the bumper
    o.append(panel(lambda x, z: back(x, z) + V((0, 0.006, 0)), [(-0.775, 0.470), (0.775, 0.470), (0.775, 0.606), (-0.775, 0.606)], "Paint", rows=[0.53], want=(0, -1, 0), hem=(0.003, 0.02)))
    # Post behind the sliding door
    c = [[V((abs(side(y, z).x) - k, y, z)) for y, k in ((SLIDE_B + 0.036, 0.138), (SLIDE_B - 0.050, 0.138), (SLIDE_B - 0.085, 0.040))] for z in (0.60, 0.95, 1.10, 1.36, 1.62, 1.90)]
    o.append(sheet(c, "Paint", (-1, -0.3, 0), 40))
    # Lower door runner and the middle one's roller plate
    o.append(box((0.030, y1 - y0, 0.020), T((0.930, (y0 + y1) / 2, 0.575)), "Track", 0.003))
    emit("DoorFrame", o)


def outside():
    wings()
    nose_panel()
    bonnet_panel()
    cowl()
    side_panels()
    roof_panel()
    pillars()
    windscreen()
    liners()
    frames()
