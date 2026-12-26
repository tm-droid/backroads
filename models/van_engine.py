"""Engine bay: a cast-iron V8 pushed half under the windscreen, with the battery, bottles and hoses round it."""
import math

from pickup_engine import belt
from van_kit import *  # noqa: F403
from van_shape import *  # noqa: F403

FWD, BACK, UP = V((0, 1, 0)), V((0, -1, 0)), V((0, 0, 1))
CZ = 0.655  # crankshaft height


def pulley(p, r, w=0.028):
    return lathe([(r, -w / 2), (r * 0.88, 0), (r, w / 2), (r * 0.72, 0.002), (0, w * 0.4)], look(p, FWD), "Steel", 13, 40)


def engine():
    y0, y1 = 1.08, 1.78
    o = []
    prof = [(-0.17, 0.58), (-0.19, 0.68), (-0.26, 0.80), (-0.18, 0.88), (0.18, 0.88), (0.26, 0.80), (0.19, 0.68), (0.17, 0.58)]
    o.append(loft([[(x, y, z) for x, z in prof] for y in (y0, y1)], "EngineBlue", angle=35))
    o.append(loft([[(a, y, b) for a, b in ((-w, 0.58), (w, 0.58), (w * 0.9, z), (-w * 0.9, z))] for y, w, z in ((y0, 0.15, 0.50), (1.52, 0.15, 0.50), (1.57, 0.15, 0.43), (y1, 0.15, 0.43))], "Underbody", angle=35))
    for s in (-1, 1):
        f = T((s * 0.215, 1.44, 0.885)) @ R(s * 40, "Y")
        o.append(box((0.15, 0.58, 0.10), f @ T((0, 0, -0.045)), "EngineBlue", 0.006))
        rows = [[V((a, b, z)) for a, b in rrect(0.120 * k, 0.540 * k3, 0.024, 2)] for z, k, k3 in ((0.004, 1.06, 1.02), (0.012, 1.0, 1.0), (0.048, 0.95, 0.985), (0.060, 0.80, 0.95))]
        o.append(loft(rows, "EngineBlue", frame=f, angle=40))
        for i in range(4):
            y = 0.20 - i * 0.135
            p = V((s * 0.270, 1.44 + y, 0.790))
            o.append(tube([p, p + V((s * 0.05, 0, 0.02)), V((s * 0.305, 1.44 + y, 0.900)), V((s * 0.18, 1.30, 0.985)), V((s * 0.03, 1.20, 1.000))], 0.0040, "Loom", 3, 5, caps=False))
            o.append(tube([(s * 0.245, 1.44 + y, 0.780), (s * 0.285, 1.43 + y, 0.755), (s * 0.292, 1.40 + y, 0.720)], 0.022, "Exhaust", 5, 0, caps=False))
        o.append(tube([(s * 0.290, 1.66, 0.720), (s * 0.292, 1.30, 0.700), (s * 0.292, 1.13, 0.595)], 0.026, "Exhaust", 7, 5))
        o.append(bolt(f @ V((0, 0.12, 0.060)), f.to_3x3() @ UP, 0.010, 0.010))
    o.append(lathe([(0.020, 0), (0.020, 0.030), (0.027, 0.032), (0.027, 0.046), (0, 0.048)], T((0.215, 1.62, 0.925)) @ R(40, "Y"), "PlasticBlack", 10))
    o.append(loft([[V((a, 1.42 + b, z)) for a, b in rrect(w, l, 0.02, 1)] for z, w, l in ((0.870, 0.28, 0.54), (0.915, 0.22, 0.46), (0.930, 0.15, 0.17), (0.975, 0.14, 0.16))], "EngineMetal", angle=40))
    o.append(lathe([(0.030, 0), (0.030, 0.04), (0.052, 0.050), (0.052, 0.080), (0.016, 0.105), (0, 0.12)], T((0.0, 1.15, 0.880)), "PlasticBlack", 12))
    emit("Engine", o)
    # Oval air cleaner, its duct running forward to the grille
    c = T((0.0, 1.440, 0.985))
    a = [loft([[V((p, q, z)) for p, q in oval(0.300 * k, 0.400 * k, 5)] for z, k in ((0, 0.90), (0.008, 1.0), (0.044, 1.0), (0.047, 1.03), (0.054, 1.03), (0.060, 0.98), (0.076, 0.93), (0.080, 0.86))], "PlasticBlack", frame=c, angle=45)]
    a.append(lathe([(0.022, 0.078), (0.020, 0.090), (0.006, 0.092), (0.005, 0.100), (0, 0.100)], c, "Zinc", 8))
    for x, y in ((-0.14, 0.06), (0.14, 0.06), (-0.12, -0.13), (0.12, -0.13)):
        a.append(box((0.016, 0.022, 0.034), c @ T((x * 1.10, y * 1.05, 0.044)), "Steel", 0.002))
    duct = [V((-0.09, 1.60, 1.030)), V((-0.17, 1.74, 1.040)), V((-0.30, 1.92, 1.030)), V((-0.40, 2.08, 1.010)), V((-0.42, 2.16, 1.000))]
    a.append(tube(duct, 0.040, "Loom", 9, 9))
    q = c @ T((0, -0.06, 0.0806))
    a += [quad(0.130, 0.060, q, "Sticker"), text("5.8 V8", 0.024, q @ T((0, 0.012, 0.0006)), "LampRed"), text("USE 5W-30 OIL", 0.0125, q @ T((0, -0.017, 0.0006)), "Void")]
    emit("AirCleaner", a)
    d = []
    y = 1.850
    crank, water, alt, steer = (0.0, CZ - 0.02, 0.084), (0.0, 0.800, 0.070), (0.270, 0.905, 0.034), (-0.265, 0.755, 0.062)
    d += [pulley((p[0], y, p[1]), p[2]) for p in (crank, water, alt, steer)]
    d.append(belt([crank, alt, water], y - 0.006))
    d.append(belt([crank, water, steer], y + 0.008))
    d.append(box((0.20, 0.06, 0.24), T((0, 1.805, 0.71)), "EngineBlue", 0.02))
    d.append(lathe([(0.030, -0.075), (0.062, -0.060), (0.068, -0.040), (0.068, 0.030), (0.030, 0.055)], look((0.270, 1.775, 0.905), FWD), "EngineMetal", 14, 40))
    d.append(lathe([(0.050, -0.09), (0.056, -0.07), (0.056, 0.0), (0.03, 0.02)], look((-0.265, 1.805, 0.755), FWD), "PlasticBlack", 12))
    emit("EngineFront", d)
    p = V((0, 1.945, 0.800))
    fan = [lathe([(0.060, -0.02), (0.060, 0.02), (0.035, 0.035), (0, 0.037)], look(p, FWD), "Steel", 12), cyl(p + V((0, -0.08, 0)), p, 0.022, "Steel", 6, False)]
    for i in range(6):
        t = math.pi * i / 3
        u, w = V((math.cos(t), 0, math.sin(t))), V((-math.sin(t), 0, math.cos(t)))
        blade = [[p + u * r + w * e * k + V((0, e * 0.35, 0)) for e in (-0.040, 0.040)] for r, k in ((0.05, 0.7), (0.13, 1.1), (0.200, 1.25))]
        fan += [sheet(blade, "PlasticBlack", FWD), sheet(blade, "PlasticBlack", BACK)]
    emit("Fan", fan, pivot=p, axis="y")


def bay():
    o = []
    for s in (-1, 1):  # inner wings, and the underside of the wing tops
        rows = []
        for y in (1.445, 1.60, 1.80, 2.00, 2.19):
            e = bonnet_edge(y)
            z = top(e, y)
            rows.append([(s * x, y, h) for x, h in ((e + 0.004, z - 0.018), (e + 0.004, 0.930), (e - 0.030, 0.885), (0.560, 0.860), (0.535, 0.835), (0.530, 0.560))])
        o.append(sheet(rows, "Paint", lambda q, s=s: V((-s, 0, 1)), 40))
    sup = panel(lambda x, z: V((x, 2.190, z)), [(-0.80, 0.58), (0.80, 0.58), (0.80, 1.040), (-0.80, 1.040)], "Paint", holes=[[(-0.40, 0.62), (0.40, 0.62), (0.40, 1.005), (-0.40, 1.005)]], want=(0, -1, 0), hem=(0.003, 0.02))
    o.append(sup)
    for a, b in ((-0.86, -0.44), (0.44, 0.86)):
        o.append(flat([(a, 2.212, 0.58), (b, 2.212, 0.58), (b, 2.212, 1.04), (a, 2.212, 1.04)], "Void", FWD))
    o.append(box((1.56, 0.050, 0.022), T((0, 2.200, 1.048)), "Paint", 0.004))
    o.append(box((0.11, 0.045, 0.012), T((0, 2.232, 1.052)), "Steel", 0.003))
    o.append(box((0.70, 0.040, 0.385), T((0, 2.150, 0.815)), "RadiatorCore", 0))
    for i in range(20):  # fins, seen through the grille
        o.append(quad(0.70, 0.004, look((0, 2.1712, 0.640 + i * 0.0185), FWD), "Steel"))
    for s in (-1, 1):
        o.append(box((0.055, 0.055, 0.400), T((s * 0.377, 2.150, 0.815)), "PlasticBlack", 0.008))
    o.append(lathe([(0.026, 0), (0.026, 0.012), (0.022, 0.016), (0, 0.017)], T((0.377, 2.150, 1.013)), "Steel", 10))
    n = 16
    circ = [V((0.225 * math.cos(a), 0, 0.225 * math.sin(a))) for a in (2 * math.pi * i / n for i in range(n))]
    sq = [V((max(-0.34, min(0.34, q.x * 2.1)), 0, max(-0.185, min(0.185, q.z * 1.9)))) for q in circ]
    at = lambda l, y, z: [q + V((0, y, z)) for q in l + l[:1]]  # noqa: E731
    o.append(sheet([at(circ, 1.930, 0.800), at(circ, 2.000, 0.800), at(sq, 2.060, 0.815), at(sq, 2.130, 0.815)], "PlasticBlack", lambda q: V((q.x, -0.2, q.z - 0.81)), 45))
    o.append(sheet([at(circ, 1.930, 0.800), at(circ, 2.000, 0.800), at(sq, 2.060, 0.815)], "PlasticBlack", lambda q: V((-q.x, -0.2, 0.81 - q.z)), 45))
    emit("EngineBay", o)
    h = [tube([(0.05, 1.76, 0.935), (0.12, 1.86, 0.985), (0.25, 1.99, 0.985), (0.34, 2.09, 0.955), (0.365, 2.13, 0.945)], 0.0215, "Rubber", 8, 10)]
    h.append(tube([(-0.08, 1.82, 0.69), (-0.22, 1.93, 0.62), (-0.35, 2.07, 0.65), (-0.375, 2.13, 0.67)], 0.021, "Rubber", 7, 8))
    for d in (0, 0.05):
        h.append(tube([(0.44 + d, 1.45, 0.985 - d), (0.45 + d, 1.55, 0.990 - d), (0.36 + d * 0.5, 1.68, 0.985 - d * 0.6), (0.16, 1.76, 0.955 - d)], 0.0105, "Rubber", 6, 7))
    for p, d, r in (((0.355, 2.112, 0.950), (0.6, 1, -0.2), 0.0235), ((0.075, 1.790, 0.952), (0.5, 1, 0.6), 0.0235)):
        h.append(lathe([(r, -0.005), (r + 0.001, 0), (r, 0.005)], look(p, d), "Steel", 9))
    h.append(tube([(-0.30, 1.452, 1.080), (-0.60, 1.47, 1.070), (-0.77, 1.56, 0.985), (-0.77, 1.80, 0.900), (-0.72, 2.10, 0.93), (-0.60, 2.17, 0.98)], 0.0100, "Loom", 5, 9))
    h.append(tube([(0.68, 1.86, 1.050), (0.55, 1.80, 1.000), (0.38, 1.77, 0.95), (0.31, 1.76, 0.93)], 0.0065, "LampRed", 5, 7))
    h.append(tube([(0.54, 1.86, 1.050), (0.46, 1.80, 0.94), (0.36, 1.72, 0.82)], 0.0065, "Loom", 5, 6))
    for x, y, m in ((-0.33, 1.60, "LampAmber"), (0.33, 1.50, "LampRed")):  # dipsticks: oil, gearbox
        h.append(tube([(x * 0.8, y, 0.70), (x, y, 0.85), (x * 1.05, y + 0.02, 1.010)], 0.0045, "Steel", 5, 4))
        h.append(tube([V((x * 1.05, y + 0.02, 1.010)) + V((0.013 * math.sin(a), 0, 0.013 - 0.013 * math.cos(a))) for a in (2 * math.pi * i / 8 for i in range(9))], 0.0026, m, 3, smooth=False))
    emit("Hoses", h)
    c = V((0.620, 1.920, 0.960))
    b = [box((0.260, 0.180, 0.180), T(c), "PlasticBlack", 0.006), box((0.262, 0.182, 0.030), T(c + V((0, 0, 0.080))), "BatteryLid", 0.005)]
    for x, m in ((0.080, "LampRed"), (-0.080, "Loom")):
        b.append(lathe([(0.0095, 0), (0.0085, 0.016), (0, 0.017)], T(c + V((x, -0.045, 0.095))), "Steel", 7))
        b.append(box((0.030, 0.034, 0.012), T(c + V((x, -0.043, 0.104))), m, 0.003))
        b.append(lathe([(0.0085, 0), (0.0130, 0.004), (0.0110, 0.007), (0, 0.007)], T(c + V((x * 0.9, -0.030, 0.108))), "Corrosion", 7))
    b.append(box((0.280, 0.200, 0.010), T(c + V((0, 0, -0.094))), "Rust", 0.002))
    b.append(box((0.016, 0.200, 0.006), T(c + V((0, 0, 0.097))), "Steel", 0.001))
    q = T(c + V((0, 0.030, 0.0955)))
    b += [quad(0.120, 0.050, q @ T((-0.055, 0.015, 0)), "Sticker"), text("12V 700 CCA", 0.0150, q @ T((-0.055, 0.020, 0.0006)), "LampRed"), text("DANGER - ACID", 0.0095, q @ T((-0.055, 0.002, 0.0006)), "Void")]
    emit("Battery", b)
    w = []
    for x, y, sx, sy, zt, cap, fluid in ((-0.640, 1.990, 0.17, 0.15, 1.020, "LampBlue", True), (-0.660, 1.790, 0.13, 0.12, 1.010, "PlasticBlack", False)):
        loops = [[V((x + a, y + k2, z)) for a, k2 in rrect(sx * k, sy * k, 0.030, 2)] for z, k in ((0.872, 0.94), (0.880, 1), (0.95, 1), (zt - 0.02, 1), (zt, 0.80), (zt + 0.012, 0.30))]
        w.append(loft(loops, lambda a, i, fluid=fluid: "WasherFluid" if a < 2 and fluid else "BottleWhite", angle=45))
        w.append(lathe([(0.028, 0.010), (0.028, 0.026), (0.022, 0.030), (0, 0.030)], T((x, y, zt)), cap, 11))
    w.append(tube([(-0.60, 1.99, 1.03), (-0.55, 1.85, 1.02), (-0.50, 1.62, 1.04), (-0.32, 1.52, 1.115)], 0.0035, "Rubber", 3, 7))
    emit("Bottles", w)
    g = []
    f = look((-0.470, 1.440, 0.960), FWD)  # brake servo and cylinder
    g.append(lathe([(0.118, 0.0), (0.124, 0.050), (0.124, 0.060), (0.070, 0.100), (0.030, 0.106)], f, "Zinc", 18, 40))
    g += [box((0.055, 0.140, 0.050), T((-0.470, 1.615, 0.955)), "Steel", 0.008), box((0.070, 0.120, 0.038), T((-0.470, 1.620, 1.000)), "BottleWhite", 0.006), box((0.074, 0.124, 0.010), T((-0.470, 1.620, 1.023)), "PlasticBlack", 0.003)]
    g.append(box((0.40, 0.110, 0.215), T((0.560, 1.495, 0.990)), "PlasticBlack", 0.010))
    g.append(lathe([(0.060, 0), (0.060, 0.040), (0.045, 0.055), (0, 0.055)], look((0.640, 1.545, 0.985), FWD), "Steel", 14))
    g.append(box((0.14, 0.065, 0.075), T((-0.160, 1.475, 1.110)), "Steel", 0.008))
    # The hole the engine passes through, lipped with foam
    g.append(flat([(-0.31, 1.4415, 0.60), (0.31, 1.4415, 0.60), (0.29, 1.4415, 0.985), (-0.29, 1.4415, 0.985)], "Void", FWD))
    g.append(strip([V(p) for p in ((-0.31, 1.442, 0.62), (-0.29, 1.442, 0.985), (0.29, 1.442, 0.985), (0.31, 1.442, 0.62))], [FWD] * 4, [(-0.012, 0), (-0.010, 0.014), (0.010, 0.014), (0.012, 0)], "Rubber"))
    for s in (-1, 1):  # bonnet hinges
        g.append(box((0.012, 0.17, 0.036), T((s * 0.735, 1.640, 1.150)) @ R(-8, "X"), "Underbody", 0.003))
        g.append(box((0.030, 0.060, 0.050), T((s * 0.745, 1.560, 1.140)), "Underbody", 0.004))
    q = T((-0.32, 2.200, 1.0596)) @ R(180, "Z")
    g += [quad(0.170, 0.036, q, "Sticker"), text("EMISSION CONTROL", 0.0105, q @ T((0, 0.007, 0.0006)), "Void")]
    g.append(tube([(0.60, 2.180, 1.064), (0.05, 2.178, 1.065), (-0.12, 2.178, 1.065)], 0.004, "Steel", 4, smooth=False))
    emit("Firewall.Parts", g)


def engine_bay():
    engine()
    bay()
