"""Engine bay: a plain carburettor V8 and everything bolted round it."""
import math

from pickup_kit import *  # noqa: F403
from pickup_shape import *  # noqa: F403

FWD = V((0, 1, 0))


def pulley(p, r, w=0.028, mat="Steel"):
    f = look(p, FWD)
    return lathe([(r, -w / 2), (r * 0.88, 0), (r, w / 2), (r * 0.80, w / 2), (r * 0.72, 0.002), (r * 0.30, 0.004), (r * 0.26, w * 0.6), (0, w * 0.6)], f, mat, 16, 40)


def belt(centres, y, w=0.011):
    """Belt round pulleys given as (x, z, radius), in order, all turned the same way."""
    pts = []
    n = len(centres)
    for i, (x, z, r) in enumerate(centres):
        a, b = centres[i - 1], centres[(i + 1) % n]

        def tangent(p, q):
            d = V((q[0] - p[0], q[1] - p[1]))
            base = math.atan2(d.y, d.x) - math.pi / 2
            return base - math.asin(max(-1, min(1, (q[2] - p[2]) / d.length)))

        a0, a1 = tangent(a, (x, z, r)), tangent((x, z, r), b)
        while a1 < a0:
            a1 += 2 * math.pi
        for k in range(5):
            t = a0 + (a1 - a0) * k / 4
            pts.append(V((x + math.cos(t) * r, y, z + math.sin(t) * r)))
    rows = []
    c = sum(pts, V((0, 0, 0))) / len(pts)
    for p in pts + pts[:1]:
        d = (p - c).normalized()
        rows.append([p + V((0, -w / 2, 0)) - d * 0.004, p + V((0, -w / 2, 0)) + d * 0.004, p + V((0, w / 2, 0)) + d * 0.004, p + V((0, w / 2, 0)) - d * 0.004])
    rows = [r + r[:1] for r in rows]
    o = loft(rows, "Rubber", closed=False, angle=40)
    return facing(o, lambda q: (q - V((c.x, y, c.z))) + V((0, (q.y - y) * 200, 0)))


def engine():
    y0, y1 = 1.13, 1.70
    o = []
    # Block, sump, heads, covers
    prof = [(-0.17, 0.60), (-0.19, 0.70), (-0.27, 0.82), (-0.19, 0.90), (0.19, 0.90), (0.27, 0.82), (0.19, 0.70), (0.17, 0.60)]
    o.append(loft([[(x, y, z) for x, z in prof] for y in (y0, y1)], "EngineMetal", angle=35))
    o.append(loft([[(a, y, b) for a, b in ((-w, 0.60), (w, 0.60), (w * 0.9, z), (-w * 0.9, z))] for y, w, z in ((y0, 0.16, 0.455), (1.42, 0.16, 0.455), (1.48, 0.15, 0.53), (y1, 0.15, 0.53))], "Underbody", angle=35))
    cover = []
    for s in (-1, 1):
        f = T((s * 0.225, 1.415, 0.905)) @ R(s * 40, "Y")
        o.append(box((0.15, 0.54, 0.10), f @ T((0, 0, -0.045)), "EngineMetal", 0.006))
        rows = [[V((a, b, z)) for a, b in rrect(0.128 * k, 0.500 * k3, 0.024, 2)] for z, k, k3 in ((0.004, 1.06, 1.02), (0.010, 1.06, 1.02), (0.012, 1, 1), (0.052, 0.95, 0.985), (0.064, 0.80, 0.95))]
        cover.append(loft(rows, "PlasticBlack", frame=f, angle=40))
        for i in range(4):
            y = -0.18 + i * 0.12
            cover.append(box((0.090, 0.008, 0.007), f @ T((0, y, 0.066)), "PlasticBlack", 0.002, "-z"))
            cover.append(bolt(f @ V((-s * 0.064, y + 0.03, 0.012)), f.to_3x3() @ V((0, 0, 1)), 0.007, 0.006))
            # Plug and lead
            p = V((s * 0.300, 1.225 + i * 0.128, 0.800))
            top = V((s * (0.03 + 0.01 * i), 1.150 - 0.006 * i, 1.020))
            o.append(tube([p, p + V((s * 0.045, 0, 0.022)), V((s * 0.335, p.y - 0.03, 0.905)), V((s * 0.235, 1.150 + 0.02 * i, 0.985 + 0.006 * i)), top], [0.0065, 0.0065, 0.004, 0.004, 0.004], "PlugLead", 3, 8))
        # Exhaust manifold: four stubs into a log
        for i in range(4):
            y = 1.20 + i * 0.140
            o.append(tube([(s * 0.265, y, 0.800), (s * 0.325, y - 0.01, 0.775), (s * 0.345, y - 0.04, 0.735)], [0.024, 0.023, 0.022], "Exhaust", 6, 0, caps=False))
        o.append(tube([(s * 0.345, 1.62, 0.735), (s * 0.350, 1.30, 0.725), (s * 0.340, 1.16, 0.690), (s * 0.333, 1.14, 0.60)], [0.025, 0.029, 0.029, 0.027], "Exhaust", 8, 8))
    # Left pipe crosses under to the right
    o.append(tube([(-0.333, 1.14, 0.61), (-0.32, 1.02, 0.47), (-0.10, 0.86, 0.385), (0.20, 0.80, 0.370), (0.33, 0.74, 0.367)], 0.025, "Exhaust", 8, 12, caps=False))
    # Inlet manifold, carburettor, distributor
    o.append(loft([[V((a, 1.415 + b, z)) for a, b in rrect(w, l, 0.02, 1)] for z, w, l in ((0.890, 0.30, 0.50), (0.930, 0.24, 0.44), (0.945, 0.13, 0.16), (0.965, 0.125, 0.15))], "EngineMetal", angle=40))
    o.append(loft([[V((a, 1.415 + b, z)) for a, b in rrect(w, l, 0.015, 1)] for z, w, l in ((0.965, 0.11, 0.14), (1.010, 0.115, 0.145), (1.028, 0.10, 0.10))], "Steel", angle=40))
    o.append(box((0.030, 0.050, 0.030), T((-0.075, 1.44, 0.985)), "Steel", 0.004))
    dist = T((0.0, 1.135, 0.90))
    o.append(lathe([(0.030, 0), (0.030, 0.045), (0.050, 0.055), (0.052, 0.085), (0.044, 0.105), (0.016, 0.108), (0.013, 0.128), (0, 0.128)], dist, ["Steel"] * 2 + ["PlasticBlack"] * 5, 14))
    emit("Engine", o, cover)
    # Round air cleaner with snorkel, wing nut and sticker
    c = T((0.0, 1.415, 1.030))
    a = [lathe([(0.150, 0), (0.178, 0.006), (0.182, 0.030), (0.186, 0.034), (0.186, 0.062), (0.180, 0.070), (0.150, 0.076), (0.060, 0.070), (0, 0.070)], c, "PlasticBlack", 26, 40)]
    a.append(lathe([(0, 0.004), (0.150, 0.0)], c, "PlasticBlack", 16))
    a[-1] = facing(a[-1], lambda p: V((0, 0, -1)))
    a.append(lathe([(0.014, 0.070), (0.014, 0.074), (0.006, 0.076), (0.005, 0.088), (0, 0.088)], c, "Chrome", 10))
    a.append(box((0.036, 0.004, 0.014), c @ T((0, 0, 0.083)) @ R(30, "Z"), "Chrome", 0.0015))
    a.append(loft([[V((-0.05 - 0.02 * i, 0.16 + 0.062 * i, 0.034)) + V((p, 0, q)) for p, q in rrect(0.085 - 0.004 * i, 0.050, 0.018, 2)] for i in range(4)], "PlasticBlack", frame=c, angle=50))
    s = c @ T((0.085, 0.0, 0.0755)) @ R(-90, "Z") @ R(0.0, "X")
    a.append(box((0.088, 0.034, 0.002), s, "Sticker", 0))
    a.append(text("5.4 LITRE V8", 0.0125, s @ T((0, 0.006, 0.0014)), "LampRed"))
    a.append(text("UNLEADED FUEL ONLY", 0.0068, s @ T((0, -0.009, 0.0014)), "Void"))
    emit("AirCleaner", a)
    # Front dress: pulleys, belts, pumps, alternator, fan
    d = []
    y = 1.765
    crank, water, alt, steer = (0.0, 0.625, 0.086), (0.0, 0.800, 0.070), (0.275, 0.925, 0.034), (-0.265, 0.760, 0.062)
    d += [pulley((p[0], y, p[1]), p[2]) for p in (crank, water, alt, steer)]
    d.append(belt([crank, alt, water], y - 0.006))
    d.append(belt([crank, water, steer], y + 0.008))
    d.append(box((0.20, 0.06, 0.24), T((0, 1.725, 0.72)), "EngineMetal", 0.02))
    af = look((0.275, 1.690, 0.925), FWD)
    d.append(lathe([(0.030, -0.075), (0.058, -0.065), (0.068, -0.045), (0.068, 0.030), (0.058, 0.048), (0.030, 0.055)], af, "EngineMetal", 16, 40))
    for i in range(8):
        t = math.pi * i / 4
        d.append(box((0.010, 0.020, 0.003), af @ T((math.cos(t) * 0.044, math.sin(t) * 0.044, 0.053)) @ R(math.degrees(t) + 90, "Z"), "Void", 0, "-z"))
    d.append(box((0.030, 0.020, 0.13), T((0.250, 1.715, 0.835)) @ R(12, "Y"), "Steel", 0.004))
    d.append(lathe([(0.050, -0.09), (0.056, -0.07), (0.056, 0.0), (0.03, 0.02)], look((-0.265, 1.720, 0.760), FWD), "PlasticBlack", 14))
    d.append(lathe([(0.030, 0), (0.030, 0.045), (0.024, 0.050), (0.024, 0.062), (0, 0.064)], T((-0.265, 1.665, 0.805)), "PlasticBlack", 12))
    emit("EngineFront", d)
    fan = [lathe([(0.060, -0.02), (0.060, 0.02), (0.035, 0.035), (0, 0.037)], look((0, 1.865, 0.800), FWD), "Steel", 14)]
    fan.append(tube([(0, 1.78, 0.800), (0, 1.85, 0.800)], 0.022, "Steel", 8))
    for i in range(6):
        t = math.pi * i / 3
        u, w = V((math.cos(t), 0, math.sin(t))), V((-math.sin(t), 0, math.cos(t)))
        blade = [[V((0, 1.865, 0.800)) + u * r + w * a * k + V((0, a * 0.35, 0)) for a in (-0.040, 0.040)] for r, k in ((0.05, 0.7), (0.13, 1.1), (0.200, 1.25))]
        fan += [sheet(blade, "PlasticBlack", FWD), sheet(blade, "PlasticBlack", -FWD)]
    emit("Fan", fan, pivot=(0, 1.865, 0.800), axis="y")


def bay():
    o = []
    # Inner wings
    for s in (-1, 1):
        prof = [(0.830, 1.146), (0.842, 0.90), (0.815, 0.872), (0.560, 0.862), (0.528, 0.840), (0.518, 0.600)]
        rows = [[(s * (x - (taper(y) if x > 0.7 else 0)), y, z - (drop(y) if z > 1 else 0)) for x, z in prof] for y in (0.985, 1.3, 1.6, 1.9, 2.145)]
        o.append(sheet(rows, "Paint", lambda p, s=s: V((-s, 0, 1)), 40))
        # Under the wing top the skin's back would be see-through
        o.append(sheet([[(s * (0.895 - taper(y)), y, 1.120 - drop(y)) for y in (1.13, 1.6, 2.0, 2.24)], [(s * (0.822 - taper(y)), y, 1.150 - drop(y)) for y in (1.13, 1.6, 2.0, 2.24)]], "Paint", (0, 0, -1)))
    # Radiator support, with the opening
    sup = panel(lambda x, z: V((x, 2.145, z)), [(-0.84, 0.60), (0.84, 0.60), (0.84, 1.010), (-0.84, 1.010)], "Paint", holes=[[(-0.36, 0.64), (0.36, 0.64), (0.36, 0.995), (-0.36, 0.995)]], want=(0, -1, 0), hem=(0.003, 0.02))
    o.append(sup)
    o.append(sheet([[(x, 2.166, z) for x in (-0.84, -0.44)] for z in (0.60, 1.01)], "Void", (0, 1, 0)))
    o.append(sheet([[(x, 2.166, z) for x in (0.44, 0.84)] for z in (0.60, 1.01)], "Void", (0, 1, 0)))
    o.append(box((1.60, 0.045, 0.022), T((0, 2.150, 1.022)), "Paint", 0.004))
    o.append(box((0.10, 0.05, 0.012), T((0, 2.185, 1.028)), "Steel", 0.003))
    # Radiator and shroud
    core = box((0.60, 0.040, 0.385), T((0, 2.105, 0.835)), "RadiatorCore", 0)
    o.append(core)
    for i in range(24):  # fin lines on the front, seen through the grille
        o.append(box((0.60, 0.003, 0.003), T((0, 2.126, 0.655 + i * 0.0156)), "Steel", 0, "-y-x+x-z+z"))
    for s in (-1, 1):
        o.append(box((0.055, 0.055, 0.400), T((s * 0.327, 2.105, 0.835)), "PlasticBlack", 0.010))
    o.append(lathe([(0.026, 0), (0.026, 0.012), (0.022, 0.016), (0, 0.017)], T((0.327, 2.105, 1.034)), "Steel", 14))
    o.append(box((0.060, 0.012, 0.006), T((0.327, 2.105, 1.046)), "Steel", 0.002))
    circ = [V((0.225 * math.cos(a), 0, 0.225 * math.sin(a))) for a in (2 * math.pi * i / 28 for i in range(28))]
    sq = [V((max(-0.30, min(0.30, p.x * 1.9)), 0, max(-0.185, min(0.185, p.z * 1.9)))) for p in circ]
    at = lambda l, y, z: [p + V((0, y, z)) for p in l]  # noqa: E731
    o.append(sheet([at(l, y, z) + at(l, y, z)[:1] for l, y, z in ((circ, 1.850, 0.800), (circ, 1.930, 0.800), (sq, 2.000, 0.835), (sq, 2.085, 0.835))], "PlasticBlack", lambda p: V((p.x, -0.2, p.z - 0.82)), 45))
    o.append(sheet([at(l, y, z) + at(l, y, z)[:1] for l, y, z in ((circ, 1.850, 0.800), (circ, 1.930, 0.800), (sq, 2.000, 0.835))], "PlasticBlack", lambda p: V((-p.x, -0.2, 0.82 - p.z)), 45))
    emit("EngineBay", o)
    # Hoses
    h = [tube([(0.05, 1.660, 0.955), (0.10, 1.74, 0.985), (0.20, 1.92, 0.985), (0.27, 2.04, 0.970), (0.315, 2.08, 0.965)], 0.0215, "Rubber", 9, 12)]
    h.append(tube([(-0.08, 1.74, 0.70), (-0.20, 1.86, 0.62), (-0.30, 2.02, 0.66), (-0.325, 2.08, 0.68)], 0.021, "Rubber", 8, 10))
    for d in (0, 0.05):
        h.append(tube([(0.42 + d, 0.99, 0.955 - d), (0.42 + d, 1.06, 0.960 - d), (0.36 + d * 0.5, 1.25, 0.985 - d * 0.6), (0.17, 1.52 + d, 1.000 - d * 0.6), (0.08 - d, 1.60, 0.955)], 0.0105, "Rubber", 7, 14))
    h.append(tube([(-0.345, 1.10, 0.985), (-0.25, 1.16, 1.010), (-0.09, 1.30, 0.995), (-0.05, 1.36, 0.975)], 0.007, "Rubber", 6, 10))
    for p, d in (((0.06, 1.672, 0.962), (0.4, 1, 0.3)), ((0.305, 2.072, 0.966), (1, 0.8, 0)), ((0.42, 1.012, 0.956), FWD), ((0.47, 1.012, 0.906), FWD)):
        r = 0.0235 if p[1] > 1.5 else 0.0125
        h.append(lathe([(r, -0.005), (r + 0.001, 0), (r, 0.005)], look(p, d), "Steel", 10))
    # Loom along the left wing, across the firewall
    h.append(tube([(-0.30, 0.995, 1.050), (-0.56, 1.02, 1.040), (-0.76, 1.12, 0.985), (-0.79, 1.40, 0.900), (-0.78, 1.80, 0.888), (-0.70, 2.12, 0.93)], 0.010, "Loom", 5, 11))
    h.append(tube([(-0.30, 0.995, 1.050), (0.05, 1.00, 1.058), (0.40, 1.00, 1.052), (0.58, 1.00, 1.020)], 0.009, "Loom", 6, 8))
    h.append(tube([(0.76, 1.86, 1.030), (0.62, 1.78, 0.975), (0.42, 1.72, 0.95), (0.31, 1.68, 0.95)], 0.0065, "LampRed", 6, 9))
    h.append(tube([(0.60, 1.86, 1.030), (0.50, 1.76, 0.94), (0.36, 1.66, 0.84)], 0.0065, "Loom", 6, 8))
    # Dipsticks with loop handles
    for x, y, m in ((-0.33, 1.52, "LampAmber"), (0.31, 1.09, "LampRed")):
        h.append(tube([(x * 0.8, y, 0.70), (x, y, 0.85), (x * 1.03, y + 0.02, 1.000)], 0.0045, "Steel", 5, 5))
        h.append(tube([V((x * 1.03, y + 0.02, 1.0)) + V((0.012 * math.sin(a), 0, 0.012 - 0.012 * math.cos(a))) for a in (2 * math.pi * i / 8 for i in range(9))], 0.0025, m, 4, smooth=False))
    emit("Hoses", h)
    # Battery and tray, right front
    b = [box((0.250, 0.185, 0.175), T((0.680, 1.900, 0.965)), "PlasticBlack", 0.006), box((0.252, 0.187, 0.028), T((0.680, 1.900, 1.040)), "Battery", 0.005)]
    for x, m in ((0.760, "LampRed"), (0.600, "Loom")):
        b.append(lathe([(0.0095, 0), (0.0085, 0.016), (0, 0.017)], T((x, 1.860, 1.053)), "Steel", 8))
        b.append(box((0.030, 0.034, 0.012), T((x, 1.862, 1.062)), m, 0.003))
    for i in range(6):
        b.append(lathe([(0.011, 0), (0.010, 0.005), (0, 0.005)], T((0.585 + i * 0.038, 1.925, 1.053)), "PlasticBlack", 8))
    b.append(box((0.270, 0.205, 0.010), T((0.680, 1.900, 0.876)), "Rust", 0.002))
    b.append(box((0.016, 0.205, 0.006), T((0.680, 1.900, 1.057)), "Steel", 0.001))
    s = T((0.680, 1.8060, 0.965)) @ R(90, "X")
    b.append(box((0.150, 0.070, 0.001), s, "Sticker", 0, "-z"))
    b.append(text("12V 650 CCA", 0.021, s @ T((0, 0.010, 0.001)), "LampRed"))
    b.append(text("DANGER - ACID", 0.012, s @ T((0, -0.018, 0.001)), "Void"))
    emit("Battery", b)
    # Washer and overflow bottles
    w = []
    for x, y, sx, sy, zt in ((-0.690, 1.960, 0.17, 0.13, 1.000), (-0.700, 1.780, 0.12, 0.11, 0.980)):
        loops = [[V((x + a, y + c, z)) for a, c in rrect(sx * k, sy * k, 0.030, 2)] for z, k in ((0.872, 0.94), (0.880, 1), (zt - 0.02, 1), (zt, 0.80), (zt + 0.012, 0.30))]
        w.append(loft(loops, lambda a, i: "WasherFluid" if a < 2 and x > -0.695 else "BottleWhite", angle=45))  # noqa: B023
        w.append(lathe([(0.026, 0.010), (0.026, 0.026), (0.022, 0.030), (0, 0.030)], T((x, y, zt)), "LampBlue" if y > 1.9 else "PlasticBlack", 12))
    w.append(tube([(-0.655, 1.96, 1.01), (-0.60, 1.80, 0.99), (-0.55, 1.50, 1.01), (-0.42, 1.18, 1.060)], 0.0035, "Rubber", 4, 9))
    emit("Bottles", w)
    # Firewall furniture: booster, cylinders, wiper motor, heater case, hinges
    g = []
    f = look((-0.420, 0.986, 0.925), FWD)
    g.append(lathe([(0.125, 0.0), (0.128, 0.050), (0.132, 0.055), (0.132, 0.063), (0.120, 0.075), (0.070, 0.105), (0.030, 0.112)], f, "Zinc", 20, 40))
    g.append(box((0.055, 0.150, 0.050), T((-0.420, 1.175, 0.920)), "Steel", 0.010))
    g.append(box((0.070, 0.130, 0.038), T((-0.420, 1.180, 0.965)), "BottleWhite", 0.008))
    g.append(box((0.074, 0.134, 0.010), T((-0.420, 1.180, 0.988)), "PlasticBlack", 0.004))
    g.append(lathe([(0.022, 0), (0.022, 0.09), (0.015, 0.10), (0, 0.10)], look((-0.600, 0.986, 0.905), FWD), "Steel", 10))
    g.append(lathe([(0.022, 0), (0.024, 0.035), (0.018, 0.040), (0, 0.040)], T((-0.600, 1.050, 0.925)), "PlasticBlack", 10))
    for d in (0, 0.03):
        g.append(tube([(-0.385, 1.15 + d * 2, 0.900), (-0.36, 1.15 + d * 2, 0.86), (-0.38, 1.10 + d, 0.70), (-0.36, 1.05, 0.55)], 0.0035, "Steel", 4, 8))
    g.append(box((0.38, 0.115, 0.205), T((0.330, 1.040, 0.925)), "PlasticBlack", 0.012))
    g.append(lathe([(0.060, 0), (0.060, 0.045), (0.045, 0.060), (0, 0.060)], look((0.420, 1.095, 0.930), FWD), "Steel", 16))
    g.append(box((0.14, 0.065, 0.075), T((-0.160, 1.015, 1.035)), "Steel", 0.010))
    g.append(box((0.10, 0.030, 0.065), T((-0.690, 1.005, 1.010)), "PlasticBlack", 0.004))
    for s in (-1, 1):
        g.append(box((0.012, 0.16, 0.040), T((s * 0.780, 1.170, 1.100)) @ R(-8, "X"), "PaintDark", 0.003))
        g.append(box((0.030, 0.060, 0.050), T((s * 0.795, 1.120, 1.080)), "PaintDark", 0.004))
        g.append(lathe([(0.055, 0), (0.060, 0.015), (0.030, 0.030), (0, 0.032)], look((s * 0.50, 2.185, 0.72), FWD), "PlasticBlack", 12))
    q = T((-0.45, 2.128, 1.0341)) @ R(180, "Z")
    g.append(box((0.150, 0.034, 0.001), q, "Sticker", 0, "-z"))
    g.append(text("EMISSION CONTROL", 0.0095, q @ T((0, 0.008, 0.001)), "Void"))
    # Bonnet stay, lying in its clip
    g.append(tube([(0.60, 2.140, 1.040), (0.0, 2.128, 1.041), (-0.20, 2.128, 1.041), (-0.215, 2.128, 1.050)], 0.004, "Steel", 5, smooth=False))
    emit("Firewall.Parts", g)


def engine_bay():
    engine()
    bay()
