"""The load bay: floor, ribs, plywood, bulkhead, sliding door and rear doors with their fittings."""
import math
import random

from kit import spline

from van_body import *  # noqa: F403
from van_front import handle, hinge, hows_my_driving, number_plate, ribbed_lens
from van_kit import *  # noqa: F403
from van_shape import *  # noqa: F403
from van_wear import door_wear

FLOOR_Z = 0.665
BAY_F, BAY_B = 0.105, -2.560
PLY_X, PLY_T = 0.905, 0.012
PLY_TOP = 1.255
BOX_X, BOX_Z, BOX_L = 0.640, 0.930, 0.505  # wheel arch boxes
POSTS = (0.03, -0.55, -1.10, -1.72, -2.28)
BOWS = (-0.02, -0.55, -1.10, -1.72, -2.28)
STEP_X = 0.728
UP, DOWN = V((0, 0, 1)), V((0, 0, -1))


def under_roof(x, y, drop=0.012):
    p = roof(max(-0.985, min(0.985, x / ROOF_X)), y)
    return p - V((0, 0, drop))


def wall(y, z, d=0.012):
    """Inside of the left outer skin."""
    return side(y, z) + V((d, 0, 0))


def floor():
    p, h = 2 * STEP_X / 13, 0.011
    xs, mats = [], []
    for i in range(13):
        a = -STEP_X + p * i
        xs += [(a, 0), (a + p * 0.26, 0), (a + p * 0.34, h), (a + p * 0.92, h)]
        mats += ["Paint", "Paint", "BedSteel" if i % 3 != 1 else "Paint", "Paint"]
    xs.append((STEP_X, 0))
    a, b = AXLE_R + BOX_L * 0.94, AXLE_R - BOX_L * 0.94  # nothing crosses the wheel houses
    o = []
    for y0, y1, lim in ((BAY_F, a, 9), (a, b, BOX_X + 0.01), (b, BAY_B + 0.05, 9)):
        k = [i for i, (x, _) in enumerate(xs) if abs(x) < lim]
        row, m = [xs[i] for i in k], [mats[i] for i in k if i < len(mats)]
        if lim < 1:  # run on under the foot of each box
            row, m = [(-lim - 0.003, 0)] + row + [(lim + 0.003, 0)], ["Paint"] + m
        q = loft([[(x, y, FLOOR_Z - 0.011 + h) for x, h in row] for y in (y0, y1)], lambda r, i, m=m: m[i], closed=False, angle=35)
        o.append(q if q.n[0][0].z > 0 else q.flipped())
    z = FLOOR_Z - 0.011
    for x0, x1, y0, y1 in ((-0.93, -STEP_X, BAY_F, a), (-0.93, -STEP_X, b, BAY_B + 0.05), (STEP_X, 0.93, SLIDE_B + 0.02, a), (STEP_X, 0.93, b, BAY_B + 0.05)):
        o.append(flat([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], "Paint", UP))
    for y, e, h, d in ((SLIDE_B + 0.02, 0.93, z, 1), (BAY_F + 0.001, 0.86, 0.625, -1)):  # ends of the step well
        o.append(flat([(STEP_X, y, 0.56), (e, y, 0.56), (e, y, h), (STEP_X, y, h)], "Paint", (0, d, 0)))
    # Bolted sill plates, worn bright, at the rear and at the side step
    y = back(0, 0.62).y + 0.090
    sill = [[(x, a, b) for x in (-0.76, 0.76)] for a, b in ((BAY_B + 0.075, FLOOR_Z + 0.004), (BAY_B - 0.012, FLOOR_Z + 0.004), (y, FLOOR_Z - 0.004), (y, 0.628))]
    o.append(sheet(sill, "BedSteel", (0, -0.4, 1), 30))
    for i in range(9):
        o.append(screw(T((-0.68 + 0.17 * i, BAY_B + 0.03, FLOOR_Z + 0.0055)), 0.008))
    o.append(box((0.050, SLIDE_F - SLIDE_B - 0.06, 0.006), T((STEP_X - 0.018, (SLIDE_F + SLIDE_B) / 2, FLOOR_Z + 0.002)), "BedSteel", 0.002, "-z"))
    # Six tie-down rings in pressed dishes
    for sx in (-1, 1):
        for yy in (-0.35, -1.00, -2.38):
            if sx > 0 and yy == -0.35:
                yy = -0.42
            f = T((sx * 0.600, yy, FLOOR_Z + 0.001))
            o.append(lathe([(0.052, 0.0), (0.046, 0.0045), (0.034, 0.001), (0, 0.001)], f, ["Steel"] * 2 + ["Void"], 12))
            lay_ = [f @ V((0.026 * math.cos(a) * 1.0, 0.026 * math.sin(a), 0.006)) for a in (2 * math.pi * i / 8 for i in range(9))]
            o.append(tube(lay_, 0.0042, "Steel", 4, smooth=False, caps=False))
            o.append(box((0.024, 0.016, 0.007), f @ T((0, 0.028, 0.005)), "Steel", 0.002, "-z"))
    emit("BayFloor", o)
    u = [sheet([[(x, y, FLOOR_Z - 0.018) for x in (-0.94, STEP_X)] for y in (BAY_F, BAY_B + 0.02)], "Underbody", DOWN)]
    u += [box((1.57, 0.080, 0.055), T((-0.075, y, FLOOR_Z - 0.044)), "Underbody", 0, "+z") for y in (0.05, -0.45, -0.95, -2.10, -2.50)]
    emit("BayUnder", u)


def wheel_boxes():
    prof = [(1.0, 0.0), (0.985, 0.55), (0.90, 0.80), (0.72, 0.95), (0.45, 1.0), (0, 1.0)]
    loop = [(AXLE_R + BOX_L * a, FLOOR_Z - 0.012 + (BOX_Z - FLOOR_Z + 0.012) * b) for a, b in prof]
    loop += [(2 * AXLE_R - y, z) for y, z in reversed(loop[:-1])]
    c = V((0, AXLE_R, 0.70))
    ins = lambda k: [(AXLE_R + (y - AXLE_R) * k, FLOOR_Z - 0.012 + (z - FLOOR_Z + 0.012) * (1 - (1 - k) * 1.6)) for y, z in loop]  # noqa: E731
    rows = [[(-x, y, z) for y, z in ins(k)] for x, k in ((0.94, 1.0), (BOX_X + 0.030, 1.0), (BOX_X + 0.010, 0.985), (BOX_X, 0.955))]
    o = [sheet(rows, "Paint", lambda p: V((0.4, p.y - c.y, p.z - c.z)), 50)]
    o.append(flat(rows[-1], "Paint", (1, 0, 0)))
    for d in (-0.26, -0.13, 0, 0.13, 0.26):  # pressed beads fanning over the top
        path = [V((-0.90, AXLE_R + d, BOX_Z)), V((-0.72, AXLE_R + d, BOX_Z)), V((-BOX_X - 0.028, AXLE_R + d, BOX_Z - 0.0005))]
        o.append(strip(path, [UP] * 3, [(-0.020, 0.0005), (-0.010, 0.006), (0.010, 0.006), (0.020, 0.0005)], "Paint"))
        o.append(strip([V((-BOX_X, AXLE_R + d, 0.72)), V((-BOX_X, AXLE_R + d * 0.98, 0.895))], [V((1, 0, 0))] * 2, [(-0.020, 0.0005), (-0.010, 0.006), (0.010, 0.006), (0.020, 0.0005)], "Paint"))
    emit("WheelBox", both(Mesh().add(o)))


def ribs():
    """Bare steel above the plywood: outer skin seen from inside, posts, rails and roof bows."""
    o = []
    zs = [0.60, 0.95, 1.10, 1.25, 1.40, 1.55, 1.70, 1.80, 1.90]
    left = grid(lambda y, z: wall(y, z), [0.245, -0.4, -1.2, -1.9, -2.2, -2.44], zs, "Paint", (1, 0, 0))
    right = grid(lambda y, z: wall(y, z), [-0.84, -1.2, -1.9, -2.2, -2.44], zs, "Paint", (1, 0, 0)).mirrored()
    o += [left, right]
    posts = Mesh()

    def post(y, dent=None):
        q = []
        zz = [1.225, 1.45, 1.65, 1.86]
        if dent:
            zz = [1.225, dent - 0.085, dent, dent + 0.065, 1.65, 1.86]
        path = [wall(y, z, 0.013) - (V((0.013, 0.009, 0)) if z == dent else V((0, 0, 0))) for z in zz]
        nr = [normal_at(side, y, z) for z in zz]
        nr = [n if n.x > 0 else -n for n in nr]
        q.append(hat(path, nr, 0.085, 0.042, "Paint"))
        for z, h in ((1.38, 0.10), (1.56, 0.10), (1.73, 0.09)):
            i = max(k for k, a in enumerate(zz[:-1]) if a <= z)  # the post runs straight between its points, so the holes must too
            if dent and zz[i + 1] - zz[i] < 0.10:
                continue
            t = (z - zz[i]) / (zz[i + 1] - zz[i])
            d = (path[i + 1] - path[i]).normalized()
            n = nr[i].lerp(nr[i + 1], t)
            n = (n - d * n.dot(d)).normalized()
            q.append(patch(oval(0.036, h, 3), look(path[i].lerp(path[i + 1], t) + n * 0.0435, n), "Void"))
        return Mesh().add(q)

    for i, y in enumerate(POSTS):  # cargo has caught two of them
        posts.add(post(y, 1.47 if i == 1 else None))
        if y < SLIDE_B:
            posts.add(post(y, 1.455 if i == len(POSTS) - 1 else None).mirrored())
    o.append(posts)
    rail = [(0.045, 1.845), (0.075, 1.860), (0.090, 1.900), (0.070, 1.945)]
    for sx, y0 in ((-1, 0.30), (1, 0.30)):
        rows = [[V((sx * (flank(y, z) - d), y, z)) for d, z in rail] for y in (y0, -0.8, -1.7, -2.46)]
        o.append(sheet(rows, "Paint", (-sx, 0, -0.3), 50))
    # Waist rail behind the top edge of the plywood, and the steel load track screwed along it
    for sx, y0 in ((-1, 0.09), (1, -0.92)):
        w = [[V((sx * (flank(y, z) - d), y, z)) for d, z in ((0.013, 1.225), (0.052, 1.235), (0.052, 1.325), (0.013, 1.345))] for y in (y0, -1.3, -2.44)]
        o.append(sheet(w, "Paint", (-sx, 0, 0.2), 30))
        L = y0 + 2.42
        f = look((sx * (flank(-1.2, 1.29) - 0.053), y0 - L / 2, 1.290), (-sx, 0, 0.0))
        o.append(box((L - 0.02, 0.050, 0.004), f @ T((0, 0, 0.002)), "Steel", 0.001, "-z"))
        for i in range(int(L / 0.115)):
            o.append(quad(0.030, 0.014, f @ T((-L / 2 + 0.07 + i * 0.115, 0, 0.0045)), "Void"))
            if i % 3 == 0:
                o.append(screw(f @ T((-L / 2 + 0.128 + i * 0.115, 0, 0.0048)), 0.005, "Track"))
    us = [-0.80, -0.70, -0.55, -0.3, 0, 0.3, 0.55, 0.70, 0.80]
    o.append(sheet([[under_roof(x, y) for x in us] for y in (0.20, -0.5, -1.5, -2.3, -2.42, -2.48)], "Paint", DOWN, 60))
    for y in BOWS:
        path = [under_roof(x, y, 0.014) for x in us]
        o.append(hat(path, [V((-x * 0.25, 0, -1)).normalized() for x in us], 0.070, 0.030, "Paint"))
    # Rear corner posts and header, inside
    yj = lambda z: back(0, z).y + 0.092  # noqa: E731
    zz = (0.60, 0.95, 1.10, 1.30, 1.50, 1.70, 1.92)
    o.append(both(sheet([[V((-0.722, yj(z), z)), V((-0.785, yj(z) + 0.012, z)), wall(-2.42, z, 0.05), wall(-2.38, z, 0.013)] for z in zz], "Paint", (1, 0.6, 0), 40)))
    us = [-0.80, -0.5, 0, 0.5, 0.80]
    o.append(sheet([[V((x, yj(1.86), 1.862)) for x in us], [V((x, yj(1.86) + 0.035, 1.895)) for x in us], [under_roof(x, -2.40, 0.014) for x in us]], "Paint", (0, 1, -1), 40))
    emit("BayRibs", o)


def ply_panel(y0, y1, joint=None):
    """One wall of plywood on the left, notched round the wheel box."""
    n = 0.018
    out = [(y0, PLY_TOP), (y0, FLOOR_Z + 0.004), (AXLE_R + BOX_L + n, FLOOR_Z + 0.004), (AXLE_R + BOX_L * 0.985 + n, 0.83), (AXLE_R + BOX_L * 0.80, BOX_Z + 0.004 + n), (AXLE_R - BOX_L * 0.80, BOX_Z + 0.004 + n), (AXLE_R - BOX_L * 0.985 - n, 0.83), (AXLE_R - BOX_L - n, FLOOR_Z + 0.004), (y1, FLOOR_Z + 0.004), (y1, PLY_TOP)]
    surf = lambda y, z: V((-PLY_X - 0.0 * z, y, z))  # noqa: E731
    o = [panel(surf, out, "Plywood", want=(1, 0, 0), hem=(0.0008, PLY_T))]
    rng = random.Random(int(abs(y0) * 100) + 7)
    x = -PLY_X + 0.0006
    clear = lambda y, z: abs(y - AXLE_R) > BOX_L + 0.03 or z > BOX_Z + 0.04  # noqa: E731
    for _ in range(int((y0 - y1) * 34)):  # grain and scuffs run along the sheet
        L = rng.uniform(0.10, 0.42)
        y, z = rng.uniform(y1 + 0.03, y0 - L - 0.03), rng.uniform(FLOOR_Z + 0.03, PLY_TOP - 0.02)
        if not (clear(y, z) and clear(y + L, z) and clear(y + L / 2, z)):
            continue
        h, b = rng.uniform(0.0010, 0.0028), rng.uniform(-0.004, 0.004)
        o.append(flat([(x, y, z), (x, y + L * 0.5, z + b - h), (x, y + L, z), (x, y + L * 0.5, z + b + h)], "PlyGrain" if rng.random() < 0.75 else "PlyPale", (1, 0, 0)))
    for y in [y0 - 0.04 - i * (y0 - y1 - 0.08) / 6 for i in range(7)]:
        for z in (0.70, 1.215):
            if clear(y, z):
                o.append(screw(look((x + 0.0008, y, z), (1, 0, 0)), 0.0065))
    o.append(box((0.004, y0 - y1, 0.004), T((x + 0.0005, (y0 + y1) / 2, PLY_TOP - 0.001)), "PlyPale", 0, "-x"))
    if joint:
        zlow = BOX_Z + 0.03 if abs(joint - AXLE_R) < BOX_L else FLOOR_Z + 0.01
        o.append(flat([(x, joint - 0.0015, zlow), (x, joint + 0.0015, zlow), (x, joint + 0.0015, PLY_TOP), (x, joint - 0.0015, PLY_TOP)], "Void", (1, 0, 0)))
    return Mesh().add(o)


def plywood():
    o = [ply_panel(0.085, -2.40, -1.14), ply_panel(SLIDE_B - 0.075, -2.40).mirrored()]
    f = look((-PLY_X + 0.0012, -0.42, 1.085), (1, 0, 0))
    o += [text("MAX LOAD 2650 LB", 0.052, f, "Decal", bold=0.001), text("STRAP IT DOWN", 0.030, f @ T((0, -0.052, 0)), "Decal")]
    f = look((-PLY_X + 0.0012, -0.86, 0.90), (1, 0, 0)) @ R(6, "Z")
    o.append(text("fragile side", 0.036, f, "PlyGrain"))  # somebody's marker pen
    emit("Plywood", o)


def bulkhead():
    """Steel frame between cab and bay: ribbed sheet below, expanded metal above that the mirror sees through."""
    y = BAY_F - 0.005
    hw = lambda z: flank(0.1, max(z, 0.95)) - 0.150  # noqa: E731
    z0, zm, z1 = FLOOR_Z - 0.01, 1.185, 1.925
    poly = [(-hw(z0), z0), (hw(z0), z0)] + [(hw(z), z) for z in (0.95, zm, 1.45, 1.70, 1.86)] + [(0.70, z1 + 0.035), (0.3, z1 + 0.075), (-0.3, z1 + 0.075), (-0.70, z1 + 0.035)] + [(-hw(z), z) for z in (1.86, 1.70, 1.45, zm, 0.95)]
    o = [tube([(x, y, z) for x, z in poly + poly[:2]], 0.0145, "RackGrey", 5, smooth=False)]
    o.append(cyl((-hw(zm), y, zm), (hw(zm), y, zm), 0.0145, "RackGrey", 6))
    for x in (-0.28, 0.28):
        o.append(cyl((x, y, zm), (x, y, z1 + 0.07), 0.0120, "RackGrey", 6))
    # Sheet with pressed ribs, both faces
    prof, x = [], -hw(z0) + 0.012
    n = 11
    p = 2 * (hw(z0) - 0.012) / n
    for i in range(n):
        prof += [(x, 0), (x + p * 0.62, 0), (x + p * 0.70, 0.010), (x + p * 0.92, 0.010)]
        x += p
    prof.append((x, 0))
    for s in (-1, 1):
        o.append(sheet([[(a, y + s * 0.0015 - b, z) for a, b in prof] for z in (z0, zm)], "RackGrey", (0, s, 0), 30))
    # Expanded metal: two sets of slanting strands, each a thin strip seen from both sides
    win = [(x, z) for x, z in poly if z >= zm - 1e-6]
    a = math.radians(33)
    for sgn in (-1, 1):
        d, m = V((math.cos(a) * sgn, math.sin(a))), V((-math.sin(a) * sgn, math.cos(a)))
        for i in range(-22, 24):
            q = V((0, 1.55)) + m * (i * 0.046)
            ts = []
            for (x1, y1), (x2, y2) in zip(win, win[1:] + win[:1]):
                e, r = V((x2 - x1, y2 - y1)), V((x1, y1)) - q
                den = d.x * e.y - d.y * e.x
                if abs(den) < 1e-9:
                    continue
                t, u = (r.x * e.y - r.y * e.x) / den, (r.x * d.y - r.y * d.x) / den
                if 0 <= u <= 1:
                    ts.append(t)
            if len(ts) < 2 or max(ts) - min(ts) < 0.03:
                continue
            a0, a1 = q + d * min(ts), q + d * max(ts)
            w = m * 0.0017
            yy = y + sgn * 0.0012
            c = [(a0 - w), (a1 - w), (a1 + w), (a0 + w)]
            for s in (-1, 1):
                o.append(flat([(k.x, yy, k.y) for k in c], "RackGrey", (0, s, 0)))
    for x in (-0.62, -0.2, 0.2, 0.62):
        o.append(bolt((x, y - 0.012, z0 + 0.03), (0, -1, 0), 0.009, 0.006))
    # Load warning on the bay side
    f = look((0.42, y - 0.0125, 1.05), (0, -1, 0))
    o += [box((0.24, 0.10, 0.0008), f, "Sticker", 0, "-z"), box((0.24, 0.026, 0.0004), f @ T((0, 0.037, 0.0006)), "LampRed", 0, "-z"), text("WARNING", 0.020, f @ T((0, 0.0365, 0.0012)), "Sticker")]
    o += [text(t, 0.0130, f @ T((0, 0.010 - i * 0.020, 0.0008)), "Void") for i, t in enumerate(("SECURE ALL CARGO", "NO RIDERS"))]
    emit("Bulkhead", o)


# ---------------------------------------------------------------- doors
def latch_handle(f):
    """Inside release: black lever in a dished plate."""
    o = [ring(rrect(0.128, 0.066, 0.012, 2), rrect(0.108, 0.046, 0.008, 2), 0.005, f, "PlasticBlack", 0.0015, 0.006), quad(0.112, 0.050, f @ T((0, 0, -0.004)), "Void")]
    pull = tube([f @ V((-0.042, 0, 0.000)), f @ V((-0.028, 0, 0.009)), f @ V((0.046, 0.002, 0.011))], [0.008, 0.0090, 0.0075], "Chrome", 8, 5, flat=0.6)
    return Mesh().add(o), pull


def slide():
    a = [sliding_door()]
    f = look(side(0.085, 1.100), (-1, 0, 0.0))
    a += [handle(f), door_wear("slide")]
    # Roller arms: middle one reaching into the rail, lower one at the front foot, upper one at the front head
    a += [box((0.060, 0.110, 0.026), T((-0.938, SLIDE_B + 0.035, 0.965)), "Track", 0.004), lathe([(0.017, -0.012), (0.017, 0.012), (0, 0.012)], T((-0.945, SLIDE_B - 0.020, 0.965)), "Rubber", 10)]
    a += [box((0.090, 0.050, 0.018), T((-0.895, SLIDE_F - 0.10, 0.590)), "Track", 0.004), box((0.070, 0.050, 0.016), T((-0.800, SLIDE_F - 0.10, 1.862)), "Track", 0.004)]
    for z in (0.90, 1.55):  # guide wedges on the closing edge
        a.append(box((0.030, 0.014, 0.060), T((-(flank(0.2, z) - 0.060), SLIDE_F - 0.006, z)), "PlasticBlack", 0.004))
    a.append(box((0.034, 0.016, 0.085), T((-0.905, SLIDE_F - 0.006, 1.10)), "Steel", 0.003))
    # Rods to the rear latch, seen through the cut-outs
    a.append(cyl((-0.900, SLIDE_F - 0.13, 1.095), (-0.900, SLIDE_B + 0.10, 0.99), 0.0045, "Steel", 5))
    g = look((-0.8830, 0.020, 1.115), (1, 0, 0))
    plate_, pull = latch_handle(g)
    a.append(plate_)
    g2 = look((-0.8825, -0.56, 1.110), (1, 0, 0))
    a += [box((0.190, 0.050, 0.0008), g2, "Sticker", 0, "-z"), text("PUSH TO LATCH", 0.019, g2 @ T((0, 0.009, 0.001)), "Void"), quad(0.150, 0.006, g2 @ T((0, -0.013, 0.001)), "LampRed")]
    door = Mesh().add(a)
    # Two wooden slats bolted across the lower frame, against shifting boxes
    for z in (0.725, 0.950):
        door.add(box((0.014, 0.94, 0.075), T((-0.868, (SLIDE_F + SLIDE_B) / 2, z)), "Plywood", 0.002))
        for y in (0.10, -0.30, -0.70):
            door.add(lathe([(0.009, 0), (0.007, 0.003), (0, 0.004)], look((-0.861, y, z), (1, 0, 0)), "Steel", 8))
    kw = dict(pivot=(0.99, (SLIDE_F + SLIDE_B) / 2, 1.2), axis="y", axis_dir=SLIDE_DIR, move="slide", travel=SLIDE_RUN * SLIDE_DIR.length)
    fix = turn_text(door)
    emit("Door_RR", fix, **kw)
    p = g @ V((0.042, 0, 0))
    emit("Door_RR.Handle", pull.mirrored(), pivot=(-p.x, p.y, p.z), axis="z", axis_dir=(0, 0, -1), use="door4", parent_part="Door_RR")


def turn_text(m):
    """Mirror a left-hand part to the right without reversing its lettering: stickers are flipped in place first."""
    o = Mesh()
    flips = {"Void", "LampRed"}
    y0 = -0.56
    b = Mesh()
    b.v, b.f, b.m, b.n = list(m.v), list(m.f), list(m.m), list(m.n)
    for i, (q, mat) in enumerate(zip(m.f, m.m)):
        c = sum((m.v[k] for k in q), V((0, 0, 0))) / len(q)
        if mat in flips and abs(c.y - y0) < 0.10 and abs(c.z - 1.11) < 0.03 and c.x > -0.8830:
            ids = []
            for k in q:
                v = m.v[k]
                b.v.append(V((v.x, 2 * y0 - v.y, v.z)))
                ids.append(len(b.v) - 1)
            b.f[i] = tuple(ids[::-1])
            b.n[i] = m.n[i][::-1]
    o.add(b)
    return o.mirrored()


def rear_doors():
    yb = back(0, 1.15).y
    for tag, s in (("BR", 1), ("BL", -1)):
        turn = (lambda q: q) if s > 0 else (lambda q: q.mirrored())
        shell, glass = back_door(pull=s > 0)
        a = [turn(shell)]
        for z in (0.800, 1.500):
            a.append(turn(hinge(z)[0]))
        # Weather strip up the closing edge, latches top and bottom, check strap
        fr = lambda x, z, d=0.0525: look(back(x, z) + V((0, d, 0)), (0, 1, -0.02))  # noqa: E731
        fit = [box((0.026, 0.055, 0.030), T(back(0.045, z) + V((0, 0.030, 0))), "Steel", 0.004) for z in (0.632, 1.872)]
        fit += [cyl(back(0.055, 0.66) + V((0, 0.046, 0)), back(0.055, 1.05) + V((0, 0.046, 0)), 0.0045, "Steel", 5), cyl(back(0.055, 1.16) + V((0, 0.056, 0)), back(0.055, 1.86) + V((0, 0.056, 0)), 0.0045, "Steel", 5)]
        fit.append(box((0.008, 0.16, 0.022), T(back(0.708, 1.12) + V((0, 0.105, 0))) @ R(8, "Z"), "Steel", 0.002))
        for x, z in ((0.075, 1.245), (0.70, 1.245), (0.075, 0.66), (0.70, 0.66)):
            fit.append(lathe([(0.007, 0), (0.006, 0.002), (0, 0.003)], fr(x, z, 0.053), "Steel", 6))
        a += [turn(Mesh().add(fit)), turn(door_wear("back"))]
        kw = dict(pivot=(s * (BACK_X - 0.0035), yb - 0.011, 1.15), axis="z", axis_dir=(0, 0, s), open_deg=150)
        if s > 0:
            a.append(handle(look(back(0.108, 1.105), (0, -1, 0.0)) @ T((0, 0, 0))))
            lip = [back(-0.006, z) + V((0, -0.0035, 0)) for z in (0.62, 0.95, 1.10, 1.30, 1.50, 1.70, 1.885)]
            a.append(strip(lip, [V((0, -1, 0.05)).normalized()] * 7, [(-0.009, -0.002), (-0.008, 0.0015), (0.008, 0.0015), (0.009, -0.002)], "Rubber"))
            a.append(strip([p + V((0.006, 0.050, 0)) for p in lip], [V((0, 1, 0))] * 7, [(-0.020, 0), (0.020, 0)], "Rubber"))
            a.append(hows_my_driving())
        else:
            p = back(-0.375, 0.790)
            f = look(p + V((0, -0.006, 0)), BACK_)
            a += number_plate(f)
            a.append(box((0.325, 0.172, 0.005), f @ T((0, 0, -0.003)), "PlasticBlack", 0.002))
            a.append(box((0.11, 0.034, 0.030), f @ T((0, 0.108, 0.014)), "PlasticBlack", 0.006))
            emit("LampPlate", box((0.080, 0.022, 0.004), f @ T((0, 0.0895, 0.016)) @ R(90, "X"), "LampPlate", 0.001), pivot=p, axis="z", parent_part="Door_BL")
        emit("Door_" + tag, a, **kw)
        emit(f"Door_{tag}.Glass", turn(glass), **kw)
        if s > 0:
            g = fr(0.165, 1.205, 0.054)
            pl, pull = latch_handle(g)
            emit("Door_BR.Latch", pl, **kw)
            q = g @ V((-0.042, 0, 0))
            emit("Door_BR.Handle", pull, pivot=q, axis="z", axis_dir=(0, 0, 1), use="tailgate", parent_part="Door_BR")


BACK_ = V((0, -1, 0))


# ---------------------------------------------------------------- things carried
def blanket(f, w, d, h, mat, rng):
    """Folded moving blanket: soft slab with a rolled fold in front and stitched diamonds."""
    loops = []
    for z, k in ((0, 0.97), (h * 0.25, 1.0), (h * 0.72, 1.0), (h, 0.955)):
        loops.append([V((a * k + rng.uniform(-0.003, 0.003), b * k + rng.uniform(-0.003, 0.003), z + (0.004 * math.sin(a * 17 + b * 9) if z else 0))) for a, b in rrect(w, d, 0.030, 3)])
    o = [loft(loops, mat, angle=75, frame=f)]
    for i in range(1, 3):  # folded edges on the front
        o.append(tube([f @ V((-w * 0.46, -d / 2 - 0.001, h * i / 3)), f @ V((0, -d / 2 - 0.003, h * i / 3 + 0.003)), f @ V((w * 0.46, -d / 2 - 0.001, h * i / 3))], 0.0024, "Piping", 3, 4))
    return Mesh().add(o)


def carried():
    rng = random.Random(5)
    o = []
    z = BOX_Z + 0.006
    for i, m in enumerate(("Quilt", "QuiltGreen", "Quilt")):
        o.append(blanket(T((-0.775 + 0.006 * i, AXLE_R + 0.03 - 0.012 * i, z)) @ R(-90 + (3, -4, 2)[i], "Z"), 0.60 - 0.02 * i, 0.235, 0.050, m, rng))
        z += 0.050
    emit("Blankets", o)
    # Ratchet strap hung on the load track, its hook in a slot
    s = []
    p = V((-(flank(-0.83, 1.29) - 0.062), -0.83, 1.285))
    web = [p + V(q) for q in ((0.004, 0.03, 0.0), (0.016, 0.028, -0.10), (0.018, 0.018, -0.26), (0.018, 0.0, -0.315), (0.018, -0.018, -0.26), (0.016, -0.028, -0.10), (0.004, -0.03, 0.0))]
    web = spline(web, 13)
    s.append(strip(web, [V((0, a.y - p.y, a.z - p.z + 0.16)).normalized() for a in web], [(-0.0125, 0), (-0.0125, 0.0022), (0.0125, 0.0022), (0.0125, 0)], "StrapOrange"))
    s.append(strip(web, [-V((0, a.y - p.y, a.z - p.z + 0.16)).normalized() for a in web], [(-0.0125, 0), (0.0125, 0)], "StrapOrange"))
    s.append(tube([p + V((-0.004, 0, 0.012)), p + V((0.022, 0, 0.012)), p + V((0.026, 0, -0.012)), p + V((0.022, 0, -0.024))], 0.0050, "Steel", 6, 7))
    r = T(p + V((0.020, 0.030, -0.150)))
    s += [box((0.034, 0.016, 0.110), r, "Steel", 0.003), box((0.042, 0.020, 0.030), r @ T((0, 0.004, 0.045)), "Steel", 0.004), cyl(r @ V((-0.023, 0.002, -0.020)), r @ V((0.023, 0.002, -0.020)), 0.011, "Steel", 8)]
    emit("Strap", s)
    # Extinguisher in its bracket by the side door
    e = T((-0.842, -0.060, 0.720))
    x = [lathe([(0.040, 0), (0.046, 0.006), (0.046, 0.235), (0.038, 0.262), (0.018, 0.275), (0.016, 0.292), (0, 0.292)], e, "ExtRed", 12, 40)]
    x += [box((0.030, 0.050, 0.020), e @ T((0.004, 0, 0.305)), "Steel", 0.003), box((0.075, 0.016, 0.008), e @ T((0.026, 0, 0.325)) @ R(-12, "Y"), "PlasticBlack", 0.002), tube([e @ V((0, -0.020, 0.300)), e @ V((0.012, -0.050, 0.27)), e @ V((0.012, -0.052, 0.16))], 0.007, "Rubber", 6, 6)]
    x.append(box((0.012, 0.106, 0.022), e @ T((-0.050, 0, 0.13)), "Steel", 0.002))
    x.append(lathe([(0.0475, 0.120), (0.0475, 0.140)], e, "Steel", 16))
    f = e @ look((0.0466, 0, 0.19), (1, 0, 0))
    x += [box((0.040, 0.052, 0.0006), f, "Sticker", 0, "-z"), text("ABC", 0.015, f @ T((0, 0.008, 0.0008)), "LampRed"), quad(0.030, 0.003, f @ T((0, -0.008, 0.0008)), "Void")]
    emit("Extinguisher", x)
    # Loom along the roof rail to the lamp
    w = [under_roof(-0.70, 0.05, 0.03), under_roof(-0.72, -0.5, 0.050), under_roof(-0.72, -1.06, 0.050), under_roof(-0.55, -1.145, 0.022), under_roof(-0.2, -1.145, 0.020), under_roof(-0.06, -1.14, 0.030)]
    emit("BayLoom", tube(w, 0.0055, "Loom", 5, 14))


def bay_lamp():
    p = under_roof(0, -1.10, 0.0445)
    f = T(p) @ R(180, "X")
    emit("DomeBase", ring(rrect(0.170, 0.090, 0.014, 2), rrect(0.146, 0.066, 0.010, 2), 0.012, f, "Chrome", 0.003, 0.0), box((0.014, 0.008, 0.008), f @ T((0.062, 0, 0.022)), "PlasticBlack", 0.0015))
    emit("LampDome", ribbed_lens(0.146, 0.066, f, "LampDome", 10, 0.0025, 0.018), use="dome")


def load_bay():
    floor()
    wheel_boxes()
    ribs()
    plywood()
    bulkhead()
    slide()
    rear_doors()
    carried()
    bay_lamp()
