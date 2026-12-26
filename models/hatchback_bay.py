"""Under the hatchback's bonnet, and behind its rear seat: a small single-cam four that has leaked a little, and a carpeted load space."""
import math

import numpy as np
from mathutils import Vector

from hatchback_body import GATE_OPEN, GATE_PIVOT, gate_v, mv
from hatchback_surf import GATE, body, gradient, on_front, on_gate, panel, ring, top
from kit import box, join, loft, obj
from sedan_body import turn_over
from sedan_kit import R, T, aim, block, bolt, cord, grid_text, hoop, sheet, spin


def deck(x, y):
    return float(top(np.array([abs(x)]), np.array([y]))[0])


def shell():
    xs = (-0.64, -0.32, 0, 0.32, 0.64)
    p = [sheet("b", [[Vector((x, y, z)) for x in xs] for y, z in ((1.045, 0.822), (1.040, 0.770), (0.945, 0.750), (0.935, 0.400), (0.915, 0.130))], "PaintDark", (0, 1, 0), 40)]
    for s in (-1, 1):
        ys = np.linspace(0.925, 1.700, 7)
        rows = []
        for x, dz, z in ((0.545, None, 0.205), (0.548, None, 0.600), (0.605, 0.100, 0), (0.648, 0.052, 0)):
            rows.append([Vector((s * (x - 0.05 * max(0, (y - 1.5) / 0.2) * (dz is not None)), y, z if dz is None else deck(x, y) - dz)) for y in ys])
        p.append(sheet("b", rows, "PaintDark", (-s, 0, 0.3), 40))
        c = Vector((s * 0.505, 1.175, 0.0))
        p.append(spin("b", [(0.098, 0.540), (0.086, 0.722), (0.074, 0.736), (0.032, 0.738), (0.028, 0.731), (0, 0.731)], T(c), "PaintDark", 18, 40))
        p.append(spin("b", [(0.028, 0.736), (0.024, 0.748), (0, 0.749)], T(c), "Rubber", 12))
        p += [bolt("b", T(c + Vector((0.052 * math.cos(a), 0.052 * math.sin(a), 0.736))), 0.0075, 0.009, "Rust" if a > 3 else "Steel") for a in (0.5, 2.6, 4.7)]
        # rust blooming on the tower seam
        q = [Vector(c) + Vector((r * math.cos(a), r * math.sin(a), 0.7385)) for r, a in ((0.058, 0.0), (0.072, 0.25), (0.073, 0.7), (0.060, 0.95), (0.052, 0.6), (0.050, 0.3))]
        p.append(obj("b", q, [tuple(range(6))], "Rust", solid=-1))
    p.append(box("b", (1.16, 0.045, 0.030), T((0, 1.738, 0.668)), "PaintDark", 0.004, 1))
    p.append(block("b", (0.060, 0.044, 0.026), T((0, 1.738, 0.690)), "Steel", 0.004))
    p.append(box("b", (1.10, 0.040, 0.050), T((0, 1.738, 0.285)), "PaintDark", 0))
    join("EngineBay", p)
    xs = np.linspace(-0.60, 0.60, 9)
    y = on_front([(x, 0.64) for x in xs])[:, 1] - 0.118
    sheet("FrontPanel", [[Vector((x, b - dy, z)) for x, b in zip(xs, y)] for z, dy in ((0.690, 0.0), (0.660, 0.004), (0.300, 0.012))], "PaintDark", (0, -1, 0), 40, both=True)
    cord("BonnetProp", [(-0.44, 1.716, 0.690), (0.20, 1.716, 0.690), (0.42, 1.718, 0.689), (0.434, 1.730, 0.684)], 0.0036, "Steel", 6, 5)
    g = T((0.26, 1.0435, 0.782)) @ R(180, "Z") @ R(93, "X")
    join("BayPlate", [box("l", (0.096, 0.040, 0.001), g, "Steel", 0), grid_text("l", "1.3  8V", 0.019, g @ T((0, 0, 0.0009)), "Void")])


def engine():
    cx, cy = 0.045, 1.365
    p = [box("e", (0.390, 0.180, 0.270), T((cx, cy, 0.420)), "RustDark", 0.010, 1)]
    p += [box("e", (0.012, 0.012, 0.200), T((cx + x, cy + 0.093, 0.420)), "RustDark", 0) for x in (-0.15, -0.05, 0.05, 0.15)]
    p += [spin("e", [(0.019, 0), (0.017, 0.004), (0, 0.003)], T((cx + x, cy + 0.090, 0.450)) @ R(-90, "X"), "Rust", 12) for x in (-0.10, 0.0, 0.10)]  # core plugs
    p.append(box("e", (0.330, 0.200, 0.080), T((cx, cy, 0.250)), "Underbody", 0.018, 1))
    p.append(box("e", (0.400, 0.190, 0.090), T((cx, cy, 0.600)), "EngineMetal", 0.006, 1))
    p.append(box("e", (0.402, 0.194, 0.004), T((cx, cy, 0.555)), "Steel", 0))  # gasket line
    # pressed steel cam cover, paint baked brown, weeping oil along its front edge
    prof = [(-0.086, 0.0), (-0.086, 0.008), (-0.068, 0.012), (-0.060, 0.046), (-0.040, 0.060), (0.040, 0.060), (0.060, 0.046), (0.068, 0.012), (0.086, 0.008), (0.086, 0.0)]
    p.append(loft("e", [[Vector((cx + x, cy + a * k, 0.645 + b * h)) for a, b in prof] for x, k, h in ((-0.196, 1, 0.12), (-0.180, 0.96, 0.90), (-0.165, 0.94, 1), (0.165, 0.94, 1), (0.180, 0.96, 0.90), (0.196, 1, 0.12))], "Rust", angle=35))
    p += [box("e", (0.250, 0.008, 0.005), T((cx - 0.02, cy + y, 0.7055)), "RustDark", 0) for y in (-0.022, 0.0, 0.022)]
    p.append(spin("e", [(0.024, 0), (0.024, 0.012), (0.019, 0.017), (0, 0.017)], T((cx + 0.140, cy, 0.704)), "PlasticBlack", 12, 35))
    p += [bolt("e", T((cx + x, cy + y, 0.652)), 0.0060, 0.008) for x in (-0.13, 0.0, 0.13) for y in (-0.078, 0.078)]
    p.append(obj("e", [(cx - 0.10, cy + 0.0958, 0.640), (cx - 0.02, cy + 0.0958, 0.640), (cx - 0.03, cy + 0.0958, 0.585), (cx - 0.05, cy + 0.0958, 0.560), (cx - 0.075, cy + 0.0958, 0.605)], [(0, 1, 2, 3, 4)], "Gloss", solid=-1))
    # cast manifold across the front, four into one, all rust
    for x in (-0.150, -0.055, 0.055, 0.150):
        e = 0.35 * x
        p.append(cord("e", [(cx + x, cy + 0.090, 0.600), (cx + x * 0.92, cy + 0.150, 0.590), (cx + e, cy + 0.170, 0.520), (cx, cy + 0.170, 0.440)], [0.022, 0.021, 0.021, 0.026], "Rust", 7, 7))
        p.append(box("e", (0.064, 0.010, 0.052), T((cx + x, cy + 0.099, 0.600)), "RustDark", 0))
    p.append(cord("e", [(cx, cy + 0.170, 0.450), (cx, cy + 0.180, 0.360), (0.03, 1.55, 0.300)], 0.0235, "Exhaust", 5, 8))
    p.append(spin("e", [(0.040, -0.006), (0.040, 0.006), (0, 0.006)], T((cx, cy + 0.172, 0.432)), "RustDark", 8))
    # round air cleaner over the inlet, wing nut, date in marker
    a = T((cx - 0.045, cy - 0.190, 0.690)) @ R(3, "X")
    p.append(spin("e", [(0.105, 0.0), (0.122, 0.004), (0.128, 0.012), (0.128, 0.050), (0.132, 0.053), (0.132, 0.060), (0.118, 0.068), (0.062, 0.070), (0.054, 0.065), (0, 0.065)], a, "PlasticBlack", 26, 40))
    p.append(spin("e", [(0.010, 0.065), (0.007, 0.076), (0, 0.077)], a, "Steel", 8))
    p.append(box("e", (0.030, 0.004, 0.012), a @ T((0, 0, 0.078)), "Steel", 0))
    p.append(cord("e", [a @ Vector((-0.10, 0.06, 0.030)), a @ Vector((-0.20, 0.13, 0.030)), a @ Vector((-0.27, 0.19, 0.020)), a @ Vector((-0.295, 0.235, 0.010))], 0.026, "PlasticBlack", 6, 9))  # snorkel
    p.append(cord("e", [(cx - 0.045, cy - 0.185, 0.690), (cx - 0.045, cy - 0.180, 0.610), (cx - 0.02, cy - 0.10, 0.590)], 0.034, "EngineMetal", 5, 9))
    # leads from the distributor on the end of the cam
    d = T((cx - 0.200, cy + 0.005, 0.632)) @ R(-90, "Y")
    p.append(spin("e", [(0.036, 0), (0.036, 0.028), (0.031, 0.052), (0.022, 0.058), (0, 0.058)], d, "PlasticBlack", 14, 40))
    for i in range(4):
        x = cx - 0.135 + 0.085 * i
        p.append(cord("e", [d @ Vector((0.018 * math.cos(i * 1.57), 0.018 * math.sin(i * 1.57), 0.050)), (cx - 0.285 + 0.004 * i, cy + 0.030 + 0.008 * i, 0.690 - 0.004 * i), (cx - 0.160, cy + 0.088 + 0.004 * i, 0.700 - 0.006 * i), (x - 0.015, cy + 0.108, 0.672), (x, cy + 0.098, 0.622)], 0.0038, "PaperBlue", 9, 4))
    # gearbox, belt side, alternator
    p.append(spin("e", [(0.130, 0), (0.138, 0.030), (0.105, 0.100), (0.082, 0.210), (0.050, 0.230), (0, 0.230)], T((cx - 0.195, cy, 0.370)) @ R(-90, "Y"), "EngineMetal", 14, 35))
    p.append(box("e", (0.028, 0.170, 0.300), T((cx + 0.209, cy, 0.530)), "PlasticBlack", 0.012, 2))  # timing cover
    f = T((cx + 0.224, cy, 0)) @ R(90, "Y")
    pul = ((-0.300, 0.000, 0.056), (-0.470, 0.130, 0.032), (-0.545, -0.060, 0.044))
    p += [spin("e", [(r, 0.004), (r - 0.006, 0.012), (r, 0.020), (r - 0.012, 0.022), (0.012, 0.015), (0, 0.015)], f @ T((x, y, 0)), "Steel", 14, 30) for x, y, r in pul]
    belt = [(-0.550, -0.105), (-0.590, -0.055), (-0.500, 0.128), (-0.470, 0.163), (-0.440, 0.130), (-0.290, 0.056), (-0.244, 0.000), (-0.300, -0.057)]
    p.append(sheet("e", [[f @ Vector((x, y, z)) for x, y in belt + belt[:1]] for z in (0.005, 0.019)], "Rubber", (1, 0, 0), 60, both=True))
    p.append(spin("e", [(0.0, -0.095), (0.050, -0.090), (0.053, -0.012), (0.036, 0)], f @ T((-0.470, 0.130, 0)), "EngineMetal", 12, 40))
    join("Engine", p)
    q = [cord("Dipstick", [(cx + 0.095, cy + 0.100, 0.43), (cx + 0.100, cy + 0.135, 0.58), (cx + 0.103, cy + 0.150, 0.690)], 0.0036, "Steel", 6, 5)]
    q.append(hoop("Dipstick", Vector((cx + 0.103, cy + 0.152, 0.704)), (1, 0, 0), (0, 0, 1), 0.0135, 0.0026, "LampInd", 10, 4))
    join("Dipstick", q)


def around_engine():
    p = [box("r", (0.440, 0.030, 0.290), T((0.02, 1.668, 0.480)), "Void", 0), box("r", (0.460, 0.042, 0.038), T((0.02, 1.668, 0.632)), "EngineMetal", 0.008, 1), box("r", (0.460, 0.042, 0.036), T((0.02, 1.668, 0.328)), "EngineMetal", 0.008, 1)]
    f = T((0.02, 1.648, 0.480)) @ R(90, "X")
    p.append(spin("r", [(0.140, 0.0), (0.136, 0.030), (0.128, 0.030), (0.128, 0.004)], f, "PlasticBlack", 22, 35))
    v, q = [], []
    for i in range(5):
        a, b = 2 * math.pi / 5 * i, len(v)
        for r, o, z in ((0.028, -0.30, 0.008), (0.122, -0.18, 0.006), (0.122, 0.18, 0.022), (0.028, 0.30, 0.020)):
            v.append((r * math.cos(a + o), r * math.sin(a + o), z))
        q.append((b, b + 1, b + 2, b + 3))
    p.append(obj("r", v, q, "PlateWhite", f, solid=-1))
    p.append(spin("r", [(0.034, 0.004), (0.034, 0.034), (0, 0.036)], f, "PlasticBlack", 10, 35))
    p += [box("r", (0.270, 0.010, 0.006), f @ T((0, 0, 0.034)) @ R(k, "Z"), "PlasticBlack", 0) for k in (45, 135)]
    p.append(spin("r", [(0.021, 0), (0.021, 0.009), (0.026, 0.011), (0.024, 0.018), (0, 0.019)], T((0.18, 1.668, 0.648)), "Steel", 12, 35))
    join("Radiator", p)
    h = [cord("Hoses", [(-0.13, 1.645, 0.632), (-0.145, 1.585, 0.655), (-0.165, 1.500, 0.660), (-0.150, 1.440, 0.620)], 0.0165, "Rubber", 9, 8)]
    h.append(cord("Hoses", [(0.21, 1.645, 0.330), (0.225, 1.580, 0.335), (0.215, 1.470, 0.360)], 0.0160, "Rubber", 6, 7))
    for x in (0.12, 0.18):
        h.append(cord("Hoses", [(x, 0.945, 0.600), (x, 1.010, 0.610), (x - 0.02, 1.120, 0.580), (x - 0.05, 1.270, 0.590)], 0.0095, "Rubber", 8, 6))
    h.append(cord("Hoses", [(0.44, 1.600, 0.640), (0.36, 1.640, 0.655), (0.26, 1.672, 0.665), (0.195, 1.668, 0.655)], 0.0048, "Rubber", 8, 5))
    h.append(cord("Hoses", [(-0.335, 1.055, 0.715), (-0.24, 1.100, 0.735), (-0.15, 1.130, 0.715), (-0.10, 1.170, 0.660)], 0.0060, "Rubber", 7, 5))
    h.append(spin("Hoses", [(0.0170, -0.005), (0.0184, -0.005), (0.0184, 0.005), (0.0170, 0.005)], T((-0.132, 1.632, 0.637)) @ R(75, "X"), "Steel", 10, 30))
    join("Hoses", h)
    # battery: fur on one terminal, strap in place of the lost clamp
    g = T((-0.440, 1.520, 0.545))
    q = [block("Battery", (0.170, 0.215, 0.160), g, "PlateWhite", 0.006), block("Battery", (0.172, 0.217, 0.028), g @ T((0, 0, 0.086)), "PlasticBlack", 0.005)]
    q += [box("Battery", (0.090, 0.110, 0.001), g @ T((-0.01, 0, 0.1005)), "LampRed", 0), grid_text("Battery", "12V 44Ah", 0.019, g @ T((-0.01, 0, 0.1014)) @ R(90, "Z"), "DialWhite")]
    for y, m in ((-0.080, "LampRed"), (0.080, "PlasticBlack")):
        q.append(block("Battery", (0.030, 0.032, 0.020), g @ T((0.055, y, 0.108)), m, 0.004))
    q += [block("Battery", (0.014, 0.012, 0.007), g @ T((0.055 + dx, 0.080 + dy, 0.1205)), "FleckTeal", 0.003) for dx, dy in ((-0.007, 0.004), (0.006, -0.005), (0.003, 0.009))]
    q.append(cord("Battery", [g @ Vector((0.060, -0.080, 0.110)), g @ Vector((0.100, -0.10, 0.104)), g @ Vector((0.130, -0.16, 0.04)), g @ Vector((0.150, -0.18, -0.08))], 0.0068, "LampRed", 8, 6))
    q.append(cord("Battery", [g @ Vector((0.060, 0.080, 0.110)), g @ Vector((0.030, 0.118, 0.098)), g @ Vector((-0.02, 0.140, 0.02))], 0.0065, "Rubber", 6, 6))
    q.append(cord("Battery", [g @ Vector((-0.088, -0.02, -0.07)), g @ Vector((-0.088, -0.02, 0.104)), g @ Vector((0.088, -0.02, 0.104)), g @ Vector((0.088, -0.02, -0.07))], 0.0040, "Rubber", 10, 4))
    q.append(box("Battery", (0.190, 0.235, 0.010), g @ T((0, 0, -0.085)), "RustDark", 0))
    join("Battery", q)
    # big washer jug, round coolant ball, servo, fuse box
    g = T((0.470, 1.400, 0.590))
    join("WasherBottle", [block("w", (0.110, 0.170, 0.190), g, "PlateWhite", 0.024, 0.90), block("w", (0.104, 0.160, 0.080), g @ T((0, 0, -0.052)), "PaperBlue", 0.020), spin("w", [(0.026, 0), (0.026, 0.014), (0.021, 0.019), (0, 0.019)], g @ T((0, 0.03, 0.094)), "PaperBlue", 12, 35)])
    g = T((0.445, 1.600, 0.560))
    join("CoolantBottle", [spin("w", [(0, -0.060), (0.040, -0.054), (0.063, -0.020), (0.066, 0.010), (0.052, 0.045), (0.026, 0.062), (0.024, 0.074)], g, "PlateWhite", 16, 50), spin("w", [(0.0665, -0.004), (0.0675, 0.0), (0.0665, 0.004)], g, "PlateWhite", 16), spin("w", [(0.027, 0.070), (0.027, 0.088), (0.022, 0.092), (0, 0.092)], g, "PaperBlue", 12, 35)])
    g = T((-0.335, 0.945, 0.655)) @ R(-90, "X")
    q = [spin("s", [(0.092, 0), (0.098, 0.036), (0.092, 0.050), (0.078, 0.084), (0.034, 0.094), (0.026, 0.094)], g, "RustDark", 20, 35), spin("s", [(0.019, 0.090), (0.019, 0.195), (0, 0.197)], g, "EngineMetal", 10, 35)]
    q += [block("s", (0.044, 0.095, 0.040), T((-0.335, 1.085, 0.698)), "PlateWhite", 0.008), spin("s", [(0.018, 0), (0.018, 0.012), (0, 0.013)], T((-0.335, 1.075, 0.717)), "LampInd", 12, 35)]
    q += [cord("s", [(-0.316, 1.080 + 0.035 * i, 0.655), (-0.24, 1.090 + 0.035 * i, 0.600), (-0.16 - 0.08 * i, 0.985, 0.500)], 0.0030, "Steel", 6, 4) for i in (0, 1)]
    join("BrakeServo", q)
    g = T((-0.470, 1.330, 0.640))
    join("FuseBox", [block("f", (0.085, 0.120, 0.050), g, "PlasticBlack", 0.007), grid_text("f", "FUSES", 0.016, g @ T((0, 0, 0.0256)) @ R(90, "Z"), "DialWhite")])
    cord("Loom", [(0.46, 0.965, 0.735), (0.10, 0.962, 0.738), (-0.18, 0.962, 0.735), (-0.44, 1.02, 0.715), (-0.535, 1.12, 0.650), (-0.530, 1.250, 0.640), (-0.480, 1.300, 0.640)], 0.0095, "Rubber", 16, 6)


# ---------------------------------------------------------------- load bay
def turn(p, piv, deg, axis=-1):
    """Turn (y, z) about a pivot; axis -1 lifts the tail end."""
    a = math.radians(deg) * axis
    y, z = p[0] - piv[0], p[1] - piv[1]
    return piv[0] + y * math.cos(a) - z * math.sin(a), piv[1] + y * math.sin(a) + z * math.cos(a)


def swing(a0, a1):
    """Degrees about +x between two directions in the (y, z) plane."""
    d = math.degrees(math.atan2(a1[1], a1[0]) - math.atan2(a0[1], a0[0]))
    return (d + 180) % 360 - 180


def link(name, sx, fixed, moving_, lo_len, hi_len):
    """Gas strut: a rod turning on the body and a barrel turning on the hatch, each pointing at the other at both ends of the travel."""
    piv = GATE_PIVOT[1:]
    P, Q = np.array(fixed[1:]), np.array(moving_[1:])
    Q1 = np.array(turn(Q, piv, GATE_OPEN))
    d0, d1 = Q - P, Q1 - P
    a, b = Vector((sx * fixed[0], *fixed[1:])), Vector((sx * moving_[0], *moving_[1:]))
    u = (b - a).normalized()
    low = join(name + "Low" + ("_L" if sx < 0 else "_R"), [cord("s", [a, a + u * lo_len], 0.0042, "Chrome", 2, 6), spin("s", [(0, -0.008), (0.009, -0.008), (0.009, 0.008), (0, 0.008)], T(a) @ R(90, "Y"), "PlasticBlack", 8)])
    mv(low, a, (1, 0, 0), open_deg=swing(d0, d1))
    low = join(low.name, [low, spin("s", [(0.0045, 0), (0.0045, 0.075)], T(a) @ R(90 * sx, "Y"), "Steel", 6)])  # stud into the pillar
    mv(low, a, (1, 0, 0), open_deg=swing(d0, d1))
    hi = join(name + ("_L" if sx < 0 else "_R"), [cord("s", [b, b - u * hi_len], 0.0095, "PlasticBlack", 2, 8), spin("s", [(0, -0.008), (0.010, -0.008), (0.010, 0.008), (0, 0.008)], T(b) @ R(90, "Y"), "PlasticBlack", 8)])
    e = np.array(turn(tuple(P), piv, GATE_OPEN, 1)) - Q  # the body end as the open hatch sees it
    mv(hi, b, (1, 0, 0), "Tailgate", open_deg=swing(P - Q, e))


def load(s):
    # floor with its lift tab, raised lip and lock striker
    obj("LoadFloor", [(-0.600, -1.775, 0.358), (0.600, -1.775, 0.358), (0.600, -1.200, 0.358), (-0.600, -1.200, 0.358)], [(0, 1, 2, 3)], "Carpet", solid=-1)
    box("LoadTab", (0.045, 0.020, 0.002), T((0, -1.690, 0.3595)), "Rubber", 0)
    box("LoadStep", (1.12, 0.010, 0.080), T((0, -1.205, 0.320)), "Carpet", 0)
    xs = np.linspace(-0.585, 0.585, 9)
    lip = [[Vector((x, y, z)) for x in xs] for y, z in ((-1.735, 0.350), (-1.745, 0.560), (-1.755, 0.582), (-1.785, 0.588), (-1.792, 0.560))]
    a = sheet("TailPanel", lip, "PlasticGrey", (0, 1, 0.5), 40)
    aim(a, (0, -1.5, 1.2))
    join("TailPanel", [a, block("TailPanel", (0.050, 0.026, 0.020), T((0, -1.768, 0.597)), "Steel", 0.003), *[box("TailPanel", (0.0016, 0.030, 0.0006), T((x, -1.768 + 0.004 * i, 0.5885)) @ R(25 * (i % 3 - 1), "Z"), "Scuffed", 0) for i, x in enumerate((-0.33, -0.29, -0.10, 0.17, 0.24, 0.38))]])
    for sx in (-1, 1):
        w = [[Vector((sx * (0.650 - 0.27 * (-1.53 - y)), y, z)) for y in np.linspace(-1.530, e, 4)] for z, e in ((0.350, -1.742), (0.640, -1.735), (0.790, -1.712), (0.880, -1.664), (0.945, -1.622))]
        sheet("LoadSide", w, "PlasticGrey", (-sx, 0, 0), 40)
    # gutter and rubber seal round the opening
    half = np.vstack([s["gate_lamp"], s["gate_side"][1:], s["gate_corner"][1:], s["gate_top"][1:]])
    p = np.vstack([half, (half * (-1, 1, 1))[::-1][1:]])
    n = gradient(body, p)
    c = np.column_stack([np.zeros(len(p)), np.interp(p[:, 2], (0.6, 1.0, 1.33), (-1.75, -1.62, -1.45)), np.clip(p[:, 2], 0.75, 1.15)])
    d = c - p
    d -= n * (d * n).sum(1)[:, None]
    d /= np.linalg.norm(d, axis=1)[:, None]
    a, b = p - n * 0.034 - d * 0.012, p - n * 0.050 + d * 0.024
    vec = lambda q: [Vector(i) for i in q]  # noqa: E731
    g = sheet("TailgateGutter", [vec(a), vec(b)], "PaintDark", (0, -1, 0.4), 50, both=True)
    seal = sheet("TailgateSeal", [vec(b), vec(b + n * 0.010), vec(b + n * 0.010 + d * 0.010), vec(b + d * 0.013 - n * 0.006)], "Rubber", (0, -1, 0.4), 70, both=True)
    del g, seal
    # moulded trim inside the hatch: pull cup, latch, screw caps
    v0, v1 = gate_v(0.628), gate_v(0.892)
    o = on_gate(ring([(-0.560, v0), (0.560, v0), (0.578, v1), (-0.578, v1)], 0.030, 0.14, 3))
    q = panel("Tailgate.Trim", GATE, o, "PlasticGrey", grid=(0.2, 0.12), deep=-0.010, lift=-0.042, gap=0, hem=0.004, rim=True)
    q = [turn_over(q)]
    y0 = on_gate([(0.0, gate_v(0.70))])[0]
    f = T(Vector(y0) + Vector((0, 0.044, 0))) @ R(180, "Z") @ R(90, "X")
    q.append(block("Tailgate.Trim", (0.130, 0.040, 0.008), f @ T((0.30, 0, 0.002)), "PlasticBlack", 0.004))
    q.append(block("Tailgate.Trim", (0.108, 0.024, 0.003), f @ T((0.30, 0, 0.0065)), "Void", 0.002))
    q.append(block("Tailgate.Trim", (0.070, 0.036, 0.018), f @ T((0, -0.066, 0.004)), "Steel", 0.003))
    q += [spin("Tailgate.Trim", [(0.009, 0), (0.008, 0.003), (0, 0.004)], f @ T((x, 0.120, 0.004)), "PlasticBlack", 10) for x in (-0.40, 0, 0.40)]
    q = join("Tailgate.Trim", q)
    mv(q, GATE_PIVOT, (-1, 0, 0))
    for sx in (-1, 1):
        link("TailgateStay", sx, (0.520, -1.600, 0.985), (0.520, -1.455, 1.215), 0.165, 0.235)
    # parcel shelf: hinges at its front edge and is lifted by two cords from the hatch
    piv, k = (-1.402, 0.897), 45.0
    sh = [sheet("ParcelShelf", [[Vector((x * w, y, z)) for x in (-1, -0.5, 0, 0.5, 1)] for y, w, z in ys], "Carpet", (0, 0, up), 30) for ys, up in ((((-1.402, 0.592, 0.902), (-1.53, 0.590, 0.902), (-1.655, 0.572, 0.902)), 1), (((-1.402, 0.592, 0.892), (-1.655, 0.572, 0.892)), -1))]
    sh.append(sheet("ParcelShelf", [[Vector((x, y, z)) for x, y in ((-0.592, -1.402), (-0.572, -1.655), (0.572, -1.655), (0.592, -1.402), (-0.592, -1.402))] for z in (0.892, 0.902)], "PlasticBlack", (0, -1, 0), 20, both=True))
    A, B = (-1.475, 1.175), (-1.632, 0.905)
    sh += [spin("ParcelShelf", [(0.008, 0), (0.007, 0.006), (0, 0.007)], T((sx * 0.485, B[0], 0.902)), "PlasticBlack", 8) for sx in (-1, 1)]
    mv(join("ParcelShelf", sh), (0, *piv), (-1, 0, 0), open_deg=k)
    A1, B1 = turn(A, GATE_PIVOT[1:], GATE_OPEN), turn(B, piv, k)
    seen = np.array(turn(B1, GATE_PIVOT[1:], GATE_OPEN, 1)) - np.array(A)
    print("shelf cord length shut %.3f open %.3f" % (math.dist(A, B), math.dist(A1, B1)))
    for sx in (-1, 1):
        o = cord("ShelfCord_" + ("L" if sx < 0 else "R"), [(sx * 0.485, *A), (sx * 0.485, *B)], 0.0018, "Rubber", 4, 4)
        mv(o, (sx * 0.485, *A), (1, 0, 0), "Tailgate", open_deg=swing(np.array(B) - np.array(A), seen))
    # winter things: jug of blue wash, jumper leads, snow brush with its scraper
    f = T((0.440, -1.655, 0.455)) @ R(8, "Z")
    join("Jug", [block("j", (0.095, 0.140, 0.180), f, "GlassLens", 0.022, 0.92), block("j", (0.089, 0.132, 0.100), f @ T((0, 0, -0.034)), "PaperBlue", 0.018), spin("j", [(0.018, 0), (0.018, 0.022), (0, 0.023)], f @ T((0, 0.030, 0.090)), "LampRed", 10, 35)])
    c = []
    for i, m in enumerate(("LampRed", "PlasticBlack", "LampRed")):
        t = [Vector((-0.30 + (0.095 + 0.008 * i) * math.cos(a), -1.52 + (0.075 + 0.006 * i) * math.sin(a), 0.366 + 0.010 * i + 0.004 * math.sin(2 * a + i))) for a in (2 * math.pi * j / 14 for j in range(15))]
        c.append(cord("JumpLeads", t, 0.0052, m, 15, 4))
    c += [block("JumpLeads", (0.020, 0.085, 0.022), T((-0.30 + x, -1.44, 0.378)) @ R(r, "Z"), m, 0.005) for x, r, m in ((0.02, 30, "LampRed"), (0.06, 50, "PlasticBlack"))]
    join("JumpLeads", c)
    g = T((0.06, -1.60, 0.372)) @ R(96, "Z")
    b = [cord("SnowBrush", [g @ Vector((0, -0.26, 0)), g @ Vector((0, 0.24, 0))], 0.0095, "LampRed", 2, 7), box("SnowBrush", (0.022, 0.170, 0.012), g @ T((0, 0.150, 0.004)), "LampRed", 0.003, 1), box("SnowBrush", (0.050, 0.150, 0.010), g @ T((0.034, 0.150, 0.004)), "Void", 0), box("SnowBrush", (0.090, 0.050, 0.004), g @ T((0, -0.280, 0)), "GlassLensOld", 0.001, 1)]
    join("SnowBrush", b)


def build(s):
    shell()
    engine()
    around_engine()
    load(s)
