"""Wheels, brakes, axles, springs, frame, driveline, exhaust and tank."""
import math

from pickup_kit import *  # noqa: F403
from pickup_shape import *  # noqa: F403

UB = "Underbody"


def tyre():
    """235/75 R15: 0.724 m across. Axle along x, outer side towards -x."""
    r0, w = 0.1955, TYRE_W / 2
    # x across, radius: bead, bulging sidewall, shoulder, slightly crowned tread
    half = [(0.076, r0 - 0.004), (0.106, r0 + 0.035), (0.1172, 0.275), (0.1165, 0.305), (0.109, 0.334), (0.097, 0.3465), (0.0, 0.3525)]
    prof = [(r, -x) for x, r in half] + [(r, half[i][0]) for i, r in ((5, 0.3465), (3, 0.305), (2, 0.275), (0, r0))]
    axis = R(90, "Y")  # local z becomes +x
    o = [lathe(prof, axis, "Tyre", 32, 45)]
    n = 28
    for i in range(n):
        a = 360 * i / n
        for s in (-1, 1):
            # Shoulder lug: a wedge that dies into the sidewall, two lengths in turn
            f = R(a + (6.4 if s > 0 else 0), "X")
            w = 0.058 if i % 2 else 0.050
            lug = [(0.066, 0.3595), (0.097, 0.3560), (0.1135, 0.336 if i % 2 else 0.341), (0.111, 0.326)]
            v = [(s * x, y, z) for y in (-w / 2, w / 2) for x, z in lug + [(0.062, 0.345)]]
            q = [(0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (0, 4, 3, 2, 1), (5, 6, 7, 8, 9)]
            o.append(facing(soft(v, q, "Tyre", 50), lambda p: p - V((0, 0, 0.30)) - V((p.x * 0.2, 0, 0))).moved(f))
        for s in (-1, 1):
            f = R(a + 6.4 + s * 1.7, "X") @ T((s * 0.027, 0, 0.3535)) @ R(s * 24, "Z")
            o.append(box((0.046, 0.046, 0.0165), f, "Tyre", 0.0, "-z"))
    # Raised lettering, our own
    def curved(body, r, size, mid, up):
        out, adv = [], size * 0.80
        for k, ch in enumerate(body):
            if ch == " ":
                continue
            a = mid + (k - (len(body) - 1) / 2) * adv / r * (-1 if up else 1)
            y, z = math.cos(a) * r, math.sin(a) * r
            face = look((-0.1184, -y, z), (-1, 0, 0.10 * 0), (0, -math.cos(a) * (1 if up else -1), math.sin(a) * (1 if up else -1)))
            out.append(text(ch, size, face, "TyreLetter"))
        return out

    o += curved("HAYMAKER", 0.272, 0.034, math.pi / 2, True)
    o += curved("LT235/75R15", 0.268, 0.017, -math.pi / 2, False)
    return Mesh().add(o)


def rim(front):
    """Painted steel wheel, eight slots, five nuts, axle hub or manual locking hub."""
    axis = R(-90, "Y")  # local z points out, towards -x
    out, inn = 0.083, -0.083
    m = "SteelWheel"
    o = [lathe([(0.2040, inn), (0.1905, inn + 0.012), (0.166, inn + 0.072), (0.166, 0.030)], axis, m, 32, 40).flipped(), lathe([(0.1885, out - 0.016), (0.2045, out - 0.003), (0.2030, out + 0.002), (0.197, out - 0.001), (0.1865, out - 0.010), (0.178, out - 0.036), (0.1640, 0.019)], axis, m, 32, 40)]
    # Disc with slots, cut from one pressed surface
    def disc(r, a):
        z = 0.030 + 0.026 * math.sin(math.pi * step(0.070, 0.165, r)) - 0.010 * step(0.12, 0.166, r) + 0.004 * (1 - step(0.066, 0.074, r))
        return V((-z, r * math.cos(a), r * math.sin(a)))

    n = 8
    seg = Mesh()
    slot_ = [(0.137 + b, c) for c, b in ((-0.17, -0.004), (-0.13, -0.012), (0, -0.0135), (0.13, -0.012), (0.17, -0.004), (0.15, 0.010), (0, 0.0135), (-0.15, 0.010))]
    half = math.pi / n
    pn = panel(disc, [(0.050, -half), (0.050, 0), (0.050, half), (0.100, half), (0.167, half), (0.167, 0), (0.167, -half), (0.100, -half)], m, holes=[slot_], rows=[-half / 2, half / 2], cols=[0.074, 0.106], want=(-1, 0, 0), hem=(0, 0), hole_hem=(0.003, 0.003), keep=lambda r, a: r < 0.0501 or r > 0.1669 or abs(abs(a) - half) < 1e-3)
    for i in range(n):
        seg.add(pn.moved(R(360 * i / n, "X")))
    o.append(seg)
    o.append(lathe([(0.050, 0.030), (0.050, 0.050), (0.046, 0.054)], axis, m, 20))
    o.append(lathe([(0, 0.026), (0.167, 0.024)], axis, "Underbody", 16))  # back of the disc
    # Nuts and studs
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3
        c = V((-0.030, 0.0700 * math.cos(a), 0.0700 * math.sin(a)))
        o.append(lathe([(0.0115, 0), (0.0115, 0.014), (0.0070, 0.018), (0, 0.024)], look(c, (-1, 0, 0)), "Steel", 6, 30))
    if front:  # locking hub with its dial
        o.append(lathe([(0.046, 0.045), (0.043, 0.060), (0.040, 0.092), (0.036, 0.098), (0.026, 0.099), (0.026, 0.102), (0, 0.103)], axis, "Steel", 20))
        o.append(box((0.040, 0.008, 0.006), look((-0.104, 0, 0), (-1, 0, 0)) @ R(35, "Z"), "Chrome", 0.0015, "-z"))
        for i in range(6):
            a = math.pi * i / 3
            o.append(bolt((-0.097, 0.0315 * math.cos(a), 0.0315 * math.sin(a)), (-1, 0, 0), 0.004, 0.003))
    else:
        o.append(lathe([(0.046, 0.045), (0.044, 0.074), (0.040, 0.079), (0.022, 0.081), (0.020, 0.086), (0, 0.086)], axis, "Steel", 20))
        for i in range(6):
            a = math.pi * i / 3
            o.append(bolt((-0.079, 0.032 * math.cos(a), 0.032 * math.sin(a)), (-1, 0, 0), 0.005, 0.004))
    # Valve
    o.append(tube([(-0.050, 0, 0.172), (-0.082, 0, 0.168)], 0.004, "Rubber", 5))
    # A thin wash of rust round the hub and one balance weight
    o.append(box((0.010, 0.030, 0.007), T((-0.084, 0.10, -0.170)) @ R(30, "X"), "Steel", 0.002))
    return Mesh().add(o)


def brakes(front):
    """What sits still or spins behind the wheel. Returns (fixed, spinning)."""
    axis = R(-90, "Y")
    if front:
        spin = lathe([(0.075, -0.052), (0.148, -0.052), (0.148, -0.028), (0.075, -0.028), (0.070, 0.022), (0, 0.024)], axis, ["BrakeDisc"] * 3 + ["Steel"] * 2, 28)
        c = Mesh()
        path = [(0.104 * math.cos(a), 0.104 * math.sin(a)) for a in (math.radians(d) for d in (150, 165, 180, 195, 210))]
        rows = [[(x, y * k, z * k) for x, k in ((-0.004, 1.0), (-0.006, 1.36), (0.0, 1.50), (0.075, 1.50), (0.088, 1.40), (0.088, 0.95))] for y, z in path]
        c.add(loft(rows, "Steel", angle=40))
        c.add(tube([(0.085, -0.115, 0.03), (0.115, -0.115, 0.035)], 0.024, "Steel", 10))
        return c, spin
    spin = lathe([(0.150, -0.075), (0.152, -0.070), (0.152, -0.010), (0.146, 0.004), (0.080, 0.012), (0.074, 0.022), (0, 0.024)], axis, "BrakeDisc", 28)
    c = lathe([(0.0, -0.085), (0.150, -0.085), (0.156, -0.078), (0.156, -0.070)], axis, UB, 24)
    return c, spin


def wheels():
    t = tyre()
    for c, tag, front in ((AXLE_F, "F", True), (AXLE_R, "R", False)):
        fixed, spin = brakes(front)
        w = Mesh().add(t, rim(front), spin)
        for s, side_ in ((-1, "L"), (1, "R")):
            m = T((-TRACK, c, HUB)) @ R(17 if front else 41, "X")
            q, k = w.moved(m), fixed.moved(T((-TRACK, c, HUB)))
            if s > 0:  # turned round, not mirrored, so lettering reads properly
                m = T((TRACK, c, HUB)) @ R(180, "Z") @ R(63 if front else 8, "X")
                q, k = w.moved(m), k.mirrored()
            emit(f"Wheel_{tag}{side_}", q, pivot=(s * TRACK, c, HUB), axis="x", axis_dir=(-1, 0, 0))
            emit(f"{'Caliper' if front else 'DrumPlate'}_{tag}{side_}", k, pivot=(s * TRACK, c, HUB), axis="z", axis_dir=(0, 0, -1))
    # Spare, slung under the bed: no lettering or lugs, it is only glimpsed
    prof = [(0.166, 0.03), (0.186, 0.05), (0.1955, 0.078), (0.300, 0.112), (0.345, 0.095), (0.352, 0.0), (0.345, -0.095), (0.300, -0.112), (0.1955, -0.078), (0.166, -0.03)]
    m = ["SteelWheel"] * 2 + ["Tyre"] * 6 + ["SteelWheel"]
    p = T((0, -2.375, 0.475))
    o = [lathe(prof, p, m, 18, 45), lathe([(0.168, 0.0), (0.10, -0.02), (0.04, -0.01), (0, -0.01)], p, "SteelWheel", 16).flipped(), lathe([(0.168, 0.0), (0.10, 0.02), (0.04, 0.01), (0, 0.01)], p, "SteelWheel", 16)]
    o = [facing(q, lambda a: a - V((0, -2.375, 0.475))) for q in o]
    o.append(tube([(0, -2.375, 0.44), (0, -2.375, 0.68)], 0.009, "Steel", 6))
    o.append(box((0.22, 0.04, 0.01), T((0, -2.375, 0.445)), UB, 0.002))
    emit("Spare", o)


RAIL = [(2.30, 0.560), (1.25, 0.560), (0.90, 0.474), (-0.68, 0.474), (-1.12, 0.590), (-2.24, 0.590), (-2.79, 0.590)]
RX = 0.415


def frame():
    o = []
    for s in (-1, 1):
        rows = []
        h, w, t = 0.068, 0.060, 0.006
        for y, z in RAIL:
            c = [(0, -h), (0, h), (-w, h), (-w, h - t), (-t, h - t), (-t, -h + t), (-w, -h + t), (-w, -h)]
            rows.append([(s * (RX + 0.0 + a), y, z + b) for a, b in c])
        o.append(loft(rows, UB, angle=35))
    for y, z, r in ((2.20, 0.545, 0.030), (0.62, 0.455, 0.0), (-0.52, 0.485, 0.030), (-1.10, 0.600, 0.0), (-1.98, 0.615, 0.030), (-2.76, 0.590, 0.0)):
        if r:
            o.append(tube([(-RX, y, z), (RX, y, z)], r, UB, 8, caps=False))
        else:
            o.append(box((2 * RX, 0.10, 0.045), T((0, y, z)), UB, 0.008))
    # Gearbox mount hangs lower
    o.append(box((0.30, 0.09, 0.02), T((0, 0.62, 0.43)), UB, 0.004))
    # Body mounts
    for s in (-1, 1):
        for y, z in ((2.12, 0.628), (0.95, 0.53), (-0.20, 0.543)):
            o.append(lathe([(0.030, 0), (0.034, 0.012), (0.030, 0.030)], T((s * (RX + 0.03), y, z)), "Rubber", 10))
            o.append(box((0.11, 0.08, 0.008), T((s * (RX + 0.03), y, z)), UB, 0))
    emit("Frame", o)


def axle(c, dx, name):
    o = [tube([(-0.70, c, HUB), (0.70, c, HUB)], 0.038, UB, 10)]
    # Banjo casing with a bolted cover
    ax = look((dx, c, HUB), (0, -1 if c < 0 else 1, 0))
    o.append(lathe([(0.115, -0.075), (0.128, -0.045), (0.128, 0.045), (0.120, 0.050), (0.110, 0.075), (0.080, 0.100), (0, 0.108)], ax, UB, 18, 40))
    for i in range(8):
        a = 2 * math.pi * i / 8
        o.append(bolt(ax @ V((0.118 * math.cos(a), 0.118 * math.sin(a), 0.048)), ax.to_3x3() @ V((0, 0, 1)), 0.007, 0.005))
    # Nose towards the middle of the truck
    n = look((dx, c, HUB), (0, 1 if c < 0 else -1, 0.03))
    o.append(lathe([(0.115, 0.07), (0.090, 0.12), (0.055, 0.19), (0.050, 0.235), (0.030, 0.24)], n, UB, 14, 40))
    for s in (-1, 1):
        a, b = sorted((dx + s * 0.10, dx + s * 0.24))
        o.append(tube([(dx + s * 0.09, c, HUB), (dx + s * 0.24, c, HUB)], [0.070, 0.042], UB, 10))
    # Springs, plates, U-bolts, hangers
    sx = 0.500 if c < 0 else 0.452
    top = 0.590 - 0.068 if c < 0 else 0.560 - 0.068
    L = 0.66 if c < 0 else 0.58
    for s in (-1, 1):
        x = s * sx
        seat = HUB + 0.046
        for k in range(4 if c < 0 else 3):
            ll = L * (1 - 0.24 * k)
            arch_ = lambda u: seat + 0.009 * k + (top - 0.035 - seat) * (u / L) ** 2 * 0.90  # noqa: B023,E731
            path = [V((x, c + u, arch_(u))) for u in [ll * (i / 3 - 1) for i in range(7)]]
            k_ = [V((0, 0, 1))] * 7
            zoff = -0.009 * 2 * k
            path = [p + V((0, 0, zoff + 0.030)) for p in path]
            leaf = strip(path, k_, [(-0.031, 0), (-0.031, 0.007), (0.031, 0.007), (0.031, 0)], UB)
            leaf2 = strip(path, [V((0, 0, -1))] * 7, [(-0.031, 0), (0.031, 0)], UB)
            o += [leaf, leaf2]
        for y in (c - L, c + L):
            eye = V((x, y, top - 0.035 - 0.009 + 0.030))
            o.append(tube([eye + V((-0.036, 0, 0)), eye + V((0.036, 0, 0))], 0.020, UB, 8))
            for q in (-0.040, 0.040):
                o.append(box((0.008, 0.050, 0.100), T(eye + V((q, 0, 0.036))), UB, 0))
            o.append(bolt(eye + V((s * 0.044, 0, 0)), (s, 0, 0), 0.011, 0.008))
        o.append(box((0.090, 0.150, 0.012), T((x, c, seat + 0.052)), UB, 0.003))
        o.append(box((0.080, 0.120, 0.030), T((x, c, HUB + 0.022)), UB, 0.004))
        for y in (-0.048, 0.048):
            o.append(tube([(x - 0.038, c + y, seat + 0.075), (x - 0.038, c + y, HUB), (x - 0.026, c + y, HUB - 0.040), (x + 0.026, c + y, HUB - 0.040), (x + 0.038, c + y, HUB), (x + 0.038, c + y, seat + 0.075)], 0.006, "Steel", 4, smooth=False))
        # Damper: body, rod and dust tube
        a, b = V((s * (sx + 0.085 if c > 0 else 0.33), c + (0.10 if c > 0 else -0.10), HUB - 0.01)), V((s * (sx + 0.085 if c > 0 else 0.27), c + (0.16 if c > 0 else -0.26), 0.655 if c < 0 else 0.70))
        m = a.lerp(b, 0.52)
        o.append(tube([a, m], 0.024, "Steel" if c > 0 else UB, 7))
        o.append(tube([m, b], 0.029, "PlasticBlack", 7))
        for p in (a, b):
            o.append(tube([p + V((-0.02, 0, 0)), p + V((0.02, 0, 0))], 0.017, "Rubber", 7))
        o.append(box((0.05, 0.05, 0.06), T(a + V((0, 0, 0.02))), UB, 0.003))
        # Hub end: steering knuckle at the front
        if c > 0:
            o.append(lathe([(0.030, -0.11), (0.052, -0.095), (0.055, 0.095), (0.030, 0.11)], T((s * 0.665, c, HUB)), UB, 10))
            o.append(box((0.03, 0.14, 0.035), T((s * 0.655, c - 0.09, HUB - 0.03)), UB, 0.004))
    if c > 0:  # tie rod, drag link, steering box
        o.append(tube([(-0.645, c - 0.15, HUB - 0.03), (0.645, c - 0.15, HUB - 0.03)], 0.014, UB, 8))
        o.append(tube([(-0.60, c + 0.06, HUB + 0.095), (-0.42, c + 0.40, 0.45)], 0.013, UB, 8))
        o.append(box((0.10, 0.17, 0.12), T((-0.475, c + 0.42, 0.565)), "Steel", 0.012))
        o.append(box((0.022, 0.05, 0.13), T((-0.45, c + 0.42, 0.485)), UB, 0.005))
    emit(name, o)


def shaft(a, b, name, r=0.040):
    a, b = V(a), V(b)
    d = (b - a).normalized()
    o = [tube([a + d * 0.05, a + d * 0.09, b - d * 0.09, b - d * 0.05], [r * 0.6, r, r, r * 0.6], UB, 9, smooth=False)]
    for p, k in ((a, 1), (b, -1)):
        q = look(p, d * k)
        o.append(box((0.080, 0.018, 0.022), q @ T((0, 0, 0.018)), UB, 0.004))
        o.append(box((0.018, 0.080, 0.022), q @ T((0, 0, 0.026)), UB, 0.004))
        o.append(lathe([(0.044, -0.012), (0.044, 0.0), (0.02, 0.006)], q, UB, 10))
    emit(name, o, pivot=(a + b) / 2, axis="y", axis_dir=d)


def driveline():
    # Gearbox, transfer case, shafts
    o = [lathe([(0.205, 0), (0.200, 0.03), (0.150, 0.16), (0.120, 0.20)], look((0, 0.98, 0.625), BACK_), "EngineMetal", 16)]
    o.append(loft([[(a, y, b + z) for a, b in rrect(w, h, 0.03, 2)] for y, w, h, z in ((0.79, 0.23, 0.25, 0.600), (0.72, 0.21, 0.23, 0.590), (0.40, 0.19, 0.22, 0.575), (0.28, 0.17, 0.18, 0.560))], "EngineMetal", angle=40))
    o.append(loft([[(a + 0.09, y, b + 0.475) for a, b in rrect(w, h, 0.07, 3)] for y, w, h in ((0.29, 0.38, 0.24), (0.25, 0.42, 0.28), (0.12, 0.42, 0.28), (0.07, 0.34, 0.20))], "EngineMetal", angle=40))
    o.append(tube([(0, 0.08, 0.525), (0, -0.03, 0.525)], 0.048, "EngineMetal", 10))
    o.append(tube([(0.250, 0.28, 0.405), (0.250, 0.36, 0.405)], 0.045, "EngineMetal", 10))
    for i in range(6):
        a = i * math.pi / 3
        o.append(bolt((0.09 + 0.17 * math.cos(a), 0.068, 0.475 + 0.10 * math.sin(a)), (0, -1, 0), 0.008, 0.006))
    emit("Gearbox", o)
    shaft((0, -0.045, 0.523), (0, AXLE_R + 0.25, HUB + 0.012), "DriveshaftRear", 0.042)
    shaft((0.250, 0.375, 0.405), (0.250, AXLE_F - 0.25, HUB + 0.012), "DriveshaftFront", 0.030)


BACK_ = V((0, -1, 0))


def exhaust():
    path = [(0.30, 1.05, 0.52), (0.30, 0.86, 0.435), (0.32, 0.55, 0.400), (0.33, 0.2, 0.395)]
    path = [(0.33, 1.16, 0.60), (0.335, 0.98, 0.47), (0.345, 0.80, 0.375), (0.345, 0.50, 0.365), (0.345, 0.05, 0.365), (0.300, -0.10, 0.385), (0.235, -0.22, 0.400)]
    o = [tube(path, 0.027, "Exhaust", 10, 16, caps=False)]
    # Catalyst and silencer
    o.append(loft([[(0.345 + a * k, y, 0.365 + b * k) for a, b in rrect(0.17, 0.10, 0.045, 3)] for y, k in ((0.62, 0.4), (0.57, 1), (0.30, 1), (0.25, 0.4))], "Exhaust", angle=40))
    o.append(loft([[(0.225 + a * k, y, 0.415 + b * k) for a, b in rrect(0.24, 0.14, 0.065, 3)] for y, k in ((-0.22, 0.35), (-0.235, 1), (-0.80, 1), (-0.815, 0.35))], "Exhaust", angle=40))
    # Over the axle and out behind the right rear wheel
    tail = [(0.235, -0.81, 0.415), (0.235, -1.05, 0.430), (0.225, -1.35, 0.560), (0.225, -1.68, 0.600), (0.24, -1.98, 0.545), (0.35, -2.13, 0.470), (0.62, -2.235, 0.430), (0.860, -2.30, 0.415), (0.925, -2.318, 0.405)]
    o.append(tube(tail, 0.0235, "Exhaust", 8, 22, caps=False))
    o.append(tube(list(reversed(tail[-3:])), 0.0205, "Void", 8, 5, caps=False).flipped())
    for p in ((0.235, -1.02, 0.428), (0.50, -2.19, 0.445)):
        o.append(tube([p, (p[0], p[1], 0.66)], 0.005, UB, 5))
        o.append(tube([(p[0], p[1] - 0.012, p[2]), (p[0], p[1] + 0.012, p[2])], 0.029, "Steel", 10))
    emit("Exhaust", o)


def tank():
    """Saddle tank on the left, with straps, filler pipe and lines."""
    o = [loft([[(-0.625 + a * k, y, 0.545 + b * k) for a, b in rrect(0.30, 0.25, 0.04, 3)] for y, k in ((-0.42, 0.94), (-0.435, 1), (-1.13, 1), (-1.145, 0.94))], "Tank", angle=40)]
    for y in (-0.58, -0.98):
        o.append(ring(rrect(0.312, 0.262, 0.045, 3), rrect(0.300, 0.250, 0.040, 3), 0.032, look((-0.625, y, 0.545), (0, 1, 0)), UB, 0.001))
    o.append(tube([(-0.90, -0.735, 0.845), (-0.84, -0.735, 0.80), (-0.80, -0.735, 0.72), (-0.72, -0.735, 0.655)], 0.022, "Rubber", 8, 8))
    o.append(lathe([(0.032, -0.02), (0.032, 0.006), (0.028, 0.012), (0, 0.012)], look((-0.915, -0.735, 0.850), (-1, 0, 0.25)), "PlasticBlack", 12))
    # Brake and fuel lines along the left rail
    for d in (0, 0.014):
        o.append(tube([(-0.345, 1.0, 0.50 + d), (-0.345, 0.7, 0.44 + d), (-0.345, -0.65, 0.44 + d), (-0.345, -1.15, 0.555 + d), (-0.345, -1.50, 0.56 + d)], 0.004, "Steel", 4, smooth=False))
    o.append(tube([(-0.345, -1.50, 0.56), (-0.25, -1.56, 0.52), (-0.18, -1.63, 0.42)], 0.006, "Rubber", 5, 6))
    emit("FuelTank", o)


def running_gear():
    wheels()
    frame()
    axle(AXLE_F, 0.250, "AxleFront")
    axle(AXLE_R, 0.0, "AxleRear")
    driveline()
    exhaust()
    tank()
