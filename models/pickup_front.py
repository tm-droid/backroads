"""Nose, lamps, bumpers, hitch, plates, mirrors, wipers and handles."""
import math

from pickup_kit import *  # noqa: F403
from pickup_shape import *  # noqa: F403

FWD, BACK = V((0, 1, 0)), V((0, -1, 0))


def nose_y(x, z):
    return 2.336 - BOW * (x / 0.82) ** 2 - 0.05 * max(0, z - 0.90) ** 1.5


def ribbed(w, h, frame, mat, ribs=8, high=0.0026, thick=0.012, across=True):
    """Moulded lens with fine ribs and a rounded edge."""
    n = ribs * 2
    xs = [-w / 2, -w / 2 + 0.002] + [(-w / 2 + 0.004) + (w - 0.008) * i / n for i in range(n + 1)] + [w / 2 - 0.002, w / 2]
    zs = [0, thick * 0.8] + [thick + high * (i % 2) for i in range(n + 1)] + [thick * 0.8, 0]
    ys = [(-h / 2, 0.0), (-h / 2 + 0.003, 1.0), (h / 2 - 0.003, 1.0), (h / 2, 0.0)]
    rows = [[(x, y, z * k) for x, z in zip(xs, zs)] for y, k in ys]
    if not across:
        rows = [[(-q[1], q[0], q[2]) for q in r] for r in rows]
    return sheet(rows, mat, (0, 0, 1), 25).moved(frame)


def sealed_beam(x, z, mat):
    """Rectangular lamp unit: reflector bowl, bulb, fluted glass, bright ring. Returns (lit part, fixed part)."""
    f = look((x, nose_y(x, z) - 0.012, z), V((0.05 * x, 1, 0)))
    w, h = 0.160, 0.098
    loops = [[V((a, b, d)) for a, b in rrect(w * k, h * k2, r, 2)] for k, k2, r, d in ((1, 1, 0.014, -0.004), (0.90, 0.90, 0.02, -0.030), (0.62, 0.70, 0.026, -0.052), (0.26, 0.34, 0.015, -0.062))]
    bowl = loft(loops, "Reflector", caps=False, angle=60)
    bowl = facing(bowl, lambda p: V((-p.x, -p.y, 0.05)))
    back = loft([loops[-1], [V((0, 0, -0.063))] * len(loops[-1])], "Reflector", caps=False)
    back = facing(back, lambda p: V((0, 0, 1)))
    ring_ = ring(rrect(w + 0.022, h + 0.022, 0.020, 2), rrect(w - 0.004, h - 0.004, 0.013, 2), 0.006, f, "Chrome", 0.002, 0.006)
    fixed = [bowl.moved(f), back.moved(f), ring_]
    # Fluted glass, slightly domed
    n, rows = 12, []
    for j in range(4):
        y = (-0.5, -0.42, 0.42, 0.5)[j] * h
        rows.append([(x_, y, 0.004 + 0.012 * (1 - (x_ / w * 2) ** 2) ** 0.5 * (1 - (y / h * 2) ** 4) ** 0.5 + (0.0016 if i % 2 else 0)) for i, x_ in enumerate(((i / (2 * n) - 0.5) * w * 0.995 for i in range(2 * n + 1)))])
    glass = sheet(rows, mat, (0, 0, 1), 30).moved(f)
    bulb = lathe([(0.0055, -0.060), (0.0065, -0.028), (0.004, -0.020), (0, -0.019)], f, mat, 8)
    return [glass, bulb], fixed


def nose():
    # The top edge tucks up under the bonnet lip and each wing's rolled corner, so no gap shows.
    top = [(x, bonnet(x, 2.36).z - 0.003) for x in (0.78, 0.6, 0.45, 0.2, 0, -0.2, -0.45, -0.6, -0.78)]
    lip = [wing(2.331, s) for s in (0.95, 1.00, 1.035, 1.07, 1.10, 1.14, 1.20)]
    gap = ((0.009, 0), (0.009, 0), (0.008, 0.003), (0.007, 0.005), (0.004, 0.006), (0, 0.006), (0, 0.006))
    corner = [(-p.x - dx, p.z - dz) for p, (dx, dz) in zip(lip, gap)]
    out = [(-corner[0][0], 0.752), (corner[0][0], 0.752)] + corner + top + [(-x, z) for x, z in reversed(corner)]
    surf = lambda x, z: V((x, nose_y(x, z), z))  # noqa: E731
    lamps = [(s * x, 0.947) for s in (-1, 1) for x in (0.765, 0.575)]
    holes = [[(a + x, b + z) for a, b in rrect(0.176, 0.114, 0.018, 2)] for x, z in lamps]
    holes += [[(a + s * 0.670, b + 0.834) for a, b in rrect(0.364, 0.060, 0.008, 2)] for s in (-1, 1)]
    holes.append([(a, b + 0.902) for a, b in rrect(0.930, 0.206, 0.012, 2)])
    shell = panel(surf, out, "Argent", holes=holes, cols=[-0.6, -0.3, 0, 0.3, 0.6], want=(0, 1, 0), hem=(0.004, 0.030), hole_hem=(0.003, 0.028))
    # Grille: broad bars in front, dark upright fins behind
    bars = []
    prof = [(-0.016, -0.030), (-0.016, -0.004), (-0.011, 0.002), (0.011, 0.002), (0.016, -0.004), (0.016, -0.030)]
    for i in range(3):
        z = 0.853 + i * 0.049
        path = [V((x, nose_y(x, z) - 0.010, z)) for x in (-0.463, -0.23, 0, 0.23, 0.463)]
        bars.append(strip(path, [FWD] * 5, prof, "Argent"))
    for i in range(27):
        x = -0.442 + i * 0.034
        bars.append(box((0.004, 0.022, 0.206), T((x, nose_y(x, 0.9) - 0.040, 0.902)), "PlasticBlack", 0, "-z+z"))
    # Sheet-metal funnel behind, open to the radiator
    for s in (-1, 1):
        bars.append(facing(soft([(s * 0.468, 2.31, 0.795), (s * 0.468, 2.31, 1.01), (s * 0.44, 2.14, 1.01), (s * 0.44, 2.14, 0.795)], [(0, 1, 2, 3)], "Void"), lambda p, s=s: V((-s, 0, 0))))
    for z, d in ((0.797, 1), (1.008, -1)):
        bars.append(facing(soft([(-0.468, 2.31, z), (0.468, 2.31, z), (0.44, 2.14, z), (-0.44, 2.14, z)], [(0, 1, 2, 3)], "Void"), lambda p, d=d: V((0, 0, d))))
    emit("Grille", shell, bars)
    # Lamp units
    lit = {"LampHead": [], "LampHigh": []}
    fixed = []
    for x, z in lamps:
        nm = "LampHead" if abs(x) > 0.7 else "LampHigh"
        a, b = sealed_beam(x, z, nm)
        lit[nm] += a
        fixed += b
    for nm, parts in lit.items():
        emit(nm, parts)
    park = []
    for s, tag in ((-1, "L"), (1, "R")):
        f = look((s * 0.670, nose_y(0.670, 0.834) - 0.014, 0.834), V((s * 0.05, 1, 0)))
        o = -s  # look() puts local x against world x when facing forward
        emit("LampInd" + tag, ribbed(0.190, 0.054, f @ T((o * 0.084, 0, 0)), "LampInd" + tag, 9), *rear_ind(s, tag), side_repeater(s, tag))
        park.append(ribbed(0.160, 0.054, f @ T((-o * 0.094, 0, 0)), "LampPark", 7))
        fixed.append(box((0.360, 0.058, 0.004), f @ T((0, 0, -0.004)), "Void", 0))
        for q in (-0.170, 0.170):
            fixed.append(bolt(f @ V((q, 0.020, 0.012)), f.to_3x3() @ V((0, 0, 1)), 0.0035, 0.002))
    emit("LampPark", park)
    emit("LampSeats", fixed)
    # Painted valance below, half hidden by the bumper
    low = panel(lambda x, z: V((x, nose_y(x, 0.8) - 0.006 - 0.35 * max(0, 0.68 - z), z)), [(-0.880, 0.625), (0.880, 0.625), (0.880, 0.7435), (-0.880, 0.7435)], "PaintLower", cols=[-0.6, -0.3, 0, 0.3, 0.6], rows=[0.68], want=(0, 1, 0), hem=(0.004, 0.03))
    emit("Valance", low)


def side_repeater(s, tag):
    p = wing(2.235, 0.700)
    return box((0.012, 0.085, 0.030), T((s * -p.x * 1.0, p.y, p.z)), "LampInd" + tag, 0.003)


def rear_ind(s, tag):
    f = look((s * 0.853, -2.806, 0.852), BACK)
    return [ribbed(0.100, 0.084, f, "LampInd" + tag, 7, across=False)]


def tail_lamps():
    brake, tail, rev, fixed = [], [], [], []
    for s in (-1, 1):
        f = lambda z: look((s * 0.853, -2.806, z), BACK)  # noqa: E731
        brake.append(ribbed(0.100, 0.100, f(1.056), "LampBrake", 8, across=False))
        tail.append(ribbed(0.100, 0.100, f(0.951), "LampTail", 8, across=False))
        rev.append(ribbed(0.100, 0.078, f(0.766), "LampReverse", 6, across=False))
        fixed.append(ring(rrect(0.112, 0.390, 0.012, 2), rrect(0.099, 0.376, 0.006, 2), 0.010, f(0.915) @ T((0, 0, 0.001)), "PlasticBlack", 0.002, 0.012))
        fixed.append(box((0.108, 0.386, 0.004), f(0.915) @ T((0, 0, -0.008)), "PlasticBlack", 0))
        for z in (1.0035, 0.8975, 0.8075):
            fixed.append(box((0.100, 0.006, 0.013), f(z) @ T((0, 0, 0.005)), "PlasticBlack", 0.0015, "-z"))
        for z in (1.092, 0.738):
            fixed.append(bolt(f(z) @ V((0.040, 0, 0.014)), BACK, 0.004, 0.003))
        fixed.append(box((0.010, 0.085, 0.030), T((s * 0.950, -2.715, 0.700)), "LensRed", 0.003))
    emit("LampBrake", brake)
    emit("LampTail", tail)
    emit("LampReverse", rev)
    emit("TailLampFrame", fixed)


def plate_(f):
    """County plate: BR and four digits, raised, with a green band."""
    w, h = 0.305, 0.152
    o = [plate(rrect(w, h, 0.014, 3), 0.0025, f, "PlateWhite", 0.0008, back=True)]
    o.append(ring(rrect(w - 0.006, h - 0.006, 0.012, 3), rrect(w - 0.012, h - 0.012, 0.010, 3), 0.0012, f @ T((0, 0, 0.0022)), "PlateGreen", 0.0003))
    o.append(box((w - 0.020, 0.022, 0.0008), f @ T((0, 0.054, 0.0026)), "PlateGreen", 0, "-z"))
    o.append(text("CORBIN COUNTY", 0.0165, f @ T((0, 0.0535, 0.0034)), "PlateWhite", bold=0.0003))
    o.append(text("BR 4172", 0.082, f @ T((0, -0.007, 0.0040)), "PlateGreen", bold=0.0012, res=2))
    o.append(text("FARM", 0.0155, f @ T((0, -0.0605, 0.0030)), "PlateGreen", bold=0.0003))
    for x in (-0.09, 0.09):
        o.append(bolt(f @ V((x, 0.066, 0.002)), f.to_3x3() @ V((0, 0, 1)), 0.006, 0.004))
    return o


def bumpers():
    # Front: pressed channel, bowed in plan and wrapped round the corners
    plan = rounded([(-0.985, 2.08), (-0.985, 2.405), (-0.5, 2.458), (0, 2.470), (0.5, 2.458), (0.985, 2.405), (0.985, 2.08)], [0, 0.085, 0.3, 0.6, 0.3, 0.085, 0], 3)
    pts = [V((x, y, 0)) for x, y in plan]
    nrm = []
    for i in range(len(pts)):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]
        nrm.append(V((-d.y, d.x, 0)).normalized())
    prof = [(-0.055, 0.688), (-0.010, 0.696), (-0.002, 0.690), (0.0, 0.680), (0.0, 0.612), (-0.004, 0.606), (-0.010, 0.560), (-0.020, 0.514), (-0.028, 0.505), (-0.060, 0.500)]
    rows = [[p + n * o + V((0, 0, z)) for o, z in prof] for p, n in zip(pts, nrm)]
    face = sheet(rows, "Chrome", lambda p: V((p.x * 0.3, 1, 0)), 40)
    back = sheet([[p + n * o + V((0, 0, z)) for o, z in ((-0.056, 0.686), (-0.007, 0.688), (-0.012, 0.560), (-0.030, 0.510), (-0.060, 0.502))] for p, n in zip(pts, nrm)], "Underbody", lambda p: V((-p.x * 0.3, -1, 0)), 40)
    pad = strip([p + V((0, 0, 0.664)) for p in pts[2:-2]], nrm[2:-2], [(-0.020, -0.002), (-0.020, 0.008), (-0.014, 0.012), (0.014, 0.012), (0.020, 0.008), (0.022, -0.002)], "Rubber", caps=True)
    bits = [bolt((x, 2.466 - 0.05 * x * x, 0.578), (0, 1, 0), 0.013, 0.007, "Chrome") for x in (-0.46, -0.30, 0.30, 0.46)]
    pf = look((0, 2.478, 0.562), (0, 1, 0.02))
    bits.append(box((0.32, 0.165, 0.004), pf @ T((0, 0, -0.005)), "PlasticBlack", 0.001))
    bits += plate_(pf)
    emit("BumperFront", face, back, pad, bits)
    # Rear: step bumper with a plate recess and ribbed treads
    def surf(x, z):
        u = abs(x)
        y = -2.922 + 0.10 * max(0, (u - 0.70) / 0.23) ** 2
        y += 0.026 * (1 - step(0.172, 0.180, u))
        y += 0.018 * (1 - step(0.500, 0.555, z))
        return V((x, y, z))

    out = rounded([(-0.930, 0.500), (0.930, 0.500), (0.930, 0.668), (-0.930, 0.668)], 0.010, 2)
    skin = panel(surf, out, "Chrome", rows=[0.515, 0.535, 0.555], cols=[-0.86, -0.79, -0.72, -0.180, -0.176, -0.172, 0.172, 0.176, 0.180, 0.72, 0.79, 0.86], want=(0, -1, 0), hem=(0.004, 0.014))
    top = []
    for a, b in ((-0.93, -0.20), (0.20, 0.93)):
        xs = [a + (b - a) * i / 6 for i in range(7)]
        top.append(sheet([[(x, -2.815, 0.671) for x in xs], [surf(x, 0.66) + V((0, 0.012, 0.011)) for x in xs]], "Chrome", (0, 0, 1)))
        c, w = (a + b) / 2, 0.52
        top.append(box((w, 0.066, 0.004), T((c, -2.868, 0.672)), "Rubber", 0.001, "-z"))
        for i in range(5):
            top.append(box((w - 0.02, 0.006, 0.004), T((c, -2.892 + i * 0.012, 0.675)), "Rubber", 0.001, "-z"))
    top.append(sheet([[(-0.2, -2.815, 0.671), (0.2, -2.815, 0.671)], [(-0.2, -2.905, 0.671), (0.2, -2.905, 0.671)]], "Chrome", (0, 0, 1)))
    under = sheet([[(x, -2.815, 0.55), (x, -2.90, 0.503)] for x in (-0.92, 0.92)], "Underbody", (0, 0, -1))
    fwd = sheet([[(x, -2.816, 0.671), (x, -2.816, 0.55)] for x in (-0.92, 0.92)], "Underbody", (0, 1, 0))
    ends = [box((0.006, 0.05, 0.14), T((s * 0.924, -2.835, 0.59)), "Chrome", 0.002) for s in (-1, 1)]
    pr = plate_(look((0, -2.898, 0.578), (0, -1, 0)))
    emit("BumperRear", skin, top, under, fwd, ends, pr)
    lp, hood = [], []
    for s in (-1, 1):
        p = V((s * 0.115, -2.905, 0.677))
        hood.append(box((0.050, 0.030, 0.018), T(p + V((0, 0, 0.004))), "PlasticBlack", 0.004))
        lp.append(box((0.036, 0.020, 0.004), T(p + V((0, -0.004, -0.007))), "LampPlate", 0.001))
    emit("LampPlate", lp)
    emit("PlateLampHood", hood)


def hitch():
    z, o = 0.415, []
    o.append(box((0.88, 0.060, 0.060), T((0, -2.60, z)), "Underbody", 0.006))
    o.append(box((0.066, 0.34, 0.066), T((0, -2.745, z)), "Underbody", 0.005))
    o.append(ring(rrect(0.078, 0.078, 0.006, 1), rrect(0.052, 0.052, 0.003, 1), 0.012, look((0, -2.916, z), BACK), "Underbody", 0.002, 0.03))
    for s in (-1, 1):
        o.append(prism([(-2.70, z - 0.03), (-2.50, z - 0.03), (-2.44, 0.62), (-2.70, 0.62)], s * 0.442 - 0.005, s * 0.442 + 0.005, "Underbody", 0.002))
        o.append(tube([(s * 0.085, -2.86, z - 0.028), (s * 0.085, -2.905, z - 0.030), (s * 0.120, -2.925, z - 0.030), (s * 0.150, -2.905, z - 0.030), (s * 0.150, -2.86, z - 0.028)], 0.007, "Steel", 6, 9))
        o.append(box((0.10, 0.10, 0.008), T((s * 0.115, -2.83, z - 0.026)), "Underbody", 0.002))
        for y in (-2.66, -2.52):
            o.append(bolt((s * 0.450, y, 0.58), (s, 0, 0), 0.012, 0.009))
    # Ball mount and ball
    b = [box((0.050, 0.20, 0.050), T((0, -2.915, z)), "Steel", 0.004), box((0.070, 0.120, 0.022), T((0, -3.020, z + 0.014)), "Steel", 0.005)]
    b.append(lathe([(0.026, 0), (0.026, 0.008), (0.017, 0.012), (0.015, 0.026), (0.0185, 0.030), (0.0240, 0.040), (0.0254, 0.050), (0.0235, 0.061), (0.017, 0.069), (0.009, 0.0735), (0, 0.074)], T((0, -3.030, z + 0.025)), "Chrome", 14, 50))
    b.append(lathe([(0.018, 0), (0.018, -0.016), (0.009, -0.017), (0.009, -0.026), (0, -0.026)], T((0, -3.030, z + 0.003)), "Steel", 6, 30))
    b.append(tube([(-0.062, -2.872, z), (0.058, -2.872, z), (0.070, -2.885, z), (0.070, -2.905, z)], 0.0075, "Steel", 7, smooth=False))
    emit("TowHitch", o, b)
    # Seven-pin socket with a sprung lid
    f = look((0.225, -2.885, z + 0.008), BACK)
    s = [box((0.080, 0.075, 0.004), f @ T((0, 0.002, -0.010)), "Underbody", 0.001), lathe([(0.029, -0.045), (0.029, 0.014), (0.026, 0.016), (0.023, 0.014), (0.023, 0.002), (0, 0.002)], f, "PlasticBlack", 16)]
    for i in range(6):
        a = i * math.pi / 3
        s.append(box((0.005, 0.002, 0.006), f @ T((math.cos(a) * 0.0145, math.sin(a) * 0.0145, 0.005)), "Steel", 0))
    s.append(lathe([(0.0035, 0.002), (0.0035, 0.010), (0, 0.010)], f, "Steel", 6))
    s.append(lathe([(0, -0.003), (0.028, -0.003), (0.030, 0), (0.028, 0.004), (0, 0.006)], f @ T((0, 0.030, 0.018)) @ R(-68, "X") @ T((0, 0.030, 0)), "PlasticBlack", 14))
    s.append(tube([(0.225, -2.84, z + 0.008), (0.225, -2.79, z + 0.03), (0.30, -2.74, 0.52), (0.40, -2.70, 0.55)], 0.007, "Rubber", 6, 10))
    emit("TrailerSocket", s)


def plough_mount():
    """Frame plates, cross tube and pins that a snow plough drops on to, plus its plug and tow hooks."""
    o = []
    for s in (-1, 1):
        x = s * 0.40
        o.append(prism(rounded([(1.98, 0.56), (2.33, 0.56), (2.41, 0.43), (2.41, 0.325), (2.30, 0.325), (2.16, 0.44), (1.98, 0.49)], [0, 0, 0.02, 0.03, 0.03, 0.03, 0], 2), x - 0.006 + s * 0.05, x + 0.006 + s * 0.05, "Underbody", 0.0015))
        o.append(prism(rounded([(2.20, 0.44), (2.41, 0.44), (2.41, 0.325), (2.30, 0.325)], [0, 0, 0.03, 0.03], 2), x - 0.006 - s * 0.025, x + 0.006 - s * 0.025, "Underbody", 0.0015))
        o.append(tube([(x - 0.075, 2.365, 0.372), (x + 0.10, 2.365, 0.372)], 0.0125, "Steel", 8))
        o.append(tube([(x + 0.088, 2.365, 0.372), (x + 0.10, 2.365, 0.40), (x + 0.088, 2.365, 0.42)], 0.0025, "Steel", 4, smooth=False))
        for y, z in ((2.05, 0.53), (2.18, 0.53), (2.05, 0.505)):
            o.append(bolt((x + s * 0.056, y, z), (s, 0, 0), 0.012, 0.009))
        # Tow hook
        h = s * 0.27
        o.append(tube([(h, 2.27, 0.49), (h, 2.42, 0.485), (h, 2.485, 0.468), (h, 2.500, 0.440), (h, 2.478, 0.415), (h, 2.445, 0.415)], [0.013, 0.013, 0.012, 0.012, 0.010, 0.007], "Rust", 6, 8))
    o.append(tube([(-0.44, 2.28, 0.385), (0.44, 2.28, 0.385)], 0.026, "Underbody", 10))
    # Plug for the plough's lamps and pump, clipped under the bumper
    f = look((0.585, 2.40, 0.475), FWD)
    o.append(box((0.060, 0.042, 0.034), f, "PlasticBlack", 0.004))
    o.append(box((0.050, 0.032, 0.004), f @ T((0, 0, 0.018)), "Rubber", 0.001))
    o.append(tube([(0.585, 2.39, 0.475), (0.585, 2.30, 0.48), (0.52, 2.18, 0.56)], 0.008, "Rubber", 6, 8))
    emit("PloughMount", o)


def mirror(s):
    """Work-truck mirror on tube arms. Returns the arms (fixed to the door) and emits the head."""
    c = V((-1.075, 0.735, 1.325))
    f = look(c, (0.14, -1, 0))
    head = [
        loft([[V((a, b, z)) for a, b in rrect(0.178 * k, 0.262 * k, 0.024, 2)] for z, k in ((0.0, 1.0), (-0.012, 0.995), (-0.030, 0.90), (-0.040, 0.62))], "Chrome", caps=True, angle=60, frame=f),
        ring(rrect(0.178, 0.262, 0.024, 2), rrect(0.164, 0.248, 0.018, 2), 0.004, f, "Rubber", 0.0015, 0.0),
        plate(rrect(0.166, 0.250, 0.018, 2), 0.0015, f, "Mirror", 0.0004),
    ]
    back = [f @ V((0, y, -0.040)) for y in (0.075, -0.075)]
    arms = []
    foot = [V((-0.912, 0.862, 1.128)), V((-0.925, 0.800, 1.075)), V((-0.925, 0.610, 1.075))]
    arms.append(tube([foot[0], foot[0] + V((-0.05, 0.004, 0.02)), back[0] + V((0.03, 0.0, 0.002)), back[0]], 0.0075, "Chrome", 6, 7))
    arms.append(tube([foot[1], foot[1] + V((-0.05, -0.004, 0.02)), back[1] + V((0.03, 0, -0.01)), back[1]], 0.0075, "Chrome", 6, 7))
    arms.append(tube([foot[2], foot[2] + V((-0.05, 0.01, 0.02)), back[1] + V((0.035, -0.02, -0.03)), back[1]], 0.0065, "Chrome", 6, 7))
    arms.append(tube([back[0] + V((0, 0.008, 0.02)), back[1] + V((0, 0.008, -0.02))], 0.010, "Chrome", 8))
    for p in foot:
        arms.append(lathe([(0.024, -0.004), (0.022, 0.004), (0.010, 0.008), (0, 0.008)], look(p + V((0.004, 0, 0)), (-1, 0, 0.2)), "Chrome", 12))
    head = Mesh().add(head)
    p = f @ V((0, 0, -0.035))
    if s > 0:
        head, p = head.mirrored(), V((-p.x, p.y, p.z))
    emit("Mirror_" + ("L" if s < 0 else "R"), head, pivot=p, axis="z", use="mirror")
    return Mesh().add(arms)


def handle():
    """Outside handle: flap in a dished recess, and the lock."""
    p = side(-0.105, 0.955)
    f = look(p, (-1, 0, 0.0))
    cup = [[V((a, b, d)) for a, b in rrect(0.150 * k, 0.056 * k2, 0.012, 2)] for k, k2, d in ((1, 1, -0.002), (0.95, 0.88, -0.016), (0.80, 0.6, -0.022))]
    o = [facing(loft(cup, "Chrome", caps=False, angle=60), lambda q: V((-q.x, -q.y, 0.03)))]
    o.append(facing(soft(cup[-1], [tuple(range(len(cup[-1])))], "Chrome"), lambda q: V((0, 0, 1))))
    o.append(ring(rrect(0.166, 0.072, 0.016, 2), rrect(0.150, 0.056, 0.012, 2), 0.004, T((0, 0, 0)), "Chrome", 0.0015))
    o.append(plate(rrect(0.136, 0.034, 0.009, 2), 0.007, T((0, 0.006, -0.007)) @ R(6, "X"), "Chrome", 0.0025, back=True))
    o = [Mesh().add(o).moved(f)]
    k = look(side(-0.115, 0.862), (-1, 0, 0))
    o.append(lathe([(0.013, 0), (0.013, 0.004), (0.010, 0.0055), (0, 0.0055)], k, "Chrome", 14))
    o.append(box((0.0025, 0.010, 0.001), k @ T((0, 0, 0.0058)), "Void", 0, "-z"))
    return Mesh().add(o)


def wipers():
    for tag, up, ub, t0 in (("L", -0.60, -0.26, 0.055), ("R", 0.10, 0.46, 0.055)):
        n = V((0, 0.73, 0.68))
        lift = lambda u, t, h: screen(u, t) + n * h  # noqa: E731
        p = screen(up, -0.045) + V((0, 0.008, 0.012))
        o = [lathe([(0.016, -0.02), (0.016, 0.006), (0.011, 0.014), (0, 0.015)], look(p, n), "PlasticBlack", 12)]
        mid = lift(ub, t0, 0.026)
        o.append(tube([p + n * 0.010, p.lerp(mid, 0.35) + n * 0.020, mid], [0.0075, 0.0065, 0.004], "PlasticBlack", 6, 5, flat=0.6))
        a, b = ub - 0.28, ub + 0.29
        q = [lift(a + (b - a) * i / 8, t0 + 0.012 * (i / 4 - 1), 0.0) for i in range(9)]
        o.append(strip([v + n * 0.004 for v in q], [n] * 9, [(-0.0015, -0.004), (-0.003, 0.004), (0.003, 0.004), (0.0015, -0.004)], "Rubber"))
        o.append(strip([v + n * (0.010 + 0.010 * (1 - abs(i / 4 - 1))) for i, v in enumerate(q)], [n] * 9, [(-0.005, -0.002), (-0.004, 0.002), (0.004, 0.002), (0.005, -0.002)], "PlasticBlack", caps=True))
        for i in (1, 3, 5, 7):
            o.append(box((0.008, 0.010, 0.012), look(q[i] + n * 0.010, n), "PlasticBlack", 0.002))
        emit("Wiper_" + tag, o, pivot=p, axis="z", axis_dir=-n, sweep=105.0)


def trim():
    o = []
    # Aerial on the right wing
    b = wing(1.22, 1.215)
    b = V((-b.x, b.y, b.z))
    o.append(lathe([(0.017, -0.002), (0.016, 0.008), (0.008, 0.016), (0.006, 0.028), (0, 0.030)], T(b), "PlasticBlack", 10))
    d = V((0.02, -0.16, 1)).normalized()
    o.append(tube([b + d * 0.02, b + d * 0.40, b + d * 0.80], [0.0022, 0.0018, 0.0014], "Chrome", 5))
    o.append(lathe([(0.003, 0), (0.0035, 0.004), (0, 0.008)], look(b + d * 0.80, d), "Chrome", 6))
    # Mud flaps
    for s in (-1, 1):
        for y, z0, h, w in ((-2.185, 0.165, 0.34, 0.29), (1.165, 0.20, 0.26, 0.24)):
            c = V((s * (0.815 if y < 0 else 0.825), y, z0 + h / 2))
            o.append(box((w, 0.008, h), T(c) @ R(4 if y < 0 else 3, "X"), "Rubber", 0.002))
            for i in range(3):
                o.append(bolt(c + V(((i - 1) * w * 0.35, -0.010, h / 2 - 0.02)), BACK, 0.007, 0.004))
    emit("Trim", o)


def details():
    nose()
    tail_lamps()
    bumpers()
    hitch()
    plough_mount()
    wipers()
    trim()
