"""Filling station: a 1960s service station whose bays became a shop, and the canopy over its pumps."""
import math

import buildings_parts as p
from buildings_kit import rect


def tyres(b, x, y, z, n, r=0.33):
    for i in range(n):
        b.lathe("Rubber", [(r * 0.58, z + i * 0.2), (r * 0.92, z + i * 0.2 + 0.01), (r, z + i * 0.2 + 0.05), (r, z + i * 0.2 + 0.15), (r * 0.92, z + i * 0.2 + 0.19), (r * 0.58, z + i * 0.2 + 0.2)], x + 0.02 * ((i * 7) % 3 - 1), y, 12)


def bollard(b, x, y, z=0.0, h=0.95, r=0.075, mat="SafetyYellow"):
    b.lathe(mat, [(r, z - 0.2), (r, z + h - 0.04), (r * 0.7, z + h), (0.0, z + h + 0.01)], x, y, 8)


def cooler(b, x0, x1, y, z0, z1, doors):
    """Wall of glass-doored drinks coolers, lit from inside."""
    b.box("Aluminium", x0, x1, y - 0.04, y, z1, z1 + 0.28, "+y")
    w = (x1 - x0) / doors
    b.face("Stock", [(x0, y + 0.20, z0), (x1, y + 0.20, z0), (x1, y + 0.20, z1), (x0, y + 0.20, z1)], out=(0, -1, 0))
    for i in range(doors):
        a, c = x0 + i * w, x0 + (i + 1) * w
        b.sheet("Aluminium", rect(a, c, z0, z1), [rect(a + 0.06, c - 0.06, z0 + 0.10, z1 - 0.06)], y)
        b.box("Ironwork", c - 0.05, c - 0.025, y - 0.05, y, z0 + 0.8, z0 + 1.2, "+y")
        b.box("WindowLit", a + 0.005, a + 0.055, y + 0.10, y + 0.14, z0 + 0.12, z1 - 0.08, "+y")


def gas_shop(b):
    b.same = {"Trim": "White", "Letters": "White", "Fascia": "Enamel", "Accent": "Enamel", "Door": "Enamel"}  # it is all painted steel
    b.colour("Block", (222, 210, 182))
    low = []
    b.colour("Door", (150, 40, 34))
    b.colour("Room", (206, 198, 180))
    X, Y0, Y1, H = 7.90, -4.66, 5.10, 3.30
    G = 0.12  # floor and walkway
    front, side = -5.32, 8.12
    b.part("Front")
    gx0, gx1, dx, dw = -3.20, 3.20, 0.95, 0.98
    bay = rect(-7.05, -4.05, 0.02, 2.95)
    with b.at(0, Y0, 0):
        glass = rect(gx0, gx1, G, 2.72)
        b.sheet("Block", rect(-X, X, -1.5, H), [bay, glass], 0, 0.16, low)
        # service bay
        p.rollup_door(b, -5.55, 0.02, 3.0, 2.93, 5, (2, 3), "Trim", deep=0.20)
        b.face("Trim", [(-7.05, 0, 2.95), (-4.05, 0, 2.95), (-4.05, 0.22, 2.95), (-7.05, 0.22, 2.95)], out=(0, 0, -1))
        for s, u in ((1, -7.05), (-1, -4.05)):
            b.face("Block", [(u, 0, 0), (u, 0.22, 0), (u, 0.22, 2.95), (u, 0, 2.95)], out=(s, 0, 0))
            b.box("Ironwork", *sorted((u, u - s * 0.09)), -0.012, 0, 0, 2.95, "+y")
        for z in (1.2, 1.79):  # light inside the bay, seen through the two glazed rows
            b.face("WindowDark", [(-7.0, 0.75, z - 0.1), (-4.1, 0.75, z - 0.1), (-4.1, 0.75, z + 0.7), (-7.0, 0.75, z + 0.7)], out=(0, -1, 0))
        for s, u in ((1, -7.0), (-1, -4.1)):
            b.face("WindowDark", [(u, 0.24, 1.1), (u, 0.75, 1.1), (u, 0.75, 2.36), (u, 0.24, 2.36)], out=(s, 0, 0))
        b.face("WindowDark", [(-7.0, 0.24, 2.36), (-4.1, 0.24, 2.36), (-4.1, 0.75, 2.36), (-7.0, 0.75, 2.36)], out=(0, 0, -1))
        # shop glazing: brick-high stall riser, plate glass, transom bar, aluminium door
        y, base = 0.07, 0.62
        runs = [(gx0, dx - dw / 2 - 0.05, 3), (dx + dw / 2 + 0.05, gx1, 1)]
        for a, c, n in runs:
            b.face("Block", [(a, y, G - 0.2), (c, y, G - 0.2), (c, y, base), (a, y, base)], out=(0, -1, 0))
            b.box("Aluminium", a, c, y - 0.05, y + 0.06, base, base + 0.04, "+y")
            for i in range(n):
                p.pane(b, a + (c - a) * i / n, a + (c - a) * (i + 1) / n, base + 0.04, 2.72, y, "Aluminium", 0.035, 0.06)
        b.box("Aluminium", dx - dw / 2 - 0.05, dx - dw / 2, y - 0.02, y + 0.08, G, 2.72, "+y-z+z")
        b.box("Aluminium", dx + dw / 2, dx + dw / 2 + 0.05, y - 0.02, y + 0.08, G, 2.72, "+y-z+z")
        p.pane(b, dx - dw / 2, dx + dw / 2, 2.24, 2.72, y, "Aluminium", 0.035)
        with b.at(0, y, 0):
            p.door(b, dx, G, dw, 2.12, "glass", "Aluminium", casing=0, deep=0.0, lit=None)
        b.box("Aluminium", dx - 0.38, dx + 0.38, y - 0.05, y - 0.03, 1.12, 1.16)
        b.face("Trim", [(gx0, 0, 2.72), (gx1, 0, 2.72), (gx1, 0.09, 2.72), (gx0, 0.09, 2.72)], out=(0, 0, -1))
        for s, u in ((1, gx0), (-1, gx1)):
            b.face("Block", [(u, 0, G), (u, 0.1, G), (u, 0.1, 2.72), (u, 0, 2.72)], out=(s, 0, 0))

    b.part("Inside")
    with b.at(0, Y0, 0):
        D = 5.6
        ix0, ix1 = -3.55, 5.0
        p.interior(b, ix0, ix1, 0.12, D, G, 2.86, floor="Lino")
        b.face("Room", [(ix0, 0.13, G), (gx0, 0.13, G), (gx0, 0.13, 2.86), (ix0, 0.13, 2.86)], out=(0, 1, 0))
        cooler(b, -1.4, 4.9, D - 0.30, G + 0.10, 2.10, 7)
        # counter with till, rolling-paper rack over it, lottery and jerky by the till
        b.box("Door", -3.1, -1.55, 1.55, 2.15, G, 1.02, "-z+z")
        b.box("Trim", -3.15, -1.50, 1.50, 2.20, 1.02, 1.07)
        b.box("Ironwork", -2.55, -2.12, 1.66, 2.05, 1.07, 1.36, "-z")
        b.box("LampWarm", -2.45, -2.22, 1.655, 1.66, 1.24, 1.32, "+y-x+x-z+z")
        b.box("Stock", -2.0, -1.62, 1.62, 1.95, 1.07, 1.42, "-z")
        p.shelves(b, -3.5, -1.6, 2.95, 3.20, 1.21, 3)
        b.box("Trim", -3.1, -1.55, 1.70, 2.05, 2.24, 2.34)
        b.face("Stock", [(-3.05, 1.72, 2.02), (-1.60, 1.72, 2.02), (-1.60, 1.72, 2.24), (-3.05, 1.72, 2.24)], out=(0, -1, 0))
        # two runs of shelves end-on to the window, and the coffee stand
        for u in (0.1, 2.35):
            for f, k in (("-x", 0.0), ("+x", 0.30)):
                p.shelves(b, u + k, u + k + 0.28, 1.5, 4.0, G + 0.09 + 0.12, 4, f)
            p.shelves(b, u, u + 0.58, 1.22, 1.48, G + 0.09 + 0.12, 4)
        b.box("Deck", 3.7, 4.95, 0.9, 1.45, G, 0.98, "-z")
        for i in range(3):
            b.box("Ironwork", 3.85 + i * 0.36, 4.10 + i * 0.36, 0.95, 1.30, 0.98, 1.42, "-z")
        for u in (-2.2, 0.6, 3.2):
            for v in (1.5, 3.8):
                p.tube_light(b, u - 0.6, u + 0.6, v, 2.85)
        for u in (-2.0, 1.5):
            b.light(u, 1.2, 2.5, 8.0, (244, 246, 236))
            b.light(u, -0.9, 2.6, 5.0, (244, 246, 236))

    b.part("Walls")
    with b.at(X, 0, 0, 90):  # right side: rest rooms
        holes = []
        for u, name in ((-1.05, "MEN"), (1.15, "WOMEN")):
            holes.append(p.door(b, u, G - 0.02, 0.86, 2.04, "plank", "Door", casing=0.07, head=False))
            b.box("White", u - 0.20, u + 0.20, 0.050, 0.068, 1.52, 1.66, "+y")
            b.text("PoleBlue", name, u, 1.59, 0.065, 0.049, "Arial Bold.ttf")
        holes.append(p.barn_sash(b, 3.3, 2.05, 0.75, 0.45, (1, 1)))
        b.sheet("Block", rect(Y0, Y1, -1.5, H), holes, 0, 0.16, low)
        p.jar_lamp(b, 0.05, 2.35)
        p.downpipe(b, 4.55, -0.10, H - 0.02, -0.04, mat="Trim")
    with b.at(-X, 0, 0, 270):
        holes = [p.barn_sash(b, u, 1.75, 1.25, 0.85, (4, 2), "Trim") for u in (-2.6, 1.6)]
        b.sheet("Block", rect(-Y1, -Y0, -1.5, H), holes, 0, 0.16, low)
        p.meter_and_mast(b, -4.2, 1.5, 3.05)
    with b.at(0, Y1, 0, 180):
        holes = [p.door(b, -2.0, G, 0.95, 2.08, "plank", "Trim", casing=0.07, head=False), p.barn_sash(b, 5.2, 1.9, 1.2, 0.7, (4, 2)), p.barn_sash(b, 1.6, 2.1, 0.8, 0.45, (2, 1))]
        b.sheet("Block", rect(-X, X, -1.5, H), holes, 0, 0.16, low)
        p.jar_lamp(b, -0.86, 2.15)
        b.box("Concrete", -2.7, -1.3, -0.21, 0, -0.3, G, "+y-z")
        for u in (-X + 0.4, X - 0.4):
            p.downpipe(b, u, -0.10, H - 0.02, -0.04, mat="Trim", kick=0.12)
        b.box("Zinc", -5.4, -4.5, -0.20, 0, 0.55, 1.25, "+y")
        for i in range(8):
            b.box("Ironwork", -5.33, -4.57, -0.212, -0.20, 0.62 + i * 0.072, 0.655 + i * 0.072, "+y-x+x")
        for u in (-5.3, -4.6):
            b.tube("Ironwork", [(u, -0.18, 0.55), (u, -0.02, 0.30)], 0.014, 4, False)

    b.part("Roof")
    f0, f1 = 2.98, 4.42  # deep steel fascia round the front and part of the sides
    b.box("Fascia", -side, side, front, front + 0.06, f0 + 0.10, f1, "+y-z")
    b.box("Trim", -side, side, front - 0.0, front + 0.06, f0, f0 + 0.10, "+y-z+z")
    b.box("Trim", -side, side, front + 0.002, front + 0.06, f1 - 0.0, f1 + 0.07, "-z")
    b.face("Letters", [(-side, front - 0.003, f0 + 0.24), (side, front - 0.003, f0 + 0.24), (side, front - 0.003, f0 + 0.31), (-side, front - 0.003, f0 + 0.31)], out=(0, -1, 0))
    b.face("Letters", [(-side, front - 0.003, f0 + 0.36), (side, front - 0.003, f0 + 0.36), (side, front - 0.003, f0 + 0.385), (-side, front - 0.003, f0 + 0.385)], out=(0, -1, 0))
    n = 11
    for i in range(1, n):  # joints between the steel pans
        u = -side + 2 * side * i / n
        b.face("Ironwork", [(u - 0.006, front - 0.004, f0 + 0.1), (u + 0.006, front - 0.004, f0 + 0.1), (u + 0.006, front - 0.004, f1), (u - 0.006, front - 0.004, f1)], out=(0, -1, 0))
    for s in (-1, 1):
        a = Y0 + 2.2
        b.box("Fascia", *sorted((s * side, s * (side - 0.06))), front + 0.06, a, f0 + 0.10, f1, "-y")
        b.box("Trim", *sorted((s * side, s * (side - 0.06))), front + 0.06, a, f0, f0 + 0.10, "-y")
        b.box("Trim", *sorted((s * side, s * (side - 0.06))), front, a, f1, f1 + 0.07, "-z")
        b.face("Letters", [(s * (side + 0.003), front, f0 + 0.24), (s * (side + 0.003), a, f0 + 0.24), (s * (side + 0.003), a, f0 + 0.31), (s * (side + 0.003), front, f0 + 0.31)], out=(s, 0, 0))
        # lower metal edge along the rest of the side
        b.box("Trim", *sorted((s * (X + 0.10), s * X)), a, Y1 + 0.10, H - 0.02, H + 0.16)
    b.box("Trim", -X - 0.10, X + 0.10, Y1, Y1 + 0.10, H - 0.02, H + 0.16, "-y")
    b.face("Soffit", [(-side, front, f0 + 0.02), (side, front, f0 + 0.02), (side, Y0, f0 + 0.02), (-side, Y0, f0 + 0.02)], out=(0, 0, -1))
    for s in (-1, 1):
        b.face("Soffit", [(s * X, Y0, f0 + 0.02), (s * side, Y0, f0 + 0.02), (s * side, Y0 + 2.2, f0 + 0.02), (s * X, Y0 + 2.2, f0 + 0.02)], out=(0, 0, -1))
    b.face("Tar", [(-side, front, H + 0.12), (side, front, H + 0.12), (side, Y0 + 2.2, H + 0.12), (-side, Y0 + 2.2, H + 0.12)], out=(0, 0, 1))
    b.face("Tar", [(-X, Y0 + 2.2, H + 0.12), (X, Y0 + 2.2, H + 0.12), (X, Y1, H + 0.12), (-X, Y1, H + 0.12)], out=(0, 0, 1))
    b.box("Zinc", -side, side, front + 0.06, front + 0.10, H + 0.1, f1, "-y-z-x+x")  # back of the fascia, and its props
    for u in (-6, -3, 0, 3, 6):
        b.tube("Zinc", [(u, front + 0.1, f1 - 0.1), (u, front + 1.3, H + 0.12)], 0.025, 4, False)
    b.box("Zinc", 2.2, 3.5, 0.6, 1.7, H + 0.18, 4.40, "-z")  # cooler plant on the roof
    b.lathe("Ironwork", [(0.42, 4.40), (0.42, 4.46), (0.0, 4.47)], 2.85, 1.15, 10)
    b.lathe("Zinc", [(0.09, H), (0.09, 4.55), (0.18, 4.58), (0.18, 4.70), (0.0, 4.76)], -5.6, 1.6, 7)
    p.aerial(b, -2.6, 3.2, H, 4.74)
    with b.at(0, front, 0):
        b.text("LettersLit", "PELL FALLS GAS & GROCERY", 0.0, 3.93, 0.46, 0.0, "Futura.ttc", 0.035, res=2)
    for u in (-5.55, -1.6, 2.4, 6.0):  # round lamps in the soffit
        b.lathe("LampWarm", [(0.0, f0 - 0.022), (0.13, f0 - 0.02), (0.15, f0 + 0.02)], u, (front + Y0) / 2 - 0.02, 9)
        b.light(u, (front + Y0) / 2, f0 - 0.25, 4.5)

    b.part("Walk")
    b.box("Concrete", -3.75, side, front, Y0, -0.35, G, "+y-z")
    b.box("SafetyYellow", -3.75, side, front - 0.004, front + 0.10, G - 0.05, G + 0.003, "+y-z")
    b.face("Concrete", [(-7.3, front, 0.012), (-3.75, front, 0.012), (-3.75, Y0 + 0.2, 0.02), (-7.3, Y0 + 0.2, 0.02)], out=(0, 0, 1))
    with b.at(0, 0, 0):
        w = Y0
        # ice chest
        x, z, sw, sh = p.put_sign(b, "ice", w - 0.60)
        b.box("White", x, x + sw, w - 0.60, w - 0.02, z, z + sh, "-y+y-z")
        # soda machine, face lit
        x, z, sw, sh = p.put_sign(b, "soda", w - 0.58)
        b.box("Accent", x, x + sw, w - 0.58, w - 0.04, z, z + sh, "-y+y-z")
        x, z, sw, sh = p.put_sign(b, "paper", w - 0.42)
        b.box("PoleBlue", x, x + sw, w - 0.42, w - 0.08, z, z + sh, "-y")
        b.box("PoleBlue", x + 0.14, x + sw - 0.14, w - 0.34, w - 0.14, G, z, "-z+z")
        # pay phone in a half booth on the wall
        x, z, sw, sh = p.put_sign(b, "phone", w - 0.12)
        b.box("Ironwork", x, x + sw, w - 0.12, w, z, z + sh, "-y+y")
        for s in (x - 0.10, x + sw + 0.06):
            b.box("Aluminium", s, s + 0.04, w - 0.42, w, z - 0.15, z + sh + 0.18, "+y")
        b.box("PoleBlue", x - 0.10, x + sw + 0.10, w - 0.42, w, z + sh + 0.18, z + sh + 0.36, "+y")
        b.tube("Ironwork", [(x + 0.08, w - 0.13, z + 0.14), (x + 0.05, w - 0.2, z - 0.12), (x + 0.16, w - 0.18, z - 0.10), (x + 0.10, w - 0.14, z + 0.05)], 0.007, 3, False)
        # air line: box on a post and a coiled hose
        x, z, sw, sh = p.put_sign(b, "air", w - 0.34)
        b.box("Accent", x, x + sw, w - 0.34, w - 0.12, z, z + sh, "-y")
        b.tube("Zinc", [(x + sw / 2, w - 0.23, -0.1), (x + sw / 2, w - 0.23, z)], 0.03, 6, False)
        for i in range(2):
            q = [(x + sw / 2 + (0.15 + i * 0.012) * math.cos(a), w - 0.37 - i * 0.02, 0.62 + (0.17 + i * 0.012) * math.sin(a)) for a in (2 * math.pi * k / 14 for k in range(15))]
            b.tube("Rubber", q, 0.013, 3, False)
        p.put_sign(b, "bay", w - 0.01)
        for k in ("milk", "coffee", "bait", "lotto"):
            p.put_sign(b, k, w + 0.075)
        p.put_sign(b, "hours", w + 0.055)
        p.put_sign(b, "open", w + 0.12)
    # litter bin, stacked tyres, bagged salt, gas bottles in a cage
    b.lathe("Ironwork", [(0.24, G), (0.26, G + 0.72), (0.27, G + 0.74), (0.20, G + 0.92), (0.0, G + 0.94)], 1.95, Y0 - 0.32, 10)
    tyres(b, -3.44, Y0 - 0.33, G, 3, 0.31)
    b.solid(-X, X, Y0, Y1, -1.5, 4.4)
    b.solid(-3.75, side, front, Y0, -1.5, G)
    b.solid(3.3, 6.05, Y0 - 0.6, Y0, G, 1.95)


def pump(b, x):
    """Two-product suction pump, about 1978: steel cabinet, dial head, nozzles in side boots, hoses on spring arms."""
    w, h, z, d = 0.96, 1.62, 0.27, 0.30
    for turn in (0, 180):
        with b.at(x, 0, 0, turn):
            p.place(b, "pump", -w / 2, z, -d)
    b.box("White", x - w / 2, x + w / 2, -d, d, z, z + h, "-y+y")
    t = 0.022  # bright trim round the cabinet
    for s in (-1, 1):
        for a in (x - w / 2 - 0.004, x + w / 2 - t + 0.004):
            b.box("Aluminium", a, a + t, s * d - 0.012, s * d + 0.012, z, z + h)
        for zz in (z + h * 0.68, z + h * 0.43):
            b.box("Aluminium", x - w / 2, x + w / 2, s * d - 0.014, s * d + 0.014, zz, zz + 0.022, "-x+x")
    b.box("Aluminium", x - w / 2 - 0.03, x + w / 2 + 0.03, -d - 0.03, d + 0.03, z + h, z + h + 0.07)
    b.box("Ironwork", x - w / 2 + 0.04, x + w / 2 - 0.04, -d + 0.03, d - 0.03, z - 0.13, z, "+z-z")
    for s in (-1, 1):
        for k in (-1, 1):
            hx, hy = x + s * (w / 2 + 0.03), k * 0.13
            b.box("Ironwork", hx - 0.035, hx + 0.035, hy - 0.05, hy + 0.05, z + 0.74, z + 1.02)  # boot
            b.tube("Aluminium", [(hx + s * 0.04, hy, z + 0.98), (hx + s * 0.055, hy, z + 0.86), (hx + s * 0.02, hy, z + 0.70)], [0.022, 0.024, 0.012], 5)
            b.box("Accent" if k > 0 else "PoleBlue", hx + s * 0.02, hx + s * 0.075, hy - 0.022, hy + 0.022, z + 0.90, z + 1.06)
            top = z + h + 0.40
            b.tube("Aluminium", [(x + s * w * 0.42, hy, z + h + 0.06), (x + s * w * 0.42, hy, top - 0.05), (x + s * (w / 2 + 0.10), hy, top)], 0.013, 4, False)
            q = [(0.10, top), (0.19, top - 0.10), (0.245, top - 0.35), (0.265, z + 0.95), (0.255, z + 0.50), (0.215, z + 0.22), (0.165, z + 0.15), (0.12, z + 0.26), (0.095, z + 0.55), (0.08, z + 0.88)]
            b.tube("Rubber", [(x + s * (w / 2 + u), hy, v) for u, v in q], 0.016, 4, False)


def gas_canopy(b):
    b.same = {"Trim": "White", "Letters": "White", "Fascia": "Enamel", "Accent": "Enamel", "Door": "Enamel"}  # it is all painted steel
    W, D = 8.40, 4.76
    z0, z1 = 4.42, 5.42
    b.part("Canopy")
    for turn, half, off in ((0, W, D), (90, D, W), (180, W, D), (270, D, W)):
        with b.at(0, 0, 0, turn):
            y = -off
            b.box("Fascia", -half, half, y, y + 0.05, z0 + 0.12, z1 - 0.06, "+y-z+z-x+x")
            b.box("Trim", -half, half, y - 0.0, y + 0.05, z0, z0 + 0.12, "+y-z-x+x")
            b.box("Trim", -half, half, y - 0.0, y + 0.05, z1 - 0.06, z1, "+y-z-x+x")
            for a, c in ((0.24, 0.33), (0.38, 0.41)):
                b.face("Letters", [(-half, y - 0.003, z0 + a), (half, y - 0.003, z0 + a), (half, y - 0.003, z0 + c), (-half, y - 0.003, z0 + c)], out=(0, -1, 0))
            n = round(half * 2 / 1.5)
            for i in range(1, n):
                u = -half + 2 * half * i / n
                b.face("Ironwork", [(u - 0.006, y - 0.004, z0 + 0.12), (u + 0.006, y - 0.004, z0 + 0.12), (u + 0.006, y - 0.004, z1 - 0.06), (u - 0.006, y - 0.004, z1 - 0.06)], out=(0, -1, 0))
            if turn != 180:
                b.text("LettersLit", "PELL FALLS GAS", 0, z0 + 0.66, 0.36, y - (0 if turn == 0 else 0.004), "Futura.ttc", 0.03 if turn == 0 else 0, res=2)
    b.face("Soffit", [(-W, -D, z0 + 0.001), (W, -D, z0 + 0.001), (W, D, z0 + 0.001), (-W, D, z0 + 0.001)], out=(0, 0, -1))
    b.face("Tar", [(-W, -D, z1 - 0.25), (W, -D, z1 - 0.25), (W, D, z1 - 0.25), (-W, D, z1 - 0.25)], out=(0, 0, 1))
    for turn, half, off in ((0, W, D), (90, D, W), (180, W, D), (270, D, W)):
        with b.at(0, 0, 0, turn):
            b.face("Zinc", [(-half, -off + 0.05, z1 - 0.25), (half, -off + 0.05, z1 - 0.25), (half, -off + 0.05, z1), (-half, -off + 0.05, z1)], out=(0, 1, 0))
    for x in (-5.9, -1.95, 1.95, 5.9):
        for y in (-2.45, 2.45):  # box lamps hung under the deck
            b.box("Zinc", x - 0.30, x + 0.30, y - 0.30, y + 0.30, z0 - 0.13, z0 + 0.015, "+z-z")
            b.face("LampWarm", [(x - 0.25, y - 0.25, z0 - 0.125), (x + 0.25, y - 0.25, z0 - 0.125), (x + 0.25, y + 0.25, z0 - 0.125), (x - 0.25, y + 0.25, z0 - 0.125)], out=(0, 0, -1))
            for t in (0, 90, 180, 270):
                with b.at(x, y, 0, t):
                    b.face("Zinc", [(-0.30, -0.30, z0 - 0.13), (0.30, -0.30, z0 - 0.13), (0.25, -0.25, z0 - 0.125), (-0.25, -0.25, z0 - 0.125)], out=(0, 0, -1))
            b.light(x, y, z0 - 0.5, 9.0, (244, 246, 232))
    b.lathe("Zinc", [(0.05, z1 - 0.25), (0.05, 5.60)], 2.0, 1.0, 6)

    b.part("Posts")
    posts = (-5.95, -1.95, 1.95, 5.95)
    for x in posts:
        b.box("Trim", x - 0.13, x + 0.13, -0.13, 0.13, 0.30, z0 + 0.02, "-z+z")
        b.box("Fascia", x - 0.137, x + 0.137, -0.137, 0.137, 0.30, 1.25, "-z")
        b.box("Trim", x - 0.20, x + 0.20, -0.20, 0.20, z0 - 0.10, z0 + 0.01, "+z")
        b.box("Ironwork", x - 0.19, x + 0.19, -0.19, 0.19, 0.17, 0.32, "-z")
    p.downpipe(b, posts[0], -0.17, z0 + 0.0, -0.15, z_foot=0.30, mat="Trim", kick=0.1)

    b.part("Pad")
    b.box("Concrete", -W + 0.05, W - 0.05, -D + 0.05, D - 0.05, -1.5, 0.035, "-z")
    for x in (-4.2, 0.0, 4.2):  # saw cuts in the slab
        b.face("Tar", [(x - 0.012, -D + 0.05, 0.038), (x + 0.012, -D + 0.05, 0.038), (x + 0.012, D - 0.05, 0.038), (x - 0.012, D - 0.05, 0.038)], out=(0, 0, 1))
    for y in (-2.6, 2.6):
        b.face("Tar", [(-W + 0.05, y - 0.012, 0.038), (W - 0.05, y - 0.012, 0.038), (W - 0.05, y + 0.012, 0.038), (-W + 0.05, y + 0.012, 0.038)], out=(0, 0, 1))

    b.part("Islands")
    for s in (-1, 1):
        cx, L, h = s * 3.95, 2.75, 0.17
        n = 6
        pts = [(cx + L - 0.55 + 0.55 * math.cos(a), 0.55 * math.sin(a)) for a in (math.pi * (i / n - 0.5) for i in range(n + 1))]
        pts += [(cx - L + 0.55 + 0.55 * math.cos(a), 0.55 * math.sin(a)) for a in (math.pi * (i / n + 0.5) for i in range(n + 1))]
        b.face("Concrete", [(x, y, h) for x, y in pts], out=(0, 0, 1))
        inner = [(cx + (x - cx) * (L - 0.13) / L, y * 0.42 / 0.55) for x, y in pts]  # the paint laps over the kerb
        for i in range(len(pts)):
            k = (i + 1) % len(pts)
            b.face("SafetyYellow", [(*pts[i], h + 0.003), (*pts[k], h + 0.003), (*inner[k], h + 0.003), (*inner[i], h + 0.003)], out=(0, 0, 1))
        for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
            b.face("SafetyYellow", [(xa, ya, 0), (xb, yb, 0), (xb, yb, h + 0.003), (xa, ya, h + 0.003)], out=(xa + xb - 2 * cx, (ya + yb) * 5, 0), smooth=True)
        pump(b, s * 3.80)
        for e in (-1, 1):
            bollard(b, cx + e * (L - 0.28), 0, h)
        # squeegee bucket, bin, oil rack
        bx = cx + s * 1.05
        b.lathe("PoleBlue", [(0.10, h), (0.13, h + 0.28)], bx, -0.22, 8)
        b.tube("Deck", [(bx, -0.22, h + 0.1), (bx + 0.10, -0.12, h + 0.75)], 0.012, 4)
        b.box("Rubber", bx + 0.0, bx + 0.20, -0.14, -0.10, h + 0.74, h + 0.79)
        b.box("Ironwork", bx + s * 0.55 - 0.21, bx + s * 0.55 + 0.21, -0.21, 0.21, h, h + 0.86, "-z")
        b.lathe("White", [(0.24, h + 0.86), (0.20, h + 1.00), (0.0, h + 1.04)], bx + s * 0.55, 0, 8)
    # oil cans on a rack at the inner end of the right island
    x, z, w, hh = p.put_sign(b, "oil", -0.20)
    b.box("SafetyYellow", x, x + w, -0.20, 0.20, z, z + hh, "-y")
    for i in range(4):
        for j in range(2):
            b.lathe("Accent" if (i + j) % 2 else "White", [(0.052, z + hh), (0.052, z + hh + 0.14)], x + 0.10 + i * 0.14, -0.09 + j * 0.18, 7)
    for u in (x + 0.03, x + w - 0.03):
        b.box("Ironwork", u - 0.02, u + 0.02, -0.17, 0.17, 0.17, z, "-z+z")

    # price board between the islands, on its own posts, readable both ways
    b.part("Prices")
    x, z, w, hh = p.put_sign(b, "prices", -0.09)
    with b.at(0, 0, 0, 180):
        p.place(b, "prices", -(x + w), z, -0.09)
    b.box("Aluminium", x, x + w, -0.09, 0.09, z, z + hh, "-y+y")
    for s in (-1, 1):
        for a, c, d, e in ((x - 0.03, x + w + 0.03, z - 0.03, z + 0.02), (x - 0.03, x + w + 0.03, z + hh - 0.02, z + hh + 0.03)):
            b.box("Aluminium", a, c, s * 0.09 - 0.012, s * 0.09 + 0.012, d, e)
    for u in (x + 0.12, x + w - 0.12):
        b.box("Trim", u - 0.05, u + 0.05, -0.05, 0.05, 0.0, z, "+z-z")
        b.lathe("Concrete", [(0.18, 0.0), (0.18, 0.40), (0.14, 0.44), (0.0, 0.45)], u, 0, 9)
    p.put_sign(b, "self", -0.17)
    b.box("White", 1.05, 2.15, -0.165, -0.14, 2.30, 2.56, "-y+y")
    with b.at(0, 0, 0, 180):
        p.place(b, "self", -2.15, 2.30, 0.14)
    for s in (-1, 1):  # kerb, and one block from post to post with the pump and the bollards in it
        b.solid(s * 3.95 - 2.75, s * 3.95 + 2.75, -0.55, 0.55, -0.5, 0.17)
        b.solid(s * 3.95 - 2.55, s * 3.95 + 2.55, -0.30, 0.30, 0.17, 2.0)
    b.solid(-0.9, 0.9, -0.12, 0.12, 0, 3.7)
    b.solid(-W, W, -D, D, z0, z1)
