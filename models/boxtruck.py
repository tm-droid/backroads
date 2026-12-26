"""A medium-duty delivery truck with a 5 m box and twin rear wheels, about 1990, for traffic. Our own design. Origin on
the ground midway between the axles, driver on the left (x < 0).
Run: blender -b --factory-startup -P models/boxtruck.py -- <outdir>"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)

from truck_kit import *  # noqa: E402, F403
from kit import mat  # noqa: E402

paints(body=(222, 221, 213), cab=(66, 86, 104))
mat("BoxInk", (34, 52, 92), 0.5)
mat("BoxRed", (150, 34, 30), 0.5)
mat("BoxShade", (196, 195, 187), 0.6)
mat("RailAlu", (158, 160, 160), 0.45, metal=1)
mat("PostGrey", (150, 151, 149), 0.5)
mat("PostLight", (166, 167, 165), 0.5)
mat("GrilleWhite", (188, 188, 182), 0.5)
mat("BumperPaint", (206, 205, 198), 0.5)
mat("Reflect", (206, 206, 200), 0.4)
mat("CabTrim", (118, 112, 104), 0.7)
mat("SlatShade", (150, 149, 141), 0.7)

B, C = "PaintLower", "Paint"
AXF, AXR, TR, TW, RIM = 2.10, -2.10, 0.42, 0.222, 0.248
# Cab
CW, CF, CB, BELT, GUT, TOP = 1.03, 1.86, 0.70, 1.60, 2.20, 2.36
CR = 0.085  # how round its edges are
CAB_LOW = 0.80
# Box
BW, BF, BB, BZ, BT = 1.20, 0.64, -4.22, 1.04, 3.37


def side_x(z):
    """The cab leans in a little above the belt."""
    return CW - 0.085 * max(0.0, (z - BELT) / (GUT - BELT)) ** 1.3 - 0.02 * max(0.0, (1.0 - z) / 0.2)


def front(x, z):
    return CF - 0.075 * (x / 1.0) ** 2 - 0.62 * max(0.0, z - BELT)


def back(x, z):
    return CB


def outline():
    n, p = 6, 2 / 2.6
    w = side_x(GUT)
    arc = [(w * math.cos(t) ** p, GUT + (TOP - GUT) * math.sin(t) ** p) for t in (math.pi / 2 * i / n for i in range(1, n))] + [(0.0, TOP)]
    half = [(side_x(z), z) for z in (CAB_LOW, 1.0, BELT, 1.85, GUT)] + arc
    return [(-a, b) for a, b in half] + [(a, b) for a, b in reversed(half[:-1])]


def on_front(x, z, lift=0.0):
    e = 0.004
    n = V((-(front(x + e, z) - front(x - e, z)) / (2 * e), 1, -(front(x, z + e) - front(x, z - e)) / (2 * e))).normalized()
    return look(V((x, front(x, z), z)) + n * lift, n)


def dirt(p, n):
    s = 0.15 + 0.85 * step(0.55, 1.25, p.z)
    return max(0.0, s)


SCREEN = [(-0.80, 1.665), (0.80, 1.665), (0.735, 2.165), (-0.735, 2.165)]


def cab():
    l = outline()
    n = [across(l, i) for i in range(len(l))]
    nose, first, rest = corner(l, n, front, CR, 1, C)
    tail, last, rest_b = corner(l, n, back, 0.06, -1, C, 2)
    k = 4
    mid = [(x, 1.10, z) for x, _, z in last]
    roof = skin([last[k:-k], mid[k:-k], first[k:-k]], [n[k:-k]] * 3, C)
    hole = rounded(SCREEN, 0.05, 2)
    wall = panel(lambda x, z: V((x, front(x, z), z)), rest, C, holes=[hole], rows=[BELT, GUT], cols=[-0.5, 0, 0.5], want=(0, 1, 0), hem=(0, 0), hole_hem=(0, 0.03))
    rear = panel(lambda x, z: V((x, CB, z)), rest_b, C, want=(0, -1, 0), hem=(0, 0))
    # Doors with their glass; the front edge of the opening follows the windscreen pillar
    fe = lambda z: front(side_x(z), z) - CR  # noqa: E731
    y0, y1 = CB + 0.10, 1.535
    door = [(y0, 0.86), (y1, 0.86), (y1, 1.60), (fe(2.17) - 0.035, 2.17), (y0, 2.17)]
    win = [(y0 + 0.065, 1.615), (y1 - 0.075, 1.615), (fe(2.10) - 0.105, 2.11), (y0 + 0.065, 2.11)]
    skin_ = lambda y, z: V((side_x(z), y, z))  # noqa: E731
    out = [(CB + 0.06, CAB_LOW), (fe(CAB_LOW), CAB_LOW), (fe(1.0), 1.0), (fe(BELT), BELT), (fe(1.85), 1.85), (fe(GUT), GUT), (CB + 0.06, GUT)]
    grow = lambda q, d: [(p.x, p.y) for p in inset([V((*a, 0)) for a in q], d)]  # noqa: E731
    body = panel(skin_, out, C, holes=[grow(door, -0.004)], rows=[1.0, BELT, 1.85], want=(1, 0, 0), hem=(0, 0), hole_hem=(0, 0.035))
    leaf = panel(skin_, grow(door, 0.004), C, holes=[rounded(win, 0.03, 1)], rows=[1.0, 1.22, BELT, 1.85], want=(1, 0, 0), hem=(0.002, 0.03), hole_hem=(0, 0.02))
    emit("CabShell", nose, tail, roof, wall, rear, both(body), both(leaf), shade=dirt)
    k, g = [], []
    # Swage line along the doors, drip rails, rubbers and glass
    for s in (-1, 1):
        k.append(strip([V((s * side_x(z), y, z)) for y, z in ((CB + 0.06, GUT - 0.012), (fe(GUT) - 0.01, GUT - 0.012), (fe(1.62) + 0.012, 1.63))], [V((s, 0, 0.1))] * 3, [(-0.010, 0), (0.0, 0.020), (0.010, 0)], C))
        w = rounded(win, 0.03, 1)
        k.append(strip([V((s * side_x(z), y, z)) for y, z in w], [V((s, 0, 0.14)).normalized()] * len(w), [(-0.018, 0.0), (-0.004, 0.007), (0.016, -0.006)], "Seal", loop=True, angle=60))
        c = [V((s * (side_x(z) - 0.010), y, z)) for y, z in grow(win, -0.004)]
        g.append(facing(soft(c, [(0, 1, 2, 3)], "WindowGlass"), lambda p, s=s: V((s, 0, 0))))
        # Quarter-light bar, handle, hinges
        yb = y1 - 0.27
        k.append(box((0.012, 0.022, 0.44), T((s * (side_x(1.85) - 0.004), yb, 1.85)) @ R(s * 8, "Y"), "TrimBlack", 0, "-z+z"))
        k.append(box((0.020, 0.135, 0.036), T((s * (side_x(1.42) + 0.006), y0 + 0.13, 1.42)), "TrimBlack", 0.006))
        k += [box((0.018, 0.03, 0.09), T((s * (side_x(z) + 0.004), y1 + 0.004, z)), C, 0) for z in (1.02, 1.42)]
    n0 = on_front(0, 1.9).to_3x3() @ UP
    k.append(strip([on_front(x, z).translation for x, z in hole], [n0] * len(hole), [(-0.026, 0.0), (-0.006, 0.010), (0.022, -0.004)], "Seal", loop=True, angle=60))
    xs = [-0.815, -0.4, 0, 0.4, 0.815]
    g.append(skin([[on_front(x * q, z, -0.010).translation for x in xs] for z, q in ((1.65, 1.0), (2.18, 0.92))], [[on_front(x, 1.9).to_3x3() @ UP for x in xs]] * 2, "WindowGlass"))
    for s in (-1, 1):
        a = on_front(s * 0.40 - 0.10, 1.625).translation
        b = on_front(s * 0.40 + 0.14, 1.80).translation
        k += wiper(a, b, n0, V((0.40, -0.03, 0.16)))
    emit("CabGlass", g)
    # Five lamps on the roof's front edge
    amber = []
    for x in (-0.72, -0.17, 0, 0.17, 0.72):
        z = 2.262 if abs(x) < 0.5 else 2.235
        amber.append(marker(on_front(x, z + 0.035, -0.012) @ R(-48, "X"), 0.10, 0.075, 0.048, "LampAmber"))
    return k, amber


NOSE = Nose(back=1.80, front=2.86, axle=AXF, hub=TR, arch=0.51, wing=(1.06, 1.0), bonnet=(0.80, 0.70), crown=(1.60, 1.40), flank=0.99, low=0.62, r=0.05, bow=0.05, lean=0.16, wing_r=(0.12, 0.10))


def bonnet(k):
    o, rest = NOSE.build(C)
    face_ = lambda x, z: NOSE.face(x, z)  # noqa: E731
    grille = [(-0.60, 0.99), (0.60, 0.99), (0.575, 1.285), (-0.575, 1.285)]
    lamps = [rect(s * 0.735, 0.865, 0.43, 0.185) for s in (-1, 1)]
    slot = [(-0.46, 0.80), (0.46, 0.80), (0.46, 0.925), (-0.46, 0.925)]
    f = panel(lambda x, z: V((x, face_(x, z), z)), rest, C, holes=[grille, slot, *lamps], rows=[1.02], cols=[-0.3, 0, 0.3], want=(0, 1, 0), hem=(0, 0), hole_hem=(0, 0.05))
    rib = strip([V((0, y, NOSE.at(NOSE.crown, y, 1.6) + (0.024 if y < 2.6 else -0.030))) for y in (1.80, 2.15, 2.50, 2.77)], [UP] * 4, [(-0.20, -0.012), (-0.155, 0.012), (0.155, 0.012), (0.20, -0.012)], C, angle=60)
    emit("Nose", o, f, rib, shade=dirt)
    d = NOSE.well()
    d.append(box((1.12, 0.98, 0.80), T((0, 2.20, 0.84)), "Deep", 0, "+z"))
    d.append(quad(1.9, 0.85, look((0, 1.79, 1.02), FWD), "Deep"))
    d += [quad(1.86, 0.28, look((0, 2.745, 0.86), FWD), "Deep"), quad(1.26, 0.38, look((0, 2.70, 1.14), FWD), "Deep")]
    a = NOSE.line(1.80)
    d.append(strip([V((x, front(x, 1.5) - 0.0, z + 0.001)) for x, z in a], [across(a, i) for i in range(len(a))], [(-0.012, 0.0), (0.0, 0.008), (0.012, 0.0)], "Seal"))
    # Grille: a pale frame with upright bars in three groups; a black slot with two bars below
    out = [V((x, face_(x, z), z)) for x, z in [(-0.60, 0.99), (0, 0.99), (0.60, 0.99), (0.575, 1.285), (0, 1.285), (-0.575, 1.285)]]
    g = [strip(out, [FWD] * 6, [(-0.024, 0.0), (-0.018, 0.018), (0.014, 0.018), (0.020, -0.03)], "GrilleWhite", loop=True, angle=30)]
    for i in range(17):
        x = -0.52 + 0.065 * i
        wide = 0.050 if i in (5, 11) else 0.020
        lean = math.degrees(math.atan(NOSE.lean))
        g.append(box((wide, 0.024, 0.30), T((x, face_(x, 1.14) - 0.012, 1.137)) @ R(lean, "X"), "GrilleWhite", 0, "-y-z+z"))
    for z in (0.842, 0.884):
        g.append(box((0.92, 0.02, 0.014), T((0, face_(0, 0.86) - 0.018, z)), "GrilleWhite", 0, "-y-x+x"))
    emit("Grille", g, shade=lambda p, n: 0.92 if n.y > 0.5 else 0.6)
    # Two square sealed beams a side, the turn lamp wrapping the corner outside them
    head, ind, amber, mids = [], [], [], []
    for s in (-1, 1):
        f = look((s * 0.735, face_(0.735, 0.865), 0.865), (s * 0.075, 1, 0))
        k.append(strip([f @ V((*q, 0)) for q in rect(0, 0, 0.42, 0.178)], [f.to_3x3() @ UP] * 4, [(-0.016, 0.0), (-0.010, 0.020), (0.008, 0.020), (0.014, -0.02)], "Alu", loop=True, angle=20))
        d.append(quad(0.43, 0.19, f @ T((0, 0, -0.022)), "Deep"))
        q = f @ T((s * 0.085, 0, -0.014))  # local x runs to the left here
        head.append(head_lens(q, 0.222, 0.150))
        mids.append(q.translation)
        q = f @ T((-s * 0.118, 0, -0.010))
        ind.append(marker(q, 0.160, 0.152, 0.022, "LampInd"))
        y = 2.63
        ind.append(marker(on_side(s, y, 0.885, NOSE.x(y) - 0.002), 0.13, 0.085, 0.018, "LampInd"))
        k.append(box((0.022, 0.12, 0.032), T((s * 1.060, 1.87, 0.972)), "Seal", 0))
    emit("LampHead", head, shade=beam_shade(mids, 0.10))
    # Bumper: painted steel channel with its ends turned back
    p = [(-1.10, 2.62), (-1.105, 2.78), (-1.05, 2.88), (-0.90, 2.915), (0, 2.95), (0.90, 2.915), (1.05, 2.88), (1.105, 2.78), (1.10, 2.62)]
    nn = [V(q).normalized() for q in ((-1, 0, 0), (-1, 0.3, 0), (-0.7, 0.75, 0), (-0.16, 1, 0), (0, 1, 0), (0.16, 1, 0), (0.7, 0.75, 0), (1, 0.3, 0), (1, 0, 0))]
    k.append(strip([V((x, y, 0.605)) for x, y in p], nn, [(-0.115, -0.09), (-0.115, -0.014), (-0.100, 0.0), (0.100, 0.0), (0.115, -0.014), (0.115, -0.09)], "BumperPaint", angle=40))
    for s in (-1, 1):
        k += [quad(0.16, 0.055, look((s * x, 2.95 - 0.043 * x + 0.004, 0.61), (s * 0.04, 1, 0)), "Deep") for x in (0.42, 0.64)]
        k.append(quad(0.05, 0.19, look((s * 0.30, 2.943, 0.605), (s * 0.04, 1, 0)), "SlatShade"))
    k += county_plate(look((0, 2.951, 0.615), FWD), "6087")
    k.append(letters("7", 0.10, look((0.94, 2.916, 0.605), (0.25, 1, 0)), "BoxInk"))
    emit("Dark", d, shade=lambda p, n: 0.7)
    return ind, amber


def box_body():
    """Sheet-metal box: rails, posts, riveted seams, roll-up door."""
    walls, k, r, ink, seam = [], [], [], [], []
    m = (BF + BB) / 2
    zb, zt = BZ + 0.10, BT - 0.10
    rad = 0.09  # front corners are round
    turn = [(s * (BW - rad + rad * math.cos(t)), BF - rad + rad * math.sin(t), s * math.cos(t), math.sin(t)) for s, ts in ((-1, (0, 0.8, math.pi / 2)), (1, (math.pi / 2, 0.8, 0))) for t in ts]
    path = [(-BW, BB, -1, 0), (-BW, -1.9, -1, 0), *turn, (BW, -1.9, 1, 0), (BW, BB, 1, 0)]
    zs = [zb, 1.7, zt]
    walls.append(skin([[(x, y, z) for x, y, *_ in path] for z in zs], [[(a, b, 0) for *_, a, b in path]] * 3, B))
    roof = [(-BW + 0.02, BB), (BW - 0.02, BB)] + [(x * 0.985, y - 0.015) for x, y, *_ in reversed(path[1:-1])]
    walls.append(face_of([(x, y) for x, y in roof], T((0, 0, BT - 0.012)), "RoofWhite"))
    k.append(face_of([(x, y) for x, y in roof], T((0, 0, BZ + 0.02)) @ Matrix.Diagonal((1, 1, -1, 1)), "Underbody"))
    P, N = [V((x, y, 0)) for x, y, *_ in path], [V((a, b, 0)) for *_, a, b in path]
    # Bottom rail, top rail with its rolled edge
    k.append(strip([q + V((0, 0, BZ + 0.055)) for q in P], N, [(-0.060, -0.03), (-0.060, 0.012), (-0.02, 0.012), (-0.014, 0.004), (0.046, 0.004), (0.050, 0.0)], "RailAlu", angle=30))
    k.append(strip([q + V((0, 0, BT - 0.055)) for q in P], N, [(-0.050, 0.0), (-0.046, 0.006), (0.020, 0.008), (0.048, -0.012), (0.056, -0.04)], "RailAlu", angle=50))
    # Riveted seams at every sheet, rivets along the rails
    for s in (-1, 1):
        for i in range(8):
            y = BB + 0.12 + 0.60 * (i + 0.5)
            seam.append(quad(0.036, zt - zb, on_side(s, y, (zb + zt) / 2, BW + 0.0018), "BoxShade"))
            r.append(rivets([(s * BW, y, z) for z in (1.35, 1.70, 2.05, 2.40, 2.75, 3.10)], (s, 0, 0), "BoxShade", 0.010, 0.006, 4))
        r.append(rivets([(s * (BW + 0.012), y, BZ + 0.015) for y in [BB + 0.2 + 0.30 * i for i in range(16)]], (s, 0, 0), "BoxShade", 0.010, 0.006, 4))
    for x in (-0.40, 0.40):
        seam.append(quad(0.036, zt - zb, look((x, BF + 0.0018, (zb + zt) / 2), FWD), "BoxShade"))
    # Markers: ambers at the front corners, reds at the back
    amber, tail = [], []
    for s in (-1, 1):
        amber.append(marker(on_side(s, BF - 0.17, BT - 0.052, BW + 0.004), 0.095, 0.042, 0.030, "LampAmber"))
        amber.append(marker(on_side(s, BF - 0.17, BZ + 0.05, BW + 0.004), 0.095, 0.042, 0.030, "LampAmber"))
        amber.append(marker(look((s * 0.98, BF + 0.002, BT - 0.055), FWD), 0.095, 0.042, 0.030, "LampAmber"))
        tail.append(marker(on_side(s, BB + 0.20, BZ + 0.05, BW + 0.004), 0.095, 0.042, 0.030, "LampTail"))
        k.append(quad(0.09, 0.04, on_side(s, BB + 0.34, BZ + 0.05, BW + 0.006), "ReflectorRed"))
    # Lettering
    for s in (-1, 1):
        ink.append(letters("TRI-COUNTY FREIGHT", 0.37, on_side(s, m + 0.02, 2.46, BW + 0.005), "BoxInk", stretch=0.95))
        ink.append(letters("PELL FALLS N.Y.", 0.19, on_side(s, m + 0.02, 1.98, BW + 0.005), "BoxInk", stretch=1.10))
        ink += [quad(3.98, h, on_side(s, m + 0.02, z, BW + 0.005), "BoxRed") for z, h in ((2.175, 0.030),)]
        ink.append(letters("7", 0.24, on_side(s, BB + 0.30, 1.42, BW + 0.005), "BoxInk"))
    ink.append(letters("7", 0.26, look((0.92, BF + 0.005, 3.00), FWD), "BoxInk"))
    back_end(k, r, ink, tail)
    emit("BoxWalls", walls, shade=lambda p, n: 0.35 + 0.65 * step(1.05, 1.9, p.z) if p.z < BT - 0.05 else 0.9)
    emit("BoxSeams", seam, shade=lambda p, n: 0.98)
    emit("BoxRivets", r, shade=lambda p, n: 1.0)
    return k, ink, amber, tail


def on_back(x, z, lift=0.0):
    return look((x, BB - lift, z), BACK)


def back_end(k, r, ink, tail):
    # Frame: posts, header and sill standing proud, door set in
    w, z0, z1 = 1.05, BZ + 0.10, BT - 0.27
    for s in (-1, 1):
        k.append(box((BW - w, 0.10, BT - BZ - 0.03), T((s * (BW + w) / 2, BB - 0.02, (BT + BZ) / 2)), "PostGrey", 0.012, "+y"))
        r.append(rivets([(s * (BW - 0.03), BB - 0.07, z) for z in (1.40, 1.90, 2.40, 2.90)], BACK, "PostLight", 0.010, 0.005, 4))
    k.append(box((2 * w, 0.10, BT - 0.01 - z1), T((0, BB - 0.02, (BT - 0.01 + z1) / 2)), "PostGrey", 0.012, "+y-x+x"))
    k.append(box((2 * w, 0.13, 0.13), T((0, BB - 0.035, BZ + 0.045)), "PostGrey", 0.012, "+y-x+x"))
    # Roll-up door: slats with a shadow line and a rounded lower lip each
    n = 8
    h = (z1 - z0) / n
    prof = []
    for i in range(n):
        z = z0 + h * i
        prof += [(z, 0.0, "SlatShade"), (z + 0.014, 0.016, B), (z + h - 0.012, 0.016, "SlatShade")]
    prof.append((z1, 0.0, "SlatShade"))
    y = BB + 0.055
    o = Mesh()
    for a, b in zip(prof, prof[1:]):
        q = face_of([(-w, a[0]), (w, a[0]), (w, b[0]), (-w, b[0])], look((0, 0, 0), BACK), a[2])
        q.v = [V((p.x, y - (a[1] if abs(p.z - a[0]) < 1e-6 else b[1]), p.z)) for p in q.v]
        o.add(q)
    k.append(o)
    k += [quad(0.05, z1 - z0, look((s * (w - 0.006), BB, (z0 + z1) / 2), (-s, -0.25, 0)), "Seal") for s in (-1, 1)]
    k.append(quad(2 * w, 0.14, look((0, BB + 0.058, z1), BACK), "Seal"))
    d = BB + 0.055 - 0.016 - 0.002
    at = lambda x, z, l=0.0: look((x, d - l, z), BACK)  # noqa: E731
    for x in (-0.62, 0.0, 0.62):  # hinges between the slats
        k += [box((0.075, 0.045, 0.008), at(x, z0 + h * i), "Alu", 0, "-z") for i in range(1, n)]
    # Latch, lift handle, strap
    k.append(box((0.26, 0.13, 0.012), at(0, z0 + 0.13), "Alu", 0, "-z"))
    k.append(box((0.17, 0.034, 0.030), at(0.0, z0 + 0.135, 0.010) @ R(-6, "Z"), "Steel", 0, "-z"))
    k.append(box((0.040, 0.16, 0.022), at(0.0, z0 + 0.07, 0.006), "Steel", 0, "-z"))
    k.append(box((0.22, 0.030, 0.045), at(-0.45, z0 + 0.10), "Alu", 0, "-z"))
    k.append(quad(0.028, 0.34, at(0.40, z0 + 0.22, 0.010), "BodyInk"))
    ink.append(letters("7", 0.17, at(0.80, z0 + h * 6.5, 0.003), "BoxInk"))
    ink.append(letters("TRI-COUNTY FREIGHT", 0.145, at(0, z0 + h * 5.5, 0.003), "BoxInk"))
    ink.append(letters("PELL FALLS N.Y.", 0.10, at(0, z0 + h * 4.5, 0.003), "BoxInk", stretch=1.1))
    # Red markers along the header
    for x in (-1.12, -0.16, 0, 0.16, 1.12):
        tail.append(marker(on_back(x, BT - 0.13, 0.070), 0.10, 0.045, 0.030, "LampTail"))


def running_gear(ind, tail):
    """Frame, sill with its lamps, underride bar, tanks, steps, axles, exhaust, flaps."""
    o, k, brake = [], [], []
    for s in (-1, 1):
        o.append(box((0.075, 6.8, 0.22), T((s * 0.42, -0.78, 0.83)), "FrameSteel", 0))
        o.append(quad(1.20, 0.50, on_side(s, AXR, 0.78, 0.55), "Deep"))
        o.append(tube([(s * 0.48, AXR - 0.60, 0.72), (s * 0.48, AXR, 0.56), (s * 0.48, AXR + 0.60, 0.72)], [0.030, 0.045, 0.030], "AxleRust", 4, caps=False))
        o.append(quad(0.54, 0.46, look((s * 0.90, AXR - 0.62, 0.52), BACK), "Seal"))
        o.append(quad(0.23, 0.28, look((s * 0.93, 1.53, 0.50), BACK), "Seal"))
        o.append(box((0.10, 0.10, 0.34), T((s * 0.62, BB + 0.10, 0.72)), "FrameSteel", 0, "-z+z"))
        # Lamps on brackets below the sill: turn, brake and tail, reverse
        k.append(box((0.62, 0.030, 0.155), T((s * 0.86, BB - 0.045, BZ - 0.105)), "FrameSteel", 0))
        f = lambda x: look((s * x, BB - 0.061, BZ - 0.105), BACK)  # noqa: E731, B023
        for x, r_, name, to in ((1.075, 0.056, "LampInd", ind), (0.925, 0.056, "LampBrake", brake), (0.775, 0.056, "LampTail", tail), (0.635, 0.045, "ReverseLens", k)):
            a, b = lamp(f(x), r_, name, 10, 0.024, rim=0.010)
            k.append(a)
            to.append(b)
        k.append(lathe([(0.036, 0), (0, 0.010)], on_back(s * 1.125, BZ + 0.045, 0.102), "ReflectorRed", 6))
        # Rubber dock blocks
        k.append(box((0.13, 0.045, 0.19), T((s * 1.10, BB - 0.115, BZ + 0.03)), "Seal", 0, "+y"))
    k += [box((2.10, 0.08, 0.105), T((0, BB + 0.02, 0.500)), "FrameSteel", 0.010)]
    k += [box((0.085, 0.06, 0.50), T((s * 0.62, BB + 0.02, 0.77)), "FrameSteel", 0, "-z+z") for s in (-1, 1)]
    for i in range(10):  # red and white bands were not yet the rule: plain red reflectors
        if i in (1, 8):
            k.append(quad(0.09, 0.05, on_back(-0.95 + 0.2111 * i, 0.500, 0.0225), "ReflectorRed"))
    for y in (-3.9, -3.3, -2.7, -1.4, -0.8, -0.2, 0.4):  # cross-members under the box floor
        o.append(box((2.30, 0.06, 0.09), T((0, y, BZ - 0.055)), "PostGrey", 0, "+z"))
    o.append(tube([(-0.62, AXR, TR), (0.62, AXR, TR)], 0.070, "AxleRust", 6, caps=False))
    o.append(lathe([(0.0, -0.18), (0.12, -0.15), (0.18, -0.02), (0.10, 0.16), (0.05, 0.22)], T((0, AXR, TR)) @ R(-90, "X"), "AxleRust", 9, 60))
    o.append(tube([(0, AXR + 0.22, 0.44), (0, 1.5, 0.66)], 0.05, "FrameSteel", 5, caps=False))
    o.append(tube([(-0.80, AXF, 0.38), (-0.48, AXF, 0.30), (0.48, AXF, 0.30), (0.80, AXF, 0.38)], 0.045, "AxleRust", 5, caps=False, smooth=False))
    # Round fuel tank under the left of the cab and box, straps, cap; battery box and air tank on the right
    c = T((-0.83, 0.52, 0.64)) @ R(-90, "X")
    o.append(lathe([(0, 0.62), (0.225, 0.60), (0.235, 0.585), (0.235, -0.585), (0.225, -0.60), (0, -0.62)], c, "Alu", 16, 40))
    o += [lathe([(0.241, y - 0.025), (0.241, y + 0.025)], c, "FrameSteel", 16, 40) for y in (-0.32, 0.32)]
    o.append(lathe([(0.045, 0), (0.045, 0.035), (0, 0.040)], look((-0.99, 0.12, 0.83), (-0.7, 0, 0.7)), "Steel", 8))
    o.append(box((0.44, 0.62, 0.40), T((0.84, 0.72, 0.64)), "FrameSteel", 0.012))
    o.append(tube([(0.80, -0.55, 0.66), (0.80, 0.25, 0.66)], 0.125, "FrameSteel", 10))
    for s in (-1, 1):  # two steps up to each door
        for z, x in ((0.47, 1.045), (0.755, 1.02)):
            o.append(box((0.20, 0.60, 0.030), T((s * (x - 0.05), 1.16 if s < 0 else 1.13, z)), "RailAlu", 0))
        o += [box((0.03, 0.03, 0.36), T((s * 0.985, y, 0.63)), "FrameSteel", 0, "-z+z") for y in (0.89, 1.42)]
    o.append(tube([(0.30, 1.4, 0.52), (0.30, 0.3, 0.50), (0.30, -0.6, 0.52), (0.62, -1.05, 0.52), (1.10, -1.18, 0.46)], 0.042, "Pipe", 6, smooth=False))
    o.append(tube([(0.30, 0.9, 0.50), (0.30, -0.1, 0.50)], 0.11, "Pipe", 8))
    o.append(quad(0.062, 0.062, look((1.102, -1.181, 0.46), (0.95, -0.25, -0.1)), "Deep"))
    k += county_plate(on_back(-0.30, BZ - 0.115, 0.03), "6087", "COMMERCIAL")
    k.append(box((0.34, 0.02, 0.17), T((-0.30, BB - 0.012, BZ - 0.115)), "FrameSteel", 0))
    emit("Gear", o)
    emit("LampBrake", brake)
    return k


def mirrors(k):
    for s in (-1, 1):
        c = V((s * 1.33, 1.52, 1.86))
        k.append(tube([(s * 1.00, 1.60, 1.52), (s * 1.30, 1.55, 1.50), (s * 1.345, 1.545, 1.86), (s * 1.30, 1.50, 2.18), (s * 0.965, 1.44, 2.13)], 0.0125, "TrimBlack", 4, smooth=False))
        k.append(tube([(s * 1.00, 0.95, 1.56), (s * 1.33, 1.53, 1.62)], 0.009, "TrimBlack", 3))
        f = look(c + V((0, -0.022, 0)), (-s * 0.22, -1, 0))
        k.append(box((0.175, 0.385, 0.045), f @ T((0, 0, -0.026)), "Alu", 0.012))
        k.append(quad(0.157, 0.367, f @ T((0, 0, -0.0015)), "Mirror"))
        k += dish(look((s * 1.315, 1.52, 1.56), (-s * 0.22, -1, -0.05)), 0.085)
        # Grab handle behind the door
        k.append(tube([(s * 1.02, CB + 0.045, 1.05), (s * 1.06, CB + 0.045, 1.07), (s * 1.045, CB + 0.045, 1.62), (s * 1.005, CB + 0.045, 1.64)], 0.011, "Alu", 4, smooth=False))


def inside():
    o = []
    o.append(quad(1.98, 1.30, T((0, 1.12, 0.92)), "FloorDark"))
    o.append(quad(1.98, 1.30, T((0, 1.12, 0.90)) @ R(180, "X"), "Underbody"))
    o.append(quad(1.86, 1.30, look((0, CB + 0.05, 1.56), FWD), "CabTrim"))
    o.append(quad(1.50, 0.60, T((0, 1.06, 2.26)) @ R(180, "X"), "CabTrim"))
    o += [quad(0.95, 0.60, look((s * 0.975, 1.12, 1.27), (-s, 0, 0)), "CabTrim") for s in (-1, 1)]
    for x, w in ((-0.52, 0.56), (0.40, 0.90)):
        o.append(box((w, 0.16, 0.66), T((x, 0.77, 1.62)) @ R(8, "X"), "SeatDark", 0.03))
        o.append(box((w, 0.50, 0.16), T((x, 1.03, 1.24)), "SeatDark", 0))
    o.append(box((1.86, 0.32, 0.24), T((0, 1.62, 1.50)), "DashDark", 0, "-z"))
    o.append(box((0.46, 0.22, 0.075), T((-0.52, 1.54, 1.645)), "DashDark", 0, "-z"))
    c = (-0.52, 1.40, 1.585)
    o += steering_wheel(c, 0.215, 34)
    o += driver((-0.52, 0.99, 1.315), c)
    o.append(box((0.26, 0.20, 0.035), T((0.35, 1.60, 1.63)) @ R(5, "Z"), "Reflect", 0, "-z"))  # clipboard on the dash
    emit("Within", o)


fit, roof_lamps = cab()
turns, _ = bonnet(fit)
box_bits, ink, box_ambers, tails = box_body()
mirrors(fit)
fit += running_gear(turns, tails)
ink += [letters("7", 0.15, on_side(s, 1.13, 1.17, side_x(1.17) + 0.004), "RoofWhite") for s in (-1, 1)]
ink += [letters("TRI-COUNTY FREIGHT", 0.050, on_side(s, 1.13, 1.045, side_x(1.045) + 0.004), "RoofWhite") for s in (-1, 1)]
emit("CabTrimmings", fit)
emit("BoxTrim", box_bits, shade=lambda p, n: 0.9 if n.z > -0.5 else 0.45)
emit("Paintwork", ink)
emit("LampAmber", roof_lamps, box_ambers)
emit("LampTail", tails)
emit("LampInd", turns)
inside()
put_wheels(TR, TW, RIM, 0.272, AXF, AXR, 0.925, 0.965, studs=8, holes=8)
wrap(sys.argv[sys.argv.index("--") + 1], "boxtruck")
