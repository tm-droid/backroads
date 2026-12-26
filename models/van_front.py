"""What is bolted to the van's outside: grille, lamps, bumpers, plates, mirrors, handles, wipers, signs and wear."""
import math
import random

from van_body import *  # noqa: F403
from van_kit import *  # noqa: F403
from van_shape import *  # noqa: F403

FWD, BACK = V((0, 1, 0)), V((0, -1, 0))
BAND = (0.7345, 1.0165)  # grille band
LAMP_P, LAMP_ZC = 0.678, 0.922  # sealed beam centres
SURF = "GrilleGrey"


def on_nose(p, z, back=0.0):
    """Frame on the nose, local z out of it."""
    return look(face(p, z, back), face_normal(p))


def wrap(p0, p1, z0, z1, mat, ribs, high=0.0022, thick=0.010, sink=0.004):
    """Fluted lens that follows the plan of the nose."""
    n = ribs * 2
    ps = [p0, p0 + 0.002] + [p0 + 0.004 + (p1 - p0 - 0.008) * i / n for i in range(n + 1)] + [p1 - 0.002, p1]
    hs = [0, thick * 0.8] + [thick + high * (i % 2) for i in range(n + 1)] + [thick * 0.8, 0]
    rows = [[face(p, z, sink - h * k) for p, h in zip(ps, hs)] for z, k in ((z0, 0), (z0 + 0.003, 1), (z1 - 0.003, 1), (z1, 0))]
    return sheet(rows, mat, lambda q: V((q.x, 1.2, 0)), 25)


def head_lamp(p, z):
    """One large oblong sealed beam: bowl, bulb shield and moulded glass. The middle of the glass is the high beam."""
    f = on_nose(p, z, 0.004)
    w, h = 0.200, 0.142
    steps = ((1, 1, 0.018, -0.002), (0.92, 0.90, 0.024, -0.030), (0.66, 0.70, 0.032, -0.058), (0.24, 0.30, 0.018, -0.072))
    loops = [[V((a, b, d)) for a, b in rrect(w * k, h * j, r, 2)] for k, j, r, d in steps]
    bowl = facing(loft(loops, "Reflector", caps=False, angle=60), lambda q: V((-q.x, -q.y, 0.05)))
    cap = facing(loft([loops[-1], [V((0, 0, -0.073))] * len(loops[-1])], "Reflector", caps=False), lambda q: V((0, 0, 1)))
    shield = lathe([(0.013, -0.050), (0.013, -0.030), (0.010, -0.026), (0, -0.025)], f, "Chrome", 10)
    rim = ring(rrect(w + 0.018, h + 0.018, 0.022, 2), rrect(w - 0.004, h - 0.004, 0.016, 2), 0.007, f, "Chrome", 0.002, 0.004)
    low, high, n = [], [], 16
    ys = (-0.5, -0.43, -0.14, 0.12, 0.43, 0.5)

    def pt(i, j):
        x, y = (i / (2 * n) - 0.5) * w * 0.995, ys[j] * h
        dome = 0.016 * (1 - (x / w * 2) ** 2) ** 0.5 * (1 - (ys[j] * 2) ** 4) ** 0.5
        flute = 0.0016 if i % 2 else 0.0
        return V((x, y, 0.004 + dome + flute + (0.0025 if j in (2, 3) else 0)))

    for j in range(5):
        for a, b, out in ((0, 10, low), (10, 22, high if 0 < j < 4 else low), (22, 2 * n, low)):
            out.append(sheet([[pt(i, k) for i in range(a, b + 1)] for k in (j, j + 1)], "LampHigh" if out is high else "LampHead", (0, 0, 1), 30).moved(f))
    return low, high, [bowl.moved(f), cap.moved(f), shield, rim]


def grille():
    lim = PMAX - 0.0045
    surf = lambda p, z: face(p, z, 0.006)  # noqa: E731
    holes = [[(a + s * LAMP_P, b + LAMP_ZC) for a, b in rrect(0.218, 0.160, 0.024, 2)] for s in (-1, 1)]
    holes += [[(a + s * 0.772, b + 0.783) for a, b in rrect(0.418, 0.056, 0.006, 2)] for s in (-1, 1)]
    holes += [[(a + s * 0.8955, b + LAMP_ZC) for a, b in rrect(0.171, 0.160, 0.010, 2)] for s in (-1, 1)]
    holes += [[(a, b + 0.8765) for a, b in rrect(1.076, 0.236, 0.014, 2)]]
    ps = [0.2, 0.4, 0.80, 0.83, 0.86, 0.885, 0.91, 0.935, 0.96, 0.975]
    shell = panel(surf, [(-lim, BAND[0]), (lim, BAND[0]), (lim, BAND[1]), (-lim, BAND[1])], SURF, holes=holes, cols=[0.0] + ps + [-p for p in ps], want=(0, 1, 0), hem=(0.003, 0.022), hole_hem=(0.003, 0.026))
    bars = []
    # Upright fins behind one broad body-width bar
    for i in range(35):
        x = -0.517 + i * 0.0304
        c = face(x, 0.8765, 0.026)
        for z0, z1 in ((0.761, 0.861), (0.893, 0.992)):
            bars.append(box((0.0060, 0.030, z1 - z0), T((c.x, c.y, (z0 + z1) / 2)), SURF, 0, "-z+z-y"))
    ps = (-0.537, -0.36, -0.18, 0, 0.18, 0.36, 0.537)
    path = [face(p, 0.877, 0.010) for p in ps]
    nrm = [face_normal(p) for p in ps]
    bars.append(strip(path, nrm, [(-0.018, -0.030), (-0.018, 0.000), (-0.013, 0.005), (0.013, 0.005), (0.018, 0.000), (0.018, -0.030)], SURF))
    # Dark box behind, open to the radiator
    x, yb = 0.545, 2.250
    for s in (-1, 1):
        bars.append(flat([(s * x, 2.385, 0.758), (s * x, 2.385, 0.996), (s * 0.45, yb, 0.996), (s * 0.45, yb, 0.758)], "Void", (-s, 0, 0)))
    for z, d in ((0.757, 1), (0.997, -1)):
        bars.append(flat([(-x, 2.40, z), (x, 2.40, z), (0.45, yb, z), (-0.45, yb, z)], "Void", (0, 0, d)))
    emit("Grille", shell, bars)
    low, high, fixed, park = [], [], [], []
    for s, tag in ((-1, "L"), (1, "R")):
        a, b, c = head_lamp(s * LAMP_P, LAMP_ZC)
        low += a
        high += b
        fixed += c
        q = [wrap(0.814, 0.977, LAMP_ZC - 0.076, LAMP_ZC + 0.076, "LampInd" + tag, 11)]
        k = [wrap(0.567, 0.977, 0.783 - 0.0255, 0.783 + 0.0255, "LampPark", 15)]
        if s < 0:
            q, k = [o.mirrored() for o in q], [o.mirrored() for o in k]
        rear = [ribbed_lens(LAMP_W - 0.012, 0.078, tail_frame(s, 1.268), "LampInd" + tag, 7)]
        mark = side(2.085, 0.862)
        rep = box((0.012, 0.092, 0.034), T((s * -mark.x, mark.y, mark.z)) @ R(-s * -2, "Z"), "LampInd" + tag, 0.003)
        emit("LampInd" + tag, q, rear, rep)
        park += k
        # Dark backs so nothing shows round the lenses
        for z0, z1, p0, p1 in ((0.842, 1.002, 0.800, 0.982), (0.755, 0.811, 0.560, 0.982)):
            pp = [p0 + (p1 - p0) * i / 6 for i in range(7)]
            fixed.append(sheet([[face(s * p, z, 0.012) for p in pp] for z in (z0, z1)], "Void", (0, 1, 0)))
        for p, z in ((0.823, 0.857), (0.968, 0.987)):
            fixed.append(bolt(face(s * p, z, -0.009), face_normal(s * p), 0.0035, 0.002))
    emit("LampHead", low)
    emit("LampHigh", high)
    emit("LampPark", park)
    emit("LampSeats", fixed)


def ribbed_lens(w, h, f, mat, ribs, high=0.0024, thick=0.012):
    n = ribs * 2
    ys = [-h / 2, -h / 2 + 0.002] + [(-h / 2 + 0.004) + (h - 0.008) * i / n for i in range(n + 1)] + [h / 2 - 0.002, h / 2]
    zs = [0, thick * 0.8] + [thick + high * (i % 2) for i in range(n + 1)] + [thick * 0.8, 0]
    return sheet([[(x, y, z * k) for y, z in zip(ys, zs)] for x, k in ((-w / 2, 0), (-w / 2 + 0.003, 1), (w / 2 - 0.003, 1), (w / 2, 0))], mat, (0, 0, 1), 25).moved(f)


def tail_frame(s, z):
    p = back(s * LAMP_X, z)
    e = back(0, z + 0.05) - back(0, z - 0.05)
    return look(p + V((0, 0.004, 0)), V((0, -e.z, e.y)))


def tail_lamps():
    parts = {"LampBrake": [], "LampTail": [], "LampReverse": []}
    fixed = []
    w = LAMP_W - 0.012
    for s in (-1, 1):
        parts["LampBrake"].append(ribbed_lens(w, 0.108, tail_frame(s, 1.170), "LampBrake", 9))
        parts["LampTail"].append(ribbed_lens(w, 0.090, tail_frame(s, 1.066), "LampTail", 8))
        parts["LampReverse"].append(ribbed_lens(w, 0.082, tail_frame(s, 0.975), "LampReverse", 7))
        for z0, z1 in ((0.925, 1.02), (1.02, 1.115), (1.115, 1.225), (1.225, 1.315)):
            f = tail_frame(s, (z0 + z1) / 2)
            fixed.append(box((LAMP_W, z1 - z0 + 0.002, 0.004), f @ T((0, 0, -0.005)), "PlasticBlack", 0, "-z"))
            if z1 < 1.3:
                fixed.append(box((w, 0.005, 0.013), tail_frame(s, z1) @ T((0, 0, 0.005)), "PlasticBlack", 0, "-z"))
            for q in (-1, 1):
                fixed.append(box((0.006, z1 - z0 + 0.002, 0.016), f @ T((q * (LAMP_W / 2 - 0.001), 0, 0.004)), "PlasticBlack", 0, "-z"))
        for z in (0.9275, 1.3125):
            fixed.append(box((LAMP_W, 0.006, 0.016), tail_frame(s, z) @ T((0, 0, 0.004)), "PlasticBlack", 0.002, "-z"))
        for z in (1.3025, 0.938):
            fixed.append(bolt(tail_frame(s, z) @ V((-s * 0.040, 0, 0.015)), BACK, 0.004, 0.003))
        m = tail(-2.44, 0.870)
        fixed.append(box((0.010, 0.095, 0.036), T((s * -m.x, m.y, m.z)), "LensRed", 0.003))
    for k, v in parts.items():
        emit(k, v)
    emit("TailLampFrame", fixed)


def number_plate(f, foot="COMMERCIAL"):
    """County plate: BR and four digits, raised."""
    w, h = 0.305, 0.152
    o = [plate(rrect(w, h, 0.014, 3), 0.0025, f, "PlateWhite", 0.0008, back=True)]
    o.append(ring(rrect(w - 0.006, h - 0.006, 0.012, 1), rrect(w - 0.012, h - 0.012, 0.010, 1), 0.0012, f @ T((0, 0, 0.0022)), "PlateGreen", 0.0003))
    o.append(box((w - 0.020, 0.022, 0.0008), f @ T((0, 0.054, 0.0026)), "PlateGreen", 0, "-z"))
    o.append(text("CORBIN COUNTY", 0.0165, f @ T((0, 0.0535, 0.0034)), "PlateWhite", bold=0.0003))
    o.append(text("BR 5086", 0.082, f @ T((0, -0.007, 0.0040)), "PlateGreen", bold=0.0012, res=2))
    o.append(text(foot, 0.0150, f @ T((0, -0.0605, 0.0030)), "PlateGreen", bold=0.0003))
    for x in (-0.09, 0.09):
        o.append(bolt(f @ V((x, 0.066, 0.002)), out_of(f), 0.006, 0.004))
    return o


def bumper_front():
    ps = [0, 0.25, 0.50, 0.70, 0.80, 0.83, 0.86, 0.89, 0.92, 0.95, 0.98, 1.02, 1.09]
    ps = [-p for p in ps[:0:-1]] + ps
    prof = [(-0.030, 0.694), (0.052, 0.700), (0.066, 0.696), (0.074, 0.684), (0.078, 0.640), (0.072, 0.612), (0.058, 0.604), (0.058, 0.590), (0.072, 0.582), (0.074, 0.548), (0.064, 0.512), (0.050, 0.500), (-0.02, 0.494)]
    row = lambda p: [face(p, z, -o) for o, z in prof]  # noqa: E731
    skin = sheet([row(p) for p in ps], "BumperGrey", lambda q: V((q.x * 0.5, 1, 0)), 42)
    back_ = sheet([[face(p, z, -o + 0.006) for o, z in ((0.05, 0.69), (0.066, 0.66), (0.050, 0.60), (0.064, 0.55), (0.045, 0.505))] for p in ps], "Underbody", lambda q: V((-q.x * 0.5, -1, 0)), 42)
    o = [skin, back_]
    for s in (-1, 1):  # worn black caps on the ends, and rubber overriders
        cap = [face(s * q, 0.6, -0.079) for q in (0.965, 0.98, 1.0, 1.03, 1.06, 1.092)]
        rows = [[face(s * q, z, -(o_ + 0.0035)) for o_, z in prof[1:-1]] for q in (0.955, 0.97, 0.985, 1.02, 1.06, 1.094)]
        o.append(sheet(rows, "PlasticBlack", lambda q, s=s: V((s, 0.3, 0)), 42))
        o.append(flat(rows[-1], "PlasticBlack", (0, -1, 0)))
        o.append(flat(rows[0], "PlasticBlack", (-s * 0.4, 1, 0)))
        f = on_nose(s * 0.40, 0.602, -0.070)
        loops = [[V((a * k, b * j, d)) for a, b in rrect(0.058, 0.205, 0.016, 2)] for d, k, j in ((0.0, 1.0, 1.0), (0.020, 0.98, 0.99), (0.030, 0.82, 0.94), (0.034, 0.5, 0.80))]
        o.append(loft(loops, "Rubber", frame=f, angle=50))
        for x in (0.52, 0.66):
            for z in (0.665, 0.548):
                o.append(bolt(face(s * x, z, -0.0745), face_normal(s * x), 0.011, 0.006, "Steel"))
        o.append(box((0.05, 0.20, 0.08), T((s * 0.43, 2.36, 0.585)), "Underbody", 0.004))
    pf = on_nose(0, 0.597, -0.082)
    o.append(box((0.32, 0.165, 0.004), pf @ T((0, 0, -0.004)), "PlasticBlack", 0.001))
    o += number_plate(pf)
    # Tow eyes under the bumper
    for s in (-1, 1):
        o.append(tube([(s * 0.33, 2.24, 0.47), (s * 0.33, 2.40, 0.470), (s * 0.33, 2.455, 0.455), (s * 0.33, 2.470, 0.430), (s * 0.33, 2.450, 0.408), (s * 0.33, 2.418, 0.410)], [0.012, 0.012, 0.012, 0.011, 0.010, 0.007], "Rust", 5, 7))
    emit("BumperFront", o)


def bumper_rear():
    """Step bumper: folded steel with ribbed tread, a dropped step in the middle and scuffed corners."""
    def surf(x, z):
        u = abs(x)
        y = -2.815 + 0.075 * max(0, (u - 0.80) / 0.17) ** 2
        y += 0.016 * (1 - step(0.468, 0.500, z)) + 0.010 * step(0.604, 0.616, z)
        return V((x, y, z))

    out = [(-0.965, 0.452), (0.965, 0.452), (0.965, 0.616), (0.40, 0.616), (0.375, 0.560), (-0.375, 0.560), (-0.40, 0.616), (-0.965, 0.616)]
    skin = panel(surf, out, "BumperGrey", rows=[0.468, 0.484, 0.500, 0.604], cols=[-0.93, -0.88, -0.84, -0.80, 0.80, 0.84, 0.88, 0.93], want=(0, -1, 0), hem=(0.004, 0.014))
    o = [skin]
    for a, b, z in ((-0.965, -0.40, 0.618), (0.40, 0.965, 0.618), (-0.40, 0.40, 0.562)):
        xs = [a + (b - a) * i / 6 for i in range(7)]
        o.append(sheet([[(x, -2.655, z) for x in xs], [surf(x, z - 0.004) + V((0, 0.010, 0.004)) for x in xs]], "BumperGrey", (0, 0, 1)))
        c, w = (a + b) / 2, (b - a) - 0.07
        c -= 0.012 * (1 if c > 0.1 else -1 if c < -0.1 else 0)
        o.append(box((w, 0.115, 0.005), T((c, -2.738, z + 0.002)), "Rubber", 0.0015, "-z"))
        for i in range(7):
            o.append(box((w - 0.02, 0.006, 0.0035), T((c, -2.786 + i * 0.016, z + 0.006)), "Rubber", 0, "-z"))
    for s in (-1, 1):
        o.append(flat([(s * 0.388, -2.655, 0.618), (s * 0.388, -2.803, 0.618), (s * 0.388, -2.803, 0.562), (s * 0.388, -2.655, 0.562)], "BumperGrey", (-s, 0, 0)))
        o.append(flat([(s * 0.968, -2.655, 0.612), (s * 0.968, -2.735, 0.612), (s * 0.968, -2.735, 0.456), (s * 0.968, -2.655, 0.456)], "BumperGrey", (s, 0, 0)))
        o.append(box((0.06, 0.16, 0.07), T((s * 0.45, -2.66, 0.515)), "Underbody", 0.004))
        for z in (0.49, 0.575):
            o.append(bolt((s * 0.50, -2.816, z), BACK, 0.011, 0.006, "Steel"))
        o.append(lathe([(0.030, 0), (0.030, 0.006), (0.026, 0.008), (0, 0.009)], look((s * 0.69, -2.815, 0.535), BACK), "LensRed", 11))
    o.append(sheet([[(x, y, z) for x in (-0.96, 0.96)] for y, z in ((-2.655, 0.555), (-2.796, 0.500), (-2.796, 0.455))], "Underbody", (0, 0.3, -1)))
    o.append(sheet([[(x, -2.654, z) for x in (-0.96, 0.96)] for z in (0.555, 0.615)], "Underbody", (0, 1, 0)))
    # Warning on the tread: our own wording
    o.append(box((0.26, 0.050, 0.001), look((0, -2.8172, 0.512), BACK), "Sticker", 0, "-z"))
    f = look((0, -2.8178, 0.512), BACK)
    o += [text("CAUTION: STEP", 0.017, f @ T((0, 0.010, 0)), "Void", bold=0.0004), text("KEEP CLEAR", 0.0130, f @ T((0, -0.012, 0)), "LampRed")]
    emit("BumperRear", Mesh().add(o).moved(T((0, 0, -0.034))))


# ---------------------------------------------------------------- fittings that ride on doors
def handle(f):
    """Bright pull bar standing in a painted dish, with a push button and the lock below."""
    cup = [[V((a, b, d)) for a, b in rrect(0.150 * k, 0.058 * j, 0.012, 2)] for k, j, d in ((1, 1, -0.002), (0.94, 0.86, -0.014), (0.84, 0.62, -0.018))]
    o = [facing(loft(cup, "Paint", caps=False, angle=60), lambda q: V((-q.x, -q.y, 0.03)))]
    o.append(facing(soft(cup[-1], [tuple(range(len(cup[-1])))], "Paint"), lambda q: V((0, 0, 1))))
    grip = [(-0.072, 0.0, 0.002), (-0.060, 0.0, 0.014), (-0.030, 0.0, 0.017), (0.030, 0.0, 0.017), (0.055, 0.0, 0.015)]
    o.append(tube(grip, [0.0075, 0.0085, 0.0090, 0.0090, 0.0100], "Chrome", 7, 5, flat=1.1))
    o.append(lathe([(0.0145, -0.004), (0.0145, 0.018), (0.0125, 0.021), (0.0095, 0.021), (0.0085, 0.0255), (0, 0.0265)], T((0.060, 0, 0)), "Chrome", 11))
    o.append(box((0.016, 0.024, 0.006), T((-0.070, 0, 0.001)), "Chrome", 0.002, "-z"))
    k = T((0.055, -0.098, 0.0))
    o.append(lathe([(0.0135, 0), (0.0115, 0.005), (0, 0.0055)], k, "Chrome", 11))
    o.append(box((0.0025, 0.010, 0.001), k @ T((0, 0, 0.0058)), "Void", 0, "-z"))
    return Mesh().add(o).moved(f)


def mirror(s):
    """Tall flat mirror with a round convex one below, on one bent-tube bracket. Returns the bracket."""
    c = V((-1.128, 0.930, 1.485))
    f = look(c, (0.34, -1, -0.02))
    head = [loft([[V((a, b, z)) for a, b in rrect(0.180 * k, 0.262 * k, 0.018, 2)] for z, k in ((0.004, 1.0), (-0.012, 1.0), (-0.026, 0.93), (-0.032, 0.78))], "Chrome", caps=True, angle=50, frame=f)]
    head.append(ring(rrect(0.182, 0.264, 0.018, 2), rrect(0.168, 0.250, 0.013, 2), 0.004, f @ T((0, 0, 0.002)), "Rubber", 0.0015, 0.0))
    head.append(plate(rrect(0.170, 0.252, 0.013, 2), 0.0015, f @ T((0, 0, 0.0025)), "Mirror", 0.0004))
    g = f @ T((0, -0.196, 0.0)) @ R(5, "X")
    head.append(lathe([(0.049, 0.004), (0.052, 0.002), (0.052, -0.010), (0.044, -0.022), (0.018, -0.030), (0, -0.030)], g, "Chrome", 18))
    head.append(lathe([(0.049, 0.004), (0.040, 0.0080), (0.024, 0.0115), (0, 0.0130)], g, "Mirror", 18, 80))
    rear = f @ V((0, 0, -0.030))
    axis_top, axis_bot = f @ V((0, 0.160, -0.042)), f @ V((0, -0.270, -0.042))
    arms = [cyl(axis_top, axis_bot, 0.0085, "Chrome", 8)]
    for y in (0.085, -0.085, -0.196):
        arms.append(box((0.030, 0.026, 0.020), f @ T((0, y, -0.036)), "Steel", 0.003))
    feet = [V((-0.925, 0.990, 1.700)), V((-0.985, 1.055, 1.235)), V((-0.985, 0.945, 1.235))]
    arms.append(tube([axis_top, axis_top + V((0.010, 0, 0.012)), feet[0] + V((-0.060, -0.010, 0.020)), feet[0]], 0.0075, "Chrome", 6, 5))
    arms.append(tube([axis_bot, axis_bot + V((0.012, 0, -0.014)), feet[1] + V((-0.050, -0.004, 0.006)), feet[1]], 0.0075, "Chrome", 6, 5))
    arms.append(tube([axis_bot, axis_bot + V((0.012, -0.004, -0.010)), feet[2] + V((-0.050, 0.004, 0.006)), feet[2]], 0.0065, "Chrome", 6, 5))
    for p, d in ((feet[0], (-1, 0, 0.3)), (feet[1], (-1, 0, 0)), (feet[2], (-1, 0, 0))):
        arms.append(lathe([(0.021, -0.006), (0.020, 0.004), (0.010, 0.007), (0, 0.007)], look(p, d), "Chrome", 10))
    head, p = Mesh().add(head), rear
    if s > 0:
        head, p = head.mirrored(), V((-p.x, p.y, p.z))
    emit("Mirror_" + ("L" if s < 0 else "R"), head, pivot=p, axis="z", use="mirror", parent_part="Door_F" + ("L" if s < 0 else "R"))
    return Mesh().add(arms)


def hinge(z):
    """Outside strap hinge on the edge of a rear door, right side. Returns (leaf on the door, leaf on the post)."""
    y = back(0, z).y
    k = T((BACK_X - 0.0035, y - 0.011, z)) @ R(-5, "X")
    door = [box((0.058, 0.005, 0.062), k @ T((-0.034, 0.008, 0)), "Paint", 0.002), cyl(k @ V((0, 0, -0.038)), k @ V((0, 0, 0.038)), 0.0075, "Paint", 8)]
    post = [box((0.036, 0.005, 0.062), k @ T((0.023, 0.008, 0)), "Paint", 0.002), cyl(k @ V((0, 0, 0.012)), k @ V((0, 0, 0.030)), 0.0092, "Steel", 8)]
    for q in (-0.018, 0.018):
        door += [bolt(k @ V((x, 0.0055, q)), BACK, 0.006, 0.004) for x in (-0.024, -0.048)]
        post.append(bolt(k @ V((0.028, 0.0055, q)), BACK, 0.006, 0.004))
    return Mesh().add(door), Mesh().add(post)


def wipers():
    # The spindles lean so that each blade follows the curve of the glass (checked over the whole sweep)
    for tag, up, ub, axis in (("L", -0.66, -0.255, (0.0461, -0.7842, -0.6188)), ("R", 0.085, 0.490, (-0.0231, -0.8256, -0.5638))):
        n = V((0, 0.75, 0.66)).normalized()
        p = screen(up, -0.050) + V((0, 0.004, 0.014))
        t0 = 0.045
        o = [lathe([(0.017, -0.03), (0.017, 0.006), (0.012, 0.014), (0, 0.015)], look(p, n), "PlasticBlack", 9)]
        mid = screen(ub, t0) + n * 0.026
        o.append(tube([p + n * 0.010, p.lerp(mid, 0.35) + n * 0.020, mid], [0.0080, 0.0068, 0.004], "PlasticBlack", 6, 5, flat=0.6))
        a, b = ub - 0.31, ub + 0.31
        q = [screen(a + (b - a) * i / 8, t0 + 0.010 * (i / 4 - 1)) for i in range(9)]
        o.append(strip([v + n * 0.004 for v in q], [n] * 9, [(-0.0015, -0.004), (-0.003, 0.004), (0.003, 0.004), (0.0015, -0.004)], "Rubber"))
        o.append(strip([v + n * (0.010 + 0.010 * (1 - abs(i / 4 - 1))) for i, v in enumerate(q)], [n] * 9, [(-0.005, -0.002), (-0.004, 0.002), (0.004, 0.002), (0.005, -0.002)], "PlasticBlack", caps=True))
        for i in (1, 3, 5, 7):
            o.append(box((0.008, 0.010, 0.012), look(q[i] + n * 0.010, n), "PlasticBlack", 0.002))
        emit("Wiper_" + tag, o, pivot=p, axis="z", axis_dir=V(axis), sweep=98.0)


# ---------------------------------------------------------------- signs and wear
def lay(mesh, u0, z0, right=False, lift=0.0016):
    """Wrap flat lettering on to the flank, reading the right way on either side."""
    o = Mesh()
    for q, m in zip(mesh.f, mesh.m):
        if area_normal([mesh.v[i] for i in q]).length < 1e-8:
            continue
        p, n = [], []
        for i in q:
            a, b = mesh.v[i].x, mesh.v[i].y
            u = u0 + a if right else u0 - a
            e = normal_at(tail, u, z0 + b)
            e = e if e.x < 0 else -e
            w = tail(u, z0 + b) + e * lift
            p.append(V((-w.x, w.y, w.z)) if right else w)
            n.append(V((-e.x, e.y, e.z)) if right else e)
        b = len(o.v)
        o.v += p
        k = area_normal(p).dot(n[0]) > 0
        ids = tuple(range(b, b + len(p)))
        o.f.append(ids if k else ids[::-1])
        o.n.append(n if k else n[::-1])
        o.m.append(m)
    return o


def signs():
    """Where an old firm's vinyl letters were pulled off, the paint under them never went chalky."""
    I = Matrix()
    big = []
    for mat, b, lift in (("GhostEdge", 0.0055, 0.0014), ("GhostPaint", 0.0, 0.0022)):
        w = Mesh().add(text("Trillium", 0.300, T((0, 0.115, 0)), mat, res=2, bold=b + 0.004), text("LINEN SERVICE", 0.112, T((0, -0.085, 0)), mat, res=1, bold=b * 0.6 + 0.002), *([text("PELL FALLS  555-0142", 0.066, T((0, -0.205, 0)), mat, bold=0.0012)] if b else []))
        big.append((w, lift))
    o = []
    for right in (False, True):
        for w, lift in big:
            o.append(lay(w, -1.780, 1.505, right, lift - 0.0045 * 0))
    # Unit number and gross weight on the doors, as the law asks
    for right in (False, True):
        o.append(lay(Mesh().add(text("14", 0.085, T((0, 0, 0)), "Decal", bold=0.002)), 1.02, 0.845, right))
        o.append(lay(Mesh().add(text("GVW 7200", 0.030, I, "Decal"), text("CORBIN CO. PARCEL", 0.030, T((0, 0.045, 0)), "Decal")), 0.62, 0.800, right))
    emit("Signs", o)


def hows_my_driving(right_door=True):
    """Sticker for a rear door, returned in the frame of the right one."""
    f = look(back(0.36, 1.236) + V((0, -0.0012, 0)), V((0, -1, 0.09)))
    o = [box((0.400, 0.088, 0.001), f, "Sticker", 0, "-z")]
    o.append(text("HOW'S MY DRIVING?", 0.034, f @ T((0, 0.018, 0.001)), "Void", bold=0.0006))
    o.append(text("CALL 555-0137   VAN 14", 0.023, f @ T((0, -0.021, 0.001)), "LampRed", bold=0.0004))
    return Mesh().add(o)


def trim():
    o = []
    p = side(1.500, 1.215)
    b = V((-p.x, p.y, p.z))
    o.append(lathe([(0.018, -0.006), (0.017, 0.008), (0.009, 0.016), (0.006, 0.028), (0, 0.030)], T(b), "PlasticBlack", 10))
    d = V((0.05, -0.26, 1)).normalized()
    o.append(tube([b + d * 0.02, b + d * 0.40, b + d * 0.82], [0.0022, 0.0018, 0.0014], "Chrome", 5))
    o.append(lathe([(0.003, 0), (0.0035, 0.004), (0, 0.008)], look(b + d * 0.82, d), "Chrome", 6))
    for s in (-1, 1):
        for y, z0, h, w in ((-2.195, 0.165, 0.34, 0.27), (1.205, 0.215, 0.28, 0.24)):
            c = V((s * 0.845, y, z0 + h / 2))
            o.append(box((w, 0.008, h), T(c) @ R(4, "X"), "Rubber", 0.002))
            for i in range(3):
                o.append(bolt(c + V(((i - 1) * w * 0.35, -0.012, h / 2 - 0.02)), BACK, 0.007, 0.004))
        for z in (0.800, 1.500):
            k = hinge(z)[1]
            o.append(k if s > 0 else k.mirrored())
    # Third brake lamp would be later than this van; three amber clearance lamps were common on delivery vans
    emit("Trim", o)


def details():
    grille()
    tail_lamps()
    bumper_front()
    bumper_rear()
    wipers()
    signs()
    trim()
