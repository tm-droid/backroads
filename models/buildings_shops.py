"""Main Street blocks: three floors of brick over a glass shop. Four fronts share the shell and the rear."""
import math

import buildings_parts as p
from buildings_kit import rect

X, FY, BY = 4.48, -8.14, 6.95  # half width, front wall, back wall
SILL = 0.12  # shop floor above the pavement
WHO = None  # set by buildings_main: another shop in one of the four fronts


def shell(b, brick, top=11.15, back=10.35, chimneys=((1, -3.0), (-1, 2.5)), lit=(1, 3)):
    """Side walls, stepped parapets, roof, and the plain brick back with its porch of iron stairs."""
    b.part("Shell")
    steps = [(FY, top), (-3.2, top - 0.27), (1.8, top - 0.54), (BY, back)]
    out = [(FY, -1.5), (BY, -1.5), (BY, steps[2][1])]
    for i in (2, 1, 0):
        out += [(steps[i][0], steps[i][1])] + ([(steps[i][0], steps[i - 1][1])] if i else [])
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, 0, 0, turn):
            line = out if s > 0 else [(-y, z) for y, z in out]
            b.sheet(brick, line, (), 0, 0.12)
            for i in range(3):  # tile coping on the parapet
                a, c = sorted((s * steps[i][0], s * steps[i + 1][0]))
                b.box("Stonework", a - 0.03, c + 0.03, -0.05, 0.30, steps[i][1], steps[i][1] + 0.07)
                b.face(brick, [(a, 0.24, back - 0.4), (c, 0.24, back - 0.4), (c, 0.24, steps[i][1]), (a, 0.24, steps[i][1])], out=(0, 1, 0))
    b.box("Tar", -X + 0.2, X - 0.2, FY + 0.2, BY, back - 0.32, back - 0.30, "-z-x+x-y+y")
    for s, y in chimneys:
        i = 0 if y < -3.2 else 1 if y < 1.8 else 2
        p.chimney(b, s * (X - 0.33), y, back - 0.3, min(11.62, steps[i][1] + 0.85), 0.60, 0.95, brick, flues=2 if y < 0 else 1)
    b.box("Zinc", -1.0, 0.0, 2.0, 3.1, back - 0.3, back + 0.35, "-z")  # roof hatch and a vent
    b.lathe("Zinc", [(0.10, back - 0.3), (0.10, back + 0.25), (0.19, back + 0.30), (0.19, back + 0.46), (0.0, back + 0.55)], 1.9, 4.3, 7)

    b.part("Rear")
    with b.at(0, BY, 0, 180):
        holes = [p.masonry_window(b, x, z, 0.95, h, ((2, 1), (2, 1)), st, l, 0.09, "brick", ac=a, brick=brick)
                 for x, z, h, st, l, a in ((-3.0, 4.7, 1.75, "shade40", lit[0], False), (-0.9, 4.7, 1.75, "half", False, False), (-3.0, 7.75, 1.60, "curtains", False, True), (-0.9, 7.75, 1.60, "shade60", lit[1], False), (-2.3, 1.15, 1.35, "blank", False, False))]
        for z in (4.02, 7.12):
            holes.append(p.door(b, 1.55, z, 0.88, 2.02, "half", casing=0.07, head=False, lit=z > 5))
        holes.append(p.door(b, 1.2, 0.16, 1.0, 2.1, "plank", casing=0.08, head=False))
        for i in range(5):
            u = -2.3 - 0.36 + i * 0.18
            b.tube("Ironwork", [(u, -0.03, 1.10), (u, -0.03, 2.55)], 0.010, 3, False)
        b.sheet(brick, rect(-X, X, -1.5, back + 0.05), holes, 0, 0.28)
        b.box("Stonework", -X, X, -0.04, 0.25, back + 0.05, back + 0.12, "+y")
        p.gutter(b, -X + 0.1, X - 0.1, 0, back - 0.25, "Zinc")
        p.downpipe(b, -X + 0.35, -0.08, back - 0.32, -0.04, mat="Zinc")
        p.meter_and_mast(b, 3.55, 1.5, 5.4)
        # iron stair: two landings and flights between them
        for z in (4.02, 7.12):
            b.box("Ironwork", 0.55, 4.25, -1.62, 0, z - 0.09, z - 0.05)
            for a, c in (((0.55, -1.60), (4.25, -1.60)), ((0.55, -1.60), (0.55, 0.0)), ((4.25, -1.60), (4.25, 0.0))):
                for h in (0.5, 0.95):
                    b.tube("Ironwork", [(*a, z + h), (*c, z + h)], 0.016, 3, False)
            for u, v in ((0.55, -1.6), (2.4, -1.6), (4.25, -1.6)):
                b.tube("Ironwork", [(u, v, z - 0.05), (u, v, z + 0.95)], 0.018, 3, False)
            for u in (0.75, 4.05):
                b.tube("Ironwork", [(u, -1.5, z - 0.09), (u, 0, z - 1.1)], 0.026, 4, False)
        for z0, z1, xa, xb in ((4.0, 7.05, 1.0, 3.75), (0.0, 3.95, 0.4, 3.75)):
            for v in (-1.52, -0.98):
                b.face("Ironwork", [(xa, v, z0), (xb, v, z1), (xb, v, z1 - 0.2), (xa, v, z0 - 0.2)], out=(0, -1, 0))
            n = round((z1 - z0) / 0.24)
            for i in range(n):
                t = (i + 0.5) / n
                u, w = xa + (xb - xa) * t, z0 + (z1 - z0) * t
                b.box("Ironwork", u - 0.11, u + 0.11, -1.51, -0.98, w - 0.012, w + 0.012, "-y+y")
        # bins by the back door
        for u, r in ((-0.35, 0.24), (-0.95, 0.24)):
            b.lathe("Zinc", [(r * 0.86, 0), (r, 0.62), (r * 1.08, 0.63), (r * 1.08, 0.68), (r * 0.5, 0.78), (0, 0.79)], u, -0.42, 9)
        p.jar_lamp(b, 0.35, 2.35)
    b.solid(-X, X, FY, BY, -1.5, back)


def display(b, x0, x1, kind, y=FY + 0.10):
    """Goods set out in a shop window, on a floor 55 cm up."""
    z = 0.58
    r = b.rng
    if kind == "hardware":
        n = 0
        x = x0 + 0.25
        while x < x1 - 0.25:
            c = n % 5
            if c == 0:  # a pyramid of paint cans
                for j in range(2):
                    for i in range(3 - j):
                        b.lathe("Zinc", [(0.08, z + j * 0.19), (0.08, z + j * 0.19 + 0.18)], x + (i - 1 + j / 2) * 0.17, y + 0.45, 6)
                x += 0.62
            elif c == 1:  # washtub and a lantern
                b.lathe("Zinc", [(0.17, z), (0.24, z + 0.24), (0.25, z + 0.25)], x, y + 0.42, 9)
                x += 0.52
            elif c == 2:  # boxed goods
                for j in range(r.randint(2, 3)):
                    b.box("Stock", x - 0.18, x + 0.18, y + 0.3, y + 0.62, z + j * 0.25, z + j * 0.25 + 0.24, "+y-z")
                x += 0.52
            elif c == 3:  # shovels and rakes on end
                for k in range(3):
                    b.tube("Timber", [(x + k * 0.11, y + 0.5, z), (x + k * 0.13, y + 0.72, z + 1.35)], 0.014, 4, False)
                    b.box("Ironwork", x + k * 0.13 - 0.07, x + k * 0.13 + 0.07, y + 0.70, y + 0.72, z + 1.2, z + 1.46)
                x += 0.52
            else:
                b.box("Accent", x - 0.15, x + 0.15, y + 0.3, y + 0.62, z, z + 0.30, "+y-z")
                b.lathe("LampWarm", [(0.06, z + 0.30), (0.10, z + 0.42), (0.05, z + 0.55)], x, y + 0.46, 7)
                x += 0.45
            n += 1
    elif kind == "pharmacy":
        for i in range(4):
            x = x0 + 0.35 + i * (x1 - x0 - 0.7) / 3
            for j in range(3):
                w = 0.22 - j * 0.06
                b.box("Stock", x - w, x + w, y + 0.26 + j * 0.08, y + 0.60, z + j * 0.22, z + j * 0.22 + 0.21, "+y-z")
        for s in (x0 + 0.18, x1 - 0.18):  # show globes
            b.lathe("Accent", [(0.05, z), (0.03, z + 0.12), (0.13, z + 0.30), (0.03, z + 0.50), (0.05, z + 0.58), (0.0, z + 0.70)], s, y + 0.8, 8)
    elif kind == "barber":
        for x in (x0 + 0.5, x0 + 1.35):
            b.lathe("Zinc", [(0.20, SILL), (0.20, SILL + 0.05), (0.05, SILL + 0.10), (0.05, SILL + 0.45)], x, y + 1.7, 8)
            q, s = y + 1.7, SILL + 0.45
            b.extrude("Accent", [(q - 0.27, s), (q + 0.20, s), (q + 0.20, s + 0.10), (q - 0.25, s + 0.15)], x - 0.24, x + 0.24)
            b.extrude("Accent", [(q + 0.14, s + 0.10), (q + 0.24, s + 0.10), (q + 0.38, s + 0.80), (q + 0.29, s + 0.82)], x - 0.23, x + 0.23)
            b.extrude("Accent", [(q + 0.31, s + 0.86), (q + 0.38, s + 0.86), (q + 0.41, s + 1.02), (q + 0.34, s + 1.03)], x - 0.13, x + 0.13)
            for e in (-1, 1):  # enamel arms with padded tops, and the footrest irons
                b.extrude("White", [(q - 0.22, s + 0.02), (q + 0.22, s + 0.02), (q + 0.24, s + 0.33), (q - 0.18, s + 0.31)], x + e * 0.28 - 0.025, x + e * 0.28 + 0.025)
                b.box("Accent", x + e * 0.28 - 0.045, x + e * 0.28 + 0.045, q - 0.20, q + 0.20, s + 0.32, s + 0.37)
                b.tube("Zinc", [(x + e * 0.15, q - 0.25, s), (x + e * 0.15, q - 0.55, s - 0.28)], 0.014, 4, False)
            b.box("Zinc", x - 0.20, x + 0.20, q - 0.66, q - 0.50, s - 0.31, s - 0.28)


def shopfront(b, brick, goods, name, font, size=0.30, door_x=0.0, door_w=1.0, sign_z=(3.05, 3.66), wall="Room", lit=True, letters="Letters", lamps=3, base=0.55):
    """Timber shop front with a recessed door, transom lights, a sign board and its own small cornice, and the shop behind."""
    if WHO:
        goods, name, font, size, base, wall, letters = WHO["goods"], WHO["name"], WHO["font"], WHO.get("size", 0.28), 0.55, "Room", "Letters"
        lamps = WHO.get("lamps", lamps)
        for m, c in WHO["paint"].items():
            b.colour(m, c)
    b.part("Shop")
    glass_top, y = 2.42, 0.10
    p0 = 0.34  # piers at the ends
    L, R = -X + p0, X - p0
    half = 0.85  # mouth of the entry
    ew = door_w / 2 + 0.10
    back = 1.30
    with b.at(0, FY, 0):
        for a, c in ((-X - 0.012, L), (R, X + 0.012)):  # panelled piers with a cap and base
            b.box("Door", a, c, -0.06, 0.30, -0.3, 3.02, "+y-z-y")
            b.panels("Door", a, c, -0.3, 3.02, -0.06, [(a + 0.07, c - 0.07, 0.42, 2.72)], 0.025, 0.02)
            b.box("Door", a - 0.0, c + 0.0, -0.10, -0.06, -0.3, 0.30, "+y-z")
            b.box("Door", a - 0.0, c + 0.0, -0.10, -0.06, 2.84, 3.02, "+y+z")
        windows = [(L, door_x - half), (door_x + half, R)]
        for k, (a, c) in enumerate(windows):
            n = max(1, round((c - a) / 1.05))
            rows = [(0.14, base - 0.09)] if base < 1 else [(0.14, base - 0.50), (base - 0.40, base - 0.09)]
            n += base >= 1
            b.fine = "flat"
            b.panels("Door", a, c, -0.2, base, y - 0.05, [(a + (c - a) * i / n + 0.07, a + (c - a) * (i + 1) / n - 0.07, *r) for i in range(n) for r in rows], 0.02, 0.02)
            b.fine = False
            b.box("Door", a, c, y - 0.10, y + 0.05, base - 0.02, base + 0.05, "+y")
            m = 1 if c - a < 2.4 else 2
            for i in range(m):
                p.pane(b, a + (c - a) * i / m, a + (c - a) * (i + 1) / m, base + 0.05, glass_top, y, "Door", 0.045)
            # splayed return to the door
            s = 1 if k == 0 else -1
            q0, q1 = (door_x - s * half, y), (door_x - s * ew, back)
            e = lambda t, z, d=0.0: (q0[0] + (q1[0] - q0[0]) * t + s * d, q0[1] + (q1[1] - q0[1]) * t, z)
            face = lambda m_, t0, t1, z0, z1, d=0.0: b.face(m_, [e(t0, z0, d), e(t1, z0, d), e(t1, z1, d), e(t0, z1, d)], out=(s, 0, 0))
            face("Door", 0, 1, SILL, base + 0.05)
            for u, v in ((0, 0.05), (0.95, 1)):
                face("Door", u, v, base + 0.05, glass_top)
                b.face("Door", [e(u, base + 0.05), e(v, base + 0.05), e(v, glass_top), e(u, glass_top)], out=(-s, 0, 0))
            face("WindowGlass", 0.05, 0.95, base + 0.05, glass_top)
            u = door_x - s * half  # corner post
            b.box("Door", *sorted((u + s * 0.008, u - s * 0.075)), y - 0.07, y + 0.07, -0.3, 2.98, "-z+z")
        # entry: floor, soffit, door with a light over it
        b.face("Stonework", [(door_x - half, -0.02, SILL - 0.06), (door_x + half, -0.02, SILL - 0.06), (door_x + ew, back + 0.1, SILL), (door_x - ew, back + 0.1, SILL)], out=(0, 0, 1))
        b.box("Stonework", door_x - half, door_x + half, -0.10, -0.02, -0.3, SILL - 0.06, "+y-z")
        b.face("Trim", [(door_x - half, y, 2.98), (door_x + half, y, 2.98), (door_x + ew, back, 2.98), (door_x - ew, back, 2.98)], out=(0, 0, -1))
        for s, u in ((1, door_x - ew), (-1, door_x + ew)):
            b.box("Door", *sorted((u, u + s * 0.10)), back - 0.02, back + 0.06, SILL, 2.98, "+y-z+z")
        with b.at(0, back - 0.02, 0):
            p.door(b, door_x, SILL, door_w, 2.16, "glass", casing=0, deep=0.02, lit=None)
            b.box("Door", door_x - door_w / 2, door_x + door_w / 2, 0, 0.05, 2.28, 2.36, "+y-x+x")
            p.pane(b, door_x - door_w / 2, door_x + door_w / 2, 2.36, 2.98, 0.01, "Door", 0.05)
        # transom of small lights across the whole front
        for a, c in ((L, door_x - half), (door_x + half, R)):
            n = max(3, round((c - a) / 0.42))
            p.sash(b, a, c, glass_top, 3.0, y, (n, 1), "Door", 0.045, 0.045, 0.06)
        b.box("Door", door_x - half, door_x + half, y - 0.04, y + 0.1, 2.90, 3.02, "-x+x+z")
        # sign board and cornice
        z0, z1 = sign_z
        b.box("Door", -X - 0.012, X + 0.012, -0.06, 0.12, 3.0, z0, "+y")
        p.sign_board(b, -X + 0.10, X - 0.10, z0, z1, "Fascia", -0.10, "Trim", 0.045)
        b.text(letters, name, 0, (z0 + z1) / 2, size, -0.104, font, res=1 if "Clar" in font else 2)
        c = [(0, z1), (0, z1 + 0.34), (-0.34, z1 + 0.26), (-0.36, z1 + 0.18), (-0.30, z1 + 0.13), (-0.28, z1 + 0.08), (-0.14, z1)]
        b.extrude("Trim", c, -X, X)
        b.face("Zinc", [(-X, -0.341, z1 + 0.262), (X, -0.341, z1 + 0.262), (X, 0, z1 + 0.345), (-X, 0, z1 + 0.345)], out=(0, 0, 1))
        for u in (-X + 0.07, X - 0.07):  # console at each end
            b.box("Trim", u - 0.09, u + 0.09, -0.27, 0, z1 - 0.10, z1 + 0.13, "+y")
            b.box("Trim", u - 0.075, u + 0.075, -0.19, 0, z0 - 0.06, z1 - 0.10, "+y+z")
        for i in range(lamps):
            p.gooseneck(b, (i - (lamps - 1) / 2) * (2 * X - 2.6) / max(1, lamps - 1), z1 + 0.42, 0, 0.62, reach=4.0)
        # the shop itself
        D = 5.2
        p.interior(b, -X + 0.22, X - 0.22, y + 0.03, D, SILL - 0.0, 3.55, wall=wall)
        for a, c in windows:
            b.box("Timber", a, c, y + 0.04, 0.98, base - 0.03, base + 0.03, "-y")
        if goods in ("hardware", "pharmacy"):
            for a, c in windows:
                display(b, a, c, goods, 0.10)
            p.shelves(b, -X + 0.35, X - 0.35, D - 0.40, D - 0.02, SILL + 0.21, 6)
            p.shelves(b, X - 0.60, X - 0.24, 1.2, D - 0.5, SILL + 0.21, 6, "-x")
            p.shelves(b, -X + 0.24, -X + 0.60, 1.2, D - 0.5, SILL + 0.21, 6, "+x")
            b.box("Door", door_x + 0.75, door_x + 2.6, 2.7, 3.25, SILL, SILL + 0.92, "-z+z")
            b.box("Timber", door_x + 0.70, door_x + 2.65, 2.65, 3.30, SILL + 0.92, SILL + 0.97)
            b.box("Zinc", door_x + 1.0, door_x + 1.38, 2.8, 3.15, SILL + 0.97, SILL + 1.28, "-z")
            for u in (-2.2, -0.7):
                p.shelves(b, u - 0.02, u + 0.25, 1.9, 4.2, SILL + 0.21, 4, "+x")
        if WHO:
            WHO["inside"](b, windows, D)
            for key, u, z in WHO["signs"]:
                p.place(b, key, u, z, y + 0.03)
            with b.at(0, 1.28, 0):
                p.place(b, WHO.get("hours", "hours"), -0.40, 1.35, 0.03)
            if "awning" in WHO:
                p.awning(b, L_(0.42), R_(0.42), 3.02, 0.62, 1.10, "Accent", WHO["awning"])
        for u in (-2.4, 0.0, 2.4):
            p.tube_light(b, u - 0.6, u + 0.6, 2.2, 3.54)
        if lit:
            for u in (-2.2, 2.2):
                b.light(u, 1.6, 2.9, 7.0, (255, 236, 206))


def windows_row(b, brick, xs, z, w, h, arch, hood, styles, lit, bars=((2, 1), (2, 1)), ac=None, sill="Stonework"):
    return [p.masonry_window(b, x, z, w, h, bars, styles[i % len(styles)], i in lit, arch, hood, sill, brick=brick, ac=i == ac, fine=False) for i, x in enumerate(xs)]


def shopfront_a(b):
    """Hartnett's Hardware, 1884: red brick, cast hoods over tall windows, a heavy bracketed cornice."""
    b.same = {"Stonework": "Stone"}
    b.colour("Trim", (196, 190, 166))
    b.colour("Door", (44, 70, 56))
    b.colour("Fascia", (36, 58, 46))
    b.colour("Letters", (222, 190, 104))
    shell(b, "Brick", 11.0)
    shopfront(b, "Brick", "hardware", "HARTNETT'S HARDWARE", "SuperClarendon.ttc", 0.30)
    b.part("Front")
    with b.at(0, FY, 0):
        xs = (-3.06, -1.02, 1.02, 3.06)
        holes = windows_row(b, "Brick", xs, 4.62, 1.02, 2.05, 0.17, "arch", ("shade40", "swept", "shade55", "swept"), (1, 3), sill="Trim")
        holes += windows_row(b, "Brick", xs, 7.88, 1.02, 1.72, 0.17, "arch", ("half", "shade30", "curtains", "shade60"), (2,), sill="Trim", ac=0)
        b.sheet("Brick", rect(-X, X, 3.95, 10.75), holes, 0, 0.28)
        for a, c in ((-X, -X + 0.42), (X - 0.42, X)):  # corner piers standing a little forward
            b.box("Brick", a, c, -0.06, 0, 4.0, 10.45, "+y-z+z")
        b.box("Brick", -X, X, -0.06, 0, 10.18, 10.45, "+y+z")
        b.box("Trim", -X, X, -0.07, 0, 7.36, 7.48, "+y")
        p.cornice(b, -X, X, 10.45, 1.12, 0.46, 6, "Trim", pairs=True)
        # raised name block in the middle
        b.box("Trim", -1.0, 1.0, -0.46, 0.1, 11.56, 11.62, "-z")
        b.box("Trim", -0.86, 0.86, -0.36, 0.1, 11.56, 11.76, "-z")
        b.text("Door", WHO["year"] if WHO else "1884", 0, 11.66, 0.11, -0.364, "Rockwell.ttc")
        if WHO:
            return
        b.part("Signs")
        with b.at(0, 1.28, 0):
            p.put_sign(b, "hours", 0.03)
            p.put_sign(b, "pull", 0.0)
        for k in ("seed", "paint"):
            p.put_sign(b, k, 0.125)
        p.put_sign(b, "keys", 0.125)


def shopfront_b(b):
    """Pell Falls Pharmacy: painted brick, moulded lintels, striped awning, a lit blade sign from the 1950s."""
    b.same = {"Stonework": "Stone"}
    b.colour("BrickPaint", (222, 212, 184))
    b.colour("Trim", (238, 234, 222))
    b.colour("Door", (42, 58, 92))
    b.colour("Fascia", (232, 228, 214))
    b.colour("Letters", (30, 58, 112))
    b.colour("Accent", (36, 74, 130))
    shell(b, "BrickPaint", 10.9, lit=(0, 1))
    shopfront(b, "BrickPaint", "pharmacy", "PELL FALLS PHARMACY", "Futura.ttc", 0.27, lamps=0)
    b.part("Front")
    with b.at(0, FY, 0):
        xs = (-2.75, 0.0, 2.75)
        holes = windows_row(b, "BrickPaint", xs, 4.65, 1.12, 1.98, 0, "cap", ("curtains", "shade45", "swept"), (0, 2), sill="Trim")
        holes += windows_row(b, "BrickPaint", xs, 7.85, 1.12, 1.70, 0, "cap", ("shade55", "swept", "half"), (1,), sill="Trim", ac=2)
        b.sheet("BrickPaint", rect(-X, X, 3.95, 10.75), holes, 0, 0.28)
        for z in (7.30, 10.20):
            b.box("Trim", -X, X, -0.055, 0, z, z + 0.13, "+y")
        p.cornice(b, -X, X, 10.52, 1.02, 0.40, 9, "Trim", panels=False)
        if WHO:
            return
        p.awning(b, L_(0.42), R_(0.42), 3.02, 0.62, 1.10, "Accent", 15)
        b.part("Signs")
        with b.at(0, 1.28, 0):
            p.put_sign(b, "hours", 0.03)
        for k in ("film", "cards", "rx"):
            p.put_sign(b, k, 0.125)
    # blade sign: its faces look along the street
    w, h = p.hanging(b, "drugs", 3.75, -8.86, 4.60, 0.18)
    for zz in (4.60 + h * 0.2, 4.60 + h * 0.8):
        b.box("Ironwork", 3.725, 3.775, -8.86 + w, FY, zz - 0.025, zz + 0.025, "-y+y")


def L_(m):
    return -X + m


def R_(m):
    return X - m


def shopfront_c(b):
    """An empty shop beside Sal's barber shop: dark brick, stone lintels, a corbelled brick parapet with no cornice."""
    b.same = {"Stonework": "Stone"}
    b.colour("Trim", (206, 200, 184))
    b.colour("Door", (112, 46, 40))
    b.colour("Fascia", (224, 216, 194))
    b.colour("Letters", (140, 32, 28))
    shell(b, "BrickDark", 11.2, chimneys=((1, -1.0), (-1, 3.5)), lit=(1, 0))
    shopfront(b, "BrickDark", "vacant", "SAL'S BARBER SHOP", "Rockwell.ttc", 0.27, door_x=0.0, lamps=2)
    b.part("Front")
    with b.at(0, FY, 0):
        xs = (-3.0, -1.0, 1.0, 3.0)
        holes = windows_row(b, "BrickDark", xs, 4.60, 0.98, 1.95, 0, "stone", ("shade70", "curtains", "shade35", "half"), (3,))
        holes += windows_row(b, "BrickDark", xs, 7.70, 0.98, 1.70, 0, "stone", ("curtains", "shade45", "shade90", "swept"), (0, 2), ac=1)
        b.sheet("BrickDark", rect(-X, X, 3.95, 11.45), holes, 0, 0.28)
        b.box("Stonework", -X, X, -0.05, 0, 7.18, 7.32, "+y")
        for i in range(3):  # corbelled courses
            b.box("BrickDark", -X, X, -0.05 * (i + 1), 0, 10.25 + i * 0.14, 10.39 + i * 0.14, "+y+z")
        n = 20
        for i in range(n):
            u = -X + (2 * X) * (i + 0.5) / n
            b.box("BrickDark", u - 0.11, u + 0.11, -0.15, 0, 10.02, 10.25, "+y+z")
        b.box("BrickDark", -X, X, -0.15, 0.3, 10.67, 11.30, "-z")
        for a in range(4):
            u = -X + 0.45 + a * (2 * X - 0.9) / 4
            v = u + (2 * X - 0.9) / 4 - 0.2
            b.panels("BrickDark", u + 0.1, v, 10.78, 11.20, -0.153, [(u + 0.2, v - 0.1, 10.86, 11.12)], 0.05, 0.0)
        b.box("Stonework", -X - 0.0, X + 0.0, -0.22, 0.34, 11.30, 11.42, "")
        b.box("Stonework", -0.75, 0.75, -0.20, 0.30, 11.42, 11.76, "-z")
        b.text("Door", WHO["year"] if WHO else "1896", 0, 11.59, 0.19, -0.204, "Rockwell.ttc")
        if WHO:
            return
        # empty side: brown paper on the glass; barber side: chairs, mirror, pole
        a, c = -X + 0.34, -0.85
        b.face("Paper", [(a, 0.17, 0.60), (c, 0.17, 0.60), (c, 0.17, 2.05), (c - 0.9, 0.17, 2.14), (a + 1.1, 0.17, 2.02), (a, 0.17, 2.12)], out=(0, -1, 0))
        display(b, 0.85, X - 0.34, "barber", 0.0)
        b.box("Zinc", 0.6, X - 0.4, 5.12, 5.18, 1.10, 2.15, "+y")
        b.box("Timber", 0.55, X - 0.35, 4.80, 5.18, 0.92, 1.0, "+y")  # back bar with bottles under the mirror
        for i in range(9):
            b.lathe(("White", "Accent", "PoleBlue")[i % 3], [(0.03, 1.0), (0.03, 1.13), (0.012, 1.17), (0.012, 1.21)], 0.8 + i * 0.36, 4.95, 5)
        b.face("Curtain", [(0.88, 0.17, 0.60), (R_(0.36), 0.17, 0.60), (R_(0.36), 0.17, 1.02), (0.88, 0.17, 1.02)], out=(0, -1, 0))
        barber_pole(b, 4.31, -0.24, 1.62)
        b.part("Signs")
        p.put_sign(b, "rent", 0.125)
        p.put_sign(b, "price", 0.125)
    with b.at(X, 0, 0, 90):
        p.put_sign(b, "ghost", -0.006)


def barber_pole(b, x, y, z, h=0.72, r=0.075):
    b.lathe("Zinc", [(0.0, z - 0.14), (r * 1.2, z - 0.09), (r * 1.2, z)], x, y, 8)
    b.lathe("Zinc", [(r * 1.2, z + h), (r * 1.2, z + h + 0.07), (0.05, z + h + 0.12), (0.06, z + h + 0.18), (0.0, z + h + 0.24)], x, y, 8)
    b.box("Zinc", x - 0.03, x + 0.03, y, 0, z - 0.06, z - 0.02, "+y")
    b.box("Zinc", x - 0.03, x + 0.03, y, 0, z + h + 0.02, z + h + 0.06, "+y")
    n, k = 10, 12
    pt = lambda s, i: (x + r * math.cos((s + i * 0.5) * 2 * math.pi / k), y + r * math.sin((s + i * 0.5) * 2 * math.pi / k), z + h * i / n)
    for i in range(n):
        for s in range(k):
            m = ("Accent", "White", "PoleBlue", "White")[s % 4]
            b.face(m, [pt(s, i), pt(s + 1, i), pt(s + 1, i + 1), pt(s, i + 1)], smooth=True)


def shopfront_d(b):
    """The Falls Tavern: brick with round-headed top windows and a pressed-metal cornice; small high windows below."""
    b.same = {"Stonework": "Stone"}
    b.colour("Trim", (92, 104, 92))
    b.colour("Door", (58, 40, 30))
    b.colour("Fascia", (38, 28, 24))
    b.colour("Letters", (226, 196, 116))
    shell(b, "Brick", 10.95, chimneys=((1, 3.0), (-1, -1.5)), lit=(0, 1))
    shopfront(b, "Brick", "tavern", "THE FALLS TAVERN", "SuperClarendon.ttc", 0.31, door_x=0.0, base=1.32, wall="WindowDark", lamps=2)
    b.part("Front")
    with b.at(0, FY, 0):
        xs = (-2.95, 0.0, 2.95)
        holes = windows_row(b, "Brick", xs, 4.62, 1.25, 1.95, 0.12, "brick", ("shade40", "curtains", "shade65"), (1,), ((3, 2), (1, 1)))
        for i, x in enumerate((-3.35, -2.35, -0.5, 0.5, 2.35, 3.35)):
            holes.append(p.masonry_window(b, x, 7.75, 0.80, 1.45, ((1, 1), (1, 1)), ("shade50", "shade50", "swept", "swept", "half", "shade30")[i], i in (2, 3), 0.40, "brick", brick="Brick"))
        b.sheet("Brick", rect(-X, X, 3.95, 10.75), holes, 0, 0.28)
        b.box("Stonework", -X, X, -0.06, 0, 7.42, 7.60, "+y")
        for i in range(2):
            b.box("Brick", -X, X, -0.04 * (i + 1), 0, 10.18 + i * 0.12, 10.30 + i * 0.12, "+y+z")
        p.cornice(b, -X, X, 10.42, 0.98, 0.42, 5, "Trim", dentils=True)
        for s in (-1, 1):  # finials
            b.box("Trim", *sorted((s * X, s * (X - 0.30))), -0.40, -0.05, 11.40, 11.62, "-z")
            b.lathe("Trim", [(0.10, 11.62), (0.06, 11.66), (0.10, 11.71), (0.0, 11.76)], s * (X - 0.15), -0.22, 8)
        if WHO:
            return
        # dark bar room: back bar with bottles and a glow
        p.shelves(b, -2.8, 2.8, 4.7, 5.0, 1.21, 3, goods="Bottles")
        b.face("WindowLit", [(-2.8, 5.1, 2.25), (2.8, 5.1, 2.25), (2.8, 5.1, 2.65), (-2.8, 5.1, 2.65)], out=(0, -1, 0))
        b.box("Timber", -3.2, 3.2, 3.2, 3.8, SILL, 1.16, "-z")
        for i in range(6):
            u = -2.7 + i * 1.08
            b.lathe("Accent", [(0.16, 0.82), (0.17, 0.90), (0.0, 0.92)], u, 2.85, 7)
            b.tube("Zinc", [(u, 2.85, SILL), (u, 2.85, 0.82)], 0.03, 4, False)
        for s in (-1, 1):
            carriage_lamp(b, s * (X - 0.17), 2.15, -0.10)
        b.part("Signs")
        with b.at(0, 0.0, 0):
            p.put_sign(b, "open", 0.13)
            p.put_sign(b, "lager", 0.13)
            p.put_sign(b, "band", 0.125)
    x, y, z = -2.0, -9.18, 3.62
    w, h = p.hanging(b, "tavern", x, y, z)
    b.tube("Ironwork", [(x, y - 0.05, z + h + 0.12), (x, FY, z + h + 0.12)], 0.018, 5)
    b.tube("Ironwork", [(x, y + 0.1, z + h + 0.12), (x, FY, z + h + 0.50)], 0.010, 4)
    for v in (y + 0.06, y + w - 0.06):
        b.tube("Ironwork", [(x, v, z + h), (x, v, z + h + 0.12)], 0.006, 3, False)


def carriage_lamp(b, x, z, y=0.0):
    b.box("Ironwork", x - 0.04, x + 0.04, y - 0.03, y, z - 0.12, z + 0.12, "+y")
    b.tube("Ironwork", [(x, y, z - 0.10), (x, y - 0.14, z - 0.10)], 0.012, 4, False)
    b.lathe("LampWarm", [(0.05, z - 0.09), (0.075, z + 0.10)], x, y - 0.14, 6, smooth=False)
    b.lathe("Ironwork", [(0.095, z + 0.10), (0.03, z + 0.19), (0.0, z + 0.24)], x, y - 0.14, 6, smooth=False)
    b.light(x, y - 0.30, z, 3.5)


def old_pump(b, x, y, z=0.0):
    """Visible-dial pump of about 1938 that still works: round-shouldered steel case, lamp globe on top."""
    b.box("Stone", x - 0.42, x + 0.42, y - 0.30, y + 0.30, z - 0.4, z + 0.10, "-z")
    b.box("Accent", x - 0.27, x + 0.27, y - 0.20, y + 0.20, z + 0.10, z + 1.38, "-z+z")
    b.lathe("Accent", [(0.36, z + 1.38), (0.31, z + 1.60), (0.20, z + 1.72), (0.0, z + 1.76)], x, y, 8, caps=False)
    b.box("White", x - 0.19, x + 0.19, y - 0.215, y - 0.20, z + 0.98, z + 1.34, "+y")
    for i in range(3):
        b.box("Dark", x - 0.12, x + 0.12, y - 0.22, y - 0.215, z + 1.04 + i * 0.10, z + 1.09 + i * 0.10, "+y")
    b.box("Zinc", x - 0.275, x + 0.275, y - 0.205, y + 0.205, z + 0.88, z + 0.92, "-z+z")
    b.tube("Zinc", [(x, y, z + 1.74), (x, y, z + 1.84)], 0.05, 6, False)
    b.lathe("LampWarm", [(0.05, z + 1.82), (0.15, z + 1.87), (0.205, z + 1.96), (0.205, z + 2.07), (0.14, z + 2.18), (0.0, z + 2.23)], x, y, 12, caps=False)
    b.light(x, y - 0.4, z + 2.0, 3.5)
    b.tube("Ironwork", [(x + 0.27, y, z + 1.20), (x + 0.42, y, z + 1.05), (x + 0.46, y, z + 0.55), (x + 0.38, y, z + 0.32), (x + 0.32, y, z + 0.55), (x + 0.30, y, z + 0.80)], 0.018, 4, False)
    b.tube("Zinc", [(x + 0.30, y, z + 0.78), (x + 0.30, y - 0.03, z + 1.02)], 0.022, 4, False)


def general_store(b):
    """Country store of about 1870: gable-roofed and clapboarded behind a square false front, porch right across."""
    X, Y0, Y1, F, plate, top = 6.08, -5.35, 7.72, 0.52, 6.25, 9.05
    front, L, cy = -7.42, Y1 - Y0, (Y0 + Y1) / 2
    roof = p.Gable(L, 2 * X, plate, 0.44, eave=0.32, rake=0.26, thick=0.14, board=0.18)
    b.colour("Trim", (222, 220, 208))
    b.colour("Door", (52, 80, 62))
    b.colour("Fascia", (62, 82, 70))
    b.colour("Roof", (112, 108, 106))
    b.colour("Room", (176, 158, 122))
    b.colour("Accent", (152, 34, 30))
    six = ((3, 2), (3, 2))
    wx = ((-5.15, -1.15), (1.15, 5.15))  # display windows
    b.part("Front")
    with b.at(0, Y0, 0):
        holes = [rect(-1.0, 1.0, F, F + 2.75)]
        for a, c in wx:
            z0, z1 = F + 0.72, F + 2.62
            for i in range(3):
                u, v = a + (c - a) * i / 3, a + (c - a) * (i + 1) / 3
                p.pane(b, u, v, z0, z1, 0.03, "Trim", 0.045, 0.05)
                p.bar(b, "Trim", (u + v) / 2 - 0.012, (u + v) / 2 + 0.012, z0 + 0.04, z1 - 0.04, 0.045)
                p.bar(b, "Trim", u + 0.04, v - 0.04, (z0 + z1) / 2 + 0.25, (z0 + z1) / 2 + 0.275, 0.044)
            b.box("Trim", a - 0.12, a, -0.03, 0.05, z0, z1, "+y-z+z")
            b.box("Trim", c, c + 0.12, -0.03, 0.05, z0, z1, "+y-z+z")
            b.box("Trim", a - 0.16, c + 0.16, -0.06, 0.05, z1, z1 + 0.13, "+y")
            b.box("Trim", a - 0.16, c + 0.16, -0.08, 0.05, z0 - 0.07, z0, "+y")
            holes.append(rect(a - 0.05, c + 0.05, z0 - 0.04, z1 + 0.05))
        p.lining(b, "Trim", -1.0, 1.0, F, F + 2.75, 0, 0.16)
        with b.at(0, 0.14, 0):
            for s in (-1, 1):  # pair of glazed doors
                p.door(b, s * 0.5, F, 0.98, 2.16, "half", "Door", casing=0, deep=0.0, lit=None)
            p.pane(b, -1.0, 1.0, F + 2.22, F + 2.75, 0.0, "Trim", 0.05)
        b.box("Trim", -1.14, -1.0, -0.03, 0.02, F, F + 2.75, "+y-z+z")
        b.box("Trim", 1.0, 1.14, -0.03, 0.02, F, F + 2.75, "+y-z+z")
        b.box("Trim", -1.18, 1.18, -0.06, 0.02, F + 2.75, F + 2.88, "+y")
        for x, st, l in ((-4.5, "curtains", True), (-1.5, "swept", True), (1.5, "shade40", False), (4.5, "curtains", False)):
            holes.append(p.window(b, x, 4.75, 0.90, 1.55, six, st, lit=l, casing=0.11, ac=(x == 1.5)))
        b.sheet("Wall", rect(-X, X, F - 0.05, top), holes, 0, 0.10)
        p.corner_boards(b, -X, X, F, top - 0.75, 0.20)
        p.cornice(b, -X - 0.05, X + 0.05, top - 0.42, h=0.72, out=0.34, brackets=7, dentils=False, panels=False)
        p.place(b, "general", -2.6, 7.10, 0.0, 0.05, "Trim")
        for x in (-2.0, 2.0):
            p.gooseneck(b, x, 8.22, out=0.62, reach=5.0)
        for n, x, z in (("milk", -5.02, F + 0.86), ("coffee", 4.55, F + 0.86), ("bait", 1.28, F + 0.86), ("lotto", -1.75, F + 2.2)):
            p.place(b, n, x, z, 0.045)
        p.place(b, "hours", 0.36, F + 1.42, 0.13)
    b.part("Falsefront")  # the back and ends of the board front, seen from the side
    b.sheet("Wall", [(X, plate - 0.4), (X, top), (-X, top), (-X, plate - 0.4)][::-1], (), Y0 + 0.22, out=1)
    for s in (-1, 1):
        b.face("Wall", [(s * X, Y0, plate - 0.3), (s * X, Y0 + 0.22, plate - 0.3), (s * X, Y0 + 0.22, top), (s * X, Y0, top)], out=(s, 0, 0))
        b.box("Timber", s * 3.2 - 0.05, s * 3.2 + 0.05, Y0 + 0.22, Y0 + 0.30, roof.z(3.2), top - 0.1, "-z-y")
    b.box("Zinc", -X - 0.05, X + 0.05, Y0 - 0.05, Y0 + 0.26, top + 0.29, top + 0.33, "")
    b.face("Trim", [(-X, Y0 + 0.23, top - 0.05), (X, Y0 + 0.23, top - 0.05), (X, Y0 + 0.23, top + 0.29), (-X, Y0 + 0.23, top + 0.29)], out=(0, 1, 0))
    b.part("Porch")
    p.porch_roof(b, -X - 0.12, X + 0.12, front, Y0, 3.62, 4.38, 0.0, "Roof", False, False, 0.22)
    b.box("Deck", -X, X, front, Y0, F - 0.06, F, "+y-z")
    b.box("Trim", -X, X, front + 0.02, front + 0.06, F - 0.22, F - 0.06, "+y+z")
    for i in range(6):
        x = -X + 0.10 + (2 * X - 0.2) * i / 5
        p.turned_post(b, x, front + 0.14, F, 3.42)
        for s in (-1, 1):
            if -X < x + s * 0.5 < X:
                p.bracket(b, x + s * 0.06, front + 0.14, 3.42, 0.42, 0.42, s)
        b.box("Fieldstone", x - 0.16, x + 0.16, front + 0.05, front + 0.35, -1.5, F - 0.2, "+z-z")
    b.face("Dark", [(-X, front + 0.45, -0.6), (X, front + 0.45, -0.6), (X, front + 0.45, F - 0.05), (-X, front + 0.45, F - 0.05)], out=(0, -1, 0))
    for s, (a, c) in enumerate(((-X, -1.35), (1.35, X))):
        q = [a + (c - a) * i / 2 for i in range(3)]
        for u, v in zip(q, q[1:]):
            p.lattice(b, u + 0.16, v - 0.16, 0.0, F - 0.24, front + 0.05)
    p.steps(b, -1.3, 1.3, front - 0.62, front, F, 2)
    for x in (-3.6, 3.6):
        b.lathe("LampWarm", [(0.0, 3.16), (0.09, 3.20), (0.05, 3.32)], x, -6.3, 7, caps=False)
        b.lathe("Ironwork", [(0.17, 3.28), (0.03, 3.40)], x, -6.3, 7, caps=False)
        b.light(x, -6.3, 3.0, 5.5)
    # what stands on the porch
    with b.at(4.55, -6.05, F):
        p.place(b, "ice", -0.75, 0.05, 0.0)
        b.box("White", -0.75, 0.75, 0.0, 0.62, 0.05, 1.60, "-y-z")
    b.box("Accent", -5.25, -4.05, -6.05, -5.42, F + 0.10, F + 0.92, "-z")  # chest of cold bottles
    b.box("Zinc", -5.28, -4.02, -6.08, -5.40, F + 0.92, F + 0.97, "")
    b.text("Letters", "COLD SODA", -4.65, F + 0.55, 0.13, -6.056, "Arial Narrow Bold.ttf")
    b.box("Timber", -3.55, -1.65, -5.85, -5.45, F + 0.42, F + 0.47, "")  # bench
    b.box("Timber", -3.55, -1.65, -5.47, -5.43, F + 0.55, F + 0.92, "")
    for x in (-3.4, -1.8):
        b.box("Timber", x - 0.04, x + 0.04, -5.80, -5.45, F, F + 0.42, "-z+z")
    for i, (x, z) in enumerate(((2.05, 0), (2.55, 0), (2.3, 0.30))):  # crates of squash and corn
        b.box("Timber", x - 0.23, x + 0.23, -6.0, -5.62, F + z, F + z + 0.27, "-z+z")
        for j in range(6):  # squash and tomatoes, one by one
            u, v = x - 0.15 + (j % 3) * 0.15, -5.90 + (j // 3) * 0.18
            b.lathe("SafetyYellow" if i == 1 else "Accent", [(0.075, F + z + 0.24), (0.055, F + z + 0.31), (0.0, F + z + 0.33)], u, v, 5, caps=False)
    old_pump(b, 3.3, -7.78)
    b.part("Inside")
    with b.at(0, Y0, 0):
        D = 4.6
        p.interior(b, -X + 0.2, X - 0.2, 0.12, D, F, 3.75)
        p.shelves(b, -X + 0.6, -0.5, D - 0.4, D, F + 0.45, 7)
        p.shelves(b, 1.4, X - 0.6, D - 0.4, D, F + 0.45, 7)
        p.shelves(b, -X + 0.2, -X + 0.55, 0.9, D - 0.5, F + 0.45, 6, "+x")
        b.box("Fascia", -4.6, -1.7, 2.3, 2.85, F, F + 0.95, "-z+z")
        b.box("Timber", -4.7, -1.6, 2.2, 2.95, F + 0.95, F + 1.01, "")
        b.box("Zinc", -2.35, -1.95, 2.4, 2.8, F + 1.01, F + 1.40, "-z")  # brass till
        for i in range(4):
            b.lathe("Accent" if i % 2 else "White", [(0.09, F + 1.01), (0.10, F + 1.20), (0.05, F + 1.26)], -4.4 + i * 0.27, 2.45, 6)
        p.shelves(b, 2.0, 4.6, 1.5, 1.85, F + 0.05, 4, "-y")
        for x in (-3.0, 0.0, 3.0):
            b.tube("Ironwork", [(x, 1.9, 3.75), (x, 1.9, 3.2)], 0.01, 3, False)
            b.lathe("LampWarm", [(0.05, 3.22), (0.17, 3.10), (0.13, 2.96), (0.0, 2.92)], x, 1.9, 8, caps=False)
        b.light(-2.5, 1.5, 2.7, 7.0)
        b.light(2.8, 1.5, 2.7, 7.0)
    b.part("Sides")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, cy, 0, turn):
            us = (-4.2, -1.3, 1.6, 4.6)
            holes = [p.window(b, u, 4.05, 0.85, 1.45, ((2, 1), (2, 1)), st, lit=l, casing=0.11) for u, st, l in zip(us, ("curtains", "shade40", "none", "curtains"), (s > 0, False, False, s < 0))]
            holes += [p.window(b, u, F + 0.95, 0.85, 1.35, ((2, 1), (2, 1)), "shade60", lit=False, casing=0.11) for u in ((4.6,) if s > 0 else (-4.6, 0.2))]
            b.sheet("Wall", rect(-L / 2, L / 2, F - 0.05, plate), holes, 0, 0.10)
            p.corner_boards(b, -L / 2, L / 2, F, roof.soffit - 0.2, 0.15)
            b.sheet("Fieldstone", rect(-L / 2 + 0.05, L / 2 - 0.05, -1.5, F), (), 0.05)
            if s > 0:
                p.place(b, "cola", -2.6, 1.55, 0.0, 0.03, "Accent", 1.5)
                p.downpipe(b, L / 2 - 0.22, -0.32, plate + 0.0, -0.03)
            else:
                p.meter_and_mast(b, 5.6, 1.7, 5.6)
                p.cylinder_tank(b, 2.6, -0.26, 0.0)
                p.cylinder_tank(b, 3.05, -0.26, 0.0)
    with b.at(0, Y1, 0, 180):
        holes = [p.window(b, u, 4.05, 0.85, 1.45, ((2, 1), (2, 1)), "curtains", lit=u < 0, casing=0.11) for u in (-3.2, 3.2)]
        holes.append(p.door(b, 0.8, F, 1.15, 2.1, "plank", "Door", casing=0.12))
        b.sheet("Wall", roof.end_wall(F - 0.05), holes, 0, 0.10)
        p.corner_boards(b, -X, X, F, roof.soffit, 0.15)
        b.sheet("Fieldstone", rect(-X + 0.05, X - 0.05, -1.5, F), (), 0.05)
        p.jar_lamp(b, 1.7, F + 1.9)
        b.box("Timber", 0.1, 1.6, -0.35, 0, -0.3, F - 0.04, "+y-z")
        for x in (-2.0, -2.7):
            p.bin_can(b, x, -0.10 - 0.18)
    b.part("Roof")
    with b.at(0, (Y0 + 0.22 + Y1) / 2, 0, 90):
        r2 = p.Gable(L - 0.22, 2 * X, plate, 0.44, eave=0.32, rake=0.26, thick=0.14, board=0.18)
        r2.draw(b, ends=(1,), frieze=0.20)
    p.chimney(b, -1.4, 3.6, roof.z(1.4) - 0.3, 9.42, 0.62, 0.62, "Fieldstone")
    p.aerial(b, 2.4, 1.0, roof.z(2.4) - 0.1, 9.3)
    b.solid(-X, X, Y0, Y1, -1.5, 8.5)
    b.solid(-X, X, front, Y0, -1.5, F)
    b.solid(2.9, 3.7, -8.05, -7.5, -0.4, 2.2)
