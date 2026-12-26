"""Under the sedan's bonnet, and the boot: a transverse four with its ancillaries, and a lined luggage space."""
import math

import numpy as np
from mathutils import Vector

from kit import box, join, loft, obj
from sedan_kit import R, T, aim, block, bolt, cord, grid_text, hoop, moving, sheet, spin
from sedan_surf import area, body, dedupe, gradient, inset3, snap, top
from sedan_trim import thin


def shell():
    """Bulkhead, inner wings, strut towers and the panel that carries the radiator."""
    xs = (-0.70, -0.35, 0, 0.35, 0.70)
    p = [sheet("b", [[Vector((x, y, z)) for x in xs] for y, z in ((1.172, 0.884), (1.165, 0.800), (1.065, 0.785), (1.055, 0.430), (1.035, 0.130))], "PaintDark", (0, 1, 0), 40)]
    for s in (-1, 1):
        ys = np.linspace(1.045, 2.12, 7)
        rows = []
        for x, dz, z in ((0.596, None, 0.215), (0.603, None, 0.660), (0.665, 0.105, 0), (0.695, 0.060, 0)):
            rows.append([Vector((s * x, y, z if dz is None else float(top(np.array([x]), np.array([y]))[0]) - dz)) for y in ys])
        p.append(sheet("b", rows, "PaintDark", (-s, 0, 0.3), 40))
        c = Vector((s * 0.545, 1.300, 0.0))
        p.append(spin("b", [(0.105, 0.600), (0.092, 0.775), (0.080, 0.790), (0.034, 0.792), (0.030, 0.784), (0, 0.784)], T(c), "PaintDark", 18, 40))
        p.append(spin("b", [(0.030, 0.790), (0.026, 0.803), (0, 0.804)], T(c), "Rubber", 12))
        p += [bolt("b", T(c + Vector((0.056 * math.cos(a), 0.056 * math.sin(a), 0.790))), 0.008, 0.010) for a in (0.5, 2.6, 4.7)]
    p.append(box("b", (1.26, 0.055, 0.035), T((0, 2.078, 0.700)), "PaintDark", 0.004, 1))
    p.append(block("b", (0.070, 0.050, 0.030), T((0, 2.075, 0.728)), "Steel", 0.004))  # catch
    p.append(box("b", (1.20, 0.050, 0.060), T((0, 2.080, 0.300)), "PaintDark", 0))
    join("EngineBay", p)
    # back of the grille and lamps
    q = [(x, 2.236 - 0.085 * (x / 0.78) ** 2 - 0.105) for x in (-0.68, -0.5, -0.3, 0, 0.3, 0.5, 0.68)]
    sheet("FrontPanel", [[Vector((x, y - dy, z)) for x, y in q] for z, dy in ((0.722, 0.0), (0.700, 0.004), (0.330, 0.020))], "PaintDark", (0, -1, 0), 40, both=True)
    cord("BonnetProp", [(-0.50, 2.050, 0.728), (0.20, 2.050, 0.728), (0.46, 2.052, 0.727), (0.475, 2.066, 0.722)], 0.0040, "Steel", 6, 5)
    # makers' plate and service label, our own wording
    g = T((0.30, 1.0745, 0.700)) @ R(180, "Z") @ R(90, "X")
    join("BayPlate", [box("l", (0.110, 0.060, 0.001), g, "Steel", 0), grid_text("l", "2.0  16V", 0.022, g @ T((0, 0, 0.0009)), "Void")])


def engine():
    cx, cy = 0.06, 1.600
    p = [box("e", (0.44, 0.230, 0.300), T((cx, cy - 0.01, 0.450)), "EngineMetal", 0.012, 1)]
    p.append(box("e", (0.36, 0.250, 0.090), T((cx, cy, 0.265)), "Underbody", 0.020, 1))  # sump
    p.append(box("e", (0.45, 0.250, 0.110), T((cx, cy, 0.655)), "EngineMetal", 0.008, 1))  # head
    # cam cover: rounded top, long ribs, filler cap, bolts
    prof = [(-0.118, 0.000), (-0.118, 0.030), (-0.104, 0.052), (-0.050, 0.060), (-0.034, 0.048), (0.034, 0.048), (0.050, 0.060), (0.104, 0.052), (0.118, 0.030), (0.118, 0.000)]
    p.append(loft("e", [[Vector((cx + x, cy + a * k, 0.710 + b)) for a, b in prof] for x, k in ((-0.222, 0.96), (-0.212, 1), (0.212, 1), (0.222, 0.96))], "PlasticBlack", angle=35))
    p += [box("e", (0.36, 0.0045, 0.006), T((cx, cy + s * (0.066 + 0.013 * i), 0.7705 - 0.0022 * i)), "Steel", 0) for s in (-1, 1) for i in range(3)]
    p.append(grid_text("e", "TWIN CAM 16", 0.026, T((cx + 0.02, cy, 0.7590)) @ R(180, "Z"), "Steel"))
    p.append(spin("e", [(0.024, 0), (0.024, 0.014), (0.020, 0.018), (0, 0.018)], T((cx + 0.165, cy - 0.074, 0.768)), "PlasticBlack", 12, 35))
    p += [bolt("e", T((cx + x, cy + y, 0.757)), 0.0065, 0.008) for x in (-0.205, 0.205) for y in (-0.018, 0.018)]
    # plug leads along the valley to the coil pack
    for i in range(4):
        x = cx - 0.150 + 0.090 * i
        p.append(cord("e", [(x, cy + 0.010, 0.755), (x, cy + 0.010, 0.782), (x - 0.030, cy - 0.004, 0.790), (cx - 0.235, cy - 0.010 + 0.007 * i, 0.782 - 0.006 * i), (cx - 0.262, cy - 0.020 + 0.018 * i, 0.735)], 0.0042, "LampRed", 9, 5))
    p.append(block("e", (0.050, 0.110, 0.070), T((cx - 0.262, cy + 0.008, 0.705)), "PlasticBlack", 0.006))
    # exhaust manifold under a tin heat shield, at the front
    p.append(loft("e", [[Vector((cx + x, 1.727 + a * k, 0.655 + b * k)) for a, b in ((0, 0.055), (0.050, 0.045), (0.082, 0.010), (0.088, -0.080), (0.060, -0.115), (0, -0.115))] for x, k in ((-0.185, 0.80), (-0.170, 1), (0.170, 1), (0.185, 0.80))], "Steel", angle=30))
    p += [bolt("e", T((cx + x, 1.813, 0.625)) @ R(-90, "X"), 0.007, 0.007) for x in (-0.13, 0.0, 0.13)]
    p.append(cord("e", [(0.06, 1.765, 0.560), (0.06, 1.775, 0.450), (0.06, 1.760, 0.300)], 0.030, "Exhaust", 5, 8))
    # inlet manifold behind: four runners into a plenum, throttle body
    for i in range(4):
        x = cx - 0.150 + 0.100 * i
        p.append(cord("e", [(x, cy - 0.110, 0.665), (x, cy - 0.180, 0.700), (x, cy - 0.245, 0.735)], 0.020, "EngineMetal", 5, 7))
    p.append(cord("e", [(cx - 0.215, cy - 0.262, 0.740), (cx - 0.20, cy - 0.262, 0.740), (cx + 0.19, cy - 0.262, 0.740), (cx + 0.205, cy - 0.262, 0.740)], [0.030, 0.042, 0.042, 0.030], "EngineMetal", 6, 10))
    p.append(spin("e", [(0.036, 0), (0.036, 0.050), (0.030, 0.052)], T((cx - 0.215, cy - 0.262, 0.740)) @ R(-90, "Y"), "Steel", 12))
    # gearbox, bell housing
    p.append(spin("e", [(0.150, 0), (0.158, 0.030), (0.120, 0.110), (0.095, 0.240), (0.060, 0.262), (0, 0.262)], T((cx - 0.220, cy, 0.400)) @ R(-90, "Y"), "EngineMetal", 14, 35))
    # belt drive on the passenger side
    f = T((cx + 0.232, cy, 0)) @ R(90, "Y")
    pul = ((-0.330, 0.000, 0.060), (-0.520, 0.110, 0.034), (-0.600, -0.100, 0.052))  # local x is down
    p += [spin("e", [(r, 0.004), (r - 0.006, 0.013), (r, 0.022), (r - 0.012, 0.024), (0.012, 0.016), (0, 0.016)], f @ T((x, y, 0)), "Steel", 14, 30) for x, y, r in pul]
    belt = [(-0.600, -0.153), (-0.654, -0.100), (-0.560, 0.105), (-0.520, 0.145), (-0.486, 0.115), (-0.320, 0.060), (-0.270, 0.000), (-0.330, -0.061)]
    rows = [[f @ Vector((x, y, z)) for x, y in belt + belt[:1]] for z in (0.005, 0.021)]
    p.append(sheet("e", rows, "Rubber", (1, 0, 0), 60, both=True))
    p.append(spin("e", [(0.0, -0.100), (0.055, -0.095), (0.058, -0.012), (0.040, 0)], f @ T((-0.520, 0.110, 0)), "EngineMetal", 12, 40))  # alternator
    join("Engine", p)
    # dipstick with its yellow ring
    q = [cord("Dipstick", [(cx + 0.120, 1.742, 0.45), (cx + 0.128, 1.800, 0.62), (cx + 0.130, 1.822, 0.750)], 0.0040, "Steel", 6, 5)]
    c = Vector((cx + 0.130, 1.824, 0.766))
    q.append(hoop("Dipstick", c, (1, 0, 0), (0, 0, 1), 0.015, 0.0028, "LampInd", 10, 4))
    join("Dipstick", q)


def around_engine():
    # radiator, its fans, cap and hoses
    p = [box("r", (0.660, 0.034, 0.300), T((0.02, 2.018, 0.480)), "Void", 0), box("r", (0.680, 0.046, 0.045), T((0.02, 2.018, 0.648)), "PlasticBlack", 0.008, 1), box("r", (0.680, 0.046, 0.040), T((0.02, 2.018, 0.318)), "PlasticBlack", 0.008, 1)]
    p.append(spin("r", [(0.022, 0), (0.022, 0.010), (0.028, 0.012), (0.026, 0.020), (0, 0.021)], T((0.20, 2.018, 0.668)), "Steel", 12, 35))
    for s in (-1, 1):
        f = T((0.02 + s * 0.165, 1.995, 0.480)) @ R(90, "X")
        p.append(spin("r", [(0.150, 0.0), (0.146, 0.034), (0.138, 0.034), (0.138, 0.004)], f, "PlasticBlack", 20, 35))
        v, q = [], []
        for i in range(6):
            a = math.pi / 3 * i
            b = len(v)
            for r, o, z in ((0.030, -0.25, 0.010), (0.132, -0.16, 0.008), (0.132, 0.16, 0.026), (0.030, 0.25, 0.024)):
                v.append((r * math.cos(a + o), r * math.sin(a + o), z))
            q.append((b, b + 1, b + 2, b + 3))
        p.append(obj("r", v, q, "PlasticBlack", f, solid=-1))
        p.append(spin("r", [(0.036, 0.006), (0.036, 0.034), (0, 0.036)], f, "PlasticBlack", 10, 35))
        p += [box("r", (0.290, 0.012, 0.006), f @ T((0, 0, 0.037)) @ R(k, "Z"), "PlasticBlack", 0) for k in (30, 90, 150)]
    join("Radiator", p)
    h = [cord("Hoses", [(-0.24, 1.985, 0.655), (-0.24, 1.925, 0.665), (-0.215, 1.830, 0.690), (-0.185, 1.700, 0.690)], 0.0190, "Rubber", 9, 8)]
    h.append(cord("Hoses", [(0.30, 1.985, 0.325), (0.31, 1.900, 0.330), (0.285, 1.760, 0.360)], 0.0180, "Rubber", 6, 7))
    for x in (-0.05, 0.02):  # heater hoses through the bulkhead
        h.append(cord("Hoses", [(x, 1.060, 0.640), (x, 1.140, 0.650), (x - 0.10, 1.270, 0.610), (x - 0.18, 1.480, 0.640)], 0.0105, "Rubber", 8, 6))
    h.append(cord("Hoses", [(0.52, 1.640, 0.735), (0.44, 1.76, 0.735), (0.33, 1.90, 0.715), (0.215, 2.000, 0.680)], 0.0055, "Rubber", 8, 5))
    h.append(cord("Hoses", [(-0.36, 1.115, 0.735), (-0.26, 1.180, 0.775), (-0.15, 1.270, 0.775), (-0.06, 1.330, 0.745)], 0.0065, "Rubber", 7, 5))  # vacuum line to the servo
    for y, x, z in ((1.965, -0.24, 0.657), (1.715, -0.186, 0.690)):  # hose clips
        h.append(spin("Hoses", [(0.0195, -0.005), (0.0208, -0.005), (0.0208, 0.005), (0.0195, 0.005)], T((x, y, z)) @ R(90, "X"), "Steel", 10, 30))
    join("Hoses", h)
    # battery on its tray, clamped
    g = T((-0.475, 1.880, 0.560))
    q = [block("Battery", (0.180, 0.240, 0.165), g, "PlasticBlack", 0.006), block("Battery", (0.182, 0.242, 0.030), g @ T((0, 0, 0.090)), "PlasticGrey", 0.006)]
    q.append(box("Battery", (0.110, 0.130, 0.001), g @ T((0, -0.01, 0.1055)), "PaperOrange", 0))
    q.append(grid_text("Battery", "12V 55Ah", 0.022, g @ T((0, -0.01, 0.1064)) @ R(90, "Z"), "Void"))
    for y, m in ((-0.095, "LampRed"), (0.095, "PlasticBlack")):
        q.append(block("Battery", (0.032, 0.034, 0.022), g @ T((0.055, y, 0.114)), m, 0.005))
    q.append(cord("Battery", [g @ Vector((0.060, -0.095, 0.116)), g @ Vector((0.105, -0.13, 0.110)), g @ Vector((0.140, -0.24, 0.05)), g @ Vector((0.155, -0.27, -0.06))], 0.0075, "LampRed", 8, 6))
    q.append(cord("Battery", [g @ Vector((0.060, 0.095, 0.116)), g @ Vector((0.030, 0.135, 0.105)), g @ Vector((-0.02, 0.160, 0.02))], 0.0070, "Rubber", 6, 6))
    q.append(box("Battery", (0.026, 0.262, 0.004), g @ T((-0.055, 0, 0.107)), "Steel", 0))
    q.append(box("Battery", (0.200, 0.260, 0.010), g @ T((0, 0, -0.088)), "PaintDark", 0))
    join("Battery", q)
    # air box in the other front corner, with its ribbed hose back to the throttle
    g = T((0.475, 1.905, 0.575))
    q = [block("AirBox", (0.210, 0.220, 0.120), g, "PlasticBlack", 0.012), block("AirBox", (0.224, 0.234, 0.014), g @ T((0, 0, 0.062)), "PlasticBlack", 0.004), block("AirBox", (0.196, 0.206, 0.040), g @ T((0, 0, 0.086)), "PlasticBlack", 0.014)]
    q += [box("AirBox", (0.150, 0.006, 0.005), g @ T((0, y, 0.107)), "PlasticBlack", 0) for y in (-0.06, -0.03, 0, 0.03, 0.06)]
    q += [box("AirBox", (0.012, 0.006, 0.034), g @ T((x, -0.119, 0.062)), "Steel", 0) for x in (-0.07, 0.07)]
    path = [(0.455, 1.795, 0.650), (0.440, 1.700, 0.690), (0.395, 1.520, 0.715), (0.365, 1.400, 0.742), (0.268, 1.338, 0.742)]
    n = 25
    q.append(cord("AirBox", path, [0.036 + 0.004 * (i % 2) for i in range(n)], "Rubber", n, 9))
    join("AirBox", q)
    # washer bottle, coolant bottle, brake servo with its reservoir, fuse box
    g = T((0.545, 1.655, 0.650))
    join("WasherBottle", [block("w", (0.085, 0.150, 0.150), g, "PlateWhite", 0.016, 0.92), spin("w", [(0.026, 0), (0.026, 0.016), (0.022, 0.020), (0, 0.020)], g @ T((0, 0.03, 0.075)), "LampPark", 12, 35), box("w", (0.0006, 0.060, 0.030), g @ T((-0.043, 0, 0.01)), "Void", 0)])
    g = T((0.540, 1.475, 0.660))
    join("CoolantBottle", [block("w", (0.090, 0.110, 0.110), g, "PlateWhite", 0.018, 0.9), spin("w", [(0.022, 0), (0.022, 0.018), (0, 0.020)], g @ T((0, 0, 0.055)), "PlasticBlack", 12, 35)])
    g = T((-0.400, 1.066, 0.690)) @ R(-90, "X")
    q = [spin("s", [(0.112, 0), (0.118, 0.045), (0.112, 0.060), (0.095, 0.100), (0.040, 0.112), (0.030, 0.112)], g, "Underbody", 20, 35), spin("s", [(0.022, 0.105), (0.022, 0.230), (0, 0.232)], g, "EngineMetal", 10, 35)]
    q.append(block("s", (0.050, 0.110, 0.045), T((-0.400, 1.235, 0.742)), "PlateWhite", 0.008))
    q.append(spin("s", [(0.020, 0), (0.020, 0.014), (0, 0.015)], T((-0.400, 1.225, 0.764)), "PlasticBlack", 12, 35))
    q += [cord("s", [(-0.378, 1.230 + 0.04 * i, 0.690), (-0.30, 1.240 + 0.04 * i, 0.640), (-0.20 - 0.1 * i, 1.110, 0.560)], 0.0032, "Steel", 6, 4) for i in (0, 1)]
    join("BrakeServo", q)
    g = T((-0.500, 1.610, 0.710))
    join("FuseBox", [block("f", (0.110, 0.180, 0.060), g, "PlasticBlack", 0.008), block("f", (0.116, 0.186, 0.022), g @ T((0, 0, 0.034)), "PlasticBlack", 0.005), grid_text("f", "FUSES", 0.020, g @ T((0, 0, 0.0456)) @ R(90, "Z"), "DialWhite")])
    # wiring loom along the bulkhead and the wing
    cord("Loom", [(0.50, 1.085, 0.760), (0.10, 1.082, 0.765), (-0.20, 1.082, 0.760), (-0.54, 1.160, 0.720), (-0.585, 1.400, 0.700), (-0.555, 1.520, 0.700)], 0.0105, "Rubber", 16, 6)


def halves(s):
    """The boot opening as four open runs: front edge, right side, tail, left side."""
    front, side, low = s["lid_front"], s["lid_side"], s["lid_low"]
    k = np.array([-1, 1, 1])
    return [np.vstack([(front * k), front[::-1][1:]]), side, np.vstack([low, (low * k)[::-1][1:]]), (side * k)[::-1]]


def boot(s):
    """Rain gutter and seal round the opening, carpeted tub, a few things left in it."""
    p = dedupe(snap(np.vstack([thin(q, 0.002)[:-1] for q in halves(s)])), 1e-3)
    n = gradient(body, p)
    a = p - n * 0.024
    turn = 1 if area(p[:, :2]) > 0 else -1
    flat = inset3(p, body, 0.026, turn) - p  # inwards, square to the edge, so the gutter keeps one width
    flat /= np.linalg.norm(flat, axis=1)[:, None]
    outer = a - flat * 0.012
    b = a + flat * 0.026 - n * 0.016
    lip = b + n * 0.012
    base = np.column_stack([np.clip(b[:, 0], -0.585, 0.585), np.clip(b[:, 1], -2.225, -1.600), np.full(len(b), 0.372)])
    close = lambda q: [Vector(i) for i in np.vstack([q, q[:1]])]  # noqa: E731
    sheet("BootGutter", [close(outer), close(b)], "PaintDark", (0, -0.4, 1))
    seal = sheet("BootSeal", [close(b), close(lip), close(lip + flat * 0.010), close(b + flat * 0.012 - n * 0.004)], "Rubber", (0, 0, 1), 70)
    aim(seal, (0, -2.2, 1.6))
    tub = sheet("BootLining", [close(b + flat * 0.008), close(base)], "Carpet", (0, 0, 1), 50)
    aim(tub, (0, -1.95, 0.70))
    floor_ = obj("BootFloor", [(-0.59, -2.23, 0.373), (0.59, -2.23, 0.373), (0.59, -1.595, 0.373), (-0.59, -1.595, 0.373)], [(0, 1, 2, 3)], "Carpet", solid=-1)
    join("BootLining", [tub, floor_])
    box("BootTab", (0.050, 0.022, 0.002), T((-0.12, -2.13, 0.375)), "Rubber", 0)
    block("BootCatch", (0.050, 0.030, 0.030), T((0, -2.268, 0.655)), "Steel", 0.004)
    # tool roll, folded blanket, jug of screenwash
    f = T((-0.36, -1.90, 0.408)) @ R(12, "Z")
    join("ToolRoll", [cord("t", [f @ Vector((x, 0, 0)) for x in (-0.15, -0.14, 0.14, 0.15)], [0.026, 0.036, 0.036, 0.026], "ClothSide", 6, 10), *[box("t", (0.014, 0.077, 0.077), f @ T((x, 0, 0)), "PadDark", 0.012, 1) for x in (-0.07, 0.07)]])
    f = T((0.32, -1.80, 0.400)) @ R(-6, "Z")
    join("Blanket", [block("t", (0.40, 0.28, 0.026), f @ T((0, 0, 0.026 * i - 0.012)) @ R(1.5 * i, "Z"), m, 0.012) for i, m in enumerate(("PlateGreen", "Cloth", "PlateGreen"))])
    f = T((0.48, -2.10, 0.468))
    join("Jug", [block("t", (0.100, 0.150, 0.190), f, "GlassLens", 0.022, 0.92), block("t", (0.094, 0.142, 0.110), f @ T((0, 0, -0.038)), "PlateGreen", 0.018), spin("t", [(0.018, 0), (0.018, 0.024), (0, 0.025)], f @ T((0, 0.035, 0.095)), "LampRed", 10, 35)])
    # liner on the lid itself, moving with it
    h = sheet("BootLiner", [[Vector((x, y, float(top(np.array([x]), np.array([y]))[0]) - 0.030)) for x in np.linspace(-0.56, 0.56, 5)] for y in (-1.86, -2.02, -2.20)], "Carpet", (0, 0, -1))
    moving(h, (0.0, -1.800, 0.975), "x", (-1, 0, 0), "Boot")


def build(s):
    shell()
    engine()
    around_engine()
    boot(s)
