"""Small and open buildings: sheds, stands, tanks and yards."""
import math

import buildings_parts as p

from buildings_kit import rect
from buildings_works import drum, pallet


def wheel(b, x, y, z, r, w, side, mat="Ironwork", hub="Zinc", sides=12):
    """Upright wheel whose outer face looks to side (+1 = +x). z is the ground."""
    with b.at(x, y, z + r, 90 * side, 90):
        b.lathe(mat, [(r * 0.86, 0.0), (r, w * 0.14), (r, w * 0.86), (r * 0.86, w), (r * 0.56, w * 0.94)], sides=sides, caps=False)
        b.lathe(hub, [(r * 0.56, w * 0.94), (r * 0.30, w * 0.78), (0.0, w * 0.84)], sides=8, caps=False)


def heap(b, x, y, r, h, mat="Yard", seed=0, sides=14, z=0.0, ground=-0.4, squash=1.0):
    """Pile of loose stone at its natural slope, a little lumpy."""
    import random

    rng = random.Random(seed)
    rings = [(1.05, ground - z), (1.0, 0.0), (0.72, 0.30), (0.40, 0.66), (0.14, 0.93)]
    pts = []
    for k, (f, v) in enumerate(rings):
        row = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            q = f * (1 + (rng.uniform(-0.07, 0.07) if k < 4 else 0))
            row.append((x + r * q * math.cos(a), y + r * q * math.sin(a) * squash, z + (v * h + rng.uniform(-0.03, 0.03) * h if k > 1 else (v if k == 0 else 0))))
        pts.append(row)
    top = (x, y, z + h)
    for lo, hi in zip(pts, pts[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            b.face(mat, [lo[i], lo[j], hi[j], hi[i]], out=(lo[i][0] + lo[j][0] - 2 * x, lo[i][1] + lo[j][1] - 2 * y, r), smooth=True)
    for i in range(sides):
        j = (i + 1) % sides
        b.face(mat, [pts[-1][i], pts[-1][j], top], out=(0, 0, 1), smooth=True)


def beam(b, mat, a, c, w=0.12, d=None):
    """Straight square timber or steel section between two points."""
    b.tube(mat, [a, c], w * 0.7, 4, False)


# ---------------------------------------------------------------- county highway garage
def plow_truck(b, x, y, z):
    """Front of a county dump truck with its plow on, in from the cold."""
    m = "Accent"
    b.box(m, x - 0.72, x + 0.72, y + 0.95, y + 2.2, z + 0.95, z + 1.72, "-z+y")
    b.box("Zinc", x - 0.62, x + 0.62, y + 0.93, y + 0.95, z + 1.02, z + 1.62, "+y")
    for i in range(6):
        b.box("Dark", x - 0.56, x + 0.56, y + 0.92, y + 0.93, z + 1.07 + i * 0.09, z + 1.11 + i * 0.09, "+y-x+x")
    b.box(m, x - 1.12, x + 1.12, y + 2.2, y + 3.6, z + 0.8, z + 1.95, "-z")
    b.box("Dark", x - 1.05, x + 1.05, y + 2.32, y + 3.5, z + 1.95, z + 2.6, "-z+z")
    b.box(m, x - 1.12, x + 1.12, y + 2.22, y + 3.6, z + 2.6, z + 2.75, "")
    for s in (-1, 1):
        b.box(m, *sorted((x + s * 1.12, x + s * 1.0)), y + 2.22, y + 2.36, z + 1.95, z + 2.6, "-z+z")
        b.box(m, *sorted((x + s * 0.72, x + s * 1.18)), y + 1.1, y + 2.2, z + 1.05, z + 1.18, "")
        wheel(b, x + s * 0.80, y + 1.62, z, 0.52, 0.30, s)
        with b.at(x + s * 0.88, y + 1.08, z + 1.32, 0, 90):
            b.lathe("Letters", [(0.10, 0.0), (0.10, 0.03), (0.0, 0.05)], sides=8, caps=False)
        b.box("SafetyYellow", x + s * 0.9 - 0.06, x + s * 0.9 + 0.06, y + 2.8, y + 2.95, z + 2.75, z + 2.9, "-z")
    b.box(m, x - 1.18, x + 1.18, y + 3.75, y + 6.0, z + 1.2, z + 2.7, "-z")
    # curved blade
    n = 5
    arc = [(y + 0.16 + 0.34 * math.sin(math.pi * (0.10 + 0.72 * i / n)), z + 0.06 + 1.0 * i / n) for i in range(n + 1)]
    for (ya, za), (yb, zb) in zip(arc, arc[1:]):
        b.face("SafetyYellow", [(x - 1.55, ya, za), (x + 1.55, ya, za), (x + 1.55, yb, zb), (x - 1.55, yb, zb)], out=(0, -1, 0), smooth=True)
    for u in (-1.5, -0.75, 0, 0.75, 1.5):
        b.box("Ironwork", x + u - 0.03, x + u + 0.03, y + 0.52, y + 0.64, z + 0.1, z + 1.02, "-y")


def county_garage(b):
    """County highway garage of about 1965: green ribbed steel on block, six truck doors, office at the end."""
    X, Y0, Y1, G, eave = 16.45, -6.95, 7.55, 0.06, 6.15
    low, bw, bh = 1.25, 3.65, 4.45
    bays = [-14.1 + i * 4.62 for i in range(6)]
    b.colour("Tin", (92, 128, 104))
    b.colour("Block", (206, 206, 196))
    b.colour("Trim", (222, 222, 214))
    b.colour("Door", (52, 82, 64))
    b.colour("Fascia", (50, 78, 62))
    b.colour("Accent", (196, 96, 34))
    b.colour("Room", (158, 160, 150))
    b.same = {"Deck": "Stonework", "Brick": "Block"}
    clear = [(x - bw / 2 - 0.15, x + bw / 2 + 0.15, 0, bh + 0.35) for x in bays]
    ox = 11.4
    b.part("Front")
    with b.at(0, Y0, 0):
        man = p.door(b, 12.55, G, 1.0, 2.12, "half", "Door", casing=0.08, lit=True, head=False)
        win = p.masonry_window(b, 14.85, 1.05, 1.9, 1.35, ((2, 1), (2, 1)), "blind", lit=True)
        hs = [rect(x - bw / 2, x + bw / 2, G, bh) for x in bays] + [man, win]
        part = lambda h, lo, hi: [(x, min(max(z, lo), hi)) for x, z in h]
        for m, lo, hi, y in (("Block", -1.5, low, 0), ("Tin", low, eave + 0.1, -0.02)):
            cut = [q for q in (part(h, lo, hi) for h in hs) if max(z for _, z in q) - min(z for _, z in q) > 0.01]
            b.sheet(m, rect(-X, X, lo, hi), cut, y, 0.0, [("Block", 0.5)] if m == "Block" else ())
        p.ribs(b, "Tin", -X, X, low, eave + 0.1, -0.02, 0.75, clear + [(11.9, 16.0, 0, 2.6), (11.4, 16.4, 3.2, 4.5)])
        p.corner_boards(b, -X, X, low, eave, 0.12, 0.06)
        for i, x in enumerate(bays):
            a, c = x - bw / 2, x + bw / 2
            if i != 2:
                p.rollup_door(b, x, G, bw, bh - G, 5, (2,), "Trim", deep=0.20)
                b.face("Dark", [(a, 0.25, 1.6), (c, 0.25, 1.6), (c, 0.25, 2.9), (a, 0.25, 2.9)], out=(0, -1, 0))
            p.lining(b, "Trim", a, c, G, bh, -0.02, 0.24)
            for s, u in ((1, a), (-1, c)):
                b.box("Trim", *sorted((u, u - s * 0.12)), -0.07, 0, G, bh, "+y-z")
                b.box("SafetyYellow", *sorted((u - s * 0.03, u - s * 0.22)), -0.35, -0.10, -0.3, 1.05, "-z")
            b.box("Trim", a - 0.12, c + 0.12, -0.07, 0, bh, bh + 0.15, "+y")
            b.box("White", x - 0.2, x + 0.2, -0.05, 0, bh + 0.28, bh + 0.68, "+y")
            b.text("Letters", str(i + 1), x, bh + 0.48, 0.28, -0.055, "Arial Bold.ttf")
            if i in (0, 3, 5):
                k = x - 2.31 if i else x + 2.31
                p.gooseneck(b, k, 5.2, out=0.6, reach=7.0)
        b.colour("Letters", (40, 44, 42))
        p.place(b, "highway", 11.55, 3.25, -0.05, 0.05, "Trim", 1.22)
        p.jar_lamp(b, 13.35, 2.3)
    b.part("Inside")
    with b.at(0, Y0, 0):
        x, d = bays[2], 9.5
        a, c = x - 2.2, x + 2.2
        p.interior(b, a, c, 0.24, d, G, 5.2, floor="Stonework")
        b.face("Room", [(a, 0.25, bh), (c, 0.25, bh), (c, 0.25, 5.2), (a, 0.25, 5.2)], out=(0, 1, 0))
        plow_truck(b, x, 0.75, G)
        for y in (1.8, 5.0):
            p.tube_light(b, x - 0.8, x + 0.8, y, 5.18)
        b.light(x, 1.6, 4.4, 8.5, (240, 244, 232))
    b.part("Walls")
    ridge = eave + 1.2
    cy, hd = (Y0 + Y1) / 2, (Y1 - Y0) / 2
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, cy, 0, turn):
            us = (-4.4, 0.0, 4.4)
            hs = [p.masonry_window(b, u, 1.7, 2.0, 1.2, ((3, 1), (3, 1)), "none", lit=(s > 0 and u == us[0])) for u in us]
            b.sheet("Block", rect(-hd, hd, -1.5, low), (), 0, 0.0, [("Block", 0.5)])
            b.sheet("Tin", [(-hd, low), (hd, low), (hd, eave + 0.1), (0, ridge + 0.1), (-hd, eave + 0.1)], hs, -0.02)
            p.ribs(b, "Tin", -hd, hd, low, eave + 0.1, -0.02, 0.75, [(u - 1.1, u + 1.1, 1.5, 3.0) for u in us])
            p.corner_boards(b, -hd, hd, low, eave, 0.12, 0.06)
            if s < 0:
                p.meter_and_mast(b, 6.2, 1.6, 5.6)
    with b.at(0, Y1, 0, 180):
        us = (-13.0, -8.0, -3.0, 3.0, 8.0, 13.0)
        hs = [p.masonry_window(b, u, 1.7, 2.0, 1.2, ((3, 1), (3, 1)), "none") for u in us]
        d = p.door(b, 0.0, G, 1.0, 2.1, "plank", "Door", casing=0.08, head=False)
        b.sheet("Block", rect(-X, X, -1.5, low), [[(x, min(z, low)) for x, z in d]], 0, 0.0, [("Block", 0.5)])
        b.sheet("Tin", rect(-X, X, low, eave + 0.1), hs + [[(x, max(z, low)) for x, z in d]], -0.02)
        p.ribs(b, "Tin", -X, X, low, eave + 0.1, -0.02, 0.75, [(u - 1.1, u + 1.1, 1.5, 3.0) for u in us] + [(-0.6, 0.6, 0, 2.4)])
        p.corner_boards(b, -X, X, low, eave, 0.12, 0.06)
        p.jar_lamp(b, 0.85, 2.4)
        for i in range(4):
            drum(b, 5.0 + i * 0.64, -0.32, 0, ("PoleBlue", "Ironwork", "Ironwork", "SafetyYellow")[i])
    b.part("Roof")
    e = 0.30
    zl = eave + 0.14 - e * 1.2 / hd
    for s in (-1, 1):
        y = cy + s * (hd + e)
        b.face("Tin", [(-X - 0.2, y, zl), (X + 0.2, y, zl), (X + 0.2, cy, ridge + 0.14), (-X - 0.2, cy, ridge + 0.14)], out=(0, s, 4))
        b.box("Fascia", -X - 0.2, X + 0.2, *sorted((y, y - s * 0.03)), zl - 0.2, zl, "+z")
        b.face("Trim", [(-X - 0.2, y, zl - 0.2), (X + 0.2, y, zl - 0.2), (X + 0.2, cy + s * hd, zl - 0.2), (-X - 0.2, cy + s * hd, zl - 0.2)], out=(0, 0, -1))
        for q in (-1, 1):
            x = q * (X + 0.2)
            b.face("Fascia", [(x, y, zl - 0.2), (x, y, zl), (x, cy, ridge + 0.14), (x, cy, ridge - 0.08)], out=(q, 0, 0))
            b.face("Trim", [(x, y, zl - 0.2), (q * X, y, zl - 0.2), (q * X, cy, ridge - 0.08), (x, cy, ridge - 0.08)], out=(0, 0, -1))
    for x in (-9.0, 0.0, 9.0):
        b.lathe("Zinc", [(0.3, ridge), (0.3, ridge + 0.22), (0.42, ridge + 0.25), (0.0, ridge + 0.36)], x, cy, 8, caps=False)
    b.face("Stonework", [(-X, -8.05, 0.02), (ox, -8.05, 0.02), (ox, Y0 + 0.24, G), (-X, Y0 + 0.24, G)], out=(0, 0, 1))
    b.box("Stonework", ox, X, Y0 - 1.1, Y0, -0.5, G, "+y-z")
    for i, x in enumerate((9.6 + 1.9, 11.9 - 0.0)):  # cones by the office
        b.box("Ironwork", x - 0.17, x + 0.17, -7.6, -7.26, G, G + 0.04, "-z")
        b.lathe("Accent", [(0.13, G + 0.04), (0.03, G + 0.68), (0.0, G + 0.69)], x, -7.43, 7, caps=False)
    b.solid(-X, bays[2] - bw / 2, Y0, Y1, -1.5, ridge)
    b.solid(bays[2] + bw / 2, X, Y0, Y1, -1.5, ridge)
    b.solid(bays[2] - bw / 2, bays[2] + bw / 2, Y0 + 0.9, Y1, -1.5, ridge)


def salt_shed(b):
    """County salt shed: concrete push walls, boarded above, open to the yard, a mountain of road salt inside."""
    X, Y0, Y1, eave, ridge = 9.35, -9.35, 9.45, 5.6, 12.05
    wall = 2.7
    b.colour("Barnboard", (214, 206, 196))
    b.same = {"Deck": "Stonework"}
    b.colour("Timber", (112, 92, 72))
    b.colour("Yard", (250, 248, 244))
    pitch = (ridge - eave) / X
    zz = lambda x: ridge - abs(x) * pitch
    b.part("Shell")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, (Y0 + Y1) / 2, 0, turn):
            h = (Y1 - Y0) / 2
            b.sheet("Stonework", rect(-h, h, -1.5, wall), (), 0, 0.3)
            b.sheet("Barnboard", rect(-h, h, wall, eave), (), 0.06)
            b.box("Timber", -h, h, -0.02, 0.06, wall, wall + 0.14, "+y-z")
            for i in range(6):
                u = -h + 2 * h * i / 5
                b.box("Stonework", max(-h, u - 0.2), min(h, u + 0.2), -0.28, 0, -1.2, wall - 0.2, "+y-z")
        x = s * (X - 0.32)
        b.face("Stonework", [(x, Y0, -0.1), (x, Y1 - 0.3, -0.1), (x, Y1 - 0.3, wall), (x, Y0, wall)], out=(-s, 0, 0))
        b.face("Barnboard", [(x, Y0, wall), (x, Y1 - 0.3, wall), (x, Y1 - 0.3, eave + 0.2), (x, Y0, eave + 0.2)], out=(-s, 0, 0))
        b.box("Stonework", *sorted((s * X, x)), Y0, Y0 + 0.02, -1.5, wall, "+y-z")
        b.box("Timber", *sorted((s * X, x)), Y0, Y0 + 0.3, wall, eave + 0.1, "-z")
    with b.at(0, Y1, 0, 180):
        b.sheet("Stonework", rect(-X, X, -1.5, wall), (), 0, 0.3)
        for i in range(5):
            b.box("Stonework", -X * 0.8 + X * 0.4 * i - 0.2, -X * 0.8 + X * 0.4 * i + 0.2, -0.2, 0, -1.2, wall - 0.2, "+y-z")
        b.sheet("Barnboard", [(-X, wall), (X, wall), (X, eave), (0, ridge), (-X, eave)], (), 0.06, 0.3)
        b.box("Timber", -X, X, -0.02, 0.06, wall, wall + 0.14, "+y-z")
    y = Y1 - 0.3
    b.face("Stonework", [(-X, y, 0), (X, y, 0), (X, y, wall), (-X, y, wall)], out=(0, -1, 0))
    b.face("Barnboard", [(-X, y, wall), (X, y, wall), (X, y, eave), (0, y, ridge), (-X, y, eave)], out=(0, -1, 0))
    b.part("Front")
    with b.at(0, Y0, 0):  # boarded gable with a wide opening cut under it
        b.sheet("Barnboard", [(-X, 3.9), (-6.2, 6.9), (6.2, 6.9), (X, 3.9), (X, eave), (0, ridge), (-X, eave)], (), 0, 0.4)
        b.sheet("Barnboard", [(-X, 3.9), (-6.2, 6.9), (6.2, 6.9), (X, 3.9), (X, eave), (0, ridge), (-X, eave)], (), 0.12, out=1)
        b.box("Timber", -6.3, 6.3, -0.04, 0.16, 6.78, 6.98, "")
        for s in (-1, 1):
            b.tube("Timber", [(s * 6.2, 0.06, 6.88), (s * (X - 0.05), 0.06, 3.9)], 0.13, 4, False)
        p.gooseneck(b, 0, 8.6, out=0.8, reach=9.0)
    b.part("Roof")
    e, r, t = 0.45, 0.35, 0.14
    for s in (-1, 1):
        xo, zo = s * (X + e), zz(X + e)
        for a, c in ((Y0 - r, 0.0), (0.0, Y1 + r)):
            b.face("TinRust", [(xo, a, zo + t), (xo, c, zo + t), (0, c, ridge + t), (0, a, ridge + t)], out=(s, 0, 1))
        b.face("Timber", [(xo, Y0 - r, zo), (xo, Y1 + r, zo), (0, Y1 + r, ridge), (0, Y0 - r, ridge)], out=(-s, 0, -1))
        b.box("Timber", *sorted((xo, xo - s * 0.04)), Y0 - r, Y1 + r, zo - 0.10, zo + t, "+z")
        for q, w in ((-1, Y0 - r), (1, Y1 + r)):
            b.face("Timber", [(xo, w, zo - 0.10), (xo, w, zo + t), (0, w, ridge + t), (0, w, ridge - 0.12)], out=(0, q, 0))
        n = 30
        for i in range(1, n):
            v = Y0 - r + (Y1 - Y0 + 2 * r) * i / n
            for w in (-0.016, 0.016):
                b.face("TinRust", [(xo, v + w, zo + t), (xo, v, zo + t + 0.034), (0, v, ridge + t + 0.034), (0, v + w, ridge + t)], out=(0, w, 0.016))
        for i in range(5):  # rafters and ties seen from the yard
            v = Y0 + 1.2 + i * 3.6
            b.tube("Timber", [(s * (X - 0.3), v, zz(X - 0.3) - 0.16), (0, v, ridge - 0.2)], 0.13, 4, False)
            b.tube("Timber", [(s * (X - 0.4), v, eave - 1.4), (s * (X - 2.4), v, zz(X - 2.4) - 0.2)], 0.10, 4, False)
    for i in range(5):
        v = Y0 + 1.2 + i * 3.6
        b.tube("Timber", [(-5.0, v, zz(5.0) - 0.2), (5.0, v, zz(5.0) - 0.2)], 0.11, 4, False)
    b.box("Zinc", -0.25, 0.25, Y0 - r, Y1 + r, ridge + t - 0.04, ridge + 0.27, "-z")
    b.part("Salt")
    b.ground = 0.0
    heap(b, 0.6, 3.2, 7.4, 5.0, "Yard", 4, 16, squash=0.82)
    heap(b, -4.4, 0.4, 3.6, 1.7, "Yard", 9, 11)
    b.face("Stonework", [(-X + 0.32, Y0 - 0.3, 0.02), (X - 0.32, Y0 - 0.3, 0.02), (X - 0.32, Y1 - 0.3, 0.02), (-X + 0.32, Y1 - 0.3, 0.02)], out=(0, 0, 1))
    b.solid(-X, -X + 0.4, Y0, Y1, -1.5, eave)
    b.solid(X - 0.4, X, Y0, Y1, -1.5, eave)
    b.solid(-X, X, Y1 - 0.4, Y1, -1.5, ridge)
    b.solid(-5.6, 6.8, -1.6, Y1 - 0.4, -0.5, 1.9)


def conveyor(b, a, c, w=0.75, mat="SafetyYellow", legs=()):
    """Lattice belt conveyor from a (low) to c (high)."""
    from mathutils import Vector

    a, c = Vector(a), Vector(c)
    along = (c - a).normalized()
    side = along.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(along)
    L = (c - a).length
    at = lambda t, s, u: tuple(a + along * t + side * s * w / 2 + up * u)
    b.face("Ironwork", [at(0, -0.86, 0.10), at(0, 0.86, 0.10), at(L, 0.86, 0.10), at(L, -0.86, 0.10)], out=tuple(up))
    n = max(3, round(L / 1.5))
    for s in (-1, 1):
        for u in (0.0, -0.62):
            b.tube(mat, [at(0, s, u), at(L, s, u)], 0.05, 4, False)
        for i in range(n):
            t0, t1 = L * i / n, L * (i + 1) / n
            q = (0.0, -0.62) if i % 2 else (-0.62, 0.0)
            b.tube(mat, [at(t0, s, q[0]), at(t1, s, q[1])], 0.028, 3, False)
    for t in (0.0, L):  # drums at the ends
        b.tube("Ironwork", [at(t, -1, 0), at(t, 1, 0)], 0.17, 8)
    b.tube("Yard", [at(L * 0.02, 0, 0.12), at(L * 0.99, 0, 0.12)], 0.13, 5, False)  # stone riding up
    for t in legs:
        q = a + along * L * t
        for s in (-1, 1):
            f = q + side * s * (w / 2 + 0.55)
            b.tube(mat, [at(L * t, s, -0.6), (f.x, f.y, -0.4)], 0.06, 4, False)
        b.tube(mat, [tuple(q + side * (w / 2 + 0.28) - Vector((0, 0, q.z * 0.5))), tuple(q - side * (w / 2 + 0.28) - Vector((0, 0, q.z * 0.5)))], 0.035, 3, False)


def gravel_plant(b):
    """Crushing and screening plant: hopper, screen tower, three belts and their piles, a tin control hut."""
    b.colour("SafetyYellow", (188, 142, 52))
    b.colour("Tin", (206, 198, 180))
    b.colour("Fascia", (104, 78, 58))
    m = "SafetyYellow"
    b.ground = 0.0
    b.part("Piles")
    heap(b, -4.9, -8.0, 3.95, 3.3, "Yard", 1)
    b.colour("Stone", (150, 146, 138))
    heap(b, 4.8, -7.9, 3.7, 3.0, "Yard", 2)
    heap(b, -5.3, 8.4, 3.55, 2.9, "Yard", 3)
    heap(b, 2.0, -11.0, 1.4, 0.8, "Yard", 5, 9)
    b.part("Tower")
    # screen house on legs
    tx, ty = 0.0, 1.8
    hw, hd, z1, z2 = 2.1, 2.6, 8.4, 12.2
    for sx in (-1, 1):
        for sy in (-1, 0, 1):
            x, y = tx + sx * hw, ty + sy * hd
            b.box(m, x - 0.13, x + 0.13, y - 0.13, y + 0.13, -0.5, z1, "-z+z")
            b.box("Stonework", x - 0.35, x + 0.35, y - 0.35, y + 0.35, -1.5, 0.25, "-z")
        for lv in (2.8, 5.6):
            b.box(m, tx + sx * hw - 0.07, tx + sx * hw + 0.07, ty - hd, ty + hd, lv - 0.12, lv + 0.12, "-y+y")
        for i, (za, zb) in enumerate(((0.2, 2.8), (2.8, 5.6), (5.6, 8.4))):
            for sy in (-1, 1):
                ya, yb = (ty, ty + sy * hd) if i % 2 else (ty + sy * hd, ty)
                b.tube(m, [(tx + sx * hw, ya, za), (tx + sx * hw, yb, zb)], 0.05, 4, False)
    for sy in (-1, 1):
        for i, (za, zb) in enumerate(((0.2, 2.8), (2.8, 5.6), (5.6, 8.4))):
            s = 1 if i % 2 else -1
            b.tube(m, [(tx - s * hw, ty + sy * hd, za), (tx + s * hw, ty + sy * hd, zb)], 0.05, 4, False)
            b.box(m, tx - hw, tx + hw, ty + sy * hd - 0.07, ty + sy * hd + 0.07, zb - 0.12, zb + 0.12, "-x+x")
    with b.at(tx, ty, 0):  # rusty tin box round the screens
        for turn, a, d in ((0, hw, hd), (90, hd, hw), (180, hw, hd), (270, hd, hw)):
            with b.at(0, 0, 0, turn), b.at(0, -d - 0.05, 0):
                hole = [rect(-0.8, 0.8, z1 + 1.3, z1 + 2.5)] if turn in (0, 90) else []
                b.sheet("TinRust", rect(-a - 0.05, a + 0.05, z1, z2 + (0.0 if turn % 180 else 0.0)), hole, 0)
                for h in hole:
                    p.lining(b, "Fascia", -0.8, 0.8, z1 + 1.3, z1 + 2.5, 0, 0.15)
                    b.face("Dark", [(-0.8, 0.15, z1 + 1.3), (0.8, 0.15, z1 + 1.3), (0.8, 0.15, z1 + 2.5), (-0.8, 0.15, z1 + 2.5)], out=(0, -1, 0))
                    p.ribs(b, "TinRust", -a, a, z1, z2, 0, 0.7, [(-0.8, 0.8, z1 + 1.3, z1 + 2.5)])
        rf = p.Gable(2 * hd + 0.1, 2 * hw + 0.1, z2, 0.4, eave=0.25, rake=0.25, thick=0.06, board=0.08)
        with b.at(0, 0, 0, 90):
            rf.draw(b, roof="TinRust", ridge="TinRust", frieze=0.0)
            for s, turn in ((1, 90), (-1, 270)):
                with b.at(s * (hd + 0.05), 0, 0, turn):
                    b.sheet("TinRust", [(-hw - 0.05, z2 - 0.02), (hw + 0.05, z2 - 0.02), (0, rf.ridge)], (), 0)
        # walkway round the box with a rail
        for turn, a, d in ((0, hw + 0.9, hd + 0.05), (90, hd + 0.9, hw + 0.05), (270, hd + 0.9, hw + 0.05)):
            with b.at(0, 0, 0, turn), b.at(0, -d, 0):
                b.box("Zinc", -a, a, -0.85, 0, z1 - 0.06, z1, "+y")
                for v in (0.5, 1.0):
                    b.tube(m, [(-a, -0.82, z1 + v), (a, -0.82, z1 + v)], 0.022, 3, False)
                for i in range(5):
                    u = -a + 2 * a * i / 4
                    b.tube(m, [(u, -0.82, z1), (u, -0.82, z1 + 1.0)], 0.022, 3, False)
        # chutes to the belts
        for x, y in ((-1.4, -2.0), (1.4, -2.0), (-1.4, 2.0)):
            b.box("Fascia", x - 0.45, x + 0.45, y - 0.45, y + 0.45, 6.2, z1, "+z")
            b.lathe("Fascia", [(0.24, 5.4), (0.64, 6.2)], x, y, 4, smooth=False, caps=False, turn=0.5)
    b.tube("Zinc", [(1.6, ty + 1.0, 13.0), (1.6, ty + 1.0, 15.55)], 0.03, 4)
    p.jar_lamp(b, 1.6, 15.2, ty + 1.0)
    # crusher and hopper at the back, fed from a ramp
    b.part("Crusher")
    b.box("Fascia", 2.8, 5.6, 8.0, 10.6, 0.3, 2.4, "-z")
    for x in (3.1, 5.3):
        b.box("Ironwork", x - 0.2, x + 0.2, 7.7, 10.9, -0.4, 0.32, "-z")
    b.box("Ironwork", 5.6, 5.75, 8.3, 10.3, 0.45, 2.2, "-x")
    wheel(b, 5.75, 9.3, 0.35, 0.95, 0.28, 1, "Fascia", "Ironwork", 14)
    b.lathe("TinRust", [(1.0, 2.4), (2.45, 4.5), (2.45, 4.9)], 4.2, 9.3, 4, smooth=False, caps=False)
    b.lathe("Fascia", [(2.35, 4.9), (0.9, 2.6)], 4.2, 9.3, 4, smooth=False, caps=False)
    heap(b, 4.2, 9.3, 1.62, 0.8, "Yard", 7, 9, z=4.72, ground=4.68)
    b.part("Belts")
    conveyor(b, (3.4, 9.0, 1.0), (0.4, ty + 0.9, 13.0), 0.9, m, (0.42,))
    conveyor(b, (-1.4, ty - 2.0, 5.2), (-4.9, -8.0, 4.3), 0.7, m, (0.62,))
    conveyor(b, (1.4, ty - 2.0, 5.2), (4.8, -7.9, 4.0), 0.7, m, (0.62,))
    conveyor(b, (-1.4, ty + 2.0, 5.2), (-5.3, 8.4, 3.9), 0.7, m, (0.62,))
    b.part("Hut")
    hx0, hx1, hy0, hy1, hz = 5.2, 8.0, 1.2, 3.9, 2.9
    for (x, y, turn, w) in (((hx0 + hx1) / 2, hy0, 0, hx1 - hx0), (hx1, (hy0 + hy1) / 2, 90, hy1 - hy0), ((hx0 + hx1) / 2, hy1, 180, hx1 - hx0), (hx0, (hy0 + hy1) / 2, 270, hy1 - hy0)):
        with b.at(x, y, 0, turn):
            hs = [p.barn_sash(b, 0.55 if turn == 0 else 0, 1.35, 1.0, 0.9, (2, 1), lit=turn == 0)]
            if turn == 0:
                hs.append(p.door(b, -0.7, 0.2, 0.85, 2.0, "plank", "Fascia", casing=0.07, head=False))
                p.jar_lamp(b, -0.1, 2.35)
            b.sheet("Tin", rect(-w / 2, w / 2, -0.4, hz), hs, 0)
            p.corner_boards(b, -w / 2, w / 2, 0.0, hz, 0.08)
    b.box("TinRust", hx0 - 0.25, hx1 + 0.25, hy0 - 0.35, hy1 + 0.25, hz, hz + 0.10, "")
    with b.at(6.6, -12.2, 0):
        p.place(b, "danger", -0.4, 1.0, 0.0, 0.03, "Timber", 1.3)
        for u in (-0.3, 0.28):
            b.box("Timber", u - 0.04, u + 0.04, 0.0, 0.08, -0.4, 1.5, "-z")
    b.solid(tx - hw, tx + hw, ty - hd, ty + hd, 8.3, 13.5)
    b.solid(-7.6, -2.3, -10.7, -5.3, -0.5, 1.9)
    b.solid(2.3, 7.3, -10.4, -5.4, -0.5, 1.8)
    b.solid(-7.8, -2.9, 6.0, 10.8, -0.5, 1.7)
    b.solid(2.8, 6.0, 7.6, 11.0, -0.5, 4.5)
    b.solid(hx0, hx1, hy0, hy1, -0.4, hz)


def sugar_shack(b):
    """Sugarhouse: grey boards under a rusty roof, steam vent with its flaps up, woodshed on the side."""
    F, X, Y0, Y1, plate, sx = 0.14, 2.35, -4.55, 4.5, 2.75, -0.55
    L, cy = Y1 - Y0, (Y0 + Y1) / 2
    roof = p.Gable(L, 2 * X, plate, 0.78, eave=0.32, rake=0.32, thick=0.08, board=0.12)
    b.colour("Barnboard", (206, 200, 190))
    b.colour("Trim", (150, 142, 128))
    b.same = {"Deck": "Stonework"}
    cx = 0.75
    b.part("Front")
    with b.at(cx, Y0, 0):
        holes = [rect(-1.0, 0.25, F, 2.2), p.barn_sash(b, 1.35, 1.15, 0.8, 0.9, (3, 2), lit=True)]
        holes.append(p.barn_sash(b, 0, 3.35, 0.6, 0.6, (2, 2), lit=False))
        b.sheet("Barnboard", roof.end_wall(-1.5), holes, 0, 0.12)
        p.lining(b, "Trim", -1.0, 0.25, F, 2.2, 0, 0.10)
        p.plank_door(b, -2.2, -0.98, F, 2.24, -0.08, brace="z", wide=0.11)
        b.box("Ironwork", -2.3, 0.4, -0.10, 0, 2.26, 2.31, "+y")
        p.place(b, "syrup", 0.55, 2.30, 0.0, 0.03, "Trim", 0.95)
        p.corner_boards(b, -X, X, 0.0, roof.soffit, 0.11)
        p.gooseneck(b, -0.4, 2.85, out=0.45, reach=4.5)
        # what stands by the door: sap buckets and a milk can
        for i, x in enumerate((0.55, 0.92)):
            b.lathe("Zinc", [(0.12, 0.05), (0.16, 0.36), (0.145, 0.36), (0.12, 0.30), (0.0, 0.30)], x, -0.28, 8, caps=False)
        b.lathe("Zinc", [(0.17, 0.05), (0.17, 0.46), (0.09, 0.60), (0.12, 0.70), (0.0, 0.72)], 1.95, -0.26, 9, caps=False)
    b.part("Inside")
    with b.at(cx, Y0, 0):
        d = 4.6
        p.interior(b, -X + 0.15, X - 0.15, 0.10, d, F, 2.7, floor="Stonework", wall="Timber", ceiling="Timber")
        b.box("Ironwork", -0.95, 0.35, 1.6, 4.3, F, F + 0.75, "-z")  # arch and pan
        b.box("Zinc", -1.0, 0.40, 1.5, 4.4, F + 0.75, F + 1.05, "-z")
        b.box("LampWarm", -0.65, 0.05, 1.59, 1.60, F + 0.2, F + 0.5, "+y")  # fire behind its doors
        p.shelves(b, 1.0, 2.1, d - 0.3, d, F + 0.6, 4)
        b.light(-0.3, 1.0, 1.8, 5.5, (255, 196, 120))
    b.part("Walls")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(cx + s * X, cy, 0, turn):
            holes = [p.barn_sash(b, u, 1.25, 0.8, 0.8, (3, 2), lit=(u < 0)) for u in ((-2.2, 1.6) if s > 0 else ())]
            b.sheet("Barnboard", rect(-L / 2, L / 2, -1.5, plate), holes, 0, 0.12)
            p.corner_boards(b, -L / 2, L / 2, 0.0, roof.soffit, 0.11)
    with b.at(cx, Y1, 0, 180):
        holes = [p.barn_sash(b, 0.9, 1.25, 0.8, 0.8, (3, 2))]
        b.sheet("Barnboard", roof.end_wall(-1.5), holes, 0, 0.12)
        p.corner_boards(b, -X, X, 0.0, roof.soffit, 0.11)
    b.part("Roof")
    with b.at(cx, cy, 0, 90):
        roof.draw(b, roof="TinRust", ridge="TinRust", frieze=0.0)
        p.roof_seams(b, roof)
        # steam vent: a second little roof along the ridge, flaps propped open
        vl, vw, z0 = 5.0, 0.62, roof.top - 0.62 * 0.78 - 0.02
        vz = z0 + 0.95
        for s in (-1, 1):
            b.face("Dark", [(-vl / 2, s * (vw - 0.12), z0), (vl / 2, s * (vw - 0.12), z0), (vl / 2, s * (vw - 0.12), vz), (-vl / 2, s * (vw - 0.12), vz)], out=(0, s, 0))
            for i in range(5):
                u = -vl / 2 + vl * i / 4
                b.box("Trim", u - 0.05, u + 0.05, *sorted((s * vw, s * (vw - 0.10))), z0, vz, "-z+z")
            for i in range(2):  # flaps
                a, c = -vl / 2 + 0.08 + i * vl / 2, -0.08 + i * vl / 2
                k = 0.75 if (i + (s > 0)) % 2 else 0.35
                b.face("Barnboard", [(a, s * vw, vz), (c, s * vw, vz), (c, s * (vw + 0.62), vz - k), (a, s * (vw + 0.62), vz - k)], out=(0, s, 1))
                b.face("Timber", [(a, s * vw, vz - 0.03), (c, s * vw, vz - 0.03), (c, s * (vw + 0.62), vz - k - 0.03), (a, s * (vw + 0.62), vz - k - 0.03)], out=(0, -s, -1))
            for e in (-1, 1):
                b.face("Barnboard", [(e * vl / 2, -vw, z0 - 0.02), (e * vl / 2, vw, z0 - 0.02), (e * vl / 2, vw, vz), (e * vl / 2, 0, vz + 0.42), (e * vl / 2, -vw, vz)], out=(e, 0, 0)) if s > 0 else None
            b.face("TinRust", [(-vl / 2 - 0.2, s * (vw + 0.2), vz - 0.08), (vl / 2 + 0.2, s * (vw + 0.2), vz - 0.08), (vl / 2 + 0.2, 0, vz + 0.48), (-vl / 2 - 0.2, 0, vz + 0.48)], out=(0, s, 1))
            b.face("Timber", [(-vl / 2 - 0.2, s * (vw + 0.2), vz - 0.12), (vl / 2 + 0.2, s * (vw + 0.2), vz - 0.12), (vl / 2 + 0.2, 0, vz + 0.44), (-vl / 2 - 0.2, 0, vz + 0.44)], out=(0, 0, -1))
        y = -1.45
        b.tube("Ironwork", [(3.6, y, roof.z(y) - 0.1), (3.6, y, 7.02)], 0.15, 9, False)
        b.lathe("Ironwork", [(0.28, 7.02), (0.0, 7.26)], 3.6, y, 9, caps=False)
        b.lathe("Zinc", [(0.36, roof.z(y) - 0.2), (0.16, roof.z(y) + 0.16)], 3.6, y, 9, caps=False)
    # lean-to for the wood, on the left
    b.part("Lean")
    lx0, lx1 = -3.18, cx - X
    zl0, zl1 = 2.0, 2.62
    b.face("TinRust", [(lx0 - 0.18, Y0 + 0.9, zl0), (lx0 - 0.18, Y1 + 0.1, zl0), (lx1, Y1 + 0.1, zl1), (lx1, Y0 + 0.9, zl1)], out=(-0.3, 0, 1))
    b.face("Timber", [(lx0 - 0.18, Y0 + 0.9, zl0 - 0.05), (lx0 - 0.18, Y1 + 0.1, zl0 - 0.05), (lx1, Y1 + 0.1, zl1 - 0.05), (lx1, Y0 + 0.9, zl1 - 0.05)], out=(0, 0, -1))
    b.box("Timber", lx0 - 0.19, lx0 - 0.15, Y0 + 0.9, Y1 + 0.1, zl0 - 0.12, zl0, "+z")
    for y in (Y0 + 1.1, cy + 0.4, Y1 - 0.1):
        b.box("Timber", lx0 - 0.06, lx0 + 0.06, y - 0.06, y + 0.06, -0.5, zl0 + 0.02, "-z+z")
    with b.at(lx0, cy, 0, 270):
        p.wood_pile(b, -L / 2 + 0.25, 0.0, 0.08, 1.3, 1.55, b.rng)
        p.wood_pile(b, 0.25, L / 2 - 1.25, 0.08, 1.3, 1.25, b.rng)
    with b.at((lx0 + lx1) / 2, Y0 + 1.22, 0):
        b.face("Bits:logs", [(-0.55, 0, 0), (0.6, 0, 0), (0.6, 0, 1.2), (-0.55, 0, 1.2)], out=(0, -1, 0))
    b.solid(cx - X, cx + X, Y0, Y1, -1.5, 4.0)
    b.solid(lx0, lx1, Y0 + 1.1, Y1, -0.5, 1.6)


def farm_stand(b):
    """Roadside stand: open front, sloping shelves of corn and squash, cash box on a post."""
    X, Y0, Y1, G = 2.45, -1.15, 1.45, 0.10
    zf, zb = 3.05, 2.38
    a, c, za, zc = Y0 - 0.82, Y1 + 0.46, zf + 0.18, zb - 0.06
    under = lambda y: za + (zc - za) * (y - a) / (c - a)  # the roof seen from below
    b.colour("Planks", (206, 196, 176))
    b.colour("Accent", (164, 44, 30))
    b.colour("Fascia", (62, 104, 58))
    b.same = {"Trim": "Timber"}
    b.box("Timber", -X, X, Y0, Y1, -0.1, G, "-z")
    for x in (-X + 0.06, 0, X - 0.06):
        b.box("Timber", x - 0.06, x + 0.06, Y0, Y0 + 0.12, -0.6, under(Y0 + 0.06), "-z+z")
    with b.at(0, Y1, 0, 180):
        b.sheet("Planks", rect(-X, X, G - 0.4, under(Y1)), (), 0)
    b.face("Planks", [(-X, Y1 - 0.04, G), (X, Y1 - 0.04, G), (X, Y1 - 0.04, under(Y1)), (-X, Y1 - 0.04, under(Y1))], out=(0, -1, 0))
    for s in (-1, 1):
        x = s * X
        for o, q in ((s, 0.0), (-s, 0.04)):
            b.face("Planks", [(x - s * q, Y0 + 0.5, G - 0.3), (x - s * q, Y1, G - 0.3), (x - s * q, Y1, under(Y1)), (x - s * q, Y0 + 0.5, under(Y0 + 0.5))], out=(o, 0, 0))
    # roof tilted back, tin on boards
    b.face("TinRust", [(-X - 0.28, a, za + 0.06), (X + 0.28, a, za + 0.06), (X + 0.28, c, zc + 0.06), (-X - 0.28, c, zc + 0.06)], out=(0, 0, 1))
    b.face("Timber", [(-X - 0.28, a, za), (X + 0.28, a, za), (X + 0.28, c, zc), (-X - 0.28, c, zc)], out=(0, 0, -1))
    b.box("Fascia", -X - 0.28, X + 0.28, a - 0.03, a, za - 0.14, za + 0.08, "")
    for s in (-1, 1):
        x = s * (X + 0.28)
        b.face("Fascia", [(x, a, za - 0.14), (x, a, za + 0.07), (x, c, zc + 0.07), (x, c, zc - 0.10)], out=(s, 0, 0))
    b.box("Fascia", -X, X, Y0 - 0.04, Y0, 2.42, 2.80, "")
    with b.at(0, Y0 - 0.04, 0):
        b.text("White", "FARM STAND", 0, 2.61, 0.23, -0.006, "Rockwell.ttc")
        p.place(b, "corn", -2.22, 0.16, 0.05, 0.02, "Timber", 0.85)
        p.place(b, "eggs", 1.62, 0.42, -0.02, 0.02)
        p.place(b, "honesty", 0.78, 1.06, 0.12)
    # sloping display with compartments
    f, k = Y0 + 0.10, 1.35
    z0, z1 = 0.78, 1.28
    b.box("Planks", -X + 0.1, X - 0.1, f, f + 0.03, G, z0, "-z")
    at = lambda t, u=0.0: (f + (k - 0.1) * t, z0 + (z1 - z0) * t + u)
    b.face("Timber", [(-X + 0.1, *at(0, -0.02)), (X - 0.1, *at(0, -0.02)), (X - 0.1, *at(1, -0.02)), (-X + 0.1, *at(1, -0.02))], out=(0, -0.4, 1))
    n = 5
    for i in range(n + 1):
        x = -X + 0.1 + (2 * X - 0.2) * i / n
        b.face("Timber", [(x, *at(0, -0.05)), (x, *at(1, -0.05)), (x, *at(1, 0.14)), (x, *at(0, 0.14))], out=(-1, 0, 0))
    b.box("Timber", -X + 0.1, X - 0.1, f - 0.03, f, z0 - 0.06, z0 + 0.14, "+y")
    rng = b.rng
    w = (2 * X - 0.2) / n
    for i, (kind, size, colour) in enumerate((("corn", 0, "Fascia"), ("round", 0.088, "Accent"), ("round", 0.115, "SafetyYellow"), ("round", 0.145, "Pumpkin"), ("corn", 0, "Fascia"))):
        x0 = -X + 0.1 + w * i
        if kind == "corn":  # ears laid side by side
            for r in range(3):
                for j in range(5):
                    x, q = x0 + 0.12 + j * (w - 0.2) / 4.2, rng.uniform(-0.02, 0.02)
                    line = [at(0.05 + r * 0.31 + k) for k in (0.0, 0.09, 0.26)]
                    b.tube("Fascia" if (j + r) % 4 else "SafetyYellow", [(x + q * k, y, z + 0.05) for k, (y, z) in enumerate(line)], [0.018, 0.044, 0.014], 4, False)
        else:
            m = colour
            step = size * 2.15
            cols, rows = int((w - 0.08) / step), int(1.2 / step)
            for r in range(rows):
                for j in range(cols):
                    if rng.random() < 0.12:
                        continue
                    x, (y, z) = x0 + 0.05 + step * (j + 0.5), at((r + 0.5) * step / 1.3)
                    b.lathe(m, [(size * 0.8, z), (size, z + size * 0.55), (size * 0.62, z + size * 1.15), (0.0, z + size * 1.2)] if size > 0 else [(size, z + size * 0.3), (size * 0.7, z + size * 1.05), (0.0, z + size * 1.2)], x, y, 6 if size > 0 else 5, caps=False)
    b.box("Timber", -X + 0.1, X - 0.1, Y1 - 0.34, Y1 - 0.04, 1.62, 1.66, "")
    for i in range(9):
        x = -2.0 + i * 0.5
        b.lathe(("Accent", "SafetyYellow", "White")[i % 3], [(0.06, 1.66), (0.06, 1.80), (0.045, 1.83), (0.0, 1.84)], x, Y1 - 0.2, 6, caps=False)
    for x, y, r in ((0.75, -1.62, 0.21), (1.20, -1.70, 0.17), (0.98, -1.40, 0.18)):  # pumpkins in front
        b.lathe("Pumpkin", [(r * 0.6, 0.0), (r, r * 0.45), (r * 0.92, r * 1.0), (r * 0.4, r * 1.35), (0.0, r * 1.25)], x, y, 8, caps=False)
        b.tube("Fascia", [(x, y, r * 1.2), (x + 0.03, y, r * 1.6)], 0.022, 3, False)
    b.light(0, Y0 + 0.4, 2.3, 3.5)
    b.lathe("LampWarm", [(0.0, 2.40), (0.045, 2.44), (0.03, 2.52)], 0, Y0 + 0.4, 5, caps=False)
    b.solid(-X, X, Y0, Y1, -0.3, 2.2)


def trailer_home(b):
    """Single-wide mobile home of about 1974 with a skirt, a wooden deck and somebody's chair on it."""
    X0, X1, Y0, Y1 = -7.35, 7.2, -1.15, 2.20
    F, H = 0.85, 3.30
    cx = (X0 + X1) / 2
    b.colour("Wall", (222, 218, 204))
    b.colour("Tin", (222, 218, 204))
    b.colour("Trim", (232, 230, 220))
    b.colour("Accent", (72, 112, 116))
    b.colour("Door", (232, 230, 220))
    b.colour("Room", (170, 160, 140))
    b.same = {"Deck": "Deck"}
    two = ((2, 1), (2, 1))
    b.part("Front")
    with b.at(0, Y0, 0):
        holes = [p.door(b, 0.95, F, 0.85, 2.0, "half", "Door", casing=0.06, lit=True, head=False, deep=0.03)]
        for x, w, st, l, ac in ((-5.9, 1.15, "curtains", False, False), (-3.6, 0.75, "shade60", True, False), (-1.35, 1.5, "swept", True, False), (3.3, 1.5, "curtains", True, True), (5.95, 1.15, "shade40", False, False)):
            holes.append(p.window(b, x, 1.75, w, 0.95, two, st, lit=l, casing=0.05, head=None, ac=ac, frame="Trim"))
        b.sheet("Wall", rect(X0, X1, F - 0.12, H - 0.05), holes, 0)
        b.box("Accent", X0, 0.42, -0.012, 0, 1.42, 1.60, "+y")
        b.box("Accent", 1.48, X1, -0.012, 0, 1.42, 1.60, "+y")
        b.sheet("Skirt", rect(X0 + 0.05, X1 - 0.05, -0.8, F - 0.12), (), 0.05)
        for i in range(12):
            u = X0 + 0.6 + i * 1.2
            b.box("Dark", u - 0.006, u + 0.006, 0.045, 0.05, 0, F - 0.12, "+y+z-z")
        p.screen_door(b, 0.95, F, 0.86, 1.98, -0.02)
        p.jar_lamp(b, 1.75, 2.45)
        b.text("Ironwork", "14", 1.72, 2.05, 0.11, -0.005, "Arial Bold.ttf")
    b.part("Rest")
    with b.at(0, Y1, 0, 180):
        holes = [p.door(b, 2.6, F, 0.8, 1.95, "four", "Door", casing=0.06, head=False, deep=0.03)]
        holes += [p.window(b, x, 1.75, w, 0.95, two, st, lit=l, casing=0.05, head=None) for x, w, st, l in ((-5.6, 1.15, "curtains", True), (-2.6, 0.7, "shade60", False), (0.4, 1.15, "half", True), (5.4, 1.15, "shade40", False))]
        b.sheet("Wall", rect(-X1, -X0, F - 0.12, H - 0.05), holes, 0)
        p.steps(b, 2.1, 3.1, -0.42, 0, F, 3, "Timber", "Timber")
        b.box("Accent", -X1, 2.14, -0.012, 0, 1.42, 1.60, "+y")
        b.box("Accent", 3.06, -X0, -0.012, 0, 1.42, 1.60, "+y")
        b.sheet("Skirt", rect(-X1 + 0.05, -X0 - 0.05, -0.8, F - 0.12), (), 0.05)
        p.meter_and_mast(b, -6.6, 1.5, 3.2)
    for s, x, turn, a, c in ((1, X1, 90, Y0, Y1), (-1, X0, 270, -Y1, -Y0)):
        with b.at(x, 0, 0, turn):
            m = (a + c) / 2
            hs = [p.window(b, m, 1.55, 1.7, 1.1, ((1, 1), (1, 1)) if s < 0 else two, "curtains", lit=s < 0, casing=0.05, head=None)]
            b.sheet("Wall", rect(a, c, F - 0.12, H - 0.05), hs, 0)
            b.sheet("Skirt", rect(a + 0.05, c - 0.05, -0.8, F - 0.12), (), 0.05)
            p.corner_boards(b, a, c, F - 0.12, H - 0.05, 0.05, 0.012)
    b.part("Roof")  # low bowed roof with a drip edge
    n = 4
    arc = [(Y0 - 0.06 + (Y1 - Y0 + 0.12) * i / n, H + 0.20 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (ya, za), (yb, zb) in zip(arc, arc[1:]):
        b.face("Tin", [(X0 - 0.06, ya, za), (X1 + 0.06, ya, za), (X1 + 0.06, yb, zb), (X0 - 0.06, yb, zb)], out=(0, 0, 1), smooth=True)
    b.box("Trim", X0 - 0.06, X1 + 0.06, Y0 - 0.06, Y1 + 0.06, H - 0.07, H, "+z")
    for s, x in ((-1, X0 - 0.06), (1, X1 + 0.06)):
        b.face("Trim", [(x, y, z) for y, z in arc], out=(s, 0, 0))
    for x in (-5.0, 0.2, 4.6):  # a few old tyres keep the roof from drumming
        b.lathe("Ironwork", [(0.18, H + 0.16), (0.20, H + 0.30), (0.33, H + 0.30), (0.34, H + 0.14)], x, 0.6, 9, caps=False)
    b.tube("Zinc", [(2.6, 1.2, H), (2.6, 1.2, H + 0.55)], 0.08, 6)
    p.aerial(b, -6.4, 1.6, H, 3.92)
    b.part("Deck")
    dx0, dx1, dy = -1.1, 2.6, -2.22
    b.box("Deck", dx0, dx1, dy, Y0, F - 0.10, F - 0.05, "-z")
    b.box("Timber", dx0, dx1, dy, Y0, F - 0.28, F - 0.10, "+z+y")
    for x in (dx0 + 0.06, 0.75, dx1 - 0.06):
        b.box("Timber", x - 0.05, x + 0.05, dy, dy + 0.10, -0.5, F + 0.85 if x != 0.75 else F - 0.1, "-z")
    p.rail(b, dx0 + 0.1, 1.2, dy + 0.05, F - 0.05, 0.86, 0.26, "Timber")
    b.box("Timber", 1.15, 1.25, dy, dy + 0.10, F - 0.1, F + 0.85, "-z")
    with b.at(dx0 + 0.05, (dy + Y0) / 2, 0, 90):
        p.rail(b, -0.5, 0.5, 0, F - 0.05, 0.86, 0.26, "Timber")
    n = 4  # steps go down along the wall, inside the plot
    for i in range(n):
        b.box("Timber", dx1 + i * 0.27, dx1 + (i + 1) * 0.27 + 0.03, dy + 0.02, Y0 - 0.06, F - 0.09 - (i + 1) * 0.16, F - 0.05 - (i + 1) * 0.16, "")
    for y in (dy + 0.05, Y0 - 0.1):
        b.tube("Timber", [(dx1, y, F - 0.16), (dx1 + n * 0.27 + 0.1, y, F - 0.16 - n * 0.17)], 0.06, 4, False)
    # webbed lawn chair, a cooler, a grill beside the deck
    q = -0.35
    b.box("Accent", q - 0.25, q + 0.25, -1.95, -1.5, F + 0.36, F + 0.38, "")
    b.face("Accent", [(q - 0.25, -1.5, F + 0.38), (q + 0.25, -1.5, F + 0.38), (q + 0.25, -1.35, F + 0.86), (q - 0.25, -1.35, F + 0.86)], out=(0, -1, 0))
    for s in (-1, 1):
        b.tube("Zinc", [(q + s * 0.27, -1.98, F - 0.05), (q + s * 0.27, -1.90, F + 0.58), (q + s * 0.27, -1.42, F + 0.58), (q + s * 0.27, -1.36, F - 0.05)], 0.014, 3, False)
    b.box("White", 2.0, 2.45, -1.6, -1.25, F - 0.05, F + 0.32, "-z")
    b.lathe("Ironwork", [(0.0, 0.62), (0.22, 0.70), (0.27, 0.84), (0.20, 1.0), (0.0, 1.07)], 4.6, -1.72, 9, caps=False)
    for k in range(3):
        a = 2 * math.pi * k / 3
        b.tube("Ironwork", [(4.6 + 0.1 * math.cos(a), -1.72 + 0.1 * math.sin(a), 0.7), (4.6 + 0.26 * math.cos(a), -1.72 + 0.26 * math.sin(a), 0.0)], 0.013, 3, False)
    # drawbar and gas bottles at the end
    for y in (0.0, 1.15):
        b.tube("Ironwork", [(X0, y, F - 0.2), (X0 - 0.16, 0.575, F - 0.2)], 0.05, 4)
    for y in (0.35, 0.80):
        p.cylinder_tank(b, X1 + 0.22, y, 0.0, 0.17, 1.1, "White")
    b.solid(X0, X1, Y0, Y1, -0.8, H + 0.1)
    b.solid(dx0, dx1, dy, Y0, -0.5, F - 0.05)


def schoolhouse(b):
    """District school of 1868: red clapboards, six tall windows, bell in an open belfry."""
    F, X, Y0, Y1, plate = 0.62, 3.75, -3.95, 5.15, 3.75
    L, cy = Y1 - Y0, (Y0 + Y1) / 2
    roof = p.Gable(L, 2 * X, plate, 0.66, eave=0.34, rake=0.28, thick=0.13, board=0.18)
    b.colour("Wall", (132, 52, 44))
    b.colour("Trim", (232, 230, 218))
    b.colour("Door", (232, 230, 218))
    b.colour("Roof", (106, 100, 98))
    b.same = {"Deck": "Stonework"}
    six = ((3, 3), (3, 3))
    with b.at(0, Y0, 0):
        holes = [p.door(b, 0, F, 1.05, 2.15, "four", "Door", casing=0.15)]
        holes += [p.window(b, u, F + 0.85, 0.95, 1.85, six, "none", lit=u < 0, casing=0.13) for u in (-2.35, 2.35)]
        b.sheet("Wall", roof.end_wall(F - 0.05), holes, 0, 0.12)
        p.place(b, "school", -0.68, 3.55, 0.0, 0.03, "Trim", 1.5)
        p.corner_boards(b, -X, X, F, roof.soffit, 0.2)
        b.sheet("Fieldstone", rect(-X + 0.04, X - 0.04, -1.5, F), (), 0.04)
        b.box("Stonework", -1.0, 1.0, -0.85, 0, -0.5, F - 0.04, "+y-z")
        b.box("Stonework", -1.0, 1.0, -1.17, -0.85, -0.5, F - 0.22, "+y-z")
        b.box("Stonework", -1.0, 1.0, -1.48, -1.17, -0.5, F - 0.42, "+y-z")
        for s in (-0.9, 0.9):
            b.tube("Ironwork", [(s, -1.42, 0.2), (s, -1.42, 1.0), (s, -0.7, F + 0.85), (s, -0.05, F + 0.85)], 0.02, 4, False)
        p.jar_lamp(b, 0.95, F + 1.9)
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, cy, 0, turn):
            holes = [p.window(b, u, F + 0.85, 0.95, 1.85, six, st, lit=(s > 0 and u < 1), casing=0.13) for u, st in ((-2.9, "none"), (0.0, "shade30"), (2.9, "none"))]
            b.sheet("Wall", rect(-L / 2, L / 2, F - 0.05, plate), holes, 0, 0.12)
            p.corner_boards(b, -L / 2, L / 2, F, roof.soffit - 0.18, 0.2)
            b.sheet("Fieldstone", rect(-L / 2 + 0.04, L / 2 - 0.04, -1.5, F), (), 0.04)
    with b.at(0, Y1, 0, 180):
        holes = [p.window(b, u, F + 0.85, 0.95, 1.85, six, "shade30", lit=False, casing=0.13) for u in (-1.8, 1.8)]
        b.sheet("Wall", roof.end_wall(F - 0.05), holes, 0, 0.12)
        p.corner_boards(b, -X, X, F, roof.soffit, 0.2)
        b.sheet("Fieldstone", rect(-X + 0.04, X - 0.04, -1.5, F), (), 0.04)
    with b.at(0, cy, 0, 90):
        roof.draw(b, returns=0.45, frieze=0.18)
        p.chimney(b, L / 2 - 1.1, 0.0, roof.top - 0.2, 7.5, 0.55, 0.55, "Fieldstone", roof_at=roof.z)
    # belfry
    with b.at(0, Y0 + 1.0, 0):
        h, z0 = 0.62, roof.top - 0.62 * 0.66 - 0.05
        z1 = roof.top + 0.35
        b.box("Trim", -h, h, -h, h, z0, z1, "-z+z")
        b.box("Trim", -h - 0.08, h + 0.08, -h - 0.08, h + 0.08, z1, z1 + 0.09, "")
        zt = z1 + 1.0
        for sx in (-1, 1):
            for sy in (-1, 1):
                b.box("Trim", *sorted((sx * h, sx * (h - 0.12))), *sorted((sy * h, sy * (h - 0.12))), z1 + 0.09, zt, "-z+z")
        b.box("Trim", -h - 0.12, h + 0.12, -h - 0.12, h + 0.12, zt, zt + 0.12, "+z")
        e, top = h + 0.18, 8.22
        for turn in (0, 90, 180, 270):
            with b.at(0, 0, 0, turn):
                b.face("Roof", [(-e, -e, zt + 0.12), (e, -e, zt + 0.12), (0, 0, top)], out=(0, -1, 0.6))
        b.box("Trim", -e, e, -e, e, zt + 0.10, zt + 0.121, "+z")
        b.lathe("Trim", [(0.05, top - 0.06), (0.07, top + 0.04), (0.0, 8.4)], 0, 0, 6, caps=False)
        b.colour("Letters", (128, 104, 58))
        b.lathe("Letters", [(0.30, z1 + 0.28), (0.24, z1 + 0.36), (0.18, z1 + 0.60), (0.10, z1 + 0.72), (0.0, z1 + 0.74)], 0, 0, 10, caps=False)
        b.tube("Ironwork", [(-h + 0.1, 0, z1 + 0.76), (h - 0.1, 0, z1 + 0.76)], 0.035, 4, False)
    b.solid(-X, X, Y0, Y1, -1.5, 5.4)
    b.solid(-1.0, 1.0, Y0 - 1.48, Y0, -0.5, F * 0.7)


def picnic_table(b, x, y, z=0.0, turn=0, w=1.7):
    with b.at(x, y, z, turn):
        for i in range(4):
            v = -0.34 + i * 0.175
            b.box("Timber", -w / 2, w / 2, v, v + 0.16, 0.71, 0.75, "")
        for s in (-1, 1):
            b.box("Timber", -w / 2, w / 2, *sorted((s * 0.60, s * 0.82)), 0.41, 0.45, "")
            u = s * (w / 2 - 0.28)
            for q in (-1, 1):
                b.tube("Timber", [(u, q * 0.20, 0.71), (u, q * 0.66, 0.0)], 0.045, 4, False)
            b.box("Timber", u - 0.02, u + 0.02, -0.78, 0.78, 0.33, 0.41, "")


def snack_bar(b):
    """Roadside ice-cream stand of about 1958: white box, tilted roof, two serving windows, tables on the grass."""
    X, Y0, Y1, G = 4.42, -0.55, 3.05, 0.12
    zf, zb = 2.95, 2.45
    b.colour("Trim", (236, 234, 226))
    b.colour("Accent", (178, 40, 36))
    b.colour("Fascia", (178, 40, 36))
    b.colour("Door", (178, 40, 36))
    b.colour("Room", (206, 204, 194))
    b.colour("Timber", (140, 104, 76))
    b.part("Front")
    with b.at(0, Y0, 0):
        ws = (-1.75, 0.55)
        holes = []
        for x in ws:
            a, c, lo, hi = x - 0.85, x + 0.85, 1.12, 2.22
            holes.append(rect(a, c, lo, hi))
            p.lining(b, "Trim", a, c, lo, hi, 0, 0.12)
            p.pane(b, a, c, lo + 0.55, hi, 0.05, "Trim", 0.05, 0.03)  # sliding glass above the open hatch
            p.bar(b, "Trim", x - 0.02, x + 0.02, lo, hi, 0.045)
            b.box("Zinc", a - 0.1, c + 0.1, -0.38, 0.12, lo - 0.05, lo, "")
            for s in (-1, 1):
                b.tube("Trim", [(x + s * 0.7, -0.33, lo - 0.05), (x + s * 0.7, 0, lo - 0.35)], 0.02, 3, False)
            b.text("Accent", "ORDER" if x < 0 else "PICK UP", x, hi + 0.13, 0.11, -0.006, "Arial Narrow Bold.ttf")
        b.sheet("Wall", rect(-X, X, G - 0.3, zf), holes, 0, 0.0, [("Wall", 0.6)])
        b.box("Accent", -X, X, -0.012, 0, G + 0.02, 0.62, "+y")
        p.corner_boards(b, -X, X, G, 2.8, 0.09)
        p.place(b, "menu", 1.95, 1.10, 0.0, 0.03, "Accent", 1.35)
        p.place(b, "open", -3.85, 1.75, -0.02, 0.0)
        x, z, w, h = p.place(b, "snacks", -1.9, zf + 0.28, -0.90, 0.06, "Accent", 1.05)
        for u in (x + 0.3, x + w - 0.3):
            b.box("Ironwork", u - 0.03, u + 0.03, -0.90, -0.84, zf + 0.1, z + h - 0.1, "-z-y")
        b.box("Ironwork", x + 0.15, x + w - 0.15, -1.26, -1.18, zf + 0.22, zf + 0.29, "")  # trough lamp shining up at it
        for u in (x + w * 0.27, x + w * 0.73):
            b.light(u, -1.40, zf + 0.42, 3.0, (255, 236, 200))
    b.part("Roof")
    a, c = Y0 - 1.05, Y1 + 0.25
    b.face("Tin", [(-X - 0.3, a, zf + 0.20), (X + 0.3, a, zf + 0.20), (X + 0.3, c, zb + 0.14), (-X - 0.3, c, zb + 0.14)], out=(0, 0, 1))
    b.face("Trim", [(-X - 0.3, a, zf + 0.02), (X + 0.3, a, zf + 0.02), (X + 0.3, c, zb), (-X - 0.3, c, zb)], out=(0, 0, -1))
    b.box("Fascia", -X - 0.3, X + 0.3, a - 0.03, a, zf - 0.04, zf + 0.24, "")
    for s in (-1, 1):
        x = s * (X + 0.3)
        b.face("Fascia", [(x, a, zf - 0.04), (x, a, zf + 0.22), (x, c, zb + 0.16), (x, c, zb - 0.04)], out=(s, 0, 0))
        b.tube("Trim", [(s * (X + 0.1), a + 0.12, 0.0), (s * (X + 0.1), a + 0.12, zf + 0.02)], 0.04, 6, False)
    for i in range(9):  # yellow bulbs that keep the moths off
        x = -4.0 + i
        b.lathe("LampWarm", [(0.0, zf - 0.08), (0.045, zf - 0.05), (0.035, zf + 0.02)], x, a + 0.18, 6, caps=False)
    b.light(-2.0, a + 0.1, zf - 0.3, 5.5, (255, 210, 130))
    b.light(1.8, a + 0.1, zf - 0.3, 5.5, (255, 210, 130))
    b.part("Inside")
    with b.at(0, Y0, 0):
        d = 2.6
        p.interior(b, -3.4, 2.4, 0.10, d, G, 2.4, floor="Lino")
        b.box("Zinc", -3.3, 2.3, d - 0.6, d, G, 1.02, "-z+y")
        b.box("Zinc", -2.6, -2.1, d - 0.5, d, 1.02, 1.70, "-z+y")  # soft-serve machine
        b.box("Ironwork", -1.2, -0.5, d - 0.5, d, 1.02, 1.32, "-z+y")
        p.shelves(b, 0.0, 2.2, d - 0.3, d, 1.35, 3)
        p.tube_light(b, -1.6, 0.2, 1.2, 2.38)
        b.light(-0.6, 0.9, 2.0, 5.0, (244, 246, 236))
    b.part("Walls")
    for s, turn, lo, hi in ((1, 90, Y0, Y1), (-1, 270, -Y1, -Y0)):
        with b.at(s * X, 0, 0, turn):
            t = lambda u: zf + ((u if s > 0 else -u) - Y0) * (zb - zf) / (Y1 - Y0)
            hs = [p.window(b, (lo + hi) / 2, 1.25, 0.8, 0.8, ((1, 1), (1, 1)), "none", lit=s < 0, casing=0.07, head=None)]
            b.sheet("Wall", [(lo, G - 0.3), (hi, G - 0.3), (hi, t(hi)), (lo, t(lo))], hs, 0, 0.0, [("Wall", 0.6)])
            b.box("Accent", lo, hi, -0.012, 0, G + 0.02, 0.62, "+y")
            p.corner_boards(b, lo, hi, G, 2.35, 0.09)
    with b.at(0, Y1, 0, 180):
        d = p.door(b, -1.6, G, 0.85, 2.0, "plank", "Door", casing=0.08, head=False)
        b.sheet("Wall", rect(-X, X, G - 0.3, zb + 0.06), [d], 0, 0.0, [("Wall", 0.6)])
        b.box("Zinc", 0.6, 1.5, -0.18, 0, 0.9, 1.6, "+y")
        p.cylinder_tank(b, 2.4, -0.2, 0, 0.16)
        p.cylinder_tank(b, 2.8, -0.2, 0, 0.16)
        p.jar_lamp(b, -0.9, 2.1)
    b.box("Stonework", -X - 0.1, X + 0.1, Y0 - 1.15, Y0 + 0.1, -0.4, G, "-z")
    b.part("Tables")
    picnic_table(b, -3.75, -2.45, 0, 12, 1.6)
    picnic_table(b, 3.7, -2.45, 0, -8, 1.6)
    x, y = 3.7, -2.45  # parasol
    b.tube("White", [(x, y, 0.0), (x, y, 2.42)], 0.022, 5, False)
    n = 8
    for i in range(n):
        q, r = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        b.face("Accent" if i % 2 else "White", [(x + 0.86 * math.cos(q), y + 0.86 * math.sin(q), 2.05), (x + 0.86 * math.cos(r), y + 0.86 * math.sin(r), 2.05), (x, y, 2.45)], out=(math.cos(q), math.sin(q), 1))
    p.bin_can(b, -1.9, -1.45, 0, "Accent")
    b.solid(-X, X, Y0, Y1, -0.4, 2.8)
    b.solid(-4.55, -2.95, -3.1, -1.8, 0, 0.75)
    b.solid(2.9, 4.5, -3.1, -1.8, 0, 0.75)


def hulk(b, x, y, z, turn, paint, kind="sedan", flat=0.0, bonnet=True, wheels=(1, 1, 1, 1)):
    """Old car past driving: body, glass, a wheel or two missing. Local x is its length, front to +x."""
    if kind == "wagon":
        side = [(-2.25, 0.35), (2.3, 0.35), (2.35, 0.62), (2.2, 0.86), (1.05, 0.94), (-2.3, 0.94), (-2.32, 0.6)]
        roof, base = (-2.05, 0.35), (-2.25, 0.98)
    elif kind == "pickup":
        side = [(-2.4, 0.42), (2.3, 0.42), (2.35, 0.72), (2.2, 1.0), (1.0, 1.08), (-2.4, 1.08)]
        roof, base = (-0.35, 0.45), (-0.55, 0.92)
    else:
        side = [(-2.25, 0.35), (2.25, 0.35), (2.3, 0.62), (2.1, 0.82), (0.95, 0.92), (-1.25, 0.94), (-2.25, 0.84), (-2.32, 0.58)]
        roof, base = (-0.95, 0.25), (-1.45, 0.95)
    top = 1.42 if kind != "pickup" else 1.72
    top -= flat
    W = 0.86
    with b.at(x, y, z, turn):
        q = side[::-1]
        for s in (-1, 1):
            b.face(paint, [(u, s * W, v) for u, v in side], out=(0, s, 0))
        for (u0, v0), (u1, v1) in zip(side[1:], side[2:] + side[:1]):
            m = "Dark" if (not bonnet and u0 > 1.5 and v0 > 0.8 and u1 < 1.2) else paint
            b.face(m, [(u0, -W, v0), (u0, W, v0), (u1, W, v1), (u1, -W, v1)], out=(u0 + u1, 0, v0 + v1 - 1.2))
        deck = max(v for _, v in side)
        i, t = 0.14, top
        lo = [(base[0], deck - 0.02), (base[1], deck - 0.02)]
        for s in (-1, 1):
            b.face("Dark", [(lo[0][0], s * (W - 0.03), lo[0][1]), (lo[1][0], s * (W - 0.03), lo[1][1]), (roof[1], s * (W - i), t), (roof[0], s * (W - i), t)], out=(0, s, 0))
            m = (roof[0] + roof[1]) / 2
            for u, v in ((m, (lo[0][0] + lo[1][0]) / 2),) if kind != "pickup" else ():
                b.face(paint, [(v - 0.05, s * (W - 0.02), deck), (v + 0.05, s * (W - 0.02), deck), (u + 0.05, s * (W - i + 0.01), t), (u - 0.05, s * (W - i + 0.01), t)], out=(0, s, 0))
        for k in (0, 1):
            b.face("Dark", [(lo[k][0], -W + 0.05, deck - 0.02), (lo[k][0], W - 0.05, deck - 0.02), (roof[k], W - i, t), (roof[k], -W + i, t)], out=(1 if k else -1, 0, 0.3))
        b.box(paint, roof[0] - 0.05, roof[1] + 0.05, -W + i - 0.02, W - i + 0.02, t - 0.02, t + 0.05, "-z")
        for f, u in ((1, 2.32), (-1, -2.32 if kind != "pickup" else -2.42)):
            b.box("Zinc", *sorted((u, u + f * 0.08)), -W, W, 0.42, 0.56, "")
        for s in (-1, 1):
            b.box("Letters" if s > 0 else "Dark", 2.27, 2.35, s * 0.62 - 0.11, s * 0.62 + 0.11, 0.62, 0.78, "-x")
        for on, u, s in zip(wheels, (1.42, 1.42, -1.42, -1.42), (-1, 1, -1, 1)):
            if on:
                with b.at(u, s * (W - 0.16), 0.30, 0 if s < 0 else 180, 90):
                    b.lathe("Ironwork", [(0.31, 0.0), (0.31, 0.18), (0.18, 0.185)], sides=9, caps=False)
                    b.lathe("Zinc", [(0.18, 0.17), (0.0, 0.20)], sides=7, caps=False)
            y = s * W * 1.004  # arch
            b.face("Dark", [(u - 0.37, y, 0.34), (u + 0.37, y, 0.34), (u + 0.35, y, 0.50), (u + 0.22, y, 0.64), (u - 0.22, y, 0.64), (u - 0.35, y, 0.50)], out=(0, s, 0))
        belt = max(v for _, v in side) - 0.04
        for s in (-1, 1):  # door gaps, a strip along the flank and handles
            y = s * (W + 0.004)
            for u in (0.88, -0.22) + ((-1.05,) if kind != "pickup" else ()):
                b.face("Dark", [(u - 0.012, y, 0.40), (u + 0.012, y, 0.40), (u + 0.012, y, belt), (u - 0.012, y, belt)], out=(0, s, 0))
            b.face("Zinc", [(-1.0, y, 0.585), (1.0, y, 0.585), (1.0, y, 0.615), (-1.0, y, 0.615)], out=(0, s, 0))
            b.box("Zinc", -0.12, 0.04, *sorted((s * W, s * (W + 0.03))), 0.74, 0.77, "")
            b.box("Rust", -0.95, 0.85, *sorted((s * W, s * (W + 0.006))), 0.35, 0.43, "-z")


def salvage(b):
    """Auto salvage: rusty tin shed, board fence with a hand-painted sign, wrecks in rows behind it."""
    b.ground = 0.0
    b.colour("TinRust", (226, 214, 200))
    b.colour("Barnboard", (196, 190, 180))
    b.colour("Door", (84, 96, 82))
    b.same = {"Trim": "Timber", "Deck": "Planks", "Barnboard": "Planks"}
    b.colour("Planks", (158, 146, 130))
    b.colour("Timber", (134, 118, 98))
    b.part("Shed")
    X0, X1, Y0, Y1, zf, zb = -7.6, -1.9, 0.2, 5.4, 4.15, 3.2
    with b.at((X0 + X1) / 2, Y0, 0):
        h = (X1 - X0) / 2
        d = rect(-2.3, 0.7, 0.04, 2.95)
        p.lining(b, "Trim", -2.3, 0.7, 0.04, 2.95, 0, 0.10)
        man = p.door(b, 1.75, 0.04, 0.9, 2.0, "half", "Door", casing=0.08, lit=True, head=False)
        b.sheet("TinRust", rect(-h, h, -0.6, zf), [d, man], 0)
        p.ribs(b, "TinRust", -h, h, 0, zf, 0, 0.6, [(-2.35, 0.75, 0, 3.0), (1.1, 2.4, 0, 2.3)])
        p.interior(b, -2.7, 1.1, 0.10, 3.6, 0.04, 3.1, floor="Stonework", wall="Dark", ceiling="Dark")
        b.box("Timber", -2.5, 0.9, 2.9, 3.6, 0.04, 0.95, "-z+y")
        for i in range(6):
            b.box(("Zinc", "Accent", "Ironwork")[i % 3], -2.3 + i * 0.52, -2.0 + i * 0.52, 3.0, 3.4, 0.95, 1.15 + 0.1 * (i % 3), "-z")
        p.gooseneck(b, -0.8, 3.25, out=0.55, reach=5.5)
        for u in (-2.55, 0.95):  # hubcaps nailed up
            for i in range(4):
                with b.at(u, 0, 0.8 + i * 0.52, 0, 90):
                    b.lathe("Zinc", [(0.19, 0.045), (0.12, 0.07), (0.0, 0.05)], sides=8, caps=False)
    for x, turn, s in ((X1, 90, 1), (X0, 270, -1)):
        with b.at(x, 0, 0, turn):
            lo, hi = (Y0, Y1) if s > 0 else (-Y1, -Y0)
            t = lambda u: zf + ((u if s > 0 else -u) - Y0) * (zb - zf) / (Y1 - Y0)
            b.sheet("TinRust", [(lo, -0.6), (hi, -0.6), (hi, t(hi) + 0.1), (lo, t(lo) + 0.1)], (), 0)
            p.ribs(b, "TinRust", lo, hi, 0, zb, 0, 0.6)
    with b.at((X0 + X1) / 2, Y1, 0, 180):
        b.sheet("TinRust", rect(-h, h, -0.6, zb + 0.1), (), 0)
    k = (zb - zf) / (Y1 - Y0)
    a, c = Y0 - 0.35, Y1 + 0.15
    za, zc = zf - 0.35 * k + 0.06, zb + 0.15 * k + 0.06
    b.face("TinRust", [(X0 - 0.15, a, za + 0.05), (X1 + 0.15, a, za + 0.05), (X1 + 0.15, c, zc + 0.05), (X0 - 0.15, c, zc + 0.05)], out=(0, 0, 1))
    b.box("Timber", X0 - 0.15, X1 + 0.15, a - 0.02, a, za - 0.1, za + 0.05, "")
    b.face("Dark", [(X0 - 0.15, a, za), (X1 + 0.15, a, za), (X1 + 0.15, Y0, zf + 0.05), (X0 - 0.15, Y0, zf + 0.05)], out=(0, 0, -1))
    b.tube("Ironwork", [(-3.0, 4.2, 3.2), (-3.0, 4.2, 5.35)], 0.09, 6, False)
    b.lathe("Ironwork", [(0.18, 5.35), (0.0, 5.5)], -3.0, 4.2, 7, caps=False)
    b.part("Fence")
    rng = b.rng
    fy = -5.35
    for x0, x1 in ((-7.75, -2.2), (1.9, 7.75)):  # boards of uneven height either side of the gate
        x = x0
        while x < x1 - 0.05:
            w = min(rng.uniform(0.55, 0.95), x1 - x)
            t = 2.05 + rng.uniform(-0.10, 0.10)
            b.box("Barnboard", x + 0.01, x + w - 0.01, fy + rng.uniform(-0.015, 0.015), fy + 0.04, -0.4, t, "-z")
            x += w
        for z in (0.55, 1.6):
            b.box("Timber", x0, x1, fy + 0.04, fy + 0.12, z, z + 0.09, "-y")
    for x in (-2.1, 1.8):
        b.box("Timber", x - 0.10, x + 0.10, fy - 0.08, fy + 0.12, -0.5, 3.55, "-z")
    b.box("Timber", -2.2, 1.9, fy - 0.04, fy + 0.08, 3.45, 3.65, "")
    with b.at(-0.15, fy - 0.04, 0):
        p.place(b, "salvage", -1.8, 3.72, 0.0, 0.05, "Timber", 1.0)
    with b.at(3.1, fy - 0.02, 0):
        p.place(b, "trespass", 0, 1.2, 0.0)
    with b.at(1.8, fy + 0.1, 0, 74):  # gate leaf standing open
        b.box("Zinc", 0.0, 1.8, -0.02, 0.02, 0.2, 0.24, "")
        b.box("Zinc", 0.0, 1.8, -0.02, 0.02, 1.7, 1.74, "")
        for i in range(8):
            u = 0.02 + i * 0.25
            b.tube("Zinc", [(u, 0, 0.2), (u, 0, 1.72)], 0.014, 3, False)
    for s, x in ((-1, -7.75), (1, 7.7)):
        n = 8
        for i in range(n):
            y0, y1 = fy + (5.3 - fy) * i / n, fy + (5.3 - fy) * (i + 1) / n
            if s < 0 and y1 > 0.3:
                continue
            t = 2.0 + rng.uniform(-0.10, 0.10)
            b.box("Barnboard", *sorted((x, x - s * 0.04)), y0 + 0.01, y1 - 0.01, -0.4, t, "-z")
    b.part("Cars")
    hulk(b, 5.05, -3.7, 0.0, 4, "CarBlue", "sedan", 0.0, False, (0, 1, 1, 1))
    hulk(b, 4.95, -1.5, 0.0, -3, "CarTan", "wagon", 0.0, True, (1, 1, 0, 1))
    hulk(b, 5.1, 0.75, 0.0, 2, "CarRust", "pickup", 0.0, True, (1, 0, 1, 1))
    hulk(b, 5.0, -1.55, 1.42, 6, "CarRed", "sedan", 0.25, True, (0, 0, 0, 0))
    hulk(b, 5.05, 3.0, 0.0, -2, "CarGreen", "sedan", 0.0, True, (1, 1, 1, 1))
    hulk(b, -5.0, -3.4, 0.0, 176, "CarRed", "wagon", 0.0, False, (1, 1, 0, 0))
    for i, (x, y) in enumerate(((-1.35, 1.2), (-1.3, 2.0))):
        for j in range(5 - i * 2):
            z = j * 0.2
            b.lathe("Ironwork", [(0.32, z), (0.345, z + 0.05), (0.345, z + 0.13), (0.32, z + 0.18)] + ([(0.19, z + 0.17), (0.17, z + 0.05)] if j == 4 - i * 2 else []), x, y, 9, caps=False)
    b.box("Ironwork", 0.2, 0.9, 3.6, 4.2, 0, 0.55, "-z")
    b.box("Zinc", 0.3, 0.8, 3.7, 4.1, 0.55, 0.70, "-z")
    b.face("Yard", [(-7.7, fy, 0.02), (7.7, fy, 0.02), (7.7, 5.4, 0.02), (-7.7, 5.4, 0.02)], out=(0, 0, 1))
    b.solid(X0, X1, Y0, Y1, -0.6, 4.0)
    b.solid(-7.75, -2.0, fy - 0.05, fy + 0.15, -0.4, 2.1)
    b.solid(1.7, 7.75, fy - 0.05, fy + 0.15, -0.4, 2.1)
    b.solid(3.1, 7.75, -4.6, 3.9, 0, 1.5)
    b.solid(-7.4, -2.6, -4.3, -2.5, 0, 1.4)


def water_tower(b):
    """Four-legged town tank of about 1935 with a round bottom, catwalk and the name of the town."""
    b.colour("Tin", (170, 188, 190))
    b.colour("Zinc", (150, 166, 168))
    b.colour("Letters", (34, 52, 72))
    b.colour("Stone", (160, 156, 148))
    R, z0, z1, top = 3.04, 23.4, 29.4, 33.6
    n = 20
    b.part("Tank")
    b.lathe("Tin", [(0.55, z0 - 2.25), (1.45, z0 - 1.92), (2.32, z0 - 1.2), (2.84, z0 - 0.45), (R, z0)], 0, 0, n, caps=False)
    b.lathe("Tin", [(R, z0), (R, z1)], 0, 0, n, caps=False)
    b.lathe("Tin", [(R + 0.12, z1 - 0.02), (R + 0.12, z1 + 0.10), (0.30, z1 + 2.55)], 0, 0, n, smooth=False, caps=False)
    b.lathe("Zinc", [(0.42, z1 + 2.4), (0.42, z1 + 2.75), (0.55, z1 + 2.78), (0.0, z1 + 3.15)], 0, 0, 8, caps=False)
    b.tube("Zinc", [(0, 0, z1 + 3.1), (0, 0, top - 0.25)], 0.03, 4, False)
    b.lathe("LampWarm", [(0.0, top - 0.30), (0.10, top - 0.24), (0.10, top - 0.06), (0.0, top)], 0, 0, 6, caps=False)
    for z in (z0 + 1.72, z0 + 3.48, z0 + 5.24):  # plate seams
        b.lathe("Zinc", [(R + 0.004, z - 0.03), (R + 0.03, z), (R + 0.004, z + 0.03)], 0, 0, n, caps=False)
    # letters set round the tank, front and back
    rows = (("PELL", 4.36), ("FALLS", 2.60))
    for turn in (0, 180):
        for word, up in rows:
            for i, c in enumerate(word):
                with b.at(0, 0, 0, (i - (len(word) - 1) / 2) * 15.0 + turn), b.at(0, -R - 0.02, 0):
                    b.text("Letters", c, 0, z0 + up, 1.30, 0.0, "Arial Narrow Bold.ttf", 0.0, 1.0)
    # catwalk
    r = R + 0.62
    ring = lambda q, z, m=n: [(q * math.cos(2 * math.pi * (i + 0.5) / m), q * math.sin(2 * math.pi * (i + 0.5) / m), z) for i in range(m + 1)]
    lo, li = ring(r, z0), ring(R - 0.05, z0)
    for i in range(n):
        b.face("Zinc", [li[i], li[i + 1], lo[i + 1], lo[i]], out=(0, 0, -1))
        b.face("Zinc", [lo[i], lo[i + 1], (lo[i + 1][0], lo[i + 1][1], z0 + 0.16), (lo[i][0], lo[i][1], z0 + 0.16)], out=(lo[i][0], lo[i][1], 0))
    for v in (0.55, 1.05):
        b.tube("Zinc", ring(r, z0 + v), 0.022, 3, False)
    for i in range(0, n, 2):
        b.tube("Zinc", [lo[i], (lo[i][0], lo[i][1], z0 + 1.05)], 0.022, 3, False)
    b.part("Legs")
    ft, tp = 3.18, 2.18  # half spacing at the ground and under the tank
    zs = (0.35, 7.9, 15.4, z0 - 0.2)
    q = lambda z: ft + (tp - ft) * (z - zs[0]) / (zs[-1] - zs[0])
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.tube("Zinc", [(sx * q(zs[0]), sy * q(zs[0]), 0.2), (sx * tp, sy * tp, z0 + 0.1)], 0.21, 7, False)
            b.box("Stone", sx * ft - 0.22, sx * ft + 0.22, sy * ft - 0.22, sy * ft + 0.22, -1.5, 0.35, "-z")
    for i in range(3):
        za, zb = zs[i], zs[i + 1]
        a, c = q(za), q(zb)
        for s in (-1, 1):
            for f in (lambda u, v, z: (u, v, z), lambda u, v, z: (v, u, z)):
                b.tube("Zinc", [f(-a, s * a, za + 0.3), f(c, s * c, zb - 0.1)], 0.035, 3, False)
                b.tube("Zinc", [f(a, s * a, za + 0.3), f(-c, s * c, zb - 0.1)], 0.035, 3, False)
                if i < 2:
                    b.tube("Zinc", [f(-c, s * c, zb), f(c, s * c, zb)], 0.09, 4, False)
    b.tube("Tin", [(0, 0, -0.5), (0, 0, z0 - 2.2)], 0.55, 12, False)  # riser
    b.lathe("Stone", [(0.95, -0.5), (0.95, 0.3), (0.0, 0.3)], 0, 0, 10, caps=False)
    x, y = ft, -ft  # ladder up one leg
    for s in (-0.18, 0.18):
        b.tube("Zinc", [(x - 0.35 + s, y - 0.1, 2.6), (tp - 0.35 + s, -tp - 0.45, z0 + 1.0)], 0.02, 3, False)
    for i in range(26):
        t = (i + 0.5) / 26
        u, v, z = x - 0.35 + (tp - x) * t, y - 0.1 + (-tp - 0.35 - y) * t, 2.6 + (z0 - 1.6) * t
        b.tube("Zinc", [(u - 0.18, v, z), (u + 0.18, v, z)], 0.012, 3, False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.solid(sx * ft - 0.35, sx * ft + 0.35, sy * ft - 0.35, sy * ft + 0.35, -1.5, 8.0)
    b.solid(-0.6, 0.6, -0.6, 0.6, -0.5, z0 - 2)
    b.solid(-R, R, -R, R, z0 - 1.5, z1 + 1.5)


def tractor(b, x, y, z, turn):
    """Farm tractor of about 1960: red, upright, big back wheels. Front to local -y."""
    with b.at(x, y, z, turn):
        m = "Accent"
        b.box(m, -0.30, 0.30, -1.75, -0.25, 0.85, 1.35, "-z")
        b.box("Zinc", -0.24, 0.24, -1.77, -1.75, 0.80, 1.28, "+y")
        b.box("Ironwork", -0.20, 0.20, -1.65, 0.75, 0.50, 0.86, "")
        b.box(m, -0.75, 0.75, 0.15, 0.95, 1.02, 1.08, "")  # platform between the wings
        for s in (-1, 1):
            n = 5
            arc = [(0.55 + 0.80 * math.cos(math.pi * (0.10 + 0.8 * i / n)), 0.72 + 0.80 * math.sin(math.pi * (0.10 + 0.8 * i / n))) for i in range(n + 1)]
            for (ya, za), (yb, zb) in zip(arc, arc[1:]):
                b.face(m, [(s * 0.55, ya, za), (s * 0.98, ya, za), (s * 0.98, yb, zb), (s * 0.55, yb, zb)], out=(0, ya - 0.55, za - 0.7))
            wheel(b, s * 0.60, 0.55, 0, 0.72, 0.36, s, "Ironwork", "Letters", 14)
            wheel(b, s * 0.48, -1.35, 0, 0.36, 0.16, s, "Ironwork", "Letters", 10)
            with b.at(s * 0.40, -1.35, 1.05, 0, 90):
                b.lathe("Letters", [(0.09, 0.0), (0.09, 0.05), (0.0, 0.07)], sides=7, caps=False)
        b.tube("Ironwork", [(-0.5, -1.35, 0.42), (0.5, -1.35, 0.42)], 0.05, 4, False)
        b.tube("Ironwork", [(0.12, -1.1, 1.35), (0.12, -1.1, 2.0)], 0.035, 5, False)
        b.tube("Ironwork", [(0, -0.25, 1.30), (0, 0.10, 1.55)], 0.02, 3, False)
        with b.at(0, 0.10, 1.55, 0, 35):
            b.lathe("Ironwork", [(0.21, 0.0), (0.19, 0.03)], sides=10, caps=False)
        b.box("Ironwork", -0.22, 0.22, 0.45, 0.80, 1.22, 1.30, "")
        b.box("Ironwork", -0.22, 0.22, 0.76, 0.82, 1.30, 1.55, "-z")


def machine_shed(b):
    """Pole shed for machinery: open to the front, steel on three sides, tractor, hay wagon and a rake inside."""
    X, Y0, Y1, zf, zb = 9.75, -5.1, 5.15, 5.93, 4.55
    b.ground = 0.0
    b.colour("Tin", (176, 178, 176))
    b.colour("Accent", (148, 40, 32))
    b.colour("Fascia", (60, 92, 66))
    b.colour("Letters", (202, 190, 150))
    b.always = {"CarBlue"}
    b.colour("Timber", (128, 110, 88))
    b.same = {"Trim": "Zinc"}
    zz = lambda y: zf + (y - Y0) * (zb - zf) / (Y1 - Y0)
    b.part("Shell")
    with b.at(0, Y1, 0, 180):
        b.sheet("Tin", rect(-X, X, -0.5, zb + 0.10), (), 0, 0.0)
        p.ribs(b, "Tin", -X, X, 0, zb, 0, 0.8)
    b.face("Tin", [(-X, Y1 - 0.05, 0), (X, Y1 - 0.05, 0), (X, Y1 - 0.05, zb + 0.10), (-X, Y1 - 0.05, zb + 0.10)], out=(0, -1, 0))
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, 0, 0, turn):
            lo, hi = (Y0, Y1) if s > 0 else (-Y1, -Y0)
            t = lambda u: zz(u if s > 0 else -u)
            b.sheet("Tin", [(lo, -0.5), (hi, -0.5), (hi, t(hi) + 0.08), (lo, t(lo) + 0.08)], (), 0)
            p.ribs(b, "Tin", lo, hi, 0, zb, 0, 0.8)
        x = s * (X - 0.05)
        b.face("Tin", [(x, Y0, 0), (x, Y1, 0), (x, Y1, zb + 0.08), (x, Y0, zf + 0.08)], out=(-s, 0, 0))
        b.box("Fascia", *sorted((s * X + s * 0.04, s * (X - 0.12))), Y0 - 0.05, Y0 + 0.02, -0.3, zf, "-z")
    e, f = 0.5, 0.2
    za, zc = zz(Y0 - e) + 0.12, zz(Y1 + f) + 0.12
    for a, c in ((-X - 0.2, 0), (0, X + 0.2)):
        b.face("Tin", [(a, Y0 - e, za), (c, Y0 - e, za), (c, Y1 + f, zc), (a, Y1 + f, zc)], out=(0, 0, 1))
    b.face("Tin", [(-X - 0.2, Y0 - e, za - 0.04), (X + 0.2, Y0 - e, za - 0.04), (X + 0.2, Y1 + f, zc - 0.04), (-X - 0.2, Y1 + f, zc - 0.04)], out=(0, 0, -1))
    b.box("Fascia", -X - 0.2, X + 0.2, Y0 - e - 0.03, Y0 - e, za - 0.22, za + 0.02, "")
    for s in (-1, 1):
        x = s * (X + 0.2)
        b.face("Fascia", [(x, Y0 - e, za - 0.18), (x, Y0 - e, za + 0.02), (x, Y1 + f, zc + 0.02), (x, Y1 + f, zc - 0.18)], out=(s, 0, 0))
    b.part("Frame")
    xs = [-X + 0.2, -X * 0.5, 0, X * 0.5, X - 0.2]
    for i, x in enumerate(xs):
        b.box("Timber", x - 0.10, x + 0.10, Y0, Y0 + 0.2, -0.5, zf - 0.35, "-z+z")
        b.box("Timber", x - 0.08, x + 0.08, 0.0, 0.16, -0.5, zz(0) - 0.3, "-z+z")
        b.tube("Timber", [(x, Y0 + 0.1, zz(Y0) - 0.2), (x, Y1 - 0.1, zz(Y1) - 0.2)], 0.13, 4, False)
        if 0 < i < 4:
            for s in (-1, 1):
                b.tube("Timber", [(x, Y0 + 0.1, zf - 1.4), (x + s * 0.95, Y0 + 0.1, zf - 0.4)], 0.07, 4, False)
    b.box("Timber", -X, X, Y0 - 0.06, Y0 + 0.02, zf - 0.55, zf - 0.22, "")
    for i in range(5):
        y = Y0 + 1.2 + i * 2.0
        b.box("Timber", -X, X, y - 0.04, y + 0.04, zz(y) - 0.06, zz(y) + 0.06, "+z-x+x")
    b.face("Yard", [(-X, Y0 - 0.3, 0.02), (X, Y0 - 0.3, 0.02), (X, Y1, 0.02), (-X, Y1, 0.02)], out=(0, 0, 1))
    b.part("Machines")
    tractor(b, -7.1, -2.0, 0.0, 8)
    # hay wagon with a load
    x, y = -2.4, 0.6
    b.box("Timber", x - 1.15, x + 1.15, y - 2.3, y + 2.3, 0.85, 0.95, "")
    for sy in (-1.5, 1.5):
        for s in (-1, 1):
            wheel(b, x + s * 0.82, y + sy, 0, 0.36, 0.18, s, "Ironwork", "Accent", 10)
        b.tube("Ironwork", [(x - 0.8, y + sy, 0.42), (x + 0.8, y + sy, 0.42)], 0.05, 4, False)
    b.tube("Ironwork", [(x, y - 2.3, 0.7), (x, y - 4.0, 0.35)], 0.05, 4, False)
    b.box("Bits:hay", x - 1.05, x + 1.05, y - 0.9, y + 2.2, 0.95, 2.35, "-z")
    b.box("Bits:hay", x - 1.0, x + 0.2, y - 0.4, y + 1.8, 2.35, 2.72, "-z")
    # side rake and a plough on the right, drums and a ladder at the back
    x, y = 2.6, -0.8
    b.tube("Fascia", [(x - 1.5, y + 1.0, 0.75), (x + 1.4, y - 1.2, 0.75)], 0.07, 4)
    for i in range(5):
        t = i / 4
        with b.at(x - 1.4 + 2.7 * t, y + 0.92 - 2.05 * t - 0.1, 0.62, -38, 90):
            ring = [(0.52 * math.cos(math.pi * k / 4), 0.52 * math.sin(math.pi * k / 4), 0.0) for k in range(9)]
            b.tube("Rust", ring, 0.022, 3, False)
            for k in range(3):
                b.tube("Rust", [ring[k], ring[k + 4]], 0.014, 3, False)
    b.tube("Fascia", [(x, y, 0.75), (x - 0.6, y - 2.4, 0.4)], 0.05, 4)
    wheel(b, x + 1.7, y - 0.6, 0, 0.32, 0.14, 1, sides=10)
    wheel(b, x - 1.3, y + 1.5, 0, 0.32, 0.14, -1, sides=10)
    b.box("Timber", 5.6, 9.2, 4.0, 4.9, 0.02, 0.9, "-z")  # bench and clutter
    for i in range(5):
        b.box(("Accent", "Zinc", "Paper")[i % 3], 5.8 + i * 0.62, 6.2 + i * 0.62, 4.2, 4.7, 0.9, 1.15 + (i % 2) * 0.2, "-z")
    drum(b, 8.9, 2.9)
    drum(b, 8.9, 2.2, 0, "Ironwork")
    rings = [((5.7, 8.5), (-3.5, 0.9), 0.02), ((5.95, 8.2), (-3.2, 0.6), 0.75), ((6.1, 8.05), (-3.0, 0.45), 1.0), ((6.3, 7.85), (-1.9, 0.2), 1.42), ((6.6, 7.55), (-1.4, -0.2), 1.52)]  # a car under a tarp
    for lo, hi in zip(rings, rings[1:]):
        c = [[(r[0][i], r[1][j], r[2]) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))] for r in (lo, hi)]
        for i in range(4):
            j = (i + 1) % 4
            b.face("CarBlue", [c[0][i], c[0][j], c[1][j], c[1][i]], out=(c[0][i][0] + c[0][j][0] - 14.1, c[0][i][1] + c[0][j][1] + 2.4, 1), smooth=True)
    b.face("CarBlue", [(rings[-1][0][i], rings[-1][1][j], 1.52) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))], out=(0, 0, 1), smooth=True)
    p.jar_lamp(b, 0, 4.4, Y0 - 0.06)
    b.solid(-X, X, Y1 - 0.15, Y1, -0.5, zb)
    b.solid(-X, -X + 0.15, Y0, Y1, -0.5, zf)
    b.solid(X - 0.15, X, Y0, Y1, -0.5, zf)
    b.solid(-8.2, -6.0, -3.9, -0.6, 0, 1.6)
    b.solid(-3.6, -1.2, -1.8, 3.0, 0, 2.3)
    b.solid(1.0, 9.4, -3.3, 4.9, 0, 1.2)


def bandstand(b):
    """Bandstand on the green, 1892: eight sides, turned posts and brackets under a bell-shaped roof."""
    b.colour("Trim", (236, 234, 226))
    b.colour("Roof", (104, 112, 108))
    b.colour("Fascia", (70, 98, 84))
    R, F = 2.64, 0.82
    c8 = math.cos(math.pi / 8)
    corner = lambda r, i, z: (r / 1 * math.cos(math.pi / 4 * (i + 0.5) - math.pi / 2 - math.pi / 4), r * math.sin(math.pi / 4 * (i + 0.5) - math.pi / 2 - math.pi / 4), z)
    side = 2 * R * math.sin(math.pi / 8)
    b.face("Deck", [corner(R + 0.08, i, F) for i in range(8)], out=(0, 0, 1))
    for i in range(8):
        a, c = corner(R + 0.08, i, F), corner(R + 0.08, i + 1, F)
        b.face("Trim", [(a[0], a[1], F - 0.12), (c[0], c[1], F - 0.12), c, a], out=(a[0] + c[0], a[1] + c[1], 0))
        with b.at(0, 0, 0, 45 * i), b.at(0, -R * c8, 0):
            h = side / 2
            if i == 0:  # open front with steps
                p.steps(b, -h + 0.12, h - 0.12, -0.46, 0, F, 3, "Deck", "Trim")
                b.sheet("Trim", rect(-h, h, -0.5, F - 0.1), (), 0.02)
            else:
                p.lattice(b, -h + 0.05, h - 0.05, 0.02, F - 0.12, 0.0, "Trim")
                b.face("Dark", [(-h, 0.12, -0.5), (h, 0.12, -0.5), (h, 0.12, F - 0.1), (-h, 0.12, F - 0.1)], out=(0, -1, 0))
                p.rail(b, -h + 0.06, h - 0.06, 0.0, F, 0.80, 0.16)
            z = 3.22  # beam, brackets and a spindle frieze
            b.box("Trim", -h - 0.02, h + 0.02, -0.06, 0.06, z, z + 0.24, "-x+x")
            b.box("Trim", -h, h, -0.02, 0.02, z - 0.30, z - 0.26, "-x+x")
            for k in range(9):
                u = -h + 0.1 + (2 * h - 0.2) * k / 8
                b.face("Trim", [(u - 0.015, 0, z - 0.26), (u + 0.015, 0, z - 0.26), (u + 0.015, 0, z), (u - 0.015, 0, z)], out=(0, -1, 0))
            for s in (-1, 1):
                p.bracket(b, s * (h - 0.05), 0.0, z - 0.30, 0.38, 0.42, -s)
        x, y, _ = corner(R - 0.02, i, 0)
        p.turned_post(b, x, y, F, 3.24, sides=7)
        b.box("Stone", x - 0.16, x + 0.16, y - 0.16, y + 0.16, -0.8, F - 0.1, "-z+z")
    # bell-curved roof in eight leaves
    prof = [(3.02, 3.40), (2.36, 3.66), (1.58, 4.10), (0.78, 4.66), (0.24, 4.98)]
    for i in range(8):
        for (ra, za), (rb, zb) in zip(prof, prof[1:]):
            q = [corner(ra, i, za), corner(ra, i + 1, za), corner(rb, i + 1, zb), corner(rb, i, zb)]
            b.face("Roof", q, out=(q[0][0] + q[1][0], q[0][1] + q[1][1], 3))
        a, c = corner(3.02, i, 3.40), corner(3.02, i + 1, 3.40)
        b.face("Trim", [(a[0], a[1], 3.28), (c[0], c[1], 3.28), c, a], out=(a[0] + c[0], a[1] + c[1], 0))
        d, e = corner(R - 0.1, i, 3.28), corner(R - 0.1, i + 1, 3.28)
        b.face("Trim", [(a[0], a[1], 3.28), (c[0], c[1], 3.28), e, d], out=(0, 0, -1))
    b.face("Trim", [corner(R, i, 3.30) for i in range(8)], out=(0, 0, -1))  # boarded ceiling
    b.lathe("Fascia", [(0.26, 4.94), (0.24, 5.06), (0.10, 5.12), (0.07, 5.22), (0.13, 5.32), (0.0, 5.6)], 0, 0, 8, caps=False)
    b.tube("Ironwork", [(0, 0, 3.3), (0, 0, 3.0)], 0.01, 3, False)
    b.lathe("LampWarm", [(0.0, 2.78), (0.10, 2.84), (0.12, 2.93), (0.05, 3.02)], 0, 0, 8, caps=False)
    b.light(0, 0, 2.7, 6.0)
    for i, a in enumerate((30, 100, 160)):  # folding chairs left from Sunday
        with b.at(1.3 * math.cos(math.radians(a)), 1.3 * math.sin(math.radians(a)), F, a - 90 + 8 * i):
            b.box("Timber", -0.21, 0.21, -0.2, 0.2, 0.42, 0.45, "")
            b.box("Timber", -0.21, 0.21, 0.18, 0.21, 0.62, 0.84, "")
            for s in (-1, 1):
                b.tube("Ironwork", [(s * 0.2, 0.22, 0.84), (s * 0.2, -0.2, 0.0)], 0.012, 3, False)
                b.tube("Ironwork", [(s * 0.2, -0.18, 0.44), (s * 0.2, 0.22, 0.0)], 0.012, 3, False)
    b.solid(-2.1, 2.1, -2.1, 2.1, -0.8, F)
    b.solid(-R, R, -R, R, 3.3, 4.6)
