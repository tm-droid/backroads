"""The long buildings: mill, supermarket, motel, school. Many windows, so each one is kept cheap."""
import math

import buildings_parts as p
from buildings_kit import rect


def opening(x, z, w, h, arch=0.0, n=4):
    """Outline of a window opening with a low brick arch."""
    r = w / 2
    top = [(x + r - w * i / n, z + h + arch * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)] if arch else [(x + r, z + h), (x - r, z + h)]
    return [(x - r, z), (x + r, z)] + top


def mill_window(b, x, z, w, h, state="glass", arch=0.16, brick="Brick", panes=(4, 5), deep=0.16, fill="BrickDark", sill="Stonework", lit=False):
    """state: glass (steel sash), broken (some panes gone), brick (walled up), half (walled up below, glass above), boards."""
    hole = opening(x, z, w, h, arch)
    x0, x1, z1 = x - w / 2, x + w / 2, z + h
    back = 0.07 if state == "brick" else deep
    top = hole[2:]
    for u, s in ((x0, 1), (x1, -1)):
        b.face(brick, [(u, 0, z), (u, back, z), (u, back, z1), (u, 0, z1)], out=(s, 0, 0))
    for q, r in zip(top, top[1:]):
        b.face(brick, [(q[0], 0, q[1]), (r[0], 0, r[1]), (r[0], back, r[1]), (q[0], back, q[1])], out=(0, 0, -1))
    b.box(sill, x0 - 0.08, x1 + 0.08, -0.06, back, z - 0.14, z, "+y-z")
    if state == "brick":
        b.face(fill, [(u, back, v) for u, v in hole], out=(0, -1, 0))
        return hole
    if state == "boards":
        b.face("Planks", [(u, 0.05, v) for u, v in hole], out=(0, -1, 0))
        return hole
    lo = z
    if state == "half":
        lo = z + h * 0.55
        b.box(fill, x0, x1, 0.05, back, z, lo, "+y-z-x+x")
    out = [(max(x0, min(x1, u)), max(lo, v)) for u, v in hole]
    b.face("WindowLit" if lit else "Dark", [(u, deep, v) for u, v in out], out=(0, -1, 0))
    g = deep - 0.05
    nx, nz = panes
    nz = max(2, round(nz * (z1 - lo) / h))
    pw, ph = w / nx, (z1 - lo) / nz
    if state == "broken":
        for i in range(nx):
            for j in range(nz):
                if b.rng.random() > 0.28:
                    b.face("WindowGlass", [(x0 + i * pw, g + 0.01, lo + j * ph), (x0 + (i + 1) * pw, g + 0.01, lo + j * ph), (x0 + (i + 1) * pw, g + 0.01, lo + (j + 1) * ph), (x0 + i * pw, g + 0.01, lo + (j + 1) * ph)], out=(0, -1, 0))
    else:
        b.face("WindowGlass", [(u, g + 0.01, v) for u, v in out], out=(0, -1, 0))
    for i in range(1, nx):
        t = 0.030 if nx % 2 == 0 and i == nx // 2 else 0.016
        p.bar(b, "Trim", x0 + i * pw - t, x0 + i * pw + t, lo, z1 + arch * 0.9, g)
    for j in range(1, nz):
        p.bar(b, "Trim", x0, x1, lo + j * ph - 0.016, lo + j * ph + 0.016, g - 0.002)
    p.bar(b, "Trim", x0, x1, lo, lo + 0.07, g - 0.003)
    return hole


def coping(b, x0, x1, y, z, deep=0.45, high=0.14, mat="Stonework", out=0.06):
    b.box(mat, x0 - out, x1 + out, y - out, y + deep, z, z + high, "")


def mill(b):
    """Knitting mill of 1872: four floors of brick, stair tower on the road side, half its windows walled up."""
    X, Y0, Y1, H = 9.95, -16.6, 20.35, 14.55
    tw, tf = 2.65, -20.35  # stair tower: half width and front
    b.colour("BrickDark", (232, 206, 196))
    b.colour("Trim", (150, 150, 138))
    b.colour("Door", (70, 92, 84))
    b.colour("Planks", (168, 158, 140))
    b.colour("Fascia", (112, 106, 96))
    floors = (1.15, 4.65, 8.10, 11.45)
    r = b.rng
    pick = ("glass", "brick", "broken", "half", "brick", "boards", "glass", "brick")

    def wall(x0, x1, us, seed, skip=(), top=H, z0=-1.5):
        holes = []
        for f, z in enumerate(floors):
            for i, u in enumerate(us):
                if (f, i) in skip:
                    continue
                s = pick[(i * 5 + f * 3 + seed + (i * f) % 3) % 8]
                holes.append(mill_window(b, u, z, 1.45, (2.30, 2.15, 2.10, 1.95)[f], s))
        return holes

    def eaves(x0, x1, z=H):  # corbelled brick table
        b.box("Brick", x0, x1, -0.10, 0, z - 0.55, z - 0.28, "+y+z")
        b.box("Brick", x0, x1, -0.20, 0, z - 0.28, z, "+y+z")
        b.box("Fascia", x0 - 0.05, x1 + 0.05, -0.34, 0.1, z, z + 0.14, "")
        n = round((x1 - x0) / 1.05)
        for i in range(n):
            u = x0 + (x1 - x0) * (i + 0.5) / n
            b.box("Brick", u - 0.12, u + 0.12, -0.20, -0.10, z - 0.50, z - 0.28, "+y+z")

    b.part("Front")
    L = Y1 - Y0
    with b.at(0, Y0, 0):
        us = (-8.0, -4.6, 4.6, 8.0)
        holes = wall(-X, X, us, 1, skip={(0, 2), (0, 3)})
        d = rect(4.6, 7.6, 1.05, 4.0)  # freight opening with a rusty roll door
        holes.append(d)
        p.lining(b, "Brick", 4.6, 7.6, 1.05, 4.0, 0, 0.18)
        b.face("TinRust", [(4.6, 0.18, 1.05), (7.6, 0.18, 1.05), (7.6, 0.18, 4.0), (4.6, 0.18, 4.0)], out=(0, -1, 0))
        b.box("Stonework", 4.4, 7.8, -0.03, 0, 4.0, 4.32, "+y")
        b.sheet("Brick", rect(-X, X, -1.5, H), holes, 0, 0.30)
        eaves(-X - 0.0, X + 0.0)
        p.place(b, "danger", 3.55, 2.0)
        p.place(b, "trespass", 8.3, 2.2)
        b.box("Stonework", 3.9, 8.9, -1.55, 0, -0.6, 1.0, "+y-z")  # loading dock and its tin roof
        b.box("Timber", 3.9, 8.9, -1.62, -1.55, 0.62, 0.98, "+y")
        b.face("TinRust", [(3.7, -1.9, 4.45), (9.1, -1.9, 4.45), (9.1, 0, 5.05), (3.7, 0, 5.05)], out=(0, 0, 1))
        b.face("Fascia", [(3.7, -1.88, 4.42), (9.1, -1.88, 4.42), (9.1, 0, 5.02), (3.7, 0, 5.02)], out=(0, 0, -1))
        b.box("Fascia", 3.7, 9.1, -1.92, -1.86, 4.28, 4.46, "")
        p.gooseneck(b, 6.1, 5.35, out=0.5, reach=6.5)
        for u in (3.95, 8.85):
            b.tube("Ironwork", [(u, -1.8, 4.36), (u, 0, 3.2)], 0.035, 4, False)
    b.part("Tower")
    th = 17.36
    with b.at(0, tf, 0):
        holes = [mill_window(b, 0, z, 1.35, 2.0, s) for z, s in ((4.55, "glass"), (8.0, "broken"), (11.4, "boards"))]
        dr = opening(0, 0.35, 1.9, 2.65, 0.42, 6)
        for u, s in ((-0.95, 1), (0.95, -1)):
            b.face("Brick", [(u, 0, 0.35), (u, 0.30, 0.35), (u, 0.30, 3.0), (u, 0, 3.0)], out=(s, 0, 0))
        for q, t in zip(dr[2:], dr[3:]):
            b.face("Brick", [(q[0], 0, q[1]), (t[0], 0, t[1]), (t[0], 0.30, t[1]), (q[0], 0.30, q[1])], out=(0, 0, -1))
        with b.at(0, 0.24, 0):
            for s in (-1, 1):
                p.door(b, s * 0.48, 0.35, 0.93, 2.35, "four", "Door", casing=0, deep=0.0)
            b.face("Trim", [(-0.95, -0.01, 2.70), (0.95, -0.01, 2.70), (0.95, -0.01, 3.0)] + [(u, -0.01, v) for u, v in dr[2:]][1:-1] + [(-0.95, -0.01, 3.0)], out=(0, -1, 0))
        b.box("Stonework", -1.25, 1.25, -0.42, 0, -0.5, 0.33, "+y-z")
        b.sheet("Brick", rect(-tw, tw, -1.5, 15.55), holes + [dr], 0, 0.30)
        b.box("Stonework", -0.95, 0.95, -0.03, 0, 3.75, 4.20, "+y")
        b.text("Ironwork", "1872", 0, 3.97, 0.26, -0.034, "Rockwell.ttc")
        with b.at(0, 0, 0):
            for u, v, k in ((0, 14.15, 0),):  # clock that stopped, or its round hole
                pts = [(u + 0.55 * math.cos(a), v + 0.55 * math.sin(a)) for a in (math.pi * (i + 0.5) / 6 for i in range(12))]
                b.face("White", [(q, -0.03, t) for q, t in pts], out=(0, -1, 0))
                for q, t in zip(pts, pts[1:] + pts[:1]):
                    k = lambda e, f: (u + (e[0] - u) * f, -0.06, v + (e[1] - v) * f)
                    b.face("Stonework", [k(q, 1), k(t, 1), k(t, 1.2), k(q, 1.2)], out=(0, -1, 0))
                b.box("Ironwork", u - 0.02, u + 0.02, -0.05, -0.04, v, v + 0.42, "+y")
                b.box("Ironwork", u - 0.02, u + 0.30, -0.05, -0.04, v - 0.02, v + 0.02, "+y")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * tw, (tf + Y0) / 2, 0, turn):
            h = (Y0 - tf) / 2
            holes = [mill_window(b, 0, z, 1.2, 2.0, st) for z, st in zip(floors[1:], ("brick", "glass", "brick"))]
            b.sheet("Brick", rect(-h, h, -1.5, 15.55), holes, 0, 0.30)
    with b.at(0, (tf + Y0) / 2, 0):
        hd = (Y0 - tf) / 2
        with b.at(0, hd, 0, 180):
            b.sheet("Brick", rect(-tw, tw, H, 15.55), (), 0)
        for turn, a, d in ((0, tw, hd), (90, hd, tw), (180, tw, hd), (270, hd, tw)):
            with b.at(0, 0, 0, turn), b.at(0, -d, 0):
                b.box("Brick", -a, a, -0.12, 0, 15.15, 15.55, "+y")
                for i in range(6):
                    u = -a + 2 * a * (i + 0.5) / 6
                    b.box("Brick", u - 0.12, u + 0.12, -0.12, 0, 14.85, 15.15, "+y+z")
                e = 0.35  # low pyramid roof
                b.face("TinRust", [(-a - e, -e, 15.55), (a + e, -e, 15.55), (0, d, 16.75)], out=(0, -0.4, 1))
                b.box("Fascia", -a - e, a + e, -e, 0, 15.45, 15.56, "+y+z")
        b.tube("Zinc", [(0, 0, 16.7), (0, 0, th)], 0.03, 4)
    b.part("Sides")
    n = 9
    for s, turn, seed in ((1, 90, 3), (-1, 270, 6)):
        with b.at(s * X, (Y0 + Y1) / 2, 0, turn):
            us = [-L / 2 + 2.05 + (L - 4.1) * i / (n - 1) for i in range(n)]
            holes = wall(-L / 2, L / 2, us, seed)
            b.sheet("Brick", rect(-L / 2, L / 2, -1.5, H), holes, 0, 0.30)
            eaves(-L / 2, L / 2)
            for i in range(n - 1):  # iron tie plates between the windows
                u = (us[i] + us[i + 1]) / 2
                if i % 2 == 0:
                    for z in (4.05, 7.6, 11.0):
                        b.box("Ironwork", u - 0.17, u + 0.17, -0.03, 0, z - 0.045, z + 0.045, "+y")
                        b.box("Ironwork", u - 0.045, u + 0.045, -0.03, 0, z - 0.17, z + 0.17, "+y")
            if s > 0:
                p.place(b, "mills", -6.15, 7.06, -0.008, scale=0.60)
                p.downpipe(b, us[2] + 2.0, -0.28, H - 0.05, -0.05, mat="Ironwork", r=0.07)
            else:  # iron fire escape down two bays
                a, c = us[4] - 1.0, us[5] + 1.0
                for f, z in enumerate(floors[1:]):
                    y = -1.15
                    b.box("Ironwork", a, c, y, 0, z - 0.10, z - 0.05, "")
                    for q in ((a, y), (c, y), ((a + c) / 2, y)):
                        b.tube("Ironwork", [(q[0], q[1], z - 0.05), (q[0], q[1], z + 0.95)], 0.02, 3, False)
                    for v in (0.5, 0.95):
                        b.tube("Ironwork", [(a, 0, z + v), (a, y, z + v), (c, y, z + v), (c, 0, z + v)], 0.016, 3, False)
                    if f:
                        zl = floors[f]
                        for q in (-0.55, -1.05):
                            b.face("Ironwork", [(a + 0.5, q, zl - 0.05), (a + 0.62, q, zl - 0.15), (c - 0.5, q, z - 0.15), (c - 0.62, q, z - 0.05)], out=(0, -1, 0))
                        for k in range(1, 11):
                            t = k / 11
                            u, v = a + 0.55 + (c - a - 1.1) * t, zl - 0.08 + (z - zl) * t
                            b.box("Ironwork", u - 0.11, u + 0.11, -1.05, -0.55, v, v + 0.02, "-y+y-z")
                p.downpipe(b, us[7] + 2.0, -0.28, H - 0.05, -0.05, mat="Ironwork", r=0.07)
    with b.at(0, Y1, 0, 180):
        us = (-7.6, -3.8, 0.0, 3.8, 7.6)
        holes = wall(-X, X, us, 2)
        b.sheet("Brick", rect(-X, X, -1.5, H), holes, 0, 0.30)
        eaves(-X, X)
    b.part("Roof")
    b.face("Tar", [(-X, Y0, H + 0.02), (0, Y0, H + 0.60), (0, Y1, H + 0.60), (-X, Y1, H + 0.02)], out=(0, 0, 1))
    b.face("Tar", [(X, Y0, H + 0.02), (0, Y0, H + 0.60), (0, Y1, H + 0.60), (X, Y1, H + 0.02)], out=(0, 0, 1))
    for y, s in ((Y0, -1), (Y1, 1)):
        b.face("Fascia", [(-X, y, H + 0.02), (X, y, H + 0.02), (0, y, H + 0.60)], out=(0, s, 0))
    for y in (-8.0, 4.0, 13.0):
        b.lathe("Zinc", [(0.45, H + 0.4), (0.45, H + 1.25), (0.62, H + 1.3), (0.0, H + 1.7)], 0, y, 8, caps=False)
    b.box("Brick", -7.6, -6.2, 15.0, 16.4, H, 17.0, "-z")  # boiler stack
    b.box("Brick", -7.72, -6.08, 14.88, 16.52, 16.55, 16.85, "")
    b.box("BrickDark", 4.0, 7.0, 6.0, 10.0, H, 16.6, "-z+z")  # lift house
    b.box("Fascia", 3.9, 7.1, 5.9, 10.1, 16.6, 16.75, "-z")
    b.solid(-X, X, Y0, Y1, -1.5, H)
    b.solid(-tw, tw, tf, Y0, -1.5, 15.5)
    b.solid(3.9, 8.9, Y0 - 1.6, Y0, -0.6, 1.0)


def trolley(b, x, y, z=0.0):
    """Shopping cart, seen from the side; many in a row nest."""
    b.box("Zinc", x - 0.26, x + 0.26, y - 0.42, y + 0.36, z + 0.52, z + 0.54, "")
    for s in (-1, 1):
        for k in range(4):
            v = z + 0.60 + k * 0.10
            b.box("Zinc", x + s * 0.26 - 0.006, x + s * 0.26 + 0.006, y - 0.42, y + 0.36, v, v + 0.014, "-y+y")
        b.tube("Zinc", [(x + s * 0.24, y - 0.38, z + 0.10), (x + s * 0.24, y + 0.30, z + 0.16), (x + s * 0.26, y + 0.44, z + 1.0)], 0.012, 3, False)
        for u in (-0.36, 0.30):
            b.box("Ironwork", x + s * 0.24 - 0.02, x + s * 0.24 + 0.02, y + u - 0.06, y + u + 0.06, z, z + 0.12, "-z")
    for k in range(5):
        u = x - 0.2 + k * 0.1
        b.box("Zinc", u - 0.006, u + 0.006, y - 0.425, y - 0.415, z + 0.54, z + 0.92, "+y")
    b.box("Accent", x - 0.27, x + 0.27, y + 0.41, y + 0.45, z + 0.98, z + 1.02, "")


def market(b):
    """Supermarket of about 1972: tan block box, shingled mansard over a glass front between brick piers, cart bay."""
    X, Y0, Y1, H, G = 16.55, -9.25, 11.5, 5.55, 0.15
    walk = -11.55
    b.colour("Block", (212, 194, 160))
    b.colour("Trim", (120, 96, 72))
    b.colour("Roof", (112, 86, 66))
    b.colour("Door", (120, 96, 72))
    b.colour("Letters", (240, 236, 224))
    b.colour("Room", (222, 218, 204))
    b.colour("Fascia", (96, 74, 56))
    b.same = {"Deck": "Stonework"}
    gx0, gx1, gt = -9.6, 6.6, 3.05  # glass front
    dx = 8.9  # doors
    b.part("Front")
    with b.at(0, Y0, 0):
        n = 6
        holes = [rect(gx0, gx1, 0.62, gt), rect(dx - 1.75, dx + 1.75, G, gt)]
        b.sheet("BrickDark", rect(-X, X, -1.5, 3.4), holes, 0, 0.0)
        p.lining(b, "Trim", gx0, gx1, 0.62, gt, 0, 0.12)
        p.lining(b, "Trim", dx - 1.75, dx + 1.75, G, gt, 0, 0.12)
        for i in range(n):
            w = (gx1 - gx0) / n
            p.pane(b, gx0 + i * w, gx0 + (i + 1) * w, 0.62, gt, 0.08, "Trim", 0.045, 0.05)
        for i in range(n + 1):  # brick piers
            u = gx0 + (gx1 - gx0) * i / n
            if i % 2 == 0:
                b.box("BrickDark", u - 0.32, u + 0.32, -0.22, 0.06, -0.5, 3.4, "+y-z+z")
        for u, w, k in ((dx - 1.20, 1.0, 1), (dx - 0.40 + 0.0, 0.0, 0), (dx + 1.20, 1.0, 1)):
            if k:
                with b.at(0, 0.06, 0):
                    p.door(b, u - 0.02, G, w, 2.15, "glass", "Zinc", casing=0, deep=0.0, lit=None)
        with b.at(0, 0.06, 0):
            p.pane(b, dx - 0.70, dx + 0.68, G, 2.30, 0.0, "Zinc", 0.05)
            p.pane(b, dx - 1.75, dx + 1.75, 2.30, gt, 0.0, "Zinc", 0.05)
            for u in (dx - 1.73, dx + 1.70):
                b.box("Zinc", u, u + 0.03, 0, 0.05, G, 2.3, "+y")
        for i, (q, u) in enumerate((("special", -9.2), ("soap", -6.5), ("special", -3.8), ("soap", 1.4), ("special", 4.3))):
            p.place(b, q, u + 0.2 * (i % 2), 1.35 + 0.1 * (i % 3), 0.115)
        p.place(b, "hours", dx + 0.95, 1.35, 0.055)
    b.part("Mansard")
    # walk canopy with a shingled mansard all along
    m0, m1, mz0, mz1 = -X, X, 3.4, 6.1
    f = walk
    b.face("Soffit", [(m0, f, mz0), (m1, f, mz0), (m1, Y0, mz0), (m0, Y0, mz0)], out=(0, 0, -1))
    b.box("Trim", m0, m1, f, f + 0.06, mz0 - 0.02, mz0 + 0.26, "+y")
    y1 = f + 1.35
    for a, c in ((m0, -4.6), (-4.6, 4.6), (4.6, m1)):
        b.face("Roof", [(a, f, mz0 + 0.26), (c, f, mz0 + 0.26), (c, y1, mz1), (a, y1, mz1)], out=(0, -1, 0.5))
    for s, x in ((-1, m0), (1, m1)):
        b.face("Roof", [(x, f, mz0 + 0.26), (x, Y0 + 0.4, mz0 + 0.26), (x, Y0 + 0.4, mz1), (x, y1, mz1)], out=(s, 0, 0))
        b.box("Trim", *sorted((x, x - s * 0.06)), f + 0.06, Y0 + 0.4, mz0 - 0.02, mz0 + 0.26, "-y+y")
    b.box("Fascia", m0 - 0.05, m1 + 0.05, y1 - 0.06, y1 + 0.18, mz1, mz1 + 0.12, "")
    b.face("Fascia", [(m0, y1 + 0.17, H - 0.3), (m1, y1 + 0.17, H - 0.3), (m1, y1 + 0.17, mz1), (m0, y1 + 0.17, mz1)], out=(0, 1, 0))
    with b.at(0, f - 0.02, 0):  # sign panel with lit letters
        b.box("Fascia", -4.9, 4.9, 0, 1.3, 4.02, 5.62, "+y")
        for q in ((-4.9, 4.9, 5.62, 5.72), (-4.9, 4.9, 3.92, 4.02)):
            b.box("Trim", *q[:2], -0.05, 1.3, *q[2:], "+y")
        b.text("LettersLit", "VALLEY MARKET", 0, 4.93, 0.78, -0.02, "Arial Bold.ttf", 0.10, 0.92)
        b.text("Letters", "FOODS - MEATS - PRODUCE", 0, 4.24, 0.20, -0.008, "Arial Narrow Bold.ttf")
        b.light(0, -0.8, 4.8, 9.0, (255, 236, 200))
    for i in range(6):
        x = -14.0 + i * 5.6
        b.box("LampWarm", x - 0.6, x + 0.6, -10.6, -10.3, mz0 - 0.03, mz0 - 0.004, "+z")
        if i % 2:
            b.light(x, -10.4, 3.1, 7.5, (240, 244, 232))
    for i in range(5):  # posts at the kerb
        x = -15.6 + i * 7.8
        b.box("BrickDark", x - 0.28, x + 0.28, f + 0.12, f + 0.62, -0.5, mz0, "-z+z")
    b.box("Stonework", m0, m1, f - 0.12, Y0, -0.5, G, "+y-z")
    b.part("Carts")
    for r in range(2):
        for i in range(5):
            trolley(b, -12.4 + r * 0.75, -9.85 - i * 0.24, G)
    for x in (-13.0, -11.05):
        b.tube("SafetyYellow", [(x, -9.4, G), (x, -9.4, G + 0.85), (x, -11.1, G + 0.85), (x, -11.1, G)], 0.03, 4, False)
    with b.at(12.2, Y0 - 0.72, G):
        p.place(b, "ice", -0.75, 0.05, 0.0)
        b.box("White", -0.75, 0.75, 0.0, 0.72, 0.05, 1.60, "-y-z+y")
    with b.at(14.0, Y0 - 0.70, G):
        p.place(b, "soda", -0.41, 0.03, 0.0)
        b.box("Accent", -0.41, 0.41, 0.0, 0.70, 0.03, 1.83, "-y-z+y")
    p.bin_can(b, 7.0 - 0.1, Y0 - 0.55, G)
    b.box("PoleBlue", -15.6, -15.15, Y0 - 0.42, Y0, G, G + 1.15, "-z+y")  # newspaper box
    b.part("Inside")
    with b.at(0, Y0, 0):
        a, c, d = gx0 - 1.2, dx + 2.4, 8.6
        p.interior(b, a, c, 0.10, d, G, 3.7, floor="Lino")
        for i in range(5):  # checkout lanes
            u = -8.0 + i * 2.55
            b.box("Accent", u - 0.35, u + 0.35, 1.5, 3.3, G, G + 0.88, "-z")
            b.box("Zinc", u - 0.38, u + 0.38, 1.45, 3.35, G + 0.88, G + 0.93, "")
            b.box("Ironwork", u - 0.2, u + 0.22, 2.7, 3.1, G + 0.93, G + 1.30, "-z")
            b.tube("Zinc", [(u - 0.3, 1.6, G + 0.9), (u - 0.3, 1.6, G + 2.0)], 0.02, 3, False)
            b.box("LampWarm" if i in (0, 2) else "White", u - 0.42, u - 0.18, 1.55, 1.65, G + 2.0, G + 2.24, "")
        for i in range(6):  # ends of the aisles and their shelves
            u = -9.2 + i * 3.1
            p.shelves(b, u - 0.5, u + 0.5, 4.6, 4.95, G + 0.12, 5, "-y")
            p.shelves(b, u - 0.42, u - 0.02, 4.95, 8.4, G + 0.12, 5, "-x")
            p.shelves(b, u + 0.02, u + 0.42, 4.95, 8.4, G + 0.12, 5, "+x")
        for i in range(5):
            for y in (1.6, 4.2, 6.8):
                p.tube_light(b, -8.6 + i * 4.2, -7.0 + i * 4.2, y, 3.68)
        for x in (-6.0, 0.5, 7.0):
            b.light(x, 1.8, 3.2, 9.5, (244, 246, 236))
    b.part("Walls")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, 0, 0, turn):
            lo, hi = (Y0, Y1) if s > 0 else (-Y1, -Y0)
            b.sheet("Block", rect(lo, hi, -1.5, H), (), 0, 0.3)
            for i in range(1, 5):
                u = lo + (hi - lo) * i / 5
                b.box("Block", u - 0.2, u + 0.2, -0.10, 0, -1.0, H - 0.2, "+y-z")
            if s < 0:
                p.meter_and_mast(b, -9.0, 1.6, 5.2)
                b.box("Zinc", -8.4, -7.4, -0.42, 0, 0.3, 1.9, "+y")
    with b.at(0, Y1, 0, 180):
        dk = rect(-9.5, -6.5, 1.15, 4.0)
        p.rollup_door(b, -8.0, 1.15, 3.0, 2.85, 5, (), "Zinc", deep=0.16)
        p.lining(b, "Block", -9.5, -6.5, 1.15, 4.0, 0, 0.17)
        d = p.door(b, 2.0, G, 1.0, 2.1, "plank", "Door", casing=0.08, head=False)
        b.sheet("Block", rect(-X, X, -1.5, H), [dk, d], 0, 0.3)
        for s in (-1, 1):
            b.box("Ironwork", -8.0 + s * 1.2 - 0.14, -8.0 + s * 1.2 + 0.14, -0.16, 0, 0.6, 1.08, "+y")
        p.jar_lamp(b, 2.9, 2.4)
        for u in (4.8, 6.0):  # bales of flattened cartons
            b.box("Paper", u, u + 1.0, -0.2, 0, 0.0, 1.0, "+y-z")
        for u in (-15.8, -3.0, 9.0, 15.8):
            p.downpipe(b, u, -0.10, H - 0.1, -0.05, mat="Zinc", r=0.05, kick=0.15)
    b.part("Roof")
    b.face("Tar", [(-X, y1 + 0.17, H - 0.25), (X, y1 + 0.17, H - 0.25), (X, Y1, H - 0.25), (-X, Y1, H - 0.25)], out=(0, 0, 1))
    for q in ((-X - 0.04, -X + 0.24, y1 + 0.18, Y1), (X - 0.24, X + 0.04, y1 + 0.18, Y1), (-X - 0.04, X + 0.04, Y1 - 0.24, Y1 + 0.04)):
        b.box("Zinc", *q, H - 0.26, H + 0.06, "-z")
    for x, y in ((-9.0, 2.0), (3.0, 3.5), (10.0, -1.0)):  # refrigeration plant
        b.box("Zinc", x - 1.1, x + 1.1, y - 0.8, y + 0.8, H - 0.2, 6.6, "-z")
        b.lathe("Ironwork", [(0.45, 6.6), (0.45, 6.70), (0.0, 6.70)], x, y, 9, caps=False)
    b.solid(-X, X, Y0 + 0.1, Y1, -1.5, H)
    b.solid(-X, X, f, Y0 + 0.1, 3.4, 6.1)
    b.solid(-X, X, f - 0.1, Y0, -0.5, G)
    b.solid(-15.9, -15.3, f, f + 0.7, 0, 3.4)
    b.solid(15.3, 15.9, f, f + 0.7, 0, 3.4)


def motel(b):
    """Motor court of 1956: ten rooms in a row behind a long porch, office with a big window at the near end."""
    X, Y0, Y1, plate, G = 22.05, -1.95, 3.75, 2.72, 0.12
    ox = 15.2  # rooms run from -X to ox, office from there on
    front = -3.95
    b.colour("Wall", (226, 218, 196))
    b.colour("Trim", (236, 234, 224))
    b.colour("Door", (44, 104, 112))
    b.colour("Fascia", (44, 104, 112))
    b.colour("Accent", (160, 84, 62))
    b.colour("Roof", (122, 116, 110))
    b.colour("Room", (182, 160, 122))
    b.same = {"Fieldstone": "Fieldstone", "Deck": "Stonework"}
    n, w = 10, (ox + X) / 10
    two = ((1, 2), (1, 2))
    b.part("Rooms")
    with b.at(0, Y0, 0):
        holes = []
        for i in range(n):
            x0 = -X + i * w
            flip = i % 2  # rooms are mirrored in pairs
            d, v = (x0 + w - 0.78, x0 + 1.35) if not flip else (x0 + 0.78, x0 + w - 1.35)
            holes.append(p.door(b, d, G, 0.88, 2.04, "four" if i not in (6,) else "four", "Door", casing=0.08, head=False))
            lit = i in (1, 4, 5, 8)
            a, c, lo, hi = v - 0.88, v + 0.88, 0.92, 2.28
            b.box("Trim", a - 0.08, c + 0.08, -0.05, 0.08, lo - 0.05, lo, "+y")
            b.sheet("Trim", rect(a - 0.08, c + 0.08, lo, hi + 0.08), [rect(a, c, lo + 0.005, hi)], -0.02)
            p.lining(b, "Trim", a, c, lo, hi, -0.02, 0.18)
            p.pane(b, a, v + 0.25, lo, hi, 0.05, "Zinc", 0.03, 0.03)
            p.plain_sash(b, v + 0.25, c, lo, hi, 0.05, ((1, 1), (1, 1)), "Zinc", 0.03)
            p.room(b, a, c, lo, hi, 0.12, lit=lit)
            p.dressing(b, a, c, lo, hi, ("curtains", "shade95", "swept", "curtains", "shade95")[(i * 3) % 5], 0.14, lit)
            holes.append(rect(a - 0.04, c + 0.04, lo - 0.02, hi + 0.04))
            b.box("Zinc", v - 0.38, v + 0.38, -0.20, 0, 0.34, 0.76, "+y")  # heater and cooler through the wall
            b.face("Grille", [(v - 0.35, -0.203, 0.37), (v + 0.35, -0.203, 0.37), (v + 0.35, -0.203, 0.73), (v - 0.35, -0.203, 0.73)], out=(0, -1, 0))
            k = d + (0.60 if flip else -0.60)
            p.place(b, f"no{i + 1}", k - 0.08, 1.62, 0.0, 0.015, "Trim")
            b.box("Ironwork", k - 0.05, k + 0.05, -0.04, 0, 1.98, 2.06, "+y")
            b.lathe("LampWarm", [(0.0, 1.86), (0.06, 1.88), (0.06, 1.99)], k, -0.08, 6, caps=False)
            if i % 2 == 0:
                b.light(k, -0.35, 1.9, 4.5)
            if i not in (3, 7):  # shell-back lawn chair
                q = v - 0.1
                b.box("Accent" if i % 3 else "Fascia", q - 0.25, q + 0.25, -0.85, -0.42, G + 0.40, G + 0.43, "")
                m = "Accent" if i % 3 else "Fascia"
                b.face(m, [(q - 0.25, -0.42, G + 0.43), (q + 0.25, -0.42, G + 0.43), (q + 0.27, -0.28, G + 0.78), (q + 0.14, -0.24, G + 0.92), (q - 0.14, -0.24, G + 0.92), (q - 0.27, -0.28, G + 0.78)], out=(0, -1, 0))
                for s in (-1, 1):
                    b.tube("Zinc", [(q + s * 0.27, -0.30, G + 0.62), (q + s * 0.27, -0.85, G + 0.60), (q + s * 0.27, -0.85, G + 0.02), (q + s * 0.27, -0.30, G + 0.02)], 0.013, 3, False)
        b.sheet("Wall", rect(-X, ox, G - 0.05, plate), holes, 0, 0.0, [("Wall", 0.5)])
        b.sheet("Stonework", rect(-X, ox, -1.5, G), (), 0.0)
    b.part("Porch")
    for i in range(11):
        x = -X + 0.10 + i * w - (0.2 if i == 10 else 0)
        b.box("Trim", x - 0.05, x + 0.05, front + 0.10, front + 0.20, G, 2.36, "-z+z")
        if i < 10:
            b.face("Trim", [(x + 0.05, front + 0.15, 2.05), (x + 0.36, front + 0.15, 2.36), (x + 0.28, front + 0.15, 2.36), (x + 0.05, front + 0.15, 2.13)], out=(0, -1, 0))
    b.box("Trim", -X, ox, front + 0.06, front + 0.24, 2.36, 2.56, "+z")
    b.box("Stonework", -X, ox, front, Y0, -0.5, G, "+y-z")
    b.part("Roof")
    ridge, yr = 4.10, 0.95
    e0, z0 = front - 0.12, 2.52  # front eaves of the long slope
    pf = (ridge - z0) / (yr - e0)
    e1 = Y1 + 0.35
    zb = plate - 0.12
    for a, c in ((-X - 0.25, -7.0), (-7.0, 8.0), (8.0, ox)):
        b.face("Roof", [(a, e0, z0 + 0.12), (c, e0, z0 + 0.12), (c, yr, ridge + 0.12), (a, yr, ridge + 0.12)], out=(0, 0, 1))
        b.face("Roof", [(a, e1, zb + 0.12), (c, e1, zb + 0.12), (c, yr, ridge + 0.12), (a, yr, ridge + 0.12)], out=(0, 0, 1))
    b.box("Fascia", -X - 0.25, ox, e0, e0 + 0.03, z0 - 0.08, z0 + 0.12, "+y+z")
    b.box("Trim", -X - 0.25, X + 0.2, e1 - 0.03, e1, zb - 0.08, zb + 0.12, "-y+z")
    b.face("Trim", [(-X - 0.25, e0 + 0.03, z0 - 0.02), (ox, e0 + 0.03, z0 - 0.02), (ox, Y0, plate - 0.02), (-X - 0.25, Y0, plate - 0.02)], out=(0, 0, -1))
    b.face("Trim", [(-X - 0.25, e1, zb - 0.08), (X + 0.2, e1, zb - 0.08), (X + 0.2, Y1, zb - 0.08), (-X - 0.25, Y1, zb - 0.08)], out=(0, 0, -1))
    p.gutter(b, -X - 0.25, ox, e0, z0 + 0.10, r=0.05)
    for x in (-X + 0.1, -7.2, 7.7):
        b.tube("Trim", [(x, e0 - 0.05, z0 + 0.04), (x, front + 0.08, 2.30), (x, front + 0.08, 0.2), (x, front - 0.10, 0.12)], 0.035, 4, False)
    x = -X - 0.25
    b.face("Trim", [(x, e0, z0 - 0.08), (x, e0, z0 + 0.12), (x, yr, ridge + 0.12), (x, yr, ridge - 0.10)], out=(-1, 0, 0))
    b.face("Trim", [(x, e1, zb - 0.08), (x, e1, zb + 0.12), (x, yr, ridge + 0.12), (x, yr, ridge - 0.10)], out=(-1, 0, 0))
    b.face("Trim", [(x, e0, z0 - 0.08), (-X, e0, z0 - 0.08), (-X, yr, ridge - 0.10), (x, yr, ridge - 0.10)], out=(0, 0, -1))
    b.face("Trim", [(x, e1, zb - 0.08), (-X, e1, zb - 0.08), (-X, yr, ridge - 0.10), (x, yr, ridge - 0.10)], out=(0, 0, -1))
    with b.at(-X, 0, 0, 270):  # near gable; the porch end is open below the beam
        at = lambda y: ridge - (yr - y) * pf if y < yr else ridge - (y - yr) * (ridge - zb) / (e1 - yr)
        hs = [p.window(b, -2.0, 1.0, 0.85, 1.15, two, "curtains", lit=True, casing=0.08, head=None)]
        b.sheet("Wall", [(-Y1, G - 0.05), (-Y0, G - 0.05), (-Y0, at(Y0)), (-yr, ridge), (-Y1, at(Y1))], hs, 0, 0.2)
        b.sheet("Stonework", rect(-Y1, -Y0, -1.5, G), (), 0)
        b.face("Wall", [(-Y0, 0, 2.56), (-front - 0.06, 0, 2.56), (-Y0, 0, at(Y0))], out=(0, -1, 0))
        p.corner_boards(b, -Y1, -Y0, G, 2.6, 0.09)
        p.meter_and_mast(b, -3.0, 1.5, 2.9)
    with b.at(0, Y1, 0, 180):
        hs = []
        for i in range(n):  # a small bathroom window for every room
            u = X - (i + 0.5) * w + (0.7 if i % 2 else -0.7)
            hs.append(p.window(b, u, 1.55, 0.55, 0.60, ((1, 1), (1, 1)), "shade95", lit=i in (4, 8), casing=0.07, head=None))
        hs.append(p.door(b, -18.0, G, 0.9, 2.02, "four", "Trim", casing=0.08, head=False))
        b.sheet("Wall", rect(-X, X, G - 0.05, plate), hs, 0, 0.0, [("Wall", 0.5)])
        b.sheet("Stonework", rect(-X, X, -1.5, G), (), 0)
        p.jar_lamp(b, -17.2, 2.1)
        for u in (-9.0, 4.0):
            p.cylinder_tank(b, u, -0.24, 0)
            p.cylinder_tank(b, u + 0.42, -0.24, 0)
    for x in (-17.6, -8.6, 0.3, 9.2):  # vent pipes on the back slope
        b.tube("Zinc", [(x, 2.0, 3.4), (x, 2.0, 4.22)], 0.045, 5)
    p.aerial(b, 18.0, 2.0, 3.5, 4.48)
    b.part("Office")
    f, oh = front + 0.05, 3.35
    with b.at(0, f, 0):
        a, c = ox + 0.45, 19.6
        hs = [rect(a, c, 0.75, 2.6), p.door(b, 20.75, G, 0.95, 2.1, "glass", "Door", casing=0.08, lit=None, head=False)]
        for i in range(3):
            p.pane(b, a + (c - a) * i / 3, a + (c - a) * (i + 1) / 3, 0.75, 2.6, 0.03, "Trim", 0.05, 0.05)
        b.sheet("Fieldstone", rect(ox, X, -1.5, 3.0), hs, 0, 0.0)
        b.sheet("Wall", rect(ox, X, 3.0, oh + 0.1), (), 0)
        p.lining(b, "Fieldstone", a, c, 0.75, 2.6, 0, 0.04)
        b.box("Stonework", a - 0.08, c + 0.08, -0.07, 0.04, 0.67, 0.75, "+y")
        p.place(b, "office", 20.45, 2.36, -0.01, 0.02, "Trim")
        p.place(b, "open", a + 0.15, 2.12, 0.06)
        p.jar_lamp(b, 21.6, 2.0)
    b.box("Fascia", ox - 0.35, X + 0.35, f - 0.45, f - 0.40, oh, oh + 0.34, "")  # flat roof with a deep lip, tilted up to the road
    b.box("Fascia", ox - 0.35, ox - 0.30, f - 0.40, 2.6, oh, oh + 0.34, "-y")
    b.box("Fascia", X + 0.30, X + 0.35, f - 0.40, Y1 + 0.3, oh, oh + 0.34, "-y")
    b.box("Fascia", ox - 0.30, X + 0.30, Y1 + 0.25, Y1 + 0.3, oh, oh + 0.34, "-x+x")
    b.face("Trim", [(ox - 0.35, f - 0.45, oh), (X + 0.35, f - 0.45, oh), (X + 0.35, Y1 + 0.3, oh), (ox - 0.35, Y1 + 0.3, oh)], out=(0, 0, -1))
    b.face("Tar", [(ox - 0.35, f - 0.45, oh + 0.26), (X + 0.35, f - 0.45, oh + 0.26), (X + 0.35, Y1 + 0.3, oh + 0.26), (ox - 0.35, Y1 + 0.3, oh + 0.26)], out=(0, 0, 1))
    with b.at(X, 0, 0, 90):
        hs = [p.window(b, u, 1.0, 1.0, 1.25, two, st, lit=l, casing=0.08, head=None) for u, st, l in ((-1.6, "curtains", True), (1.8, "shade40", False))]
        b.sheet("Wall", rect(f, Y1, G - 0.05, oh), hs, 0, 0.0, [("Wall", 0.5)])
        b.sheet("Stonework", rect(f, Y1, -1.5, G), (), 0)
        p.corner_boards(b, f, Y1, G, oh, 0.09)
    with b.at(ox, 0, 0, 270):
        b.sheet("Wall", rect(-Y0, -f, G - 0.05, oh), (), 0)
        b.sheet("Wall", rect(-Y1, -Y0, 2.9, oh), (), 0)
    with b.at(0, Y1, 0, 180):
        b.sheet("Wall", rect(-X, -ox, plate, oh), (), 0)
    with b.at(0, f, 0):
        a, c, d = ox + 0.15, X - 0.15, 3.4
        p.interior(b, a, c, 0.08, d, G, 2.95, floor="Lino")
        b.box("Timber", 16.2, 19.0, 1.9, 2.45, G, G + 1.02, "-z")
        b.box("Trim", 16.1, 19.1, 1.8, 2.5, G + 1.02, G + 1.07, "")
        b.box("Timber", 16.4, 18.6, d - 0.08, d, 1.35, 2.35, "+y")  # key rack
        for i in range(10):
            b.box("Accent", 16.55 + (i % 5) * 0.42, 16.67 + (i % 5) * 0.42, d - 0.12, d - 0.08, 1.95 - (i // 5) * 0.4, 2.12 - (i // 5) * 0.4, "+y")
        b.lathe("LampWarm", [(0.17, G + 1.42), (0.10, G + 1.68)], 18.6, 2.15, 7, caps=False)
        b.box("Accent", 19.9, 20.5, 2.6, 3.2, G, G + 0.45, "-z")
        p.tube_light(b, 17.0, 18.4, 1.4, 2.93)
        b.light(17.8, 1.0, 2.5, 6.5, (250, 240, 214))
    b.box("Stonework", ox, X, f - 0.2, f, -0.5, G, "+y-z")
    with b.at(14.35, Y0 - 0.65, G):
        p.place(b, "soda", -0.41, 0.03, 0.0)
        b.box("Accent", -0.41, 0.41, 0.0, 0.62, 0.03, 1.83, "-y-z+y")
    b.solid(-X, ox, Y0, Y1, -1.5, 3.4)
    b.solid(ox, X, f, Y1, -1.5, oh + 0.3)
    b.solid(-X, ox, front, Y0, -0.5, G)
