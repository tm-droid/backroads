"""Wheels, brakes, suspension, wheel housings, underside and exhaust of the sedan."""
import math

import numpy as np
from mathutils import Matrix, Vector

from kit import box, join, loft, obj, slot
from sedan_kit import R, T, aim, block, bolt, cord, grid_text, moving, sheet, spin, with_normals
from sedan_surf import AXLE, WHEEL_R, around, bumper, fill, flip, ring

TRACK = 0.742  # wheel centre plane from the middle
SEG = 32


def tyre(f):
    """195/65 R15: 317 mm radius, 195 mm wide, tread bands with dark grooves, our own lettering."""
    prof = [(0.198, -0.076), (0.262, -0.0975), (0.3135, -0.068), (0.3165, -0.045), (0.3165, -0.036), (0.317, -0.0045), (0.317, 0.0045), (0.3165, 0.036), (0.3165, 0.045), (0.3135, 0.068), (0.304, 0.083), (0.282, 0.0935), (0.246, 0.0975), (0.213, 0.089), (0.198, 0.076)]
    t = spin("Tyre", prof, f, "Tyre", SEG, 60)
    if f.to_3x3().determinant() < 0:
        raise ValueError("mirrored wheel")
    dark = slot(t, "Void")
    inv = f.inverted()
    for q in t.data.polygons:
        p = inv @ q.center
        if math.hypot(p.x, p.y) > 0.31 and min(abs(abs(p.z) - 0.0405), abs(p.z)) < 0.001:
            q.material_index = dark
    v, fc = [], []
    for s in (1,):  # slots across the outer shoulder
        for i in range(SEG):
            a0 = 2 * math.pi * (i + 0.5) / SEG
            for (r0, z0), (r1, z1) in (((0.3128, 0.0672), (0.3042, 0.0822)),):
                b = len(v)
                for r, z, o in ((r0, z0, -0.007), (r0, z0, 0.004), (r1, z1, 0.010), (r1, z1, -0.001)):
                    a = a0 + o * 1.1 / 0.3
                    k = r * math.cos(math.pi / SEG) / math.cos(a - a0) + 0.0011
                    v.append((k * math.cos(a), k * math.sin(a), s * z))
                fc.append((b, b + 1, b + 2, b + 3) if s > 0 else (b + 3, b + 2, b + 1, b))
    parts = [t, obj("Tyre", v, fc, "Void", f, solid=-1)]
    # raised lettering round the outer wall
    for body_, mid, size in (("HILLGRIP", 90, 0.026), ("195/65 R15", 270, 0.0180)):
        x = -len(body_) * size * 0.36
        for ch in body_:
            a = math.radians(mid) - x / 0.262
            x += size * 0.72
            if ch == " ":
                continue
            r = 0.262
            g = f @ T((r * math.cos(a), r * math.sin(a), 0.0972)) @ R(math.degrees(a) - 90, "Z")
            parts.append(grid_text("Tyre", ch, size, g @ R(-9, "X"), "TyreText"))
    return join("Tyre", parts)


def face_z(r):
    """Depth of the wheel's face: dished in the middle, rising to the lip."""
    t = np.clip((r - 0.034) / (0.176 - 0.034), 0, 1)
    return 0.041 + 0.013 * t**2 - 0.004 * np.sin(np.pi * t)


def alloy(f):
    """Ten-window cast wheel."""
    n, k = 10, 0.115
    half = math.pi / n
    rs = [0.034, 0.058, 0.085, 0.120, 0.152, 0.176]
    left = [(-half * k, r) for r in rs]
    right = [(half * k, r) for r in reversed(rs)]
    outer = np.array(left + [(half * k * u, 0.176) for u in (-0.5, 0, 0.5)] + right + [(0, 0.034)])
    win = ring([(-0.0205, 0.158), (0.0205, 0.158), (0.0130, 0.086), (-0.0130, 0.086)], [0.011, 0.011, 0.012, 0.012], 0.2, 2)
    if ((win[:, 0] * np.roll(win[:, 1], -1) - np.roll(win[:, 0], -1) * win[:, 1]).sum()) < 0:
        win = win[::-1]
    big = ring([(-0.0235, 0.1615), (0.0235, 0.1615), (0.0155, 0.0825), (-0.0155, 0.0825)], [0.013, 0.013, 0.014, 0.014], 0.2, 2)
    if len(big) != len(win):
        raise ValueError("window outlines differ")
    if ((big[:, 0] * np.roll(big[:, 1], -1) - np.roll(big[:, 0], -1) * big[:, 1]).sum()) < 0:
        big = big[::-1]
    out = outer[::-1]
    tri = fill(out, [big], [])
    m0, m1 = len(out), len(big)
    V, N, F = [], [], []
    for s in range(n):
        a = 2 * half * s

        def put(q, z, nor):
            th = math.pi / 2 - q[0] / k + a
            c, w = math.cos(th), math.sin(th)
            V.append((q[1] * c, q[1] * w, z))
            N.append((nor[0] * c, nor[0] * w, nor[1]))

        b = len(V)
        for q in np.vstack([out, big]):
            d = float(face_z(q[1] + 1e-4) - face_z(q[1] - 1e-4)) / 2e-4
            put(q, float(face_z(q[1])), (-d, 1))
        for q in win:  # rounded edge, then the wall going back
            put(q, float(face_z(q[1])) - 0.004, (0, 0.55))
        for q in win:
            put(q, float(face_z(q[1])) - 0.024, (0, 0.25))
        F += [tuple(b + i for i in t) for t in tri]
        for i in range(m1):
            j = (i + 1) % m1
            for lo in (0, 1):
                p, q = b + m0 + lo * m1, b + m0 + (lo + 1) * m1
                F.append((p + i, p + j, q + j, q + i))
    # make every face look outwards or into its window
    VV = [Vector(v) for v in V]
    NN = [Vector(x) for x in N]
    FF = []
    for q in F:
        nn = (VV[q[1]] - VV[q[0]]).cross(VV[q[-1]] - VV[q[0]])
        if len(q) == 3:
            FF.append(q if nn.z > 0 else q[::-1])
        else:
            s = min(range(n), key=lambda i: (Vector((0.12 * math.cos(math.pi / 2 + 2 * half * i), 0.12 * math.sin(math.pi / 2 + 2 * half * i), 0)) - Vector((VV[q[0]].x, VV[q[0]].y, 0))).length)
            c = Vector((0.12 * math.cos(math.pi / 2 + 2 * half * s), 0.12 * math.sin(math.pi / 2 + 2 * half * s), 0.045))
            mid = sum((VV[i] for i in q), Vector()) / 4
            FF.append(q if nn.dot(c - mid) > 0 else q[::-1])
            for i in q:
                w = (c - VV[i])
                w.z = 0
                if NN[i].z < 0.6:
                    NN[i] = (w.normalized() * 0.8 + Vector((0, 0, NN[i].z))).normalized()
    parts = [with_normals("Wheel", VV, FF, NN, "AlloyWheel", f)]
    parts.append(spin("Wheel", [(0.176, float(face_z(0.176))), (0.1840, 0.0730), (0.1925, 0.0800), (0.1990, 0.0760)], f, "AlloyWheel", SEG, 50))
    parts.append(spin("Wheel", [(0.180, 0.052), (0.170, -0.060), (0.199, -0.076)][::-1], f, "SteelWheel", 20, 50))
    face_to(parts[-1], f.translation)
    parts.append(spin("Wheel", [(0.034, 0.0405), (0.0330, 0.0460), (0.028, 0.0490), (0, 0.0510)][::-1], f, "PlasticGrey", 16, 50))
    for i in range(5):
        a = math.radians(90 + 72 * i)
        parts.append(bolt("Wheel", f @ T((0.0505 * math.cos(a), 0.0505 * math.sin(a), 0.036)), 0.0105, 0.015, "Chrome"))
    a = math.radians(90 + 18)
    parts.append(cord("Wheel", [f @ Vector((0.168 * math.cos(a), 0.168 * math.sin(a), 0.050)), f @ Vector((0.160 * math.cos(a), 0.160 * math.sin(a), 0.078))], [0.0050, 0.0038], "Rubber", 3, 6))
    parts.append(box("Wheel", (0.022, 0.008, 0.005), f @ R(230, "Z") @ T((0.1955, 0, 0.0815)) @ R(90, "Z"), "Steel", 0))  # balance weight
    return parts


def wheels():
    for nm, sx, y in (("FL", -1, AXLE), ("FR", 1, AXLE), ("RL", -1, -AXLE), ("RR", 1, -AXLE)):
        f = T((sx * TRACK, y, WHEEL_R)) @ R(90 * sx, "Y") @ R({"FL": 20, "FR": 71, "RL": 133, "RR": 252}[nm], "Z")
        parts = [tyre(f)] + alloy(f)
        front = y > 0
        if front:
            parts.append(spin("Disc", [(0.074, 0.030), (0.076, -0.002), (0.128, -0.002), (0.128, -0.022), (0.080, -0.022)][::-1], f, "BrakeDisc", 24, 40))
        else:
            parts.append(spin("Drum", [(0.0, 0.030), (0.105, 0.028), (0.114, 0.020), (0.114, -0.030), (0.122, -0.032), (0.122, -0.040)][::-1], f, "Underbody", 20, 40))
        moving(join("Wheel_" + nm, parts), (sx * TRACK, y, WHEEL_R), "x", (-1, 0, 0))
        g = T((sx * TRACK, y, WHEEL_R)) @ R(90 * sx, "Y")
        # local x of g points down (right) or up (left); build in car axes instead
        o = Vector((sx * TRACK, y, WHEEL_R))
        c = []
        if front:  # floating caliper behind the disc, with its pad carrier and hose
            for dx, w in ((-0.034, 0.030), (0.007, 0.014)):
                sect = ((0.088, dx - w / 2), (0.088, dx + w / 2), (0.142, dx + w / 2), (0.142, dx - w / 2))
                c.append(loft("Caliper", [[o + Vector((sx * x_, -r_ * math.cos(a), r_ * math.sin(a))) for r_, x_ in sect] for a in np.radians(np.linspace(-32, 32, 6))], "EngineMetal", angle=40))
            bridge = [[o + Vector((sx * x_, -0.144 * math.cos(a), 0.144 * math.sin(a))) for a in np.radians(np.linspace(-22, 22, 5))] for x_ in (-0.034, 0.012)]
            c.append(sheet("Caliper", bridge, "EngineMetal", (0, -1, 0), 40, both=True))
            c.append(cord("Caliper", [o + Vector((sx * -0.045, -0.115, 0.0)), o + Vector((sx * -0.10, -0.12, 0.07)), o + Vector((sx * -0.15, -0.02, 0.15))], 0.0055, "Rubber", 8, 5))
        else:  # drum back plate, wheel cylinder and cable
            h = T(o) @ R(90 * sx, "Y")
            c.append(spin("Caliper", [(0, -0.046), (0.124, -0.046), (0.126, -0.036)], h, "Underbody", 24, 40))
            c.append(cord("Caliper", [o + Vector((sx * -0.046, 0.02, 0.06)), o + Vector((sx * -0.09, 0.10, 0.03)), o + Vector((sx * -0.16, 0.24, -0.03))], 0.0050, "Rubber", 8, 5))
        del g
        moving(join("Caliper_" + nm, c), tuple(o), "z")


def housings():
    """Liners closing each wheel arch off from the cabin, the engine bay and the boot."""
    for sx in (-1, 1):
        for y0, r, a0, a1 in ((AXLE, 0.388, -18, 200), (-AXLE, 0.388, -22, 190)):
            an = np.radians(np.linspace(a0, a1, 20))
            xi, xo = 0.605, 0.838
            rows = [[Vector((sx * x, y0 + r_ * math.cos(a), 0.325 + r_ * math.sin(a))) for a in an] for x, r_ in ((xo, r - 0.004), (xi + 0.05, r), (xi, r - 0.03))]
            v = [Vector((sx * xi, y0 + (r - 0.03) * math.cos(a), 0.325 + (r - 0.03) * math.sin(a))) for a in an]
            arch = sheet("Liner", rows, "Underbody", (0, 0, -1), 60)
            # sheet() faces the average way; every strip must look at the wheel
            face_to(arch, Vector((sx * 0.75, y0, 0.325)))
            hole = [Vector((sx * xi, y0 + 0.10 * math.cos(a), 0.325 + 0.10 * math.sin(a))) for a in an]
            wall = sheet("Liner", [v, hole], "Underbody", (sx, 0, 0))
            join("Liner", [arch, wall])
            if y0 < 0:  # carpet over the housing, seen beside the rear bench
                an = np.radians(np.linspace(0, 125, 9))
                rows = [[Vector((sx * x, y0 + r_ * math.cos(a), 0.325 + r_ * math.sin(a))) for a in an] for x, r_ in ((0.790, r + 0.012), (xi + 0.045, r + 0.012), (xi - 0.006, r - 0.016), (xi - 0.004, 0.05))]
                aim(sheet("WheelHouse", rows, "Carpet", (0, 0, 1), 50), (sx * 0.3, -0.6, 1.2))


def face_to(ob, target):
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.dot(target - f.calc_center_median()) < 0])
    bm.to_mesh(ob.data)
    bm.free()


def coil(name, a, b, r, wire, turns, material="Underbody"):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    w = d.cross(u)
    n = int(turns * 7)
    pts = [a.lerp(b, i / n) + (u * math.cos(2 * math.pi * turns * i / n) + w * math.sin(2 * math.pi * turns * i / n)) * r for i in range(n + 1)]
    return cord(name, pts, wire, material, n + 1, 3)


def rod(name, a, b, r, material, sides=8):
    return cord(name, [a, b], r, material, 2, sides)


def suspension():
    for sx in (-1, 1):
        # front: strut, coil, lower arm, driveshaft with rubber boots, track rod
        hub = Vector((sx * 0.668, AXLE, WHEEL_R))
        topm = Vector((sx * 0.560, AXLE - 0.03, 0.790))
        p = [rod("s", hub + Vector((sx * -0.02, 0, 0.02)), hub.lerp(topm, 0.48), 0.027, "Underbody", 10), rod("s", hub.lerp(topm, 0.45), topm, 0.011, "Chrome")]
        p.append(coil("s", hub.lerp(topm, 0.42), hub.lerp(topm, 0.96), 0.062, 0.0065, 4))
        p.append(spin("s", [(0.030, 0), (0.078, 0.004), (0.080, 0.012), (0.030, 0.016)], T(hub.lerp(topm, 0.40)) @ (topm - hub).to_track_quat("Z", "Y").to_matrix().to_4x4(), "Underbody", 14))
        p.append(block("s", (0.060, 0.090, 0.130), T(hub + Vector((sx * -0.005, 0, 0))), "EngineMetal", 0.014))
        arm = [Vector((sx * 0.655, AXLE, 0.205)), Vector((sx * 0.36, AXLE + 0.045, 0.215)), Vector((sx * 0.36, AXLE - 0.29, 0.215))]
        v = [q + Vector((0, 0, h)) for h in (-0.012, 0.014) for q in (arm[0] + Vector((0, 0.035, 0)), arm[1] + Vector((0, 0.03, 0)), arm[1] + Vector((0, -0.03, 0)), arm[0] + Vector((sx * -0.10, -0.045, 0)), arm[2] + Vector((0, 0.03, 0)), arm[2] + Vector((0, -0.03, 0)), arm[0] + Vector((0, -0.035, 0)))]
        fc = [(0, 1, 2, 3, 4, 5, 6)[::-1], tuple(range(7, 14))] + [(i, (i + 1) % 7, 7 + (i + 1) % 7, 7 + i) for i in range(7)]
        p.append(obj("s", v, fc, "Underbody", bevel=0.004, seg=1))
        p.append(rod("s", Vector((sx * 0.20, AXLE - 0.02, 0.335)), hub, 0.0125, "Steel"))
        for t0, t1 in ((0.06, 0.24), (0.78, 0.95)):  # bellows
            a, b = Vector((sx * 0.20, AXLE - 0.02, 0.335)), hub
            n = 5
            p.append(cord("s", [a.lerp(b, t0 + (t1 - t0) * i / n) for i in range(n + 1)], [0.043 - 0.0032 * i - 0.006 * (i % 2) for i in range(n + 1)], "Rubber", n + 1, 8))
        p.append(rod("s", Vector((sx * 0.30, AXLE - 0.16, 0.300)), hub + Vector((sx * -0.03, -0.12, -0.02)), 0.008, "Steel", 6))
        join("SuspFront_" + ("L" if sx < 0 else "R"), p)
        # rear: trailing arm, coil, damper
        hub = Vector((sx * 0.655, -AXLE, WHEEL_R))
        q = [cord("s", [(sx * 0.555, -0.905, 0.255), (sx * 0.575, -1.10, 0.235), (sx * 0.590, -AXLE, 0.262), (sx * 0.590, -1.44, 0.262)], [0.030, 0.034, 0.036, 0.030], "Underbody", 7, 8, flat=0.75)]
        q.append(spin("s", [(0, -0.03), (0.028, -0.03), (0.028, 0.03), (0, 0.03)], T((sx * 0.555, -0.900, 0.255)) @ R(90, "Y"), "Rubber", 10))
        q.append(coil("s", (sx * 0.505, -1.30, 0.265), (sx * 0.505, -1.30, 0.470), 0.054, 0.0065, 4))
        q += [rod("s", (sx * 0.560, -1.455, 0.250), (sx * 0.545, -1.440, 0.450), 0.022, "Underbody", 10), rod("s", (sx * 0.545, -1.440, 0.440), (sx * 0.535, -1.430, 0.600), 0.009, "Chrome", 6)]
        q.append(spin("s", [(0, 0), (0.030, 0), (0.030, 0.075), (0, 0.075)], T(hub - Vector((sx * 0.02, 0, 0))) @ R(90 * sx, "Y"), "EngineMetal", 12))
        join("SuspRear_" + ("L" if sx < 0 else "R"), q)
    # twist beam, front subframe with rack and roll bar
    box("RearBeam", (1.12, 0.070, 0.060), T((0, -1.090, 0.262)), "Underbody", 0.012, 2)
    p = [box("f", (0.80, 0.130, 0.055), T((0, AXLE - 0.27, 0.225)), "Underbody",  0), box("f", (0.80, 0.060, 0.050), T((0, 1.985, 0.235)), "Underbody",  0)]
    p += [box("f", (0.070, 0.80, 0.050), T((s * 0.37, 1.60, 0.228)), "Underbody",  0) for s in (-1, 1)]
    p.append(rod("f", (-0.30, AXLE - 0.16, 0.300), (0.30, AXLE - 0.16, 0.300), 0.022, "EngineMetal"))
    p.append(cord("f", [(-0.63, AXLE + 0.03, 0.25), (-0.56, AXLE - 0.20, 0.270), (-0.40, AXLE - 0.24, 0.275), (0.40, AXLE - 0.24, 0.275), (0.56, AXLE - 0.20, 0.270), (0.63, AXLE + 0.03, 0.25)], 0.010, "Underbody", 12, 5))
    join("Subframe", p)


def exhaust():
    pipe = [(0.06, 1.76, 0.300), (0.05, 1.62, 0.180), (0.03, 1.40, 0.150), (0.02, 0.95, 0.118), (0.02, 0.20, 0.108), (0.02, -0.75, 0.110), (0.08, -1.00, 0.140), (0.17, -1.12, 0.205), (0.24, -1.335, 0.225), (0.27, -1.55, 0.200), (0.28, -1.72, 0.200)]
    p = [cord("Exhaust", pipe, 0.0235, "Exhaust", 18, 6)]
    # catalyst, middle box, rear silencer
    for a, b, rx, rz, m in (((0.02, 0.98, 0.120), (0.02, 0.66, 0.116), 0.062, 0.042, "EngineMetal"), ((0.02, 0.02, 0.109), (0.02, -0.34, 0.109), 0.062, 0.042, "Exhaust")):
        a, b = Vector(a), Vector(b)
        ls = [[a.lerp(b, t) + Vector((math.cos(w) * rx * k, 0, math.sin(w) * rz * k)) for w in (2 * math.pi * i / 14 for i in range(14))] for t, k in ((0, 0.38), (0.10, 1), (0.90, 1), (1, 0.38))]
        p.append(loft("Exhaust", ls, m, angle=40))
    ls = [[Vector((x, -1.86 + math.cos(w) * 0.088 * k, 0.232 + math.sin(w) * 0.062 * k)) for w in (2 * math.pi * i / 16 for i in range(16))] for x, k in ((0.10, 0.90), (0.106, 1), (0.494, 1), (0.50, 0.90))]
    p.append(loft("Exhaust", ls, "Exhaust", angle=40))
    p.append(cord("Exhaust", [(0.28, -1.70, 0.200), (0.28, -1.78, 0.215), (0.28, -1.84, 0.225)], 0.0235, "Exhaust", 4, 8))
    tail = [(0.47, -1.90, 0.232), (0.49, -2.06, 0.222), (0.50, -2.24, 0.212), (0.50, -2.395, 0.206)]
    p.append(cord("Exhaust", tail, 0.0215, "Exhaust", 9, 12, caps=False))
    p.append(cord("Exhaust", [(0.50, -2.394, 0.206), (0.50, -2.30, 0.209)], 0.0185, "Void", 2, 12))
    for x, yy, z in ((0.10, -0.52, 0.128), (0.40, -1.92, 0.300), (0.18, -1.92, 0.300)):  # rubber hangers
        p.append(spin("Exhaust", [(0.010, -0.006), (0.021, -0.006), (0.021, 0.006), (0.010, 0.006)], T((x, yy, z)) @ R(90, "X"), "Rubber", 6, close=True))
    join("Exhaust", p)


def floor():
    """Pressed floor pan: ribs along the footwells, a shallow tunnel, kick-up over the rear axle, boot floor."""
    xs = [-0.745, -0.71, -0.58, -0.565, -0.505, -0.49, -0.15, -0.115]
    xs = xs + [0.0] + [-x for x in reversed(xs)]

    def z(x, y):
        a = abs(x)
        rib = 0.009 if 0.50 < a < 0.57 else 0.0
        tun = 0.024 if a < 0.12 else 0.0
        lip = 0.020 if a > 0.72 else 0.0
        return 0.126 + rib + tun + lip

    rows = [[Vector((x, y, z(x, y) + (0.0 if -0.85 < y < 0.93 else 0.012))) for x in xs] for y in (0.955, 0.92, 0.50, 0.46, 0.08, 0.04, -0.40, -0.44, -0.84, -0.93)]
    a = sheet("Floorpan", rows, "Underbody", (0, 0, -1), 25)
    rear = [[Vector((x, y, zz)) for x in (-0.60, -0.45, -0.2, 0, 0.2, 0.45, 0.60)] for y, zz in ((-0.93, 0.135), (-0.99, 0.29), (-1.16, 0.355), (-1.55, 0.385), (-1.66, 0.360), (-2.20, 0.355), (-2.26, 0.400))]
    b = sheet("Floorpan", rear, "Underbody", (0, 0, -1), 30)
    # spare wheel well, sills and chassis legs
    w = spin("Floorpan", [(0.0, 0.245), (0.275, 0.245), (0.300, 0.265), (0.305, 0.36)], T((-0.12, -1.94, 0)) @ Matrix.Diagonal((1.0, 0.94, 1, 1)), "Underbody", 20, 40)
    face_to(w, Vector((-0.12, -1.94, -2)))
    legs = [box("Floorpan", (0.075, 0.95, 0.075), T((s * 0.445, 1.50, 0.400)), "PaintDark", 0.006, 1) for s in (-1, 1)]
    legs += [box("Floorpan", (0.060, 0.75, 0.055), T((s * 0.52, -1.88, 0.340)), "Underbody", 0) for s in (-1, 1)]
    legs += [box("Floorpan", (0.055, 1.70, 0.018), T((s * 0.41, 0.0, 0.121)), "Underbody", 0) for s in (-1, 1)]
    join("Floorpan", [a, b, w] + legs)
    # inner sills, closing the gap between floor and outer skin
    for s in (-1, 1):
        r = [[Vector((s * x, y, zz)) for y in (0.3, -0.35)] for x, zz in ((0.735, 0.146), (0.752, 0.145), (0.762, 0.151), (0.768, 0.170))]
        r = [[a[0] + Vector((0, 0.690, 0.040)), a[0] + Vector((0, 0.665, 0)), *a, a[1] + Vector((0, -0.605, 0)), a[1] + Vector((0, -0.640, 0.045))] for a in r]
        sheet("SillUnder", r, "Underbody", (0, 0, -1), 40)
        for y in (0.952, -0.931):  # end plates, seen past the tyres
            sheet("SillEnd", [[Vector((s * 0.60, y, z)), Vector((s * x, y, z))] for x, z in ((0.742, 0.144), (0.768, 0.200), (0.775, 0.340))], "Underbody", (0, y, 0))
    # undertrays closing the bumpers off below
    for z, y0, y1, z1, front in ((0.222, 1.70, 1.985, 0.262, True), (0.252, -1.70, -2.10, 0.352, False)):
        a = around(z, y0, bumper, front, 7, 3)
        a = np.vstack([flip(a), a[::-1][1:]]) * (0.975, 0.990, 1)
        b = np.array([(max(-0.54, min(0.54, q[0])), y1 if abs(q[1]) > abs(y1) else q[1], z1) for q in a])
        sheet("UnderTray", [[Vector(q) for q in e] for e in (a, b)], "Underbody", (0, 0, -1), 40)
    # fuel tank with its straps, brake and fuel lines
    p = [box("Tank", (0.62, 0.230, 0.115), T((-0.16, -1.255, 0.275)), "Underbody", 0.022, 2)]
    p += [box("Tank", (0.030, 0.236, 0.121), T((x, -1.255, 0.275)), "Steel", 0) for x in (-0.36, 0.03)]
    join("FuelTank", p)
    ln = [cord("Lines", [(x, 0.90, 0.119), (x, 0.0, 0.117), (x, -0.80, 0.119), (x + 0.02, -0.97, 0.200)], 0.0035, "Steel", 6, 4) for x in (-0.185, -0.198, -0.211)]
    join("BrakeLines", ln)


def build():
    wheels()
    housings()
    suspension()
    exhaust()
    floor()
