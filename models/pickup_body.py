"""Outer panels, cab shell and load bed."""
import math
import random

from pickup_kit import *  # noqa: F403
from pickup_shape import *  # noqa: F403

FLOOR_Z = 0.735
BED_F, BED_B = -0.345, -2.795


def two_tone(u, s):
    return "Paint" if s > SWAGE else "PaintLower"


ROWS = [0.53] + CREASES[:3] + [0.76, 0.86, 0.94] + CREASES[3:] + BELT


def band(c, grow, lo, n=22):
    return arch(c, lo, lo, grow, n)


def wings():
    out = [(2.331, 1.252), (2.331, 0.66), (2.30, 0.625)] + arch(AXLE_F, 0.60, 0.45) + [(0.966, 0.45), (0.966, 1.205), (1.125, 1.205), (1.125, 1.252)]
    p = panel(wing, out, two_tone, rows=ROWS, cols=[1.05, 1.2, 1.45, 1.675, 1.9, 2.1, 2.248, 2.279, 2.302, 2.318, 2.328], lines=[band(AXLE_F, 1.07, 0.60), band(AXLE_F, 1.11, 0.60)], want=(-1, 0, 0.3), hem=(0.003, 0.028))
    return emit("Wing", both(p))


def bonnet_panel():
    e = bonnet_edge
    ys = [1.135, 1.4, 1.7, 2.0, 2.26, 2.36]
    out = [(-e(y), y) for y in ys] + [(e(y), y) for y in reversed(ys)]
    crease = lambda o, s: [(s * (0.50 - 0.13 * (y - 1.1) / 1.2 + o), y) for y in (1.0, 2.4)]  # noqa: E731
    lines = [crease(o, s) for o in (-0.014, 0, 0.014) for s in (-1, 1)]
    skin = panel(bonnet, out, "Paint", rows=[1.3, 1.5, 1.7, 1.9, 2.08, 2.2, 2.26, 2.29, 2.315, 2.34], cols=[-0.70, -0.2, 0, 0.2, 0.70], lines=lines, want=(0, 0, 1), hem=(0.003, 0.022))
    # Underside: a pressed frame with a cross brace, so an open bonnet has something to show.
    back = panel(lambda x, v: bonnet(x, v) - V((0, 0, 0.021)), [(x * 0.985, y * 0.996 + 0.006) for x, y in out], "PaintDark", rows=[1.5, 1.9, 2.2, 2.3], cols=[-0.4, 0.4], want=(0, 0, -1), hem=(0.001, 0.001))
    ribs = []
    for a, b in (((-0.70, 1.20), (0.70, 1.20)), ((-0.70, 1.20), (-0.62, 2.20)), ((0.70, 1.20), (0.62, 2.20)), ((-0.62, 2.20), (0.62, 2.20)), ((-0.64, 1.25), (0.0, 2.18)), ((0.64, 1.25), (0.0, 2.18))):
        n = 8
        path = [bonnet(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) - V((0, 0, 0.022)) for i in range(n + 1)]
        ribs.append(strip(path, [V((0, 0, -1))] * (n + 1), [(-0.038, 0), (-0.026, 0.016), (0.026, 0.016), (0.038, 0)], "PaintDark"))
    latch = [box((0.09, 0.03, 0.03), T((0, 2.24, bonnet(0, 2.24).z - 0.045)), "Steel", 0.003), tube([(0, 2.24, 1.055), (0, 2.24, 1.02), (0, 2.262, 1.015), (0, 2.262, 1.04)], 0.005, "Steel", 6, smooth=False)]
    # Washer jets
    jets = [box((0.022, 0.014, 0.008), T(bonnet(s * 0.30, 1.19) + V((0, 0, 0.007))), "PlasticBlack", 0.003, "-z") for s in (-1, 1)]
    return emit("Bonnet", skin, back, ribs, latch, jets, pivot=(0, 1.15, 1.165), axis="x", open_deg=52)


def cowl():
    """Painted scuttle with slots, between bonnet and windscreen."""
    def surf(x, t):
        a = V((x, 1.127, 1.158 + 0.028 * (1 - (x / 0.82) ** 2)))
        b = screen(max(-1, min(1, x / 0.815)), 0) + V((0, 0.004, -0.004))
        return a.lerp(b, t)

    slots = [rrect(0.030, 0.42, 0.010, 1) for _ in range(20)]
    holes = [[(a - 0.53 + i * 0.0558, b * 0.9 + 0.40) for a, b in s] for i, s in enumerate(slots) if abs(-0.53 + i * 0.0558 + 0.18) > 0.05 and abs(-0.53 + i * 0.0558 - 0.40) > 0.05]
    p = panel(surf, [(-0.80, 0.0), (0.80, 0.0), (0.80, 1.0), (-0.80, 1.0)], "Paint", holes=holes, cols=[-0.6, -0.3, 0, 0.3, 0.6], want=(0, 0, 1), hem=(0.002, 0.014), hole_hem=(0.004, 0.004))
    under = sheet([[(x, y, z - 0.02 * abs(x)) for x in (-0.80, 0, 0.80)] for y, z in ((1.129, 1.180), (1.124, 1.135), (0.97, 1.135))], "Void", (0, -0.3, 1))
    return emit("Cowl", p, under)


def cab_shell():
    window = rounded([(-1.25, 1.268), (-0.545, 1.268), (-0.555, 1.655), (-1.25, 1.655)], [0, 0.045, 0.045, 0], 4)
    out = [(-0.196, 0.465), (-0.196, 1.752), (-1.2, 1.752)] + [(-1.2, p[1]) for p in ((0, 1.655),)] + window[1:-1][::-1] + [(-1.2, 1.268), (-1.2, 0.60), (-0.32, 0.60), (-0.30, 0.465)]
    # Rear wall behind the bed is plain, so rows stop mattering there.
    p = panel(cab, out, two_tone, rows=CREASES + [0.72, 0.84, 0.93] + BELT + [1.30, 1.5], cols=[-0.24, -0.2675, -0.295, -0.3225, -0.35, -0.75], want=(-1, -1, 0), hem=(0.003, 0.02), keep=lambda u, s: u < -1.195)
    return emit("Cab", both(p))


def roof_panel():
    c = [-1 + 2 * (0.5 - 0.5 * math.cos(math.pi * i / 16)) for i in range(17)]
    r = [-1 + 2 * (0.5 - 0.5 * math.cos(math.pi * i / 11)) for i in range(12)]
    g = [[roof(a, b) for a in c] for b in r]
    skin = sheet(g, "Paint", (0, 0, 1), 80)
    # Rain gutter along each side, and the drip lip over the rear window.
    path = [roof(-1, b) + V((-0.004, 0, -0.004)) for b in (0.96, 0.7, 0.4, 0, -0.4, -0.8, -0.98)]
    path = [side(0.905, 1.265) + V((-0.012, 0.006, 0)), side(0.70, 1.52) + V((-0.012, 0.006, 0.0)), side(0.535, 1.728) + V((-0.012, 0.008, 0.0))] + path[1:]
    n = [V((-0.8, 0, 0.6)).normalized()] * len(path)
    gutter = strip(path, n, [(-0.010, -0.006), (-0.011, 0.009), (-0.008, 0.009), (-0.004, 0.001), (0.004, 0.001), (0.008, 0.010), (0.011, 0.010), (0.011, -0.008)], "Paint", caps=True)
    # Five marker lamps would be a dually's; one plain seam strip keeps the back edge honest.
    lip = tube([roof(a, -1) + V((0, -0.002, -0.004)) for a in (-0.93, -0.5, 0, 0.5, 0.93)], 0.006, "Paint", 6)
    return emit("Roof", skin, both(gutter), lip)


def pillars():
    """Windscreen pillars: a pressed box from the wing up to the roof."""
    def ring_at(t):
        s = 1.215 + (1.752 - 1.215) * t
        y = 0.946 + (0.516 - 0.946) * t
        a = side(y, s) + V((0.002, 0, 0))  # edge by the door
        b = screen(-1, t) + V((-0.004, 0.0, 0.0))  # edge by the glass
        m = (a + b) / 2 + V((-0.012, 0.012, 0.006))
        q = [a, a.lerp(m, 0.5) + V((-0.007, 0.002, 0.003)), m, m.lerp(b, 0.5) + V((-0.001, 0.008, 0.003)), b]
        return q + [b + V((0.012, -0.030, -0.008)), a + V((0.035, -0.008, -0.004))]

    loops = [ring_at(t) for t in (-0.06, 0.15, 0.4, 0.65, 0.88, 1.03)]
    return emit("PillarAOut", both(loft(loops, "Paint", caps=False, angle=60)))


def windscreen():
    n = 14
    us = [-1 + 2 * i / n for i in range(n + 1)]
    ts = [i / 5 for i in range(6)]
    glass = sheet([[screen(u, t) for u in us] for t in ts], "Glass", (0, 1, 0.8), 80)
    inner = sheet([[screen(u, t) + V((0, -0.005, -0.004)) for u in us] for t in ts], "Glass", (0, -1, -0.8), 80)
    loop = [screen(u, 0) for u in us] + [screen(1, t) for t in ts[1:]] + [screen(u, 1) for u in us[-2::-1]] + [screen(-1, t) for t in ts[-2:0:-1]]
    nrm = [V((0.25 * p.x, 0.72, 0.66)).normalized() for p in loop]
    seal = strip(loop, nrm, [(-0.013, -0.008), (-0.013, 0.003), (-0.006, 0.0065), (0.006, 0.0065), (0.013, 0.003), (0.013, -0.008)], "Rubber", loop=True)
    band_ = sheet([[screen(u, t) + V((0, 0.001, 0.001)) for u in us] for t in (0.90, 0.995)], "GlassTint", (0, 1, 0.8), 80)
    return [emit("Windscreen", glass, inner), emit("WindscreenSeal", seal), emit("SunBand", band_)]


def rear_window():
    """Three panes: fixed sides, and a middle one that slides."""
    def at(x, z, o=0.0):
        return V((x, rear_y(z) + o, z))

    hole = rrect(1.255, 0.378, 0.045, 4)
    zc = 1.413
    loop = [at(x, z + zc, -0.002) for x, z in hole]
    n = [V((0, -1, 0.1)).normalized()] * len(loop)
    prof = [(-0.016, -0.020), (-0.016, 0.004), (-0.008, 0.008), (0.006, 0.008), (0.014, 0.003), (0.014, -0.020)]
    seal = strip(loop, n, prof, "Rubber", loop=True)
    face = look((0, rear_y(zc) + 0.010, zc), (0, -1, 0.102))
    parts = [seal]
    for s in (-1, 1):
        parts.append(box((0.016, 0.366, 0.016), face @ T((s * 0.205, 0, 0)), "PlasticBlack", 0.002))
    for s in (-1, 1):
        parts.append(box((1.24, 0.012, 0.022), face @ T((0, s * 0.180, -0.002)), "PlasticBlack", 0.002))
    glass = [box((0.405, 0.350, 0.004), face @ T((s * 0.415, 0, 0)), "Glass", 0.0) for s in (-1, 1)]
    emit("RearGlass", glass)
    emit("RearWindowFrame", parts)
    f2 = face @ T((0, 0, -0.010))
    pane = [box((0.40, 0.346, 0.004), f2, "Glass", 0.0)]
    pane += [box((0.012, 0.346, 0.010), f2 @ T((s * 0.197, 0, 0)), "PlasticBlack", 0.002) for s in (-1, 1)]
    pane.append(box((0.045, 0.022, 0.014), f2 @ T((0.165, 0, -0.008)), "PlasticBlack", 0.003))
    emit("RearSlider", pane, pivot=(0, rear_y(zc), zc), axis="x", axis_dir=(-1, 0, 0), move="slide", travel=0.38, use="rearwindow")


def liners():
    """Inside of the wheel openings and the wheel boxes in the bed."""
    o = []
    for c, deep, z0, z1 in ((AXLE_F, 0.52, 0.46, 0.46), (AXLE_R, 0.555, 0.48, 0.48)):
        prof = arch(c, z0, z1, 1.012, 14)
        skin = [min(0.952, -wing(y, z).x - 0.010) for y, z in prof]  # the outer edge follows the body
        rows = [[(-min(x, k), y, z) for k, (y, z) in zip(skin, prof)] for x in (0.952, 0.90, deep)]
        o.append(sheet(rows, "Underbody", lambda p, c=c: V((0, c - p.y, HUB - p.z))))
        wall = [(-deep, y, z) for y, z in prof]
        o.append(facing(soft(wall, [tuple(range(len(wall)))], "Underbody"), lambda p: V((-1, 0, 0))))
    return emit("WheelLiner", both(Mesh().add(o)))


def bed():
    top = 1.252
    pockets = [[(yc + a, 1.2205 + b) for a, b in rrect(0.074, 0.040, 0.006, 1)] for yc in (-0.47, -1.16, -1.98, -2.67)]
    fuel = [(a - 0.735, b + 0.845) for a, b in rrect(0.185, 0.165, 0.022, 3)]
    out = [(BED_F, top), (BED_F, 0.475)] + arch(AXLE_R, 0.475, 0.475) + [(BED_B, 0.475), (BED_B, top)]
    cols = [-0.6, -0.9, -1.2, -1.675, -2.1, -2.45, -2.7]
    lines = [band(AXLE_R, 1.07, 0.475), band(AXLE_R, 1.11, 0.475)]
    kw = dict(rows=ROWS + [1.225], cols=cols, lines=lines, want=(-1, 0, 0.3), hem=(0.004, 0.026), hole_hem=(0.002, 0.045))
    left = panel(wing, out, two_tone, holes=pockets + [fuel], **kw)
    right = panel(wing, out, two_tone, holes=pockets, **kw).mirrored()
    # Fuel door, with its own gap, finger notch and dark box behind
    door = panel(wing, [(a * 0.955 - 0.735, b * 0.95 + 0.845) for a, b in rrect(0.185, 0.165, 0.022, 3)], "PaintLower", want=(-1, 0, 0), hem=(0.002, 0.012), lift=-0.0005)
    emit("FuelDoor", door, pivot=(-0.965, -0.645, 0.845), axis="z", axis_dir=(0, 0, -1), open_deg=110)
    back = box((0.01, 0.22, 0.20), T((-0.925, -0.735, 0.845)), "Void", 0)
    # Rear posts
    lamp = [(a - 0.853, b + 0.915) for a, b in rrect(0.112, 0.390, 0.012, 2)]
    xo = lambda z: width(z) - taper(BED_B) if z < 1.07 else section(1.07 + 0.12 * math.asin(min(1, (z - 1.07) / 0.095)) / (math.pi / 2))[0] - taper(BED_B)  # noqa: E731
    zs = [0.48, 0.613, 0.625, 0.72, 0.86, 1.0, 1.012, 1.07, 1.12, 1.15, 1.161]
    rim = [(-xo(z), z) for z in zs] + [(-0.782, 1.161), (-0.782, 0.48)]
    posts = panel(lambda x, z: V((x, BED_B - 0.004, z)), rim, lambda x, z: "Paint" if z > 1.004 else "PaintLower", holes=[lamp], rows=[1.004], want=(0, -1, 0), hem=(0.004, 0.03), hole_hem=(0.002, 0.02))
    inside_post = box((0.02, 0.05, 0.42), T((-0.790, BED_B + 0.03, 0.945)), "Paint", 0.004)
    # Inner sides with a pressed step, over the wheel boxes
    prof = [(0.829, 1.148), (0.822, 1.122), (0.800, 1.105), (0.797, 1.02), (0.785, 1.005), (0.785, 0.90), (0.797, 0.885), (0.797, 0.765), (0.785, FLOOR_Z)]
    inner = sheet([[(-x, y, z) for x, z in prof] for y in (BED_F - 0.03, -1.2, -2.0, BED_B + 0.01)], "Paint", (1, 0, 0), 40)
    # Back of the lower outer skin, which shows from underneath
    lower_back = [sheet([[wing(y, z) + V((0.016, 0, 0)) for z in (0.485, 0.60, 0.76)] for y in (a, b)], "Underbody", (1, 0, 0)) for a, b in ((BED_F - 0.01, -1.165), (-2.185, BED_B + 0.01))]
    # Wheel boxes
    wb = arch(AXLE_R, 0.71, 0.71, 1.035, 14)
    wb = [(y, min(z, 0.935) + 0.02) for y, z in wb]
    rows = [[(-x, y, z) for y, z in wb] for x in (0.80, 0.590, 0.578)]
    rows += [[(-0.570, AXLE_R + (y - AXLE_R) * 0.975, FLOOR_Z - 0.01 + (z - FLOOR_Z + 0.01) * 0.955) for y, z in wb]]
    wheelbox = sheet(rows, "Paint", lambda p: V((0.3, p.y - AXLE_R, p.z - 0.5)), 50)
    cap = [V(p) for p in rows[-1]]
    wheelbox.add(facing(soft(cap, [tuple(range(len(cap)))], "Paint"), lambda p: V((1, 0, 0))))
    # Ribbed floor, bare on the crowns where loads have slid
    xs, mats = [], []
    n = 13
    for i in range(n):
        a = -0.785 + 1.57 * i / n
        p = 1.57 / n
        xs += [(a, 0), (a + p * 0.30, 0), (a + p * 0.42, 0.012), (a + p * 0.88, 0.012)]
        mats += ["Paint", "Paint", "BedSteel", "Paint"]
    xs.append((0.785, 0))
    ys = [BED_F - 0.02, -0.75, -1.35, -2.25, BED_B + 0.015]
    floor = loft([[(x, y, FLOOR_Z + h) for x, h in xs] for y in ys], lambda a, i: mats[i], closed=False, angle=35)
    floor = floor if floor.n[0][0].z > 0 else floor.flipped()
    # Front wall
    fw = lambda x, z: V((x, BED_F - 0.028 - 0.010 * (step(0.055, 0.075, z - FLOOR_Z) - step(0.34, 0.36, z - FLOOR_Z)) * (1 - step(0.70, 0.72, abs(x))) * step(0.04, 0.06, abs(abs(x) - 0.34) + 0.0), z))  # noqa: E731
    front = panel(fw, [(-0.80, FLOOR_Z), (0.80, FLOOR_Z), (0.80, 1.150), (-0.80, 1.150)], "Paint", rows=[0.79, 0.81, 1.075, 1.095], cols=[-0.72, -0.70, -0.40, -0.38, -0.30, -0.28, 0.28, 0.30, 0.38, 0.40, 0.70, 0.72], want=(0, -1, 0), hem=(0.001, 0.001))
    rail = box((1.66, 0.050, 0.030), T((0, BED_F - 0.012, 1.150)), "Paint", 0.006)
    outer = sheet([[(x, BED_F + 0.004, z) for x in (-0.9, 0.9)] for z in (0.55, 1.15)], "Paint", (0, 1, 0))
    # Cross sills under the floor
    sills = [box((1.50, 0.075, 0.050), T((0, y, FLOOR_Z - 0.032)), "Underbody", 0.005) for y in (-0.42, -0.95, -1.42, -1.95, -2.40, -2.76)]
    base = sheet([[(x, y, FLOOR_Z - 0.006) for x in (-0.80, 0.80)] for y in (BED_F, BED_B)], "Underbody", (0, 0, -1))
    # Tie-down hooks
    hooks = []
    for y in (-0.55, -1.05, -2.3):
        hooks.append(tube([(-0.795, y - 0.03, 0.96), (-0.770, y - 0.028, 0.955), (-0.762, y, 0.94), (-0.770, y + 0.028, 0.955), (-0.795, y + 0.03, 0.96)], 0.005, "Steel", 5, 6))
    wall_back = sheet([[(k * (wing(BED_F, s).x + 0.006), BED_F + 0.006, wing(BED_F, s).z - 0.006) for k in (1, -1)] for s in (0.49, 0.62, 0.72, 1.0, 1.07, 1.12, 1.16)], "PaintDark", (0, 1, 0))
    emit("Bed", left, right, back, both(Mesh().add(posts, lower_back, inside_post, inner, wheelbox, hooks)), front, wall_back, rail, outer)
    emit("BedFloor", floor, box((1.56, 0.030, 0.086), T((0, BED_B - 0.006, 0.702)), "PaintLower", 0.006))
    emit("BedUnder", sills, base)


def tailgate():
    y0, z0, z1 = BED_B - 0.008, 0.752, 1.158
    field = lambda x, z: step(0.0, 0.012, 0.600 - abs(x)) * step(0.0, 0.012, min(z - 0.800, 1.000 - 0.012 - z))  # noqa: E731

    def surf(x, z):
        bow = 0.010 * (1 - ((z - 0.95) / 0.25) ** 2)
        roll = 0.012 * step(1.10, 1.158, z)
        ledge_ = 0.008 * (step(0.84, 1.0, z) if z <= 1.0 else 1 - step(1.0, 1.012, z))
        return V((x, y0 - bow - ledge_ + roll + 0.007 * field(x, z), z))

    cols = [s * a for a in (0.588, 0.594, 0.600, 0.3) for s in (-1, 1)]
    handle = [(a, b + 1.078) for a, b in rrect(0.180, 0.064, 0.010, 2)]
    skin = panel(surf, rounded([(-0.768, z0), (0.768, z0), (0.768, z1), (-0.768, z1)], 0.008, 2), lambda x, z: "Paint" if z > 1.0 else "PaintLower", holes=[handle], rows=[0.800, 0.806, 0.812, 0.90, 0.976, 0.982, 0.988, 1.0, 1.012, 1.11], cols=cols, want=(0, -1, 0), hem=(0.004, 0.030), hole_hem=(0.002, 0.016))
    # Inside face, ribbed like the floor
    fi = lambda x, z: V((x, BED_B + 0.036 - 0.009 * step(0.0, 0.014, 0.05 - abs(((x + 0.785) % 0.262) - 0.131) + 0.02) * step(0.0, 0.014, min(z - 0.79, 1.08 - z)), z))  # noqa: E731
    cs = [i * 0.262 - 0.785 + 0.131 + d for i in range(6) for d in (-0.07, -0.056, 0.056, 0.07)]
    inner = panel(fi, [(-0.766, z0), (0.766, z0), (0.766, z1 - 0.004), (-0.766, z1 - 0.004)], "Paint", rows=[0.79, 0.804, 1.066, 1.08], cols=cs, want=(0, 1, 0), hem=(0.004, 0.018))
    f = look((0, y0 - 0.006, 1.078), (0, -1, 0))
    latch = [ring(rrect(0.196, 0.080, 0.014, 2), rrect(0.160, 0.046, 0.008, 2), 0.006, f, "PlasticBlack", 0.002, 0.024), box((0.17, 0.056, 0.004), f @ T((0, 0, -0.022)), "Void", 0), plate(rrect(0.150, 0.034, 0.006, 2), 0.006, f @ T((0, 0.004, -0.010)) @ R(-14, "X"), "PlasticBlack", 0.002)]
    rods = [box((0.012, 0.030, 0.040), T((s * 0.772, BED_B + 0.012, 1.10)), "Steel", 0.002) for s in (-1, 1)]
    pins = [box((0.012, 0.022, 0.030), T((s * 0.760, BED_B + 0.042, 1.075)), "Steel", 0.003) for s in (-1, 1)]
    emit("Tailgate", skin, inner, latch, rods, pins, pivot=(0, BED_B + 0.010, 0.755), axis="x", open_deg=90, use="tailgate")
    # Folding stays: the upper arm turns on the bed post, the lower arm joins it to the gate.
    for s, tag in ((-1, "L"), (1, "R")):
        x = s * 0.752
        L = 0.262
        hinge = V((x, BED_B + 0.010, 0.755))
        a, c = V((x, -2.690, 1.090)), V((x, BED_B + 0.046, 1.075))
        down = hinge + R(90, "X").to_3x3() @ (c - hinge)

        def elbow(e):
            """Where the arms meet when the gate end is at e: always the lower of the two answers."""
            d = e - a
            side_ = d.cross(V((1, 0, 0))).normalized() * math.sqrt(max(0, L * L - d.length_squared / 4))
            return min((a + d / 2 + side_, a + d / 2 - side_), key=lambda p: p.z)

        def turn(p, q):
            return math.degrees(math.atan2(p.y * q.z - p.z * q.y, p.y * q.y + p.z * q.z))

        j, j2 = elbow(c), elbow(down)
        for name, p, q, off, deg in (("TailgateStay_" + tag, a, j, 0, turn(j - a, j2 - a)), ("TailgateStayLow_" + tag, j, c, s * -0.006, turn(c - j, down - j2))):
            up = (q - p).normalized()
            bar = box((0.004, 0.018, (q - p).length + 0.018), look((p + q) / 2 + V((off, 0, 0)), up, (0, 1, 0)), "Steel", 0.0015)
            eye = lathe([(0.008, -0.004), (0.008, 0.004), (0, 0.005)], look(p + V((off - s * 0.002, 0, 0)), (-s, 0, 0)), "Steel", 8)
            low = name.startswith("TailgateStayLow")
            extra = {"parent_part": "TailgateStay_" + tag, "open_deg": deg - turn(j - a, j2 - a)} if low else {"open_deg": deg}
            emit(name, bar, eye, pivot=p, axis="x", **extra)
        emit("StayBracket", box((0.024, 0.040, 0.050), T((s * 0.768, a.y, a.z)), "Steel", 0.004))


def door_skin():
    """Left door: outer skin, inner shell and window channel. Returned as a mesh for the cabin to finish."""
    out = rounded([(0.955, 0.455), (0.955, 1.212), (0.925, 1.226), (0.504, 1.742), (-0.185, 1.742), (-0.185, 0.455)], [0.05, 0.02, 0.02, 0.04, 0.035, 0.025], 3)
    hole = rounded([(0.848, 1.232), (0.470, 1.696), (-0.140, 1.696), (-0.140, 1.232)], [0.018, 0.045, 0.035, 0.015], 3)
    pull = [(a - 0.105, b + 0.955) for a, b in rrect(0.150, 0.056, 0.012, 2)]
    skin = panel(side, out, two_tone, holes=[hole, pull], rows=ROWS + [1.45], cols=[0.2, 0.6], want=(-1, 0, 0), hem=(0.003, 0.036), hole_hem=(0.002, 0.018))

    def inner(y, s):
        x, z = section(s)
        k = step(0.98, 1.20, s)
        return V((-(0.846 * (1 - k) + (x - 0.040) * k), y, z))

    c = V((0.38, 1.05))
    shrink = lambda q, d: [tuple(V(p) + (c - V(p)).normalized() * d) for p in q]  # noqa: E731
    shell = panel(inner, shrink(out, 0.010), "Paint", holes=[hole], rows=[1.0, 1.05, 1.10, 1.15, 1.19, 1.21, 1.45], cols=[0.6], want=(1, 0, 0), hem=(0.003, 0.070), hole_hem=(0.002, 0.022))
    path = [side(y, s) + V((0.004, 0, 0)) for y, s in hole]
    seal = strip(path, [V((-0.97, 0, 0.24))] * len(path), [(-0.010, -0.010), (-0.010, 0.003), (-0.003, 0.006), (0.006, 0.004), (0.006, -0.010)], "Rubber", loop=True)
    path = [inner(y, s) - V((0.004, 0, 0)) for y, s in hole]
    seal2 = strip(path, [V((0.97, 0, -0.24))] * len(path), [(-0.008, -0.010), (-0.008, 0.002), (0.004, 0.003), (0.006, -0.010)], "Rubber", loop=True)
    return Mesh().add(skin, shell, seal, seal2), inner


def sidewall_trim():
    """Door posts, sill and seals: what shows when a door is open."""
    o = [
        box((0.110, 0.105, 0.70), T((-0.842, 1.022, 0.80)), "Paint", 0.008),  # hinge post
        box((0.085, 0.085, 0.72), T((-0.850, -0.243, 0.80)), "Paint", 0.008),  # lock post
        box((0.150, 1.24, 0.105), T((-0.842, 0.385, 0.505)), "Paint", 0.010),  # sill
        box((0.085, 1.06, 0.006), T((-0.838, 0.385, 0.561)), "Steel", 0),  # tread plate
        box((0.018, 0.016, 0.044), T((-0.850, -0.196, 0.86)), "Steel", 0.004),  # striker
    ]
    for z in (0.62, 0.98):
        o.append(tube([(-0.905, 0.962, z - 0.045), (-0.905, 0.962, z + 0.045)], 0.009, "Steel", 8))
        o.append(box((0.040, 0.050, 0.060), T((-0.885, 0.985, z)), "Paint", 0))
    o.append(box((0.105, 0.130, 0.060), T((-0.835, 1.000, 1.128)), "PaintDark", 0.004))  # closes the corner by the dash
    # Rubber flange standing in the shut line, so no daylight shows round a closed door
    edge = rounded([(0.960, 0.50), (0.960, 1.215), (0.930, 1.231), (0.509, 1.747), (-0.190, 1.747), (-0.190, 0.50)], [0, 0.02, 0.02, 0.04, 0.035, 0], 2)
    c = V((0.38, 1.10))
    rows = []
    for y, s in edge:
        q = (V((y, s)) - c).normalized() * 0.019
        rows.append([side(y + k * q.x, s + k * q.y) + V((0.030, 0, 0)) for k in (-1, 1)])
    o += [sheet(rows, "Rubber", (w, 0, 0)) for w in (-1, 1)]
    # Inside of the cab corner behind the lock post, seen past the edge of the door
    o.append(sheet([[cab(u, z) + V((0.012, 0.012, 0)) for u in (-0.196, -0.25, -0.30, -0.36, -0.42)] for z in (0.50, 0.80, 1.0, 1.10, 1.20, 1.30, 1.72)], "PaintDark", (1, 0.6, 0)))
    loop = [(-0.792, 0.955, 0.60), (-0.792, 0.960, 1.15), (-0.755, 0.80, 1.32), (-0.700, 0.545, 1.655), (-0.690, 0.40, 1.672), (-0.690, -0.12, 1.672), (-0.705, -0.195, 1.62), (-0.790, -0.205, 1.15), (-0.792, -0.200, 0.60)]
    o.append(tube(loop, 0.010, "Rubber", 5, smooth=False))
    return emit("DoorFrame", both(Mesh().add(o)))


def rust():
    """Rust where salt eats first: thin ragged patches just off the paint."""
    rng = random.Random(11)
    o = []

    def spot(surf, u, v, r, mat, flat=1.0, want=(-1, 0, 0), mirror=False, turn=0.0):
        n = 7
        co, si = math.cos(turn), math.sin(turn)
        pts = []
        for i in range(n):
            a, k = 2 * math.pi * i / n, r * rng.uniform(0.45, 1.25)
            x, y = math.cos(a) * k, math.sin(a) * k * flat
            pts.append((u + x * co - y * si, v + x * si + y * co))
        nrm = normal_at(surf, u, v)
        nrm = nrm if nrm.dot(V(want)) > 0 else -nrm
        vs = [surf(*p) + nrm * 0.0006 for p in pts] + [surf(u, v) + nrm * 0.0007]
        p = facing(soft(vs, [(i, (i + 1) % n, n) for i in range(n)], mat, 80), lambda q: V(want))
        o.append(p.mirrored() if mirror else p)

    def cluster(surf, u, v, turn, mirror, size):
        """One eaten patch with specks trailing along the edge."""
        spot(surf, u, v, size, "Rust", 0.5, mirror=mirror, turn=turn)
        for _ in range(4):
            d = rng.uniform(-3.2, 3.2) * size
            e = rng.uniform(-0.2, 0.9) * size
            spot(surf, u + math.cos(turn) * d - math.sin(turn) * e, v + math.sin(turn) * d + math.cos(turn) * e, size * rng.uniform(0.12, 0.38), "Rust", 0.7, mirror=mirror, turn=turn)

    edge = arch(AXLE_R, 0.50, 0.50, 1.022, 24)
    for i, mir, size in ((3, False, 0.016), (19, False, 0.022), (21, True, 0.018), (6, True, 0.012)):
        (y, z), (y2, z2) = edge[i], edge[i + 1]
        cluster(wing, y, z, math.atan2(z2 - z, y2 - y), mir, size)
    edge = arch(AXLE_F, 0.50, 0.50, 1.022, 24)
    for i, mir, size in ((20, False, 0.018), (22, True, 0.020)):
        (y, z), (y2, z2) = edge[i], edge[i + 1]
        cluster(wing, y, z, math.atan2(z2 - z, y2 - y), mir, size)
    for surf, y, mir, size in ((side, -0.08, False, 0.016), (side, 0.78, True, 0.013), (wing, -2.62, False, 0.020), (wing, -0.52, True, 0.015), (wing, 1.06, False, 0.012)):
        cluster(surf, y, 0.483, 0.0, mir, size)
    return emit("Wear", o)


def outside():
    wings()
    bonnet_panel()
    cowl()
    cab_shell()
    roof_panel()
    pillars()
    windscreen()
    rear_window()
    liners()
    bed()
    tailgate()
    sidewall_trim()
    rust()
