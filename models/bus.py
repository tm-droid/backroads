"""A 65-seat yellow school bus, bonnet in front, about 1990, for traffic. Our own design. Origin on the ground midway
between the axles, driver on the left (x < 0).
Run: blender -b --factory-startup -P models/bus.py -- <outdir>"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)

from truck_kit import *  # noqa: E402, F403
from kit import mat  # noqa: E402

paints(body=(232, 150, 20))
mat("BusShade", (212, 136, 19), 0.6)
mat("GrilleGrey", (118, 120, 122), 0.5)
mat("StopRed", (172, 20, 24), 0.45)
for side in "LR":  # the red warning lamps, left and right, flash in turn; so do the upper and lower one on the stop arm
    mat("LampWarn" + side, (150, 14, 14), 0.15)
    MATS["LampWarn" + side]["tile"] = 0.35  # the usual size, but written down: the exporter then keeps them apart on the arm too
    mat("LampSoon" + side, (222, 112, 14), 0.15)  # the amber ones beside them flash before the stop

Y = "PaintLower"
W, GUTTER = 1.22, 2.46
YF, YB, RF, RB = 2.50, -6.50, 0.12, 0.12  # front and back walls, and how round their edges are
AXF, AXR, TR, TW, RIM = 3.25, -3.25, 0.49, 0.262, 0.286
ARCH = 0.585
SILL, HEAD, PITCH = 1.72, 2.40, 0.70
ROWS = [0.97 - PITCH * i for i in range(11)]
DOOR = (1.41, 2.15, 0.47, 2.40)
RAIL_TOP, RAIL_MID, RAIL_LOW = 1.625, 1.20, 0.665


def front(x, z):
    return YF - 0.07 * (x / 1.1) ** 2 - 0.12 * max(0.0, z - 1.68)


def back(x, z):
    return YB


def crown(y):
    return 0.63 - 0.15 * step(1.3, 2.55, y) - 0.05 * step(-5.8, -6.6, y)


def outline(y, low):
    """Left to right over the roof."""
    h, n, p = crown(y), 6, 2 / 2.3
    arc = [(W * math.cos(t) ** p, GUTTER + h * math.sin(t) ** p) for t in (math.pi / 2 * i / n for i in range(n))] + [(0.0, GUTTER + h)]
    half = [(W, low), (W, 0.95), (W, 1.7)] + arc
    return [(-a, b) for a, b in half] + [(a, b) for a, b in reversed(half[:-1])]


def normals(line):
    n = [across(line, i) for i in range(len(line))]
    for i in range(4):
        n[i], n[-1 - i] = V((-1, 0, 0)), V((1, 0, 0))
    return n


def dirt(p, n):
    """Road spray low down, worst behind the wheels."""
    s = 0.12 + 0.88 * step(0.42, 1.15, p.z)
    for y in (AXR, AXF):
        s -= 0.25 * step(1.3, 0.5, abs(p.y - (y - 0.9))) * step(1.2, 0.6, p.z)
    return max(0.0, s)


def on_front(x, z, lift=0.0):
    e = 0.004
    n = V((-(front(x + e, z) - front(x - e, z)) / (2 * e), 1, -(front(x, z + e) - front(x, z - e)) / (2 * e))).normalized()
    return look(V((x, front(x, z), z)) + n * lift, n)


def on_back(x, z, lift=0.0):
    return look((x, YB - lift, z), BACK)


def rubber(points, normal, wide, out, mat_="Seal"):
    """Black strip lying over the edge of an opening."""
    p = [V(q) for q in points]
    return strip(p, [V(normal)] * len(p), [(-wide * 0.5, 0.0), (-wide * 0.1, out), (wide * 0.5, -0.002)], mat_, loop=True, angle=40)


def shell():
    fl = outline(2.3, 0.42)
    nose, first, rest_f = corner(fl, normals(fl), front, RF, 1, Y)
    bl = outline(YB, 0.50)
    tail, last, rest_b = corner(bl, normals(bl), back, RB, -1, Y)
    # Roof: yellow ends, white between
    k = 3
    ys = [-5.95, -3.5, -1.05, 1.32]
    P, N = [last[k:-k]], [normals(bl)[k:-k]]
    for y in (-6.2, *ys, 1.7, 2.05):
        l = outline(y, 0.5)
        a, b = outline(y - 0.05, 0.5), outline(y + 0.05, 0.5)
        P.append([(x, y, z) for x, z in l[k:-k]])
        nn = normals(l)
        N.append([(n - V((0, (b[i][1] - a[i][1]) / 0.1 * n.z, 0))).normalized() for i, n in enumerate(nn)][k:-k])
    P.append(first[k:-k])
    N.append(normals(fl)[k:-k])
    cols = len(P[0]) - 1
    white = lambda j, i: "RoofWhite" if 2 <= j <= 4 and 2 <= i < cols - 2 else Y  # noqa: E731
    roof = skin(P, N, white)
    # Front wall and back wall
    screen_ = rect(0, 2.075, 2.02, 0.645, 0.07, 2)
    wall = panel(lambda x, z: V((x, front(x, z), z)), rest_f, Y, holes=[screen_], rows=[1.68, 2.46], cols=[-0.55, 0, 0.55], want=(0, 1, 0), hem=(0, 0), hole_hem=(0, 0.03))
    door = rect(0, 1.52, 0.965, 1.625, 0.045, 1)
    side_w = [rect(s * 0.795, 1.95, 0.45, 0.58, 0.06, 2) for s in (-1, 1)]
    rear = panel(lambda x, z: V((x, YB, z)), rest_b, Y, holes=[door, *side_w], rows=[0.95, 2.46], want=(0, -1, 0), hem=(0, 0), hole_hem=(0, 0.03))
    leaf = panel(lambda x, z: V((x, YB - 0.014, z)), rect(0, 1.52, 0.935, 1.595, 0.035, 1), Y, holes=[rect(0, 1.95, 0.70, 0.58, 0.06, 2), rect(0, 1.205, 0.70, 0.37, 0.06, 2)], rows=[0.95], want=(0, -1, 0), hem=(0.004, 0.045), hole_hem=(0, 0.03))
    # Sides
    arc = [(AXR + ARCH * math.cos(a), TR + ARCH * math.sin(a)) for a in (math.pi - 0.02 - (math.pi - 0.04) * i / 12 for i in range(13))]
    fe = lambda z: front(W, z) - RF  # noqa: E731
    line = [(YB + RB, 0.50)] + arc + [(1.27, 0.50), (1.35, 0.42), (fe(0.42), 0.42), (fe(1.68), 1.68), (fe(GUTTER), GUTTER), (YB + RB, GUTTER)]
    holes = [rect(y, (SILL + HEAD) / 2, 0.60, HEAD - SILL) for y in ROWS]
    kw = dict(rows=[0.66, 0.86, 1.10], hem=(0, 0), hole_hem=(0, 0.035))
    left = panel(lambda y, z: V((-W, y, z)), line, Y, holes=holes + [rect(1.80, 2.03, 0.70, 0.74)], want=(-1, 0, 0), cols=[-4.4], **kw)
    a, b, c, d = DOOR
    right = panel(lambda y, z: V((W, y, z)), line, Y, holes=holes + [rect((a + b) / 2, (c + d) / 2, b - a, d - c)], want=(1, 0, 0), cols=[-4.4], **kw)
    lip = [strip([V((s * W, y, z)) for y, z in arc], [V((s, 0, 0))] * len(arc), [(-0.024, 0.0), (0.002, 0.012), (0.006, -0.05)], Y, angle=40) for s in (-1, 1)]
    for l, s in zip(lip, (-1, 1)):
        c0 = V((s * W, AXR, TR))
        facing(l, lambda p, s=s, c0=c0: V((s, 0, 0)) + (c0 - p) * 0.2)
    emit("Shell", nose, tail, wall, rear, leaf, left, right, lip, shade=dirt)
    emit("RoofSkin", roof, shade=lambda p, n: 1.0)
    seams()


def seams():
    """Gutters, roof bows, lap joints and rows of rivets."""
    o = []
    for s in (-1, 1):
        o.append(strip([V((s * W, -6.36, GUTTER)), V((s * W, 2.24, GUTTER))], [V((s, 0, 0))] * 2, [(-0.012, 0), (-0.008, 0.022), (0.008, 0.022), (0.012, 0)], Y, caps=True))
    for y in (-5.95, 1.32):  # where the white stops
        l = outline(y, 0.5)[3:-3]
        n = normals(outline(y, 0.5))[3:-3]
        o.append(strip([V((x, y, z)) for x, z in l], n, [(-0.026, 0.0), (0.0, 0.006), (0.026, 0.0)], Y))
    emit("Drips", o, shade=lambda p, n: 0.9)
    r = []
    for y in (-3.5, -1.05):
        l = outline(y, 0.5)[5:-5]
        n = normals(outline(y, 0.5))[5:-5]
        r.append(strip([V((x, y, z)) for x, z in l], n, [(-0.022, 0.0), (0.0, 0.006), (0.022, 0.0)], "RoofWhite"))
    for y, end in ((2.10, 0), (1.34, 0), (-5.97, 0)):
        l = outline(y, 0.5)
        for i in range(3, len(l) - 4):
            if y < 0 and i % 2:
                continue
            a, b = l[i], l[i + 1]
            for t in (0.25, 0.75):
                n = across(l, i) if t < 0.5 else across(l, i + 1)
                r.append(rivets([(a[0] + (b[0] - a[0]) * t + n.x * 0.003, y, a[1] + (b[1] - a[1]) * t + n.z * 0.003)], n, "BusShade", 0.010, 0.006))
    for s in (-1, 1):
        for i, y in enumerate(ROWS[1:] + [ROWS[-1] - PITCH]):
            y += PITCH / 2
            if i < 10:
                r.append(rivets([(s * W, y, z) for z in (1.51,)], (s, 0, 0), "BusShade"))
            if i % 2 == 0 and abs(y - AXR) > 0.7 and i < 10:
                r.append(quad(0.006, 0.42, on_side(s, y, 0.92, W + 0.0025), "BusShade"))
    for z, x1 in ((2.435, 1.02),):
        r.append(rivets([(x, YB, z) for x in [-x1 + 2 * x1 * i / 15 for i in range(16)] if abs(x) > 0.36], BACK, "BusShade"))
    emit("Rivets", r)


def windows():
    frame_, glass_ = [], []

    def unit(f, w, h, drop=0.0):
        t = 0.024
        q, i = rect(0, 0, w, h), rect(0, 0, w - 2 * t, h - 2 * t)
        v = [V((*p, -0.010)) for p in q] + [V((*p, -0.014)) for p in i]
        frame_.append(facing(soft(v, [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)], "Alu", 30), lambda p: UP).moved(f))
        frame_.append(box((w - 2 * t, 0.030, 0.016), f @ T((0, -drop, -0.016)), "Alu", 0, "-z-x+x"))
        glass_.append(quad(w - 0.01, h / 2, f @ T((0, -h / 4, -0.022)), "WindowGlass"))
        glass_.append(quad(w - 0.01, h / 2, f @ T((0, h / 4 - drop, -0.016)), "WindowGlass"))
        if drop:
            frame_.append(box((w - 2 * t, 0.018, 0.012), f @ T((0, h / 2 - drop, -0.018)), "Alu", 0, "-z-x+x"))

    for s in (-1, 1):
        for i, y in enumerate(ROWS):
            unit(on_side(s, y, (SILL + HEAD) / 2, W), 0.60, HEAD - SILL, 0.11 if (s, i) in ((-1, 3), (1, 6), (-1, 7)) else 0.0)
    # The driver's own window: two panes that slide
    f = on_side(-1, 1.80, 2.03, W)
    frame_.append(ring(rect(0, 0, 0.70, 0.74), rect(0, 0, 0.65, 0.69), 0.002, f @ T((0, 0, -0.012)), "Alu", 0.0005, deep=0.02))
    frame_.append(box((0.026, 0.69, 0.016), f @ T((0.02, 0, -0.016)), "Alu", 0, "-z"))
    glass_.append(quad(0.65, 0.69, f @ T((0, 0, -0.030)), "WindowGlass"))
    emit("WindowFrames", frame_)
    # Windscreen in two halves, its rubber and the back windows
    hole = rect(0, 2.075, 2.02, 0.645, 0.07, 2)
    seal = [rubber([on_front(x, z).translation for x, z in hole], on_front(0, 2.07).to_3x3() @ UP, 0.050, 0.010)]
    seal.append(strip([on_front(0, z).translation for z in (1.75, 2.40)], [on_front(0, 2.07).to_3x3() @ UP] * 2, [(-0.022, -0.01), (-0.016, 0.010), (0.016, 0.010), (0.022, -0.01)], "Seal"))
    xs = [-1.01, -0.55, 0, 0.55, 1.01]
    glass_.append(skin([[on_front(x, z, -0.012).translation for x in xs] for z in (1.75, 2.40)], [[on_front(x, z).to_3x3() @ UP for x in xs] for z in (1.75, 2.40)], "WindowGlass"))
    for x, z, w, h, d in ((-0.795, 1.95, 0.45, 0.58, 0.0), (0.795, 1.95, 0.45, 0.58, 0.0), (0, 1.95, 0.70, 0.58, 0.014), (0, 1.205, 0.70, 0.37, 0.014)):
        seal.append(rubber([on_back(a, b, d).translation for a, b in rect(x, z, w, h, 0.06, 2)], BACK, 0.036, 0.008))
        glass_.append(quad(w, h, on_back(x, z, d - 0.012), "WindowGlass"))
    seal += [quad(w, h, on_back(x, z, -0.050), "Seal") for x, z, w, h in ((-0.475, 1.52, 0.07, 1.66), (0.475, 1.52, 0.07, 1.66), (0, 2.325, 0.96, 0.07), (0, 0.715, 0.96, 0.07))]
    emit("Seals", seal)
    emit("Glazing", glass_)


def entrance():
    """Folding door on the right, shut, with the step below it."""
    a, b, c, d = DOOR
    o, g, k = [], [], []
    k.append(ring(rect(0, 0, b - a + 0.01, d - c + 0.01), rect(0, 0, b - a - 0.05, d - c - 0.04), 0.004, on_side(1, (a + b) / 2, (c + d) / 2, W - 0.012), "Seal", 0.001, deep=0.04))
    w = (b - a - 0.05) / 2
    for i, y in enumerate((a + 0.025 + w / 2, b - 0.025 - w / 2)):
        tall = d - c - 0.05
        f = on_side(1, y, (c + d) / 2, W - 0.022)
        surf = lambda u, v, f=f: f @ V((u, v, 0))  # noqa: E731
        up_, lo_ = rect(0, 0.555, w - 0.115, 0.66, 0.05, 1), rect(0, -0.33, w - 0.115, 0.98, 0.05, 1)
        o.append(panel(surf, rect(0, 0, w - 0.018, tall), Y, holes=[up_, lo_], want=(1, 0, 0), hem=(0.003, 0.02), hole_hem=(0, 0.012)))
        for q in (up_, lo_):
            k.append(rubber([f @ V((*p, 0)) for p in q], (1, 0, 0), 0.028, 0.006))
        g += [quad(w - 0.115, 0.66, f @ T((0, 0.555, -0.008)), "WindowGlass"), quad(w - 0.115, 0.98, f @ T((0, -0.33, -0.008)), "WindowGlass")]
    k.append(box((0.018, 0.05, d - c - 0.05), T((W - 0.022, (a + b) / 2, (c + d) / 2)), "Seal", 0, "-x-z+z"))
    k.append(box((0.022, 0.72, 0.030), T((W + 0.004, (a + b) / 2, c - 0.025)), "Alu", 0.004, "-x"))
    m = (a + b) / 2
    k += [quad(0.09, d - c, on_side(1, y, (c + d) / 2, W - 0.055), "Seal") for y in (a + 0.01, b - 0.01)]
    # Step well: two steps up to the floor, and its sides
    k += [quad(0.34, 0.76, T((W - 0.20, m, 0.455)), "FloorDark"), quad(0.76, 0.29, on_side(1, m, 0.60, W - 0.36), "Underbody"), quad(0.30, 0.76, T((W - 0.50, m, 0.745)), "FloorDark"), quad(0.76, 0.27, on_side(1, m, 0.87, W - 0.64), "Underbody")]
    k += [quad(0.70, 0.56, look((W - 0.36, y, 0.72), (0, e, 0)), "Underbody") for y, e in ((a - 0.01, 1), (b + 0.01, -1))]
    k.append(tube([(W + 0.004, b + 0.045, 0.98), (W + 0.045, b + 0.045, 1.00), (W + 0.045, b + 0.045, 1.38), (W + 0.004, b + 0.045, 1.40)], 0.011, "Alu", 5, smooth=False))
    emit("DoorLeaves", o, shade=dirt)
    emit("DoorTrim", k)
    emit("DoorGlass", g)


def rails():
    o = []
    for s in (-1, 1):
        n = V((s, 0, 0))
        end = 2.14 if s < 0 else 1.35
        for z, h, a, b in ((RAIL_TOP, 0.085, -6.36, end), (RAIL_LOW, 0.10, -6.36, AXR - ARCH - 0.03), (RAIL_LOW, 0.10, AXR + ARCH + 0.03, 1.29)):
            o.append(ribbed_strip([(s * W, a, z), (s * W, b, z)], [n, n], h, 0.020, "RailBlack"))
        turn = [(s * (W - RB + RB * math.cos(t)), YB + RB - RB * math.sin(t), RAIL_MID) for t in (0, 0.8, math.pi / 2)]
        nn = [V((s * math.cos(t), -math.sin(t), 0)) for t in (0, 0.8, math.pi / 2)]
        o.append(ribbed_strip([(s * W, end if s > 0 else 1.50, RAIL_MID)] + turn + [(s * 0.545, YB, RAIL_MID)], [n] + nn + [BACK], 0.10, 0.020, "RailBlack"))
    # Bumpers
    p, n = [], []
    for s in (-1, 1):
        q = [(s * (W + 0.005), -6.20), (s * (W + 0.005), YB + 0.09)] + [(s * (W - 0.095 + 0.10 * math.cos(t)), YB - 0.01 - 0.085 * math.sin(t)) for t in (0.8, math.pi / 2)]
        m = [V((s, 0, 0)), V((s, 0, 0))] + [V((s * math.cos(t), -math.sin(t), 0)) for t in (0.8, math.pi / 2)]
        p += q if s < 0 else q[::-1]
        n += m if s < 0 else m[::-1]
    o.append(ribbed_strip([(x, y, 0.59) for x, y in p], n, 0.25, 0.022, "RailBlack"))
    o.append(sheet([[(x, y, z) for x, y in p] for z in (0.465,)] + [[(x * 0.9, min(y + 0.10, -6.2), 0.465) for x, y in p]], "RailBlack", (0, 0, -1)))
    f = [(-1.17, 3.74), (-1.175, 3.90), (-1.13, 4.01), (-0.95, 4.06), (0, 4.10), (0.95, 4.06), (1.13, 4.01), (1.175, 3.90), (1.17, 3.74)]
    fn = [V(q).normalized() for q in ((-1, 0, 0), (-1, 0.25, 0), (-0.75, 0.75, 0), (-0.16, 1, 0), (0, 1, 0), (0.16, 1, 0), (0.75, 0.75, 0), (1, 0.25, 0), (1, 0, 0))]
    o.append(strip([V((x, y, 0.655)) for x, y in f], fn, [(-0.135, -0.09), (-0.135, -0.016), (-0.115, 0.0), (0.115, 0.0), (0.135, -0.016), (0.135, -0.09)], "RailBlack", angle=40))
    for s in (-1, 1):
        o.append(quad(0.07, 0.045, look((s * 0.42, 4.093, 0.655), (0, 1, 0)), "Deep"))
        o.append(tube([(s * 0.42, 4.05, 0.63), (s * 0.42, 4.125, 0.63), (s * 0.42, 4.125, 0.60), (s * 0.42, 4.05, 0.58)], 0.013, "FrameSteel", 3, smooth=False))
    emit("Rails", o)


NOSE = Nose(back=2.46, front=3.98, axle=AXF, hub=TR, arch=0.575, wing=(1.17, 1.09), bonnet=(0.88, 0.76), crown=(1.655, 1.50), flank=1.15, low=0.67, bow=0.06, lean=0.10)


def bonnet():
    o, rest = NOSE.build(Y, rows=[0.80])
    grille = [(-0.60, 0.86), (0.60, 0.86), (0.565, 1.385), (-0.565, 1.385)]
    lamps = [rect(s * 0.815, 1.035, 0.27, 0.27, 0.03, 1) for s in (-1, 1)]
    surf = lambda x, z: V((x, NOSE.face(x, z), z))  # noqa: E731
    face = panel(surf, rest, Y, holes=[grille, *lamps], rows=[1.28], cols=[-0.3, 0, 0.3], want=(0, 1, 0), hem=(0, 0), hole_hem=(0.003, 0.05))
    bulge = []  # raised middle of the bonnet, with a crease each side
    for s in (-1, 1):
        ys = [2.50, 2.62, 3.2, 3.76, 3.90]
        x = lambda y, k: s * (0.40 - 0.10 * (y - 2.5) / 1.4 + k)  # noqa: E731
        bulge.append(strip([V((x(y, 0), y, NOSE.at(NOSE.crown, y, 1.6) + (0.018 if 2.6 < y < 3.8 else 0.006))) for y in ys], [UP] * 5, [(-0.030, -0.004), (0.0, 0.009), (0.030, -0.004)], Y, angle=70))
    emit("Nose", o, face, bulge, shade=lambda p, n: dirt(p, n) if p.z < 1.1 else 1.0)
    d = NOSE.well()
    d.append(box((1.12, 1.30, 0.90), T((0, 3.22, 0.90)), "Deep", 0, "+z"))
    d.append(quad(2.2, 1.2, look((0, 2.42, 1.05), (0, 1, 0)), "Deep"))
    # Joint between bonnet and body
    a = NOSE.line(2.46)
    d.append(strip([V((x, 2.497 - 0.06 * (x / 1.1) ** 2, z + 0.001)) for x, z in a], [across(a, i) for i in range(len(a))], [(-0.012, 0.0), (-0.010, 0.006), (0.010, 0.006), (0.012, 0.0)], "Seal"))
    # Grille: grey surround, dark mesh behind, bars across and two uprights
    on = lambda x, z, lift=0.0: look((x, NOSE.face(x, z) + lift, z), (0, 1, 0))  # noqa: E731
    k = []
    d.append(quad(1.34, 0.60, look((0, NOSE.face(0, 1.12) - 0.052, 1.12), (0, 1, 0.1)), "Deep"))
    out = [V((x, NOSE.face(x, z), z)) for x, z in [(-0.60, 0.86), (0, 0.86), (0.60, 0.86), (0.565, 1.385), (0, 1.385), (-0.565, 1.385)]]
    k.append(strip(out, [FWD] * 6, [(-0.030, 0.0), (-0.026, 0.020), (0.020, 0.020), (0.026, -0.03)], "GrilleGrey", loop=True, angle=30))
    for i in range(6):
        z = 0.925 + i * 0.079
        k.append(box((1.18 - (z - 0.86) * 0.134, 0.030, 0.030), T((0, NOSE.face(0, z) - 0.022, z)) @ R(-14, "X"), "GrilleGrey", 0, "-x+x-y"))
    for x in (-0.20, 0.20):
        k.append(box((0.022, 0.03, 0.52), T((x, NOSE.face(x, 1.12) - 0.012, 1.12)) @ R(5.7, "X"), "GrilleGrey", 0, "-y-z+z"))
    head, ind, amber = [], [], []
    centres = []
    for s in (-1, 1):
        f = on(s * 0.815, 1.035, -0.02)
        k.append(strip([f @ V((*q, 0.0)) for q in rect(0, 0, 0.246, 0.246, 0.045, 1)], [FWD] * 8, [(-0.020, 0.0), (-0.014, 0.028), (0.014, 0.026), (0.024, 0.0)], "TrimBlack", loop=True, angle=60))
        d.append(quad(0.26, 0.26, f @ T((0, 0, -0.012)), "Deep"))
        k.append(lathe([(0.103, 0.022), (0.089, 0.015)], f, "Alu", 14, 30))
        head.append(head_lens(f @ T((0, 0, 0.012)), 0.180, 0.180, True))
        centres.append(f.translation + V((0, 0.03, 0)))
        # Turn and parking lamps under the headlamps, and big ambers on the wings
        f = on(s * 0.815, 0.80, 0.001)
        k.append(box((0.245, 0.092, 0.012), f, "TrimBlack", 0, "-z"))
        ind.append(marker(f @ T((0, 0, 0.006)), 0.224, 0.074, 0.018, "LampInd"))
        p = V((s * 0.985, 3.56, 1.285))
        k.append(box((0.10, 0.075, 0.03), T(p + V((0, 0, -0.004))), "TrimBlack", 0, "-z"))
        ind.append(box((0.115, 0.066, 0.075), T(p + V((0, 0, 0.045))), "LampInd", 0.012, "-z"))
        amber.append(lamp(look((s * (NOSE.x(3.76) - 0.0), 3.76, 1.10), (s, 0, 0)), 0.030, "LampAmber", 8, 0.014))
        # Rubber latch at the back of the bonnet
        k.append(box((0.022, 0.13, 0.034), T((s * 1.172, 2.51, 1.135)), "Seal", 0))
    emit("Grille", k, [a for a, _ in amber])
    emit("LampHead", head, shade=beam_shade(centres, 0.09))
    emit("Dark", d, shade=lambda p, n: 0.7)
    return ind, [b for _, b in amber]


def lamps_and_signs(ind, amber):
    k, red, warn, brake, tail, paint = [], {-1: [], 1: []}, {-1: [], 1: []}, [], [], []
    for on, d in ((on_front, 1), (on_back, -1)):
        for s in (-1, 1):
            # A black panel with a red lamp outside and an amber one inside, each under its hood
            pod = [(0.565, 2.555), (1.045, 2.555), (1.045, 2.70), (0.985, 2.80), (0.90, 2.855), (0.565, 2.875)]
            pod = [(x, z - (0.03 if d > 0 else 0)) for x, z in pod]
            pod = [on(s * x, z, 0.004).translation for x, z in pod]
            n = on(s * 0.8, 2.69).to_3x3() @ UP
            m = soft(pod, [tuple(range(len(pod)))], "TrimBlack", 80)
            k.append(facing(m, lambda p, n=n: n))
            for x, name, to in ((0.915, "LampWarnL" if s < 0 else "LampWarnR", red[s]), (0.688, "LampSoonL" if s < 0 else "LampSoonR", warn[s])):
                f = on(s * x, 2.675 if d > 0 else 2.69, 0.004)
                a, b = lamp(f, 0.088, name, 12, 0.036, rim=0.014)
                k.append(a)
                to.append(b)
                hood = [[f @ V((math.cos(t) * r, math.sin(t) * r, z)) for t in (0.15 + (math.pi - 0.3) * i / 5 for i in range(6))] for r, z in ((0.108, 0.0), (0.112, 0.095))]
                k.append(sheet(hood, "TrimBlack", lambda p, c=f.translation: p - c))
        z = 2.665 if d > 0 else 2.69
        for i, (ch, x) in enumerate([("SCHOOL BUS", 0)]):
            paint.append(letters(ch, 0.205, on(x, z, 0.005), "BodyInk", stretch=0.70))
    # Clearance lamps: three in the middle and one at each corner
    for x in (-0.16, 0, 0.16):
        y = 2.27
        amber.append(marker(T((x, y, GUTTER + crown(y) - 0.002)) @ R(-10, "X"), 0.095, 0.055, 0.040, "LampAmber"))
        tail.append(marker(T((x, -6.36, GUTTER + crown(-6.36) - 0.002)), 0.095, 0.055, 0.040, "LampTail"))
    for s in (-1, 1):
        for y, to, name in ((2.10, amber, "LampAmber"), (-6.28, tail, "LampTail"), (-1.40, amber, "LampAmber")):
            f = on_side(s, y, 2.56, W - 0.012)
            to.append(marker(f @ T((0, 0, 0.004)) @ R(-14, "X"), 0.095, 0.042, 0.030, name))
        # Back: turn, brake, reverse; below them the tail lamps
        a, b = lamp(on_back(s * 0.955, 1.425), 0.088, "LampInd", 12, 0.034)
        k.append(a)
        ind.append(b)
        a, b = lamp(on_back(s * 0.745, 1.425), 0.088, "LampBrake", 12, 0.034)
        k.append(a)
        brake.append(b)
        a, b = lamp(on_back(s * 0.585, 1.425), 0.045, "ReverseLens", 8, 0.020, "Alu", 0.008)
        k += [a, b]
        a, b = lamp(on_back(s * 0.66, 1.035), 0.058, "LampTail", 10, 0.030)
        k.append(a)
        tail.append(b)
        k.append(lathe([(0.040, 0), (0, 0.010)], on_back(s * 1.02, 0.83), "ReflectorRed", 6))
        k.append(lathe([(0.040, 0), (0, 0.010)], on_side(s, -6.10, 0.88, W), "ReflectorRed", 6))
        # Names and numbers along the sides
        paint.append(letters("CORBIN COUNTY CENTRAL SCHOOLS", 0.185, on_side(s, -2.35, 1.415, W + 0.003), "BodyInk", stretch=1.06))
        paint.append(letters("14", 0.17, on_side(s, 0.98, 0.96, W + 0.003), "BodyInk"))
    paint.append(letters("DIESEL", 0.045, on_side(1, 0.42, 1.10, W + 0.003), "StopRed", cut=0))
    paint.append(letters("EMERGENCY DOOR", 0.055, on_back(0, 2.385, 0.004), "BodyInk"))
    paint.append(letters("14", 0.15, on_back(0.86, 0.90, 0.004), "BodyInk"))
    paint.append(letters("14", 0.13, look((0.92, 4.066, 0.655), (0.10, 1, 0)), Y))
    k += county_plate(on_back(-0.785, 0.880, 0.004), "3914", "SCHOOL")
    k += county_plate(look((-0.85, 4.074, 0.660), (-0.12, 1, 0)), "3914")
    stop_arm(k)
    # Back door: handle, hinges, holder
    k.append(tube([on_back(-0.36, 1.50, 0.014).translation, on_back(-0.36, 1.50, 0.06).translation, on_back(-0.24, 1.50, 0.06).translation], 0.011, "Alu", 5, smooth=False))
    for z in (0.92, 1.50, 2.16):
        k.append(box((0.13, 0.055, 0.022), on_back(0.475, z, 0.016), "BusShade", 0, "-z"))
        k.append(tube([on_back(0.478, z - 0.045, 0.028).translation, on_back(0.478, z + 0.045, 0.028).translation], 0.013, "BusShade", 5, smooth=False))
    # Fuel door, heater and battery flaps
    k += outline_of(0.17, 0.21, on_side(1, 0.42, 0.95, W), "BusShade") + [face_of(rect(0, 0, 0.10, 0.17, 0.045, 2), on_side(1, 0.42, 0.95, W + 0.004), "Deep")]
    k += outline_of(0.62, 0.34, on_side(-1, 0.10, 0.92, W), "BusShade") + [box((0.05, 0.022, 0.012), on_side(-1, 0.10, 1.06, W + 0.004), "Alu", 0, "-z")]
    emit("Fittings", k)
    emit("Paintwork", paint)
    emit("LampWarnL", red[-1])
    emit("LampWarnR", red[1])
    emit("LampSoonL", warn[-1])
    emit("LampSoonR", warn[1])
    emit("LampBrake", brake)
    emit("LampTail", tail)
    emit("LampInd", ind)
    emit("LampAmber", amber)


def stop_arm(k):
    """Eight-sided sign lying folded along the left side, with STOP on both faces. It turns on the upright of its bracket,
    ahead of the sign: 90 degrees about axis_dir (clockwise from above) stands it straight out from the body."""
    f = on_side(-1, 1.86, 1.385, W + 0.052)
    back = f @ R(180, "Y")
    r = 0.232 / math.cos(math.pi / 8)
    o8 = lambda q: [(math.cos(math.pi / 8 + math.pi / 4 * i) * q, math.sin(math.pi / 8 + math.pi / 4 * i) * q) for i in range(8)]  # noqa: E731
    disc = [V((*p, z)) for z in (0, 0.006) for p in o8(r)]
    sides = [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)]
    arm = [soft(disc, [*sides, tuple(range(8, 16)), tuple(range(7, -1, -1))], "RoofWhite").moved(f)]
    for g, lift, sides in ((f, 0.0085, 8), (back, 0.0025, 6)):
        arm.append(face_of(o8(r - 0.018), g @ T((0, 0, lift)), "StopRed"))
        arm.append(letters("STOP", 0.155, g @ T((0, 0, lift + 0.003)), "RoofWhite", stretch=0.98))
        for z, name in ((0.165, "LampWarnL"), (-0.165, "LampWarnR")):
            arm += lamp(g @ T((0, z, lift)), 0.036, name, sides, 0.020, rim=0.007)
    for z in (1.30, 1.47):
        arm.append(box((0.050, 0.17, 0.030), T((-W - 0.028, 2.155, z)), "RailBlack", 0, "+y"))
    emit("StopArm", arm, pivot=(-W - 0.028, 2.235, 1.385), axis="z", axis_dir=(0, 0, -1), open_deg=90, shade=lambda p, n: 1.0)
    k.append(box((0.060, 0.07, 0.30), T((-W - 0.028, 2.235, 1.385)), "RailBlack", 0, "+x"))


def mirrors():
    k = []
    for s in (-1, 1):
        # Tall flat mirror with a round one under it, on a tube frame at the front corner
        c = V((s * 1.435, 2.44, 2.10))
        k.append(tube([(s * 1.20, 2.33, 2.44), (s * 1.42, 2.42, 2.40), (s * 1.445, 2.43, 2.10), (s * 1.42, 2.42, 1.70), (s * 1.215, 2.34, 1.62)], 0.0125, "TrimBlack", 4, smooth=False))
        k.append(tube([(s * 1.21, 2.34, 2.02), (s * 1.43, 2.43, 2.02)], 0.009, "TrimBlack", 3))
        f = look(c + V((0, -0.022, 0)), (-s * 0.22, -1, 0))
        k.append(box((0.175, 0.385, 0.045), f @ T((0, 0, -0.026)), "TrimBlack", 0.012))
        k.append(quad(0.157, 0.367, f @ T((0, 0, -0.0015)), "Mirror"))
        f = look((s * 1.43, 2.405, 1.785), (-s * 0.22, -1, -0.05))
        k += dish(f, 0.096)
        # Round mirror on a wing stalk, and the crossing mirror ahead of the bumper
        top = V((s * 1.03, 3.42, 1.62))
        for d in ((-0.09, -0.10), (0.03, 0.12)):
            k.append(tube([(s * 0.96 + s * d[0] * 0.4, 3.42 + d[1], 1.275), tuple(top)], 0.009, "TrimBlack", 3))
        f = look(top + V((0, -0.01, 0.04)), (-s * 0.35, -1, 0.10))
        k += dish(f, 0.112, sides=12)
        k.append(tube([(s * 1.02, 3.80, 1.18), (s * 1.10, 4.05, 1.32), (s * 1.10, 4.24, 1.52), (s * 1.06, 4.26, 1.60)], 0.0115, "TrimBlack", 4, 6))
        k.append(tube([(s * 1.06, 3.92, 0.80), (s * 1.10, 4.14, 1.40)], 0.0085, "TrimBlack", 3))
        f = look((s * 1.045, 4.24, 1.62), (-s * 0.45, -1, 0.25))
        k += dish(f, 0.108, sides=12)
        n = on_front(0, 2).to_3x3() @ UP
        a = on_front(-0.52 if s < 0 else 0.42, 1.70).translation
        b = on_front(-0.36 if s < 0 else 0.62, 1.93).translation
        k += wiper(a, b, n, V((0.30, 0, 0.36)) if s < 0 else V((0.30, 0, 0.36)))
    k += hatch(0, -0.95, GUTTER + crown(0) - 0.004, 0.60, 0.60) + hatch(0, -4.45, GUTTER + crown(-4) - 0.004, 0.60, 0.60)
    k.append(lathe([(0.10, 0), (0.095, 0.05), (0.05, 0.075), (0, 0.078)], T((0, 0.55, GUTTER + crown(0) - 0.006)), "RoofWhite", 8))
    emit("Outriggers", k)


def inside():
    o = []
    floor = 1.0
    o += [quad(2.40, 7.80, T((0, -2.50, floor)), "FloorDark"), quad(1.78, 0.92, T((-0.31, 1.86, floor)), "FloorDark")]
    # Pale lining: ceiling, window posts and the walls under the sills
    l = [(x * 0.965, z - 0.05) for x, z in outline(0, 0.5)[3:-3]]
    l = [(-1.178, 2.36)] + [l[i] for i in (2, 4, 6, 8, 10)] + [(1.178, 2.36)]
    o.append(sheet([[(x, y, z - (0.10 if y > 2 else 0)) for x, z in l] for y in (-6.44, 2.30)], "Liner", (0, 0, -1), 80))
    o.append(face_of([(-x, z) for x, z in l] + [(1.17, 2.26), (-1.17, 2.26)], look((0, -6.43, 0), FWD), "Liner"))
    o.append(face_of([(x * 0.97, z - 0.12) for x, z in l] + [(1.14, 2.36), (-1.14, 2.36)], look((0, 2.27, 0), BACK), "Liner"))
    x = W - 0.045
    for s in (-1, 1):
        edges = [ROWS[0] + 0.55] + [y for r_ in ROWS for y in (r_ + 0.27, r_ - 0.27)] + [-6.45]
        for a, b in zip(edges[::2], edges[1::2]):
            o.append(quad(a - b, 0.62, look((s * x, (a + b) / 2, 2.03), (-s, 0, 0)), "Liner"))
        o.append(quad(7.7, 0.72, look((s * x, -2.55, 1.36), (-s, 0, 0)), "Liner"))
        for i, y in enumerate(ROWS):  # high-backed bench seats
            if s > 0 and i == 0:
                y -= 0.10
            b = y - 0.30
            prof = [(b + 0.06, floor + 0.36), (b - 0.01, floor + 1.02), (b - 0.09, floor + 1.01), (b - 0.03, floor + 0.36)]
            xs = (s * 0.27, s * 1.13)
            loops = [[(q, u, v) for u, v in prof] for q in sorted(xs)]
            o.append(loft(loops, "SeatDark", closed=False, angle=50))
            if o[-1].n[1][0].z < 0:
                o[-1] = o[-1].flipped()
            o.append(facing(soft(loops[0 if s < 0 else 1], [(0, 1, 2, 3)], "SeatDark"), lambda p, s=s: V((s, 0, 0))))
    o.append(quad(1.0, 0.72, look((-x, 1.80, 1.30), (1, 0, 0)), "Liner"))
    # The driver's place
    c = (-0.60, 1.95, 1.72)
    o += steering_wheel(c, 0.225, 28)
    o.append(box((2.1, 0.34, 0.26), T((0, 2.22, 1.60)), "DashDark", 0, "-z"))
    o.append(box((0.52, 0.30, 0.09), T((-0.60, 2.10, 1.735)), "DashDark", 0, "-z"))
    o.append(box((0.50, 0.12, 0.72), T((-0.60, 1.30, 1.72)) @ R(6, "X"), "SeatEdge", 0))
    o.append(box((0.50, 0.48, 0.14), T((-0.60, 1.52, 1.38)), "SeatEdge", 0))
    o += driver((-0.60, 1.52, 1.44), c)
    o.append(box((0.50, 0.03, 0.12), look((0.05, 2.25, 2.36), (0, -1, 0)) @ R(90, "X"), "TrimBlack", 0))
    o.append(tube([(0.42, 1.44, 1.0), (0.42, 1.44, 1.86), (1.10, 1.44, 1.86)], 0.016, "Alu", 5, smooth=False))
    o.append(box((0.72, 0.02, 0.60), T((0.76, 1.42, 1.44)), "SeatDark", 0))
    emit("Within", o)


def underneath():
    o = []
    o += [quad(2.40, 7.80, T((0, -2.50, 0.985)) @ R(180, "X"), "Underbody"), quad(1.78, 0.92, T((-0.31, 1.86, 0.985)) @ R(180, "X"), "Underbody")]
    for s in (-1, 1):
        o.append(quad(1.24, 0.52, on_side(s, AXR, 0.74, 0.56), "Deep"))
        o.append(box((0.075, 9.9, 0.24), T((s * 0.43, -1.35, 0.79)), "FrameSteel", 0, "-y+y"))
        o.append(quad(0.56, 0.44, look((s * 0.91, AXR - 0.72, 0.42), BACK), "Seal"))  # mud flaps
        o.append(quad(0.24, 0.28, look((s * 1.03, 2.60, 0.52), BACK), "Seal"))
        for y in (AXR,):  # leaf springs
            o.append(tube([(s * 0.50, y - 0.66, 0.70), (s * 0.50, y, 0.60 if y > 0 else 0.62), (s * 0.50, y + 0.66, 0.70)], [0.030, 0.045, 0.030], "AxleRust", 4, caps=False))
    o.append(tube([(-0.62, AXR, TR), (0.62, AXR, TR)], 0.075, "AxleRust", 8))
    o.append(lathe([(0.0, -0.19), (0.13, -0.16), (0.20, -0.02), (0.11, 0.18), (0.05, 0.24)], T((0, AXR, TR)) @ R(-90, "X"), "AxleRust", 10, 60))
    o.append(tube([(0, AXR + 0.24, 0.51), (0, 2.6, 0.72)], 0.055, "FrameSteel", 5, caps=False))
    o.append(tube([(-0.80, AXF, 0.45), (-0.50, AXF, 0.36), (0.50, AXF, 0.36), (0.80, AXF, 0.45)], 0.050, "AxleRust", 6, smooth=False))
    for y in (-5.9, -4.6, -1.9):
        o.append(box((0.80, 0.08, 0.16), T((0, y, 0.80)), "FrameSteel", 0, "+z-x+x"))
    # Fuel tank behind the right skirt, battery box opposite, exhaust out of the back
    o.append(box((0.62, 1.35, 0.46), T((0.84, 0.10, 0.62)), "RailBlack", 0.04, "+z"))
    o += [box((0.635, 0.035, 0.475), T((0.84, y, 0.62)), "FrameSteel", 0, "+z") for y in (-0.25, 0.45)]
    o.append(box((0.40, 0.66, 0.36), T((-0.98, 0.10, 0.64)), "RailBlack", 0, "+z"))
    o.append(tube([(-0.26, 2.4, 0.56), (-0.27, 0.6, 0.55), (-0.27, -2.2, 0.56), (-0.27, -2.9, 0.82), (-0.27, -3.7, 0.82), (-0.45, -4.4, 0.58), (-0.60, -5.2, 0.50), (-0.60, -6.655, 0.425)], 0.048, "Pipe", 5))
    o.append(tube([(-0.27, -0.4, 0.555), (-0.27, -1.6, 0.555)], 0.12, "Pipe", 8))
    o.append(quad(0.075, 0.075, look((-0.60, -6.657, 0.425), BACK), "Deep"))
    for s in (-1, 1):  # tow hooks
        o.append(tube([(s * 0.43, -6.3, 0.52), (s * 0.43, -6.54, 0.45), (s * 0.43, -6.54, 0.39), (s * 0.43, -6.48, 0.38)], 0.014, "FrameSteel", 3, smooth=False))
    emit("Under", o)


shell()
windows()
entrance()
rails()
lamps_and_signs(*bonnet())
mirrors()
inside()
underneath()
put_wheels(TR, TW, RIM, 0.318, AXF, AXR, 1.005, 1.070)
wrap(sys.argv[sys.argv.index("--") + 1], "bus")
