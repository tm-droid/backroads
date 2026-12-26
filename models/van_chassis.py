"""Wheels, brakes, suspension, frame, driveline, exhaust and tank of the van."""
import math

from van_kit import *  # noqa: F403
from van_shape import *  # noqa: F403

UB = "Underbody"
FWD, BACK = V((0, 1, 0)), V((0, -1, 0))


def tyre():
    """LT225/75 R16 highway tyre: four ribs, three grooves, notched shoulders. Axle along x, outer side towards -x."""
    r0 = 0.2085
    wall = [(0.078, r0 - 0.005), (0.096, r0 + 0.010), (0.1095, 0.262), (0.1125, 0.295), (0.1095, 0.325), (0.101, 0.3455), (0.090, 0.3570)]
    tread = [(0.049, 0.3622), (0.0435, 0.3510), (0.038, 0.3630), (0.006, 0.3648)]
    prof = [(r, -x) for x, r in wall + tread] + [(0.3530, 0.0)] + [(r, x) for x, r in reversed(wall[::3] + tread)]
    o = [lathe(prof, R(90, "Y"), "Tyre", 32, 32)]
    n = 32
    for i in range(n):
        for s in (-1, 1):  # sipes: thin dark cuts over the shoulder and across the middle ribs
            f = R(360 * (i + 0.5) / n, "X") @ Matrix.Diagonal((1, 1, 0.9960, 1))
            q = [V((s * x, d, r)) for x, r, d in ((0.0665, 0.3612, -0.002), (0.0665, 0.3612, 0.002), (0.0900, 0.3578, 0.0035), (0.0900, 0.3578, 0.0005))]
            o.append(flat(q, "Void", (s * 0.3, 0, 1)).moved(f))
            q = [V((s * x, d, r)) for x, r, d in ((0.0900, 0.3578, 0.0005), (0.0900, 0.3578, 0.0035), (0.1030, 0.3440, 0.004), (0.1030, 0.3440, 0.001))]
            if s < 0:
                o.append(flat(q, "Void", (s, 0, 0.6)).moved(f))
            if i % 2:
                q = [V((s * x, d, 0.3654)) for x, d in ((0.0100, -0.005), (0.0100, -0.002), (0.0350, 0.005), (0.0350, 0.002))]
                o.append(flat(q, "Void", (0, 0, 1)).moved(f))

    def curved(body, r, size, mid, up):
        out, adv = [], size * 0.82
        for k, ch in enumerate(body):
            if ch == " ":
                continue
            a = mid + (k - (len(body) - 1) / 2) * adv / r * (-1 if up else 1)
            y, z, u = math.cos(a) * r, math.sin(a) * r, 1 if up else -1
            out.append(text(ch, size, look((-0.1138, -y, z), (-1, 0, 0), (0, -math.cos(a) * u, math.sin(a) * u)), "TyreLetter", res=2 if size > 0.02 else 1))
        return out

    o += curved("LONGHAUL", 0.283, 0.030, math.pi / 2, True)
    o += curved("LT225/75R16", 0.280, 0.016, -math.pi / 2, False)
    return Mesh().add(o)


def rim(front):
    """White steel truck wheel: eight round holes, eight nuts, open centre with the hub standing through."""
    axis = R(-90, "Y")
    m = "SteelWheel"
    out, inn = 0.082, -0.082
    o = [lathe([(0.2150, inn), (0.203, inn + 0.012), (0.180, inn + 0.070), (0.180, 0.030)], axis, m, 20, 40).flipped()]
    o.append(lathe([(0.2010, out - 0.014), (0.2165, out - 0.003), (0.2155, out + 0.002), (0.209, out - 0.001), (0.1990, out - 0.010), (0.1780, 0.014)], axis, m, 26, 40))

    def disc(r, a):
        z = 0.014 + 0.030 * step(0.180, 0.128, r) - 0.018 * step(0.108, 0.090, r)
        return V((-z, r * math.cos(a), r * math.sin(a)))

    n = 8
    hole = [(0.146 + math.cos(t) * 0.0150, math.sin(t) * 0.0165 / 0.146) for t in (2 * math.pi * i / 8 for i in range(8))]
    half = math.pi / n
    pn = panel(disc, [(0.060, -half), (0.060, 0), (0.060, half), (0.112, half), (0.181, half), (0.181, 0), (0.181, -half), (0.112, -half)], m, holes=[hole], rows=[-half / 2, half / 2], cols=[0.090, 0.099, 0.108, 0.128, 0.164], want=(-1, 0, 0), hem=(0, 0), hole_hem=(0.003, 0.005), keep=lambda r, a: r < 0.0601 or r > 0.1809 or abs(abs(a) - half) < 1e-3)
    for i in range(n):
        o.append(pn.moved(R(360 * i / n, "X")))
    o.append(lathe([(0, 0.004), (0.180, 0.004)], axis, UB, 14))
    for i in range(8):
        a = 2 * math.pi * i / 8 + 0.2
        c = V((-0.026, 0.0825 * math.cos(a), 0.0825 * math.sin(a)))
        o.append(lathe([(0.0125, 0), (0.0120, 0.013), (0.006, 0.022), (0, 0.022)], look(c, (-1, 0, 0)), "Steel", 6, 30))
    o.append(lathe([(0.061, 0.020), (0.056, 0.024), (0.050, 0.023)], axis, "Rust", 14))
    if front:
        o.append(lathe([(0.053, 0.020), (0.052, 0.050), (0.036, 0.057), (0.033, 0.078), (0.024, 0.090), (0, 0.094)], axis, "Steel", 14, 40))
    else:
        o.append(lathe([(0.053, 0.020), (0.052, 0.085), (0.046, 0.091), (0, 0.096)], axis, UB, 14, 40))
        for i in range(8):
            a = math.pi * i / 4
            o.append(bolt((-0.0905, 0.038 * math.cos(a), 0.038 * math.sin(a)), (-1, 0, 0), 0.0055, 0.004))
    o.append(tube([(-0.050, 0, 0.186), (-0.078, 0, 0.181)], 0.004, "Rubber", 5))
    o.append(box((0.010, 0.034, 0.007), T((-0.082, 0.11, -0.176)) @ R(32, "X"), "Steel", 0.002))
    return Mesh().add(o)


def brakes(front):
    axis = R(-90, "Y")
    if front:
        spin = lathe([(0.080, -0.055), (0.158, -0.055), (0.158, -0.028), (0.080, -0.028), (0.074, 0.010), (0, 0.012)], axis, ["BrakeDisc"] * 3 + ["Rust"] * 2, 24)
        c = Mesh()
        path = [(0.108 * math.cos(a), 0.108 * math.sin(a)) for a in (math.radians(d) for d in (148, 164, 180, 196, 212))]
        c.add(loft([[(x, y * k, z * k) for x, k in ((-0.004, 1.0), (-0.004, 1.38), (0.004, 1.54), (0.075, 1.54), (0.092, 1.42), (0.092, 0.95))] for y, z in path], "Steel", angle=40))
        c.add(tube([(0.086, -0.125, 0.0), (0.125, -0.125, 0.004)], 0.028, "Steel", 10))
        return c, spin
    spin = lathe([(0.166, -0.085), (0.168, -0.080), (0.168, -0.014), (0.160, 0.000), (0, 0.010)], axis, "Rust", 20)
    c = lathe([(0.0, -0.095), (0.166, -0.095), (0.172, -0.088), (0.172, -0.078)], axis, UB, 20)
    return c, spin


def wheels():
    t = tyre()
    for c, tag, front in ((AXLE_F, "F", True), (AXLE_R, "R", False)):
        fixed, spin = brakes(front)
        w = Mesh().add(t, rim(front), spin)
        for s, side_ in ((-1, "L"), (1, "R")):
            m = T((-TRACK, c, HUB)) @ R(23 if front else 58, "X")
            q, k = w.moved(m), fixed.moved(T((-TRACK, c, HUB)))
            if s > 0:  # turned round, not mirrored, so the lettering still reads
                m = T((TRACK, c, HUB)) @ R(180, "Z") @ R(71 if front else 12, "X")
                q, k = w.moved(m), k.mirrored()
            emit(f"Wheel_{tag}{side_}", q, pivot=(s * TRACK, c, HUB), axis="x", axis_dir=(-1, 0, 0))
            emit(f"{'Caliper' if front else 'DrumPlate'}_{tag}{side_}", k, pivot=(s * TRACK, c, HUB), axis="z", axis_dir=(0, 0, -1))
    prof = [(0.180, 0.03), (0.200, 0.05), (0.2085, 0.078), (0.300, 0.110), (0.345, 0.095), (0.360, 0.0), (0.345, -0.095), (0.300, -0.110), (0.2085, -0.078), (0.180, -0.03)]
    p = T((0, -2.250, 0.420))
    o = [lathe(prof, p, ["SteelWheel"] * 2 + ["Tyre"] * 6 + ["SteelWheel"], 16, 45), lathe([(0.182, 0.0), (0.10, -0.02), (0.04, -0.01), (0, -0.01)], p, "SteelWheel", 14), lathe([(0.182, 0.0), (0.10, 0.02), (0.04, 0.01), (0, 0.01)], p, "SteelWheel", 14)]
    o = [facing(q, lambda a: a - V((0, -2.250, 0.420))) for q in o]
    o += [cyl((0, -2.250, 0.38), (0, -2.250, 0.63), 0.009, "Steel", 6), box((0.24, 0.045, 0.012), T((0, -2.250, 0.395)), "Rust", 0.002)]
    emit("Spare", o)


RX = 0.420


def frame():
    o = []
    rail = [(2.36, 0.545), (1.30, 0.545), (0.95, 0.480), (-0.95, 0.480), (-1.25, 0.565), (-2.10, 0.565), (-2.62, 0.545)]
    for s in (-1, 1):
        h, w, t = 0.066, 0.058, 0.006
        prof = [(0, -h), (0, h), (-w, h), (-w, h - t), (-t, h - t), (-t, -h + t), (-w, -h + t), (-w, -h)]
        o.append(loft([[(s * (RX + a), y, z + b) for a, b in prof] for y, z in rail], UB, angle=35))
        for y, z in ((1.05, 0.545), (0.20, 0.545), (-0.72, 0.545), (-2.30, 0.625)):  # body mounts
            o.append(lathe([(0.032, 0), (0.032, 0.040)], T((s * (RX + 0.035), y, z)), "Rubber", 7))
            o.append(box((0.12, 0.08, 0.008), T((s * (RX + 0.035), y, z)), UB, 0))
    for y, z in ((2.30, 0.535), (0.42, 0.455), (-0.62, 0.480), (-2.02, 0.580), (-2.58, 0.540)):
        o.append(box((2 * RX, 0.090, 0.050), T((0, y, z)), UB, 0.008))
    # Front crossmember with coil towers, arms, coils and dampers
    o.append(loft([[(x, 1.70 + a, z + b) for a, b in rrect(0.20, 0.09, 0.02, 2)] for x, z in ((-0.46, 0.40), (-0.30, 0.33), (0.30, 0.33), (0.46, 0.40))], UB, angle=40))
    for s in (-1, 1):
        hub = V((s * 0.735, 1.70, HUB))
        low, up = hub + V((0, 0, -0.115)), hub + V((s * -0.03, -0.01, 0.155))
        for y in (1.58, 1.84):
            o.append(tube([(s * 0.36, y, 0.310), (s * 0.55, (y + 1.70) / 2, 0.275), low], [0.024, 0.026, 0.020], UB, 6, 5, flat=0.7))
        o.append(flat([(s * 0.40, 1.60, 0.298), (s * 0.40, 1.82, 0.298), low + V((0, 0, 0.0)), (s * 0.60, 1.66, 0.275)], UB, (0, 0, -1)))
        for y in (1.62, 1.79):
            o.append(tube([(s * 0.475, y, 0.560), up], [0.018, 0.015], UB, 6))
        o.append(tube([low, hub + V((s * -0.02, 0, 0)), up], [0.026, 0.042, 0.022], UB, 8, 5))
        o.append(cyl(hub + V((s * -0.02, 0, 0)), hub + V((s * 0.06, 0, 0)), 0.038, UB, 10))
        turns, n = 4.6, 23
        coil = [V((s * 0.545 + 0.058 * math.cos(a), 1.70 + 0.058 * math.sin(a), 0.300 + 0.27 * i / n)) for i, a in ((i, 2 * math.pi * turns * i / n) for i in range(n + 1))]
        o.append(tube(coil, 0.0085, "Steel", 3))
        o.append(cyl((s * 0.545, 1.70, 0.29), (s * 0.545, 1.70, 0.58), 0.024, "PlasticBlack", 7))
        o.append(lathe([(0.030, 0), (0.078, 0.004), (0.078, 0.035)], T((s * 0.545, 1.70, 0.568)), UB, 12))
        o.append(tube([(s * 0.18, 1.535, 0.350), hub + V((s * -0.03, -0.165, -0.03))], 0.012, UB, 6))
    o.append(cyl((-0.30, 1.535, 0.350), (0.30, 1.535, 0.350), 0.014, UB, 7))
    o.append(tube([(-0.66, 1.86, 0.29), (-0.60, 2.02, 0.42), (-0.35, 2.10, 0.45), (0.35, 2.10, 0.45), (0.60, 2.02, 0.42), (0.66, 1.86, 0.29)], 0.012, UB, 5, 10))  # anti-roll bar
    o.append(box((0.11, 0.18, 0.13), T((-0.47, 1.98, 0.555)), "EngineMetal", 0.012))
    o.append(cyl((-0.47, 1.90, 0.60), (-0.47, 1.32, 0.86), 0.011, "Steel", 6))
    emit("Frame", o)


def rear_axle():
    c = AXLE_R
    o = [cyl((-0.76, c, HUB), (0.76, c, HUB), 0.041, UB, 10)]
    ax = look((0, c, HUB), BACK)
    o.append(lathe([(0.118, -0.085), (0.134, -0.050), (0.134, 0.050), (0.126, 0.056), (0.116, 0.080), (0.080, 0.106), (0, 0.114)], ax, UB, 16, 40))
    for i in range(10):
        a = 2 * math.pi * i / 10
        o.append(bolt(ax @ V((0.124 * math.cos(a), 0.124 * math.sin(a), 0.054)), BACK, 0.007, 0.005))
    o.append(lathe([(0.118, 0.07), (0.092, 0.13), (0.056, 0.20), (0.050, 0.245), (0.030, 0.25)], look((0, c, HUB), (0, 1, 0.03)), UB, 10, 40))
    top_, seat, L = 0.500, HUB + 0.048, 0.70
    for s in (-1, 1):
        x = s * 0.520
        o.append(tube([(s * 0.10, c, HUB), (s * 0.26, c, HUB)], [0.074, 0.044], UB, 10))
        for k in range(4):  # leaf spring
            ll = L * (1 - 0.23 * k)
            pts = [V((x, c + u, seat + 0.028 - 0.0095 * k + (top_ - seat - 0.03) * (u / L) ** 2)) for u in [ll * (i / 3 - 1) for i in range(7)]]
            o.append(strip(pts, [V((0, 0, 1))] * 7, [(-0.034, -0.0040), (-0.034, 0.0040), (0.034, 0.0040), (0.034, -0.0040)], UB))
            o.append(strip(pts, [V((0, 0, -1))] * 7, [(-0.034, 0.004), (0.034, 0.004)], UB))
        for y in (c - L, c + L):
            eye = V((x, y, top_ - 0.004))
            o.append(cyl(eye + V((-0.038, 0, 0)), eye + V((0.038, 0, 0)), 0.021, UB, 8))
            for q in (-0.042, 0.042):
                o.append(box((0.008, 0.052, 0.120), T(eye + V((q, 0, 0.045))), UB, 0))
            o.append(bolt(eye + V((s * 0.046, 0, 0)), (s, 0, 0), 0.012, 0.009))
        o.append(box((0.094, 0.160, 0.012), T((x, c, seat + 0.040)), UB, 0.003))
        o.append(box((0.084, 0.120, 0.050), T((x, c, HUB + 0.028)), UB, 0.004))
        for y in (-0.050, 0.050):
            o.append(tube([(x - 0.040, c + y, seat + 0.070), (x - 0.040, c + y, HUB), (x - 0.026, c + y, HUB - 0.043), (x + 0.026, c + y, HUB - 0.043), (x + 0.040, c + y, HUB), (x + 0.040, c + y, seat + 0.070)], 0.0070, "Steel", 3, smooth=False))
        a, b = V((s * 0.360, c - 0.09, HUB - 0.02)), V((s * 0.300, c - 0.24, 0.610))
        m = a.lerp(b, 0.52)
        o += [cyl(a, m, 0.025, "Steel", 7), cyl(m, b, 0.030, "PlasticBlack", 7), box((0.05, 0.05, 0.06), T(a + V((0, 0, 0.02))), UB, 0.003)]
    emit("AxleRear", o)


def driveline():
    o = [lathe([(0.205, 0), (0.200, 0.03), (0.150, 0.16), (0.120, 0.20)], look((0, 0.88, 0.610), BACK), "EngineMetal", 16)]
    o.append(loft([[(a, y, b + z) for a, b in rrect(w, h, 0.03, 2)] for y, w, h, z in ((0.70, 0.24, 0.25, 0.585), (0.62, 0.22, 0.23, 0.575), (0.38, 0.18, 0.20, 0.560), (0.10, 0.12, 0.13, 0.545))], "EngineMetal", angle=40))
    o.append(box((0.30, 0.26, 0.05), T((0, 0.52, 0.462)), "EngineMetal", 0.012))
    for i in range(8):
        a = 2 * math.pi * i / 8
        o.append(bolt((0.195 * math.cos(a), 0.872, 0.610 + 0.195 * math.sin(a)), BACK, 0.008, 0.006))
    emit("Gearbox", o)
    a, b = V((0, 0.050, 0.540)), V((0, AXLE_R + 0.265, HUB + 0.010))
    d, r = (b - a).normalized(), 0.044
    o = [tube([a + d * 0.05, a + d * 0.09, b - d * 0.09, b - d * 0.05], [r * 0.6, r, r, r * 0.6], UB, 9, smooth=False)]
    for p, k in ((a, 1), (b, -1)):
        q = look(p, d * k)
        o += [box((0.084, 0.018, 0.022), q @ T((0, 0, 0.018)), UB, 0.004), box((0.018, 0.084, 0.022), q @ T((0, 0, 0.026)), UB, 0.004), lathe([(0.046, -0.012), (0.046, 0.0), (0.02, 0.006)], q, UB, 10)]
    emit("DriveshaftRear", o, pivot=(a + b) / 2, axis="y", axis_dir=d)


def exhaust():
    o = []
    path = [(0.292, 1.14, 0.60), (0.31, 0.94, 0.45), (0.30, 0.72, 0.385), (0.27, 0.40, 0.380), (0.27, 0.0, 0.380), (0.27, -0.18, 0.390)]
    o.append(tube(path, 0.029, "Exhaust", 8, 9, caps=False))
    o.append(tube([(-0.292, 1.14, 0.60), (-0.31, 1.00, 0.43), (-0.18, 0.86, 0.360), (0.12, 0.80, 0.355), (0.28, 0.70, 0.380)], 0.026, "Exhaust", 7, 9, caps=False))
    for x, z, w, h, r, ys in ((0.27, 0.380, 0.17, 0.10, 0.045, (0.44, 0.40, 0.10, 0.06)), (0.27, 0.400, 0.26, 0.15, 0.068, (-0.18, -0.20, -0.86, -0.88))):
        o.append(loft([[(x + a * k, y, z + b * k) for a, b in rrect(w, h, r, 3)] for y, k in zip(ys, (0.4, 1, 1, 0.4))], "Exhaust", angle=40))
    tail_ = [(0.27, -0.87, 0.400), (0.27, -1.10, 0.420), (0.25, -1.40, 0.560), (0.25, -1.70, 0.585), (0.28, -1.98, 0.500), (0.44, -2.14, 0.410), (0.72, -2.26, 0.385), (0.93, -2.36, 0.375), (0.985, -2.39, 0.370)]
    o.append(tube(tail_, 0.0255, "Exhaust", 7, 16, caps=False))
    o.append(tube(list(reversed(tail_[-3:])), 0.0225, "Void", 8, 5, caps=False).flipped())
    for p in ((0.27, -1.04, 0.41), (0.60, -2.215, 0.395)):
        o += [cyl(p, (p[0], p[1], 0.60), 0.005, UB, 5), cyl((p[0], p[1] - 0.012, p[2]), (p[0], p[1] + 0.012, p[2]), 0.031, "Steel", 8)]
    emit("Exhaust", o)


def tank():
    o = [loft([[(-0.665 + a * k, y, 0.420 + b * k) for a, b in rrect(0.40, 0.24, 0.05, 3)] for y, k in ((-0.18, 0.93), (-0.20, 1), (-1.05, 1), (-1.07, 0.93))], "Tank", angle=40)]
    for y in (-0.38, -0.86):
        o.append(ring(rrect(0.412, 0.252, 0.055, 1), rrect(0.392, 0.232, 0.050, 1), 0.034, look((-0.665, y, 0.420), FWD), "Rust", 0.001))
    o.append(tube([(-0.930, -0.560, 0.795), (-0.925, -0.565, 0.720), (-0.915, -0.57, 0.62), (-0.82, -0.57, 0.52)], 0.022, "Rubber", 7, 8))
    for d in (0, 0.014):
        o.append(tube([(-0.350, 1.2, 0.54 + d), (-0.350, 0.9, 0.46 + d), (-0.350, -0.85, 0.46 + d), (-0.350, -1.25, 0.545 + d), (-0.30, -1.58, 0.50 + d)], 0.004, "Steel", 4, smooth=False))
    emit("FuelTank", o)


def running_gear():
    wheels()
    frame()
    rear_axle()
    driveline()
    exhaust()
    tank()
