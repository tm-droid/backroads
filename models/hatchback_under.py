"""Wheels and hubcaps, brakes, suspension, wheel housings, underside and exhaust of the hatchback."""
import math

import numpy as np
from mathutils import Matrix, Vector

from hatchback_surf import ARCH_C, AXLE, TRACK, WHEEL_R, around, bumper, fill, flip, ring
from kit import box, join, loft, obj, slot
from sedan_kit import R, T, block, bolt, cord, grid_text, moving, sheet, spin, with_normals
from sedan_under import coil, face_to, rod

SEG = 30


def tyre(f, worn=0):
    """155/80 R13: 289 mm radius, narrow and tall, mud-and-snow blocks, our own lettering."""
    prof = [(0.166, -0.058), (0.212, -0.0765), (0.2800, -0.058), (0.2870, -0.050), (0.2885, -0.030), (0.2885, -0.022), (0.289, -0.004), (0.289, 0.004), (0.2885, 0.022), (0.2885, 0.030), (0.2870, 0.050), (0.2800, 0.058), (0.2560, 0.0710), (0.2120, 0.0765), (0.182, 0.070), (0.166, 0.058)]
    t = spin("Tyre", prof, f, "Tyre", SEG, 50)
    dark = slot(t, "Void")
    inv = f.inverted()
    for q in t.data.polygons:
        p = inv @ q.center
        if math.hypot(p.x, p.y) > 0.282 and min(abs(abs(p.z) - 0.026), abs(p.z)) < 0.001:
            q.material_index = dark
    v, fc = [], []

    def patch(i, off, rz, tilt=1.0):
        a0 = 2 * math.pi * (i + 0.5) / SEG
        b = len(v)
        for r, z, o in rz:
            a = a0 + (o + off) / 0.289
            k = r * math.cos(math.pi / SEG) / math.cos(a - a0) + 0.0010
            v.append((k * math.cos(a), k * math.sin(a), z))
        fc.append((b, b + 1, b + 2, b + 3))

    for i in range(SEG):  # lugs: a bar across each shoulder and one slanting over each middle rib
        for off in (-0.015, 0.015):
            patch(i, off, ((0.2868, 0.0505, -0.0035), (0.2868, 0.0505, 0.0035), (0.2700, 0.0632, 0.0045), (0.2700, 0.0632, -0.0025)))
        patch(i, 0.0, ((0.2875, 0.0475, -0.003), (0.2884, 0.0315, -0.008), (0.2884, 0.0315, -0.003), (0.2875, 0.0475, 0.002))[::-1])
        patch(i, 0.0, ((0.2884, 0.0210, 0.003), (0.2889, 0.0050, 0.010), (0.2889, 0.0050, 0.014), (0.2884, 0.0210, 0.007)))
        patch(i, 0.0, ((0.2889, -0.0050, -0.014), (0.2884, -0.0210, -0.007), (0.2884, -0.0210, -0.003), (0.2889, -0.0050, -0.010))[::-1])
    lug = obj("Tyre", v, fc, "Void", f, solid=-1)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(lug.data)
    bm.normal_update()
    c, ax = f.translation, (f.to_3x3() @ Vector((0, 0, 1))).normalized()
    bad = [q for q in bm.faces if q.normal.dot((q.calc_center_median() - c) - ax * (q.calc_center_median() - c).dot(ax)) < 0]
    bmesh.ops.reverse_faces(bm, faces=bad)
    bm.to_mesh(lug.data)
    bm.free()
    parts = [t, lug]
    for body_, mid, size in (("NORTHWAY", 90, 0.0200), ("155/80 R13", 270, 0.0125)):
        x = -len(body_) * size * 0.36
        for ch in body_:
            a = math.radians(mid) - x / 0.234
            x += size * 0.72
            if ch == " ":
                continue
            g = f @ T((0.234 * math.cos(a), 0.234 * math.sin(a), 0.0749)) @ R(math.degrees(a) - 90, "Z")
            parts.append(grid_text("Tyre", ch, size, g @ R(-7, "X"), "TyreText"))
    return join("Tyre", parts)


def windowed(n, r0, r1, win, zf, depth, material, f, back=None, rings=()):
    """A round plate with one window per sector. win is (across, out) around the sector's middle; zf gives the face height."""
    half = math.pi / n
    rs = np.linspace(r0, r1, 5)
    out = np.array([(-half * r, r) for r in rs] + [(half * r1 * u, r1) for u in (-0.5, 0, 0.5)] + [(half * r, r) for r in rs[::-1]] + [(0, r0)])
    big = np.array(win)
    signed = lambda q: float((q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum())  # noqa: E731
    if signed(big) > 0:
        big = big[::-1]
    if signed(out) < 0:
        out = out[::-1]
    mid = big.mean(0)
    small = big + (mid - big) * 0.10
    extra = [(0.0, r) for r in rings]
    tri = fill(out, [big], extra)
    pts = np.vstack([out, big] + ([np.array(extra)] if extra else []))
    V, N, F = [], [], []
    for s in range(n):
        a = 2 * half * s

        def put(q, z, nor):
            th = math.pi / 2 - q[0] / q[1] + a
            c, w = math.cos(th), math.sin(th)
            V.append(Vector((q[1] * c, q[1] * w, z)))
            N.append(Vector((nor[0] * c + nor[2] * w, nor[0] * w - nor[2] * c, nor[1])))

        b = len(V)
        for q in pts:
            d = (zf(q[1] + 1e-4) - zf(q[1] - 1e-4)) / 2e-4
            put(q, zf(q[1]), (-d, 1, 0))
        k = len(V)
        for q, dz in [(q, 0.0025) for q in small] + [(q, depth) for q in small]:
            e = (mid - q) / (np.linalg.norm(mid - q) + 1e-9)
            put(q, zf(q[1]) - dz, (e[1], 0.6 if dz < 0.01 else 0.15, e[0]))
        for t in tri:
            q = tuple(b + i for i in t)
            nn = (V[q[1]] - V[q[0]]).cross(V[q[2]] - V[q[0]])
            F.append(q if nn.z > 0 else q[::-1])
        m0, m1 = len(out), len(big)
        th = math.pi / 2 + a
        c = Vector((mid[1] * math.cos(th), mid[1] * math.sin(th), 0))
        for i in range(m1):
            j = (i + 1) % m1
            for lo, hi in ((b + m0, k), (k, k + m1)):
                q = (lo + i, lo + j, hi + j, hi + i)
                nn = (V[q[1]] - V[q[0]]).cross(V[q[3]] - V[q[0]])
                w = c - (V[q[0]] + V[q[1]]) / 2
                w.z = 0
                F.append(q if nn.dot(w) + nn.z * 0.0001 > 0 else q[::-1])
    return with_normals("Wheel", V, F, [x.normalized() for x in N], material, f)


def rim(f, bare):
    """Pressed steel wheel. Only the side without its hubcap shows the slots, the rust and the nuts."""
    m = "SteelWheel"
    if not bare:
        p = [spin("Wheel", [(0.150, 0.030), (0.1685, 0.0590), (0.1735, 0.0640), (0.1725, 0.0665)], f, m, 24, 50), spin("Wheel", [(0.153, 0.030), (0.145, -0.045), (0.168, -0.060)][::-1], f, m, 16, 50)]
        face_to(p[-1], f.translation)
        p.append(spin("Wheel", [(0.0, 0.010), (0.153, 0.012)][::-1], f, "Underbody", 16, 40))
        p.append(spin("Wheel", [(0.0, 0.006), (0.153, 0.008)], f, m, 16, 40))  # the disc as seen from under the car
        return p
    p = [spin("Wheel", [(0.146, 0.004), (0.152, 0.020), (0.160, 0.052), (0.1685, 0.0590), (0.1735, 0.0640), (0.1725, 0.0665), (0.1660, 0.0625)], f, m, SEG, 50)]
    p.append(spin("Wheel", [(0.153, 0.030), (0.145, -0.045), (0.168, -0.060)][::-1], f, m, 20, 50))
    face_to(p[-1], f.translation)
    zf = lambda r: float(np.interp(r, (0.030, 0.045, 0.066, 0.082, 0.100, 0.118, 0.136, 0.149), (0.0145, 0.0140, 0.0150, 0.0265, 0.0330, 0.0305, 0.0190, 0.0060)))  # noqa: E731
    win = ring([(-0.0185, 0.1290), (0.0185, 0.1290), (0.0155, 0.1080), (-0.0155, 0.1080)], 0.0090, 0.2, 2)
    p.append(windowed(8, 0.030, 0.149, win, zf, 0.016, m, f, rings=(0.045, 0.066, 0.082, 0.093)))
    p.append(spin("Wheel", [(0.030, 0.0145), (0.0290, 0.034), (0.0265, 0.0385), (0, 0.0395)][::-1], f, "Rust", 16, 40))
    # rust: a ring round the centre, streaks from the slots
    rag = [1 + 0.10 * math.sin(3 * t + 1) + 0.06 * math.sin(7 * t) for t in (2 * math.pi * i / 32 for i in range(32))]
    p.append(sheet("Wheel", [[f @ Vector((r * k * math.cos(t), r * k * math.sin(t), zf(r * k) + 0.0013)) for k, t in zip([k if j else 1 for k in rag] + [rag[0] if j else 1], [2 * math.pi * i / 32 for i in range(33)])] for j, r in enumerate((0.029, 0.045, 0.057, 0.066))], "Rust", f.col[2].xyz, 60))
    for i, (r_, w, h) in enumerate(((0.140, 0.014, 0.010), (0.139, 0.020, 0.009), (0.141, 0.010, 0.012), (0.0995, 0.016, 0.006), (0.0990, 0.012, 0.007), (0.140, 0.017, 0.010))):
        a = math.radians((11, 97, 171, 222, 304, 268)[i])
        q = [(r_ + h * math.sin(t) * (0.8 + 0.3 * (k % 2)), w * math.cos(t) / r_ + a) for k, t in enumerate(2 * math.pi * j / 9 for j in range(9))]
        p.append(obj("Wheel", [(r * math.cos(b), r * math.sin(b), zf(min(r, 0.149)) + 0.0009) for r, b in q], [tuple(range(9))], "Rust" if i % 2 else "RustDark", f, solid=-1))
        c = f.to_3x3() @ Vector((0, 0, 1))
        if p[-1].data.polygons[0].normal.dot(c) < 0:
            p[-1].data.flip_normals()
    for i in range(4):
        a = math.radians(45 + 90 * i)
        p.append(spin("Wheel", [(0.0125, 0.0155), (0.0110, 0.0175)][::-1], f @ T((0.050 * math.cos(a), 0.050 * math.sin(a), 0)), m, 10, 40))
        p.append(bolt("Wheel", f @ T((0.050 * math.cos(a), 0.050 * math.sin(a), 0.0155)), 0.0100, 0.0150, "RustDark" if i == 2 else "Steel"))
    return p


def hubcap(f, chipped=False):
    """Our own full plastic trim: twelve slanting slots, flat hub with four false nuts."""
    zf = lambda r: float(np.interp(r, (0.036, 0.050, 0.070, 0.095, 0.120, 0.143, 0.157), (0.0560, 0.0590, 0.0640, 0.0680, 0.0700, 0.0705, 0.0690)))  # noqa: E731
    win = ring([(-0.0040, 0.1420), (0.0300, 0.1420), (0.0060, 0.0860), (-0.0110, 0.0860)], [0.006, 0.009, 0.005, 0.005], 0.2, 1)
    win = win - (0.006, 0)
    p = [windowed(12, 0.052, 0.157, win, zf, 0.022, "AlloyWheel", f, rings=())]
    p.append(spin("Wheel", [(0.157, 0.0690), (0.1640, 0.0688), (0.1705, 0.0655), (0.1715, 0.0610)][::-1], f, "AlloyWheel", SEG, 45))
    p.append(spin("Wheel", [(0.0, 0.0540), (0.030, 0.0540), (0.034, 0.0600), (0.043, 0.0612), (0.052, 0.0592)], f, "AlloyWheel", 24, 35))
    p.append(spin("Wheel", [(0.050, 0.046), (0.152, 0.044)][::-1], f, "Void", 16, 60))
    p.append(spin("Wheel", [(0.0225, 0.0545), (0.0215, 0.0565), (0.0195, 0.0565), (0.0185, 0.0545)], f, "PlasticGrey", 20, 40))
    for i in range(4):
        a = math.radians(45 + 90 * i)
        p.append(bolt("Wheel", f @ T((0.0425 * math.cos(a), 0.0425 * math.sin(a), 0.0590)), 0.0068, 0.0045, "PlasticGrey"))
    if chipped:  # kerbed edge
        for a in (0.4, 0.62, 2.9, 4.1):
            p.append(box("Wheel", (0.0030, 0.020, 0.0012), f @ R(math.degrees(a), "Z") @ T((0.1672, 0, 0.0676)) @ R(25, "Y"), "Scuffed", 0))
    return p


def wheels():
    for nm, sx, y in (("FL", -1, AXLE), ("FR", 1, AXLE), ("RL", -1, -AXLE), ("RR", 1, -AXLE)):
        f = T((sx * TRACK, y, WHEEL_R)) @ R(90 * sx, "Y") @ R({"FL": 24, "FR": 77, "RL": 141, "RR": 262}[nm], "Z")
        bare, front = nm == "FR", y > 0
        parts = [tyre(f)] + rim(f, bare) + ([] if bare else hubcap(f, nm in ("FL", "RR")))
        a = math.radians(15)
        parts.append(cord("Wheel", [f @ Vector((0.151 * math.cos(a), 0.151 * math.sin(a), 0.036)), f @ Vector((0.143 * math.cos(a), 0.143 * math.sin(a), 0.082 if not bare else 0.066))], [0.0050, 0.0036], "Rubber", 3, 6))
        parts.append(box("Wheel", (0.020, 0.007, 0.005), f @ R(230, "Z") @ T((0.1700, 0, 0.0675)) @ R(90, "Z"), "Steel", 0))
        if front:
            parts.append(spin("Disc", [(0.060, 0.008), (0.062, -0.016), (0.118, -0.016), (0.118, -0.027), (0.070, -0.027)][::-1], f, "BrakeDisc", 24, 40))
        else:
            parts.append(spin("Drum", [(0.0, 0.010), (0.092, 0.008), (0.100, 0.0), (0.100, -0.040), (0.107, -0.042), (0.107, -0.049)][::-1], f, "RustDark", 20, 40))
        moving(join("Wheel_" + nm, parts), (sx * TRACK, y, WHEEL_R), "x", (-1, 0, 0))
        o = Vector((sx * TRACK, y, WHEEL_R))
        c = []
        if front:
            for dx, w in ((-0.040, 0.028), (-0.007, 0.012)):
                sect = ((0.078, dx - w / 2), (0.078, dx + w / 2), (0.130, dx + w / 2), (0.130, dx - w / 2))
                c.append(loft("Caliper", [[o + Vector((sx * x_, -r_ * math.cos(a), r_ * math.sin(a))) for r_, x_ in sect] for a in np.radians(np.linspace(-32, 32, 6))], "EngineMetal", angle=40))
            bridge = [[o + Vector((sx * x_, -0.132 * math.cos(a), 0.132 * math.sin(a))) for a in np.radians(np.linspace(-22, 22, 5))] for x_ in (-0.040, -0.003)]
            c.append(sheet("Caliper", bridge, "RustDark", (0, -1, 0), 40, both=True))
            c.append(cord("Caliper", [o + Vector((sx * -0.050, -0.105, 0.0)), o + Vector((sx * -0.09, -0.11, 0.07)), o + Vector((sx * -0.13, -0.02, 0.15))], 0.0050, "Rubber", 8, 5))
        else:
            h = T(o) @ R(90 * sx, "Y")
            c.append(spin("Caliper", [(0, -0.053), (0.108, -0.053), (0.110, -0.044)], h, "Underbody", 22, 40))
            c.append(cord("Caliper", [o + Vector((sx * -0.054, 0.02, 0.05)), o + Vector((sx * -0.09, 0.09, 0.04)), o + Vector((sx * -0.14, 0.20, -0.01))], 0.0045, "Rubber", 8, 5))
        moving(join("Caliper_" + nm, c), tuple(o), "z")


XI, HR = 0.548, 0.365  # inner wall and roof radius of the wheel housings


def housings():
    """Liners closing each arch off from cabin, engine bay and load bay."""
    for sx in (-1, 1):
        for y0, a0, a1 in ((AXLE, -14, 200), (-AXLE, -20, 192)):
            an = np.radians(np.linspace(a0, a1, 19))
            at = lambda x, r: [Vector((sx * x, y0 + r * math.cos(a), ARCH_C + r * math.sin(a))) for a in an]  # noqa: E731,B023
            edge = [Vector((sx * (0.772 if v.z > 0.33 else 0.722), v.y, v.z)) for v in at(0.772, HR - 0.004)]  # tucks in behind the sill
            arch = sheet("Liner", [edge, at(XI + 0.045, HR), at(XI, HR - 0.028)], "Underbody", (0, 0, -1), 60)
            face_to(arch, Vector((sx * 0.70, y0, ARCH_C)))
            wall = sheet("Liner", [at(XI, HR - 0.028), at(XI, 0.10)], "Underbody", (sx, 0, 0))
            join("Liner", [arch, wall])


def suspension():
    for sx in (-1, 1):
        hub = Vector((sx * 0.632, AXLE, WHEEL_R))
        topm = Vector((sx * 0.520, AXLE - 0.03, 0.735))
        p = [rod("s", hub + Vector((sx * -0.02, 0, 0.02)), hub.lerp(topm, 0.48), 0.024, "Underbody", 10), rod("s", hub.lerp(topm, 0.45), topm, 0.010, "Chrome")]
        p.append(coil("s", hub.lerp(topm, 0.46), hub.lerp(topm, 0.96), 0.056, 0.0058, 3))
        p.append(spin("s", [(0.026, 0), (0.070, 0.004), (0.072, 0.010), (0.026, 0.014)], T(hub.lerp(topm, 0.44)) @ (topm - hub).to_track_quat("Z", "Y").to_matrix().to_4x4(), "RustDark", 14))
        p.append(block("s", (0.050, 0.080, 0.115), T(hub), "EngineMetal", 0.012))
        a = [Vector((sx * 0.620, AXLE, 0.178)), Vector((sx * 0.34, AXLE + 0.02, 0.195))]
        p.append(cord("s", a, [0.016, 0.020], "Underbody", 4, 6, flat=0.8))
        p.append(cord("s", [a[0] + Vector((sx * -0.05, 0, 0)), Vector((sx * 0.46, AXLE + 0.24, 0.190)), Vector((sx * 0.40, AXLE + 0.42, 0.205))], 0.0105, "RustDark", 7, 6))
        inn = Vector((sx * 0.16, AXLE - 0.01, 0.315))
        p.append(rod("s", inn, hub, 0.0115, "Rust"))
        for t0, t1 in ((0.04, 0.22), (0.78, 0.95)):
            p.append(cord("s", [inn.lerp(hub, t0 + (t1 - t0) * i / 5) for i in range(6)], [0.038 - 0.003 * i - 0.005 * (i % 2) for i in range(6)], "Rubber", 6, 8))
        p.append(rod("s", Vector((sx * 0.27, AXLE - 0.15, 0.285)), hub + Vector((sx * -0.03, -0.11, -0.02)), 0.0075, "Steel", 6))
        join("SuspFront_" + ("L" if sx < 0 else "R"), p)
        hub = Vector((sx * 0.612, -AXLE, WHEEL_R))
        q = [cord("s", [(sx * 0.500, -0.880, 0.235), (sx * 0.515, -1.05, 0.215), (sx * 0.520, -AXLE, 0.245), (sx * 0.515, -1.36, 0.245)], [0.026, 0.030, 0.032, 0.026], "Underbody", 7, 8, flat=0.7)]
        q.append(spin("s", [(0, -0.03), (0.026, -0.03), (0.026, 0.03), (0, 0.03)], T((sx * 0.500, -0.875, 0.235)) @ R(90, "Y"), "Rubber", 10))
        q.append(coil("s", (sx * 0.462, -1.27, 0.250), (sx * 0.462, -1.27, 0.338), 0.048, 0.0060, 3))
        q += [rod("s", (sx * 0.505, -1.375, 0.215), (sx * 0.500, -1.372, 0.290), 0.020, "RustDark", 10), rod("s", (sx * 0.500, -1.372, 0.285), (sx * 0.497, -1.370, 0.345), 0.008, "Chrome", 6)]
        q.append(spin("s", [(0, 0), (0.026, 0), (0.026, 0.055), (0, 0.055)], T(hub - Vector((sx * 0.02, 0, 0))) @ R(90 * sx, "Y"), "EngineMetal", 12))
        join("SuspRear_" + ("L" if sx < 0 else "R"), q)
    # open-section twist beam with its roll bar, front crossmember, rack
    be = [[Vector((x, -1.075 + y, 0.240 + z)) for y, z in ((-0.032, 0.026), (0.0, 0.030), (0.032, 0.026), (0.036, -0.026), (0.028, -0.026), (0.022, 0.016), (-0.022, 0.016), (-0.028, -0.026), (-0.036, -0.026))] for x in (-0.505, 0.505)]
    join("RearBeam", [sheet("b", [l + l[:1] for l in be], "Underbody", (0, 0, 1), 30, both=True), rod("b", (-0.50, -1.075, 0.232), (0.50, -1.075, 0.232), 0.008, "RustDark", 6)])
    p = [box("f", (0.72, 0.110, 0.050), T((0, AXLE - 0.25, 0.212)), "Underbody", 0), box("f", (0.84, 0.050, 0.045), T((0, 1.660, 0.216)), "Underbody", 0)]
    p.append(rod("f", (-0.27, AXLE - 0.15, 0.285), (0.27, AXLE - 0.15, 0.285), 0.020, "EngineMetal"))
    join("Subframe", p)


def exhaust():
    pipe = [(0.03, 1.55, 0.300), (0.03, 1.50, 0.175), (0.02, 1.30, 0.135), (0.02, 0.90, 0.112), (0.02, 0.10, 0.104), (0.02, -0.62, 0.106), (0.08, -0.86, 0.130), (0.17, -0.98, 0.178), (0.22, -1.20, 0.182), (0.27, -1.36, 0.190)]
    p = [cord("Exhaust", pipe, 0.0205, "Exhaust", 18, 6)]
    for a, b, rx, rz, m in (((0.02, 0.86, 0.113), (0.02, 0.58, 0.109), 0.055, 0.036, "EngineMetal"), ((0.02, -0.04, 0.105), (0.02, -0.36, 0.105), 0.056, 0.036, "Rust")):
        a, b = Vector(a), Vector(b)
        p.append(loft("Exhaust", [[a.lerp(b, t) + Vector((math.cos(w) * rx * k, 0, math.sin(w) * rz * k)) for w in (2 * math.pi * i / 14 for i in range(14))] for t, k in ((0, 0.38), (0.10, 1), (0.90, 1), (1, 0.38))], m, angle=40))
    # rear silencer lengthways on the right, patched with a clamp-on band; pipe out under the bumper
    a, b = Vector((0.30, -1.34, 0.198)), Vector((0.36, -1.70, 0.200))
    p.append(loft("Exhaust", [[a.lerp(b, t) + Vector((math.cos(w) * 0.080 * k, 0, math.sin(w) * 0.050 * k)) for w in (2 * math.pi * i / 16 for i in range(16))] for t, k in ((0, 0.5), (0.06, 1), (0.94, 1), (1, 0.5))], "Rust", angle=40))
    p.append(loft("Exhaust", [[a.lerp(b, t) + Vector((math.cos(w) * 0.083, 0, math.sin(w) * 0.053)) for w in (2 * math.pi * i / 16 for i in range(16))] for t in (0.40, 0.52)], "Steel", angle=40))
    p.append(cord("Exhaust", [(0.375, -1.69, 0.200), (0.388, -1.78, 0.193), (0.396, -1.888, 0.186)], 0.0180, "Rust", 6, 12, caps=False))
    p.append(cord("Exhaust", [(0.396, -1.887, 0.186), (0.391, -1.80, 0.191)], 0.0152, "Void", 2, 12))
    for x, yy, z in ((0.09, -0.50, 0.126), (0.38, -1.74, 0.232), (0.25, -1.36, 0.225)):
        p.append(spin("Exhaust", [(0.009, -0.006), (0.019, -0.006), (0.019, 0.006), (0.009, 0.006)], T((x, yy, z)) @ R(90, "X"), "Rubber", 6, close=True))
    join("Exhaust", p)


def floor():
    """Pressed floor: ribs, shallow tunnel, kick-up over the tank, luggage floor with a well for the spare."""
    xs = [-0.735, -0.70, -0.56, -0.545, -0.480, -0.465, -0.14, -0.105]
    xs = xs + [0.0] + [-x for x in reversed(xs)]

    def z(x):
        a = abs(x)
        return 0.128 + (0.009 if 0.47 < a < 0.55 else 0) + (0.022 if a < 0.11 else 0) + (0.018 if a > 0.71 else 0)

    rows = [[Vector((x, y, z(x) + (0.0 if -0.72 < y < 0.80 else 0.012))) for x in xs] for y in (0.840, 0.80, 0.44, 0.40, 0.04, 0.0, -0.36, -0.40, -0.72, -0.80)]
    a = sheet("Floorpan", rows, "Underbody", (0, 0, -1), 25)
    toe = sheet("Floorpan", [[Vector((x, y, zz)) for x in (-0.60, -0.2, 0.2, 0.60)] for y, zz in ((0.838, 0.142), (0.905, 0.260), (0.925, 0.420))], "Underbody", (0, 0.4, -1), 25)
    rear = [[Vector((x, y, zz)) for x in (-0.555, -0.42, -0.2, 0, 0.2, 0.42, 0.555)] for y, zz in ((-0.79, 0.135), (-0.84, 0.270), (-0.98, 0.310), (-1.16, 0.325), (-1.24, 0.335), (-1.72, 0.335), (-1.79, 0.340))]
    b = sheet("Floorpan", rear, "Underbody", (0, 0, -1), 30)
    w = spin("Floorpan", [(0.0, 0.212), (0.235, 0.212), (0.262, 0.232), (0.268, 0.336)], T((-0.10, -1.500, 0)) @ Matrix.Diagonal((1.0, 0.96, 1, 1)), "Underbody", 20, 40)
    face_to(w, Vector((-0.10, -1.50, -2)))
    legs = [box("Floorpan", (0.065, 0.80, 0.065), T((s * 0.405, 1.34, 0.360)), "PaintDark", 0.006, 1) for s in (-1, 1)]
    legs += [box("Floorpan", (0.050, 0.50, 0.045), T((s * 0.455, -1.53, 0.315)), "Underbody", 0) for s in (-1, 1)]
    legs += [box("Floorpan", (0.050, 1.50, 0.016), T((s * 0.38, 0.02, 0.122)), "Underbody", 0) for s in (-1, 1)]
    patch = box("Floorpan", (0.16, 0.22, 0.003), T((-0.30, 0.20, 0.1255)), "RustDark", 0)  # welded repair
    join("Floorpan", [a, toe, b, w, patch] + legs)
    for s in (-1, 1):
        r = [[Vector((s * x, y, zz)) for y in (0.812, 0.60, 0.2, -0.3, -0.72, -0.815)] for x, zz in ((0.722, 0.146), (0.738, 0.148), (0.748, 0.156), (0.752, 0.172))]
        sheet("SillUnder", r, "Underbody", (0, 0, -1), 40)
        for y in (0.836, -0.826):
            sheet("SillEnd", [[Vector((s * 0.54, y, zz)), Vector((s * x, y, zz))] for x, zz in ((0.715, 0.150), (0.735, 0.200), (0.742, 0.345))], "Underbody", (0, y, 0))
    for zz, y0, y1, z1, front in ((0.214, 1.545, 1.730, 0.250, True), (0.240, -1.545, -1.780, 0.330, False)):
        a = around(zz, y0, bumper, front, 7, 3)
        a = np.vstack([flip(a), a[::-1][1:]]) * (0.975, 0.990, 1)
        b = np.array([(max(-0.52, min(0.52, q[0])), y1 if abs(q[1]) > abs(y1) else q[1], z1) for q in a])
        sheet("UnderTray", [[Vector(q) for q in e] for e in (a, b)], "Underbody", (0, 0, -1), 40)
    p = [box("Tank", (0.60, 0.200, 0.120), T((-0.13, -0.945, 0.232)), "Underbody", 0.020, 2)]
    p += [box("Tank", (0.028, 0.206, 0.126), T((x, -0.945, 0.232)), "RustDark", 0) for x in (-0.32, 0.06)]
    join("FuelTank", p)
    join("BrakeLines", [cord("Lines", [(x, 0.80, 0.121), (x, 0.0, 0.119), (x, -0.70, 0.121), (x + 0.02, -0.83, 0.175)], 0.0033, "Rust" if x < -0.18 else "Steel", 6, 4) for x in (-0.165, -0.178, -0.191)])


def build():
    wheels()
    housings()
    suspension()
    exhaust()
    floor()
