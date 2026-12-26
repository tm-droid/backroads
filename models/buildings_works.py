"""Garages, yards and other places of work."""
import math

import buildings_parts as p
from buildings_gas import bollard, tyres
from buildings_kit import rect


def drum(b, x, y, z=0.0, m="PoleBlue"):
    b.lathe(m, [(0.29, z), (0.29, z + 0.28), (0.305, z + 0.30), (0.29, z + 0.32), (0.29, z + 0.60), (0.305, z + 0.62), (0.29, z + 0.64), (0.29, z + 0.88), (0.0, z + 0.88)], x, y, 10, caps=False)


def garage(b):
    """Repair shop, about 1948: painted block, stepped front, three overhead doors with the middle one up, office at the end."""
    X, Y0, Y1, H, G = 8.50, -5.92, 5.86, 4.75, 0.06
    b.colour("Block", (232, 230, 220))
    b.same = {"Deck": "Stonework"}
    b.colour("Trim", (226, 226, 220))
    b.colour("Door", (44, 74, 112))
    b.colour("Fascia", (44, 74, 112))
    b.colour("Letters", (30, 52, 92))
    b.colour("Room", (166, 160, 146))
    bays, bw, bh = (-6.55, -2.75, 1.05), 3.15, 3.25
    ox0, ox1, dx = 3.62, 7.9, 6.95  # office glass and door

    b.part("Front")
    with b.at(0, Y0, 0):
        holes = [rect(x - bw / 2, x + bw / 2, G, bh) for x in bays]
        holes += [rect(ox0, 6.10, 0.92, 2.55), rect(dx - 0.48, dx + 0.48, G, 2.55)]
        step = [(-X, -1.5), (X, -1.5), (X, 5.10), (5.2, 5.10), (5.2, 5.55), (2.7, 5.55), (2.7, 6.02), (-3.6, 6.02), (-3.6, 5.55), (-6.2, 5.55), (-6.2, 5.10), (-X, 5.10)]
        b.sheet("Block", step, holes, 0, 0.0, [("Block", 0.03), ("Block", 0.6)])
        for a, c, z in ((-X, -6.2, 5.10), (-6.2, -3.6, 5.55), (-3.6, 2.7, 6.02), (2.7, 5.2, 5.55), (5.2, X, 5.10)):  # tile coping
            b.box("Zinc", a - 0.05, c + 0.05, -0.06, 0.28, z, z + 0.12, "")
        for x, s, lo, hi in ((-6.2, -1, 5.10, 5.55), (-3.6, -1, 5.55, 6.02), (2.7, 1, 5.55, 6.02), (5.2, 1, 5.10, 5.55)):  # ends of the steps
            b.face("Block", [(x, 0, lo), (x, 0.27, lo), (x, 0.27, hi), (x, 0, hi)], out=(s, 0, 0))
        for i, x in enumerate(bays):
            a, c = x - bw / 2, x + bw / 2
            if i != 1:
                p.rollup_door(b, x, G, bw, bh - G, 5, (2, 3) if i else (2,), "Trim", deep=0.20)
                b.face("Dark", [(a, 0.26, G + 0.6), (c, 0.26, G + 0.6), (c, 0.26, bh - 0.2), (a, 0.26, bh - 0.2)], out=(0, -1, 0))
            for s, u in ((1, a), (-1, c)):
                b.face("Block", [(u, 0, G), (u, 0.24, G), (u, 0.24, bh), (u, 0, bh)], out=(s, 0, 0))
                b.box("SafetyYellow", *sorted((u, u - s * 0.12)), -0.014, 0, G, 1.15, "+y-z")
            b.face("Block", [(a, 0, bh), (c, 0, bh), (c, 0.24, bh), (a, 0.24, bh)], out=(0, 0, -1))
            b.box("Stonework", a - 0.1, c + 0.1, -0.02, 0, bh, bh + 0.24, "+y")
            b.box("White", x - 0.17, x + 0.17, -0.02, 0, bh + 0.40, bh + 0.74, "+y")
            b.text("Letters", str(i + 1), x, bh + 0.57, 0.22, -0.024, "Arial Bold.ttf")
        for x in (-4.65, -0.85):
            p.gooseneck(b, x, 3.72, out=0.62, reach=6.0)
        p.gooseneck(b, 5.4, 3.72, out=0.62, reach=6.0)
        b.text("Letters", "WHITBECK'S GARAGE", -0.45, 5.18, 0.46, -0.008, "Rockwell.ttc")
        b.text("Letters", "WELDING - TOWING - INSPECTIONS", -0.45, 4.66, 0.19, -0.008, "Arial Narrow Bold.ttf")
        # office
        for a, c in ((ox0, (ox0 + 6.1) / 2), ((ox0 + 6.1) / 2, 6.10)):
            p.pane(b, a, c, 0.92, 2.55, 0.07, "Door", 0.05)
        p.lining(b, "Block", ox0, 6.10, 0.92, 2.55, 0, 0.08)
        b.box("Stonework", ox0 - 0.08, 6.18, -0.06, 0.08, 0.82, 0.92, "+y")
        p.lining(b, "Block", dx - 0.48, dx + 0.48, G, 2.55, 0, 0.08)
        with b.at(0, 0.07, 0):
            p.door(b, dx, G, 0.96, 2.10, "half", "Door", casing=0, deep=0.0, lit=None)
            p.pane(b, dx - 0.48, dx + 0.48, 2.16, 2.55, 0.0, "Door", 0.04)
        for n, x, z, y in (("tires", 3.72, 1.92, 0.10), ("oil", 4.18, 1.02, 0.10), ("open", 5.35, 2.12, 0.10), ("hours", dx - 0.17, 1.42, 0.075)):
            p.place(b, n, x, z, y)
        p.jar_lamp(b, 7.72, 2.45)

    b.part("Inside")
    with b.at(0, Y0, 0):
        # open bay: lift with a gap, bench along the back, tools on the wall, tyres
        a, c, d = bays[1] - 1.85, bays[1] + 1.85, 7.4
        p.interior(b, a, c, 0.24, d, G, 3.9, floor="Stonework")
        b.face("Room", [(a, 0.25, bh), (c, 0.25, bh), (c, 0.25, 3.9), (a, 0.25, 3.9)], out=(0, 1, 0))
        for s in (-1, 1):  # door on its tracks under the ceiling, two-post lift
            b.box("Zinc", bays[1] + s * 1.5 - 0.03, bays[1] + s * 1.5 + 0.03, 0.4, 3.3, 3.30, 3.36, "")
            u = bays[1] + s * 1.38
            b.box("PoleBlue", u - 0.13, u + 0.13, 2.9, 3.2, G, 3.1, "-z")
            b.box("PoleBlue", u - s * 0.13, u - s * 0.75, 2.55, 2.68, 0.30, 0.40, "")
            b.box("PoleBlue", u - s * 0.13, u - s * 0.75, 3.45, 3.58, 0.30, 0.40, "")
        for i in range(4):
            b.box("Trim", bays[1] - 1.5, bays[1] + 1.5, 0.45 + i * 0.68, 0.45 + i * 0.68 + 0.64, 3.24, 3.28, "+z")
        b.box("Timber", a + 0.1, c - 1.0, d - 0.65, d, 0.82, 0.90, "+y")
        b.box("Dark", a + 0.2, c - 1.1, d - 0.55, d, G, 0.82, "+y-z+z")
        b.face("Timber", [(a + 0.1, d - 0.02, 1.25), (c - 1.0, d - 0.02, 1.25), (c - 1.0, d - 0.02, 2.25), (a + 0.1, d - 0.02, 2.25)], out=(0, -1, 0))
        for i in range(9):  # spanners and hoses on the board
            x = a + 0.35 + i * 0.26
            b.face("Zinc" if i % 3 else "Accent", [(x, d - 0.03, 1.45 + 0.03 * (i % 4)), (x + 0.05, d - 0.03, 1.45 + 0.03 * (i % 4)), (x + 0.05, d - 0.03, 2.05), (x, d - 0.03, 2.05)], out=(0, -1, 0))
        b.box("Accent", c - 0.75, c - 0.05, 5.2, 5.75, G + 0.1, 1.25, "-z+x")  # tool chest
        for i in range(5):
            b.box("Zinc", c - 0.76, c - 0.75, 5.25, 5.70, 0.32 + i * 0.18, 0.345 + i * 0.18, "+x-y+y-z")
        tyres(b, a + 0.42, 5.6, G, 4, 0.32)
        p.shelves(b, a + 0.02, a + 0.36, 1.2, 4.2, 1.21, 4, "+x")
        for y in (2.0, 5.2):
            p.tube_light(b, bays[1] - 0.7, bays[1] + 0.7, y, 3.86)
        b.light(bays[1], 2.5, 3.2, 8.5, (240, 244, 232))
        # office: counter, shelves of oil and belts, calendar
        a, c, d = ox0 - 0.35, X - 0.25, 3.3
        p.interior(b, a, c, 0.12, d, G, 2.75, floor="Lino")
        b.box("Fascia", 3.9, 6.0, 1.5, 2.0, G, 1.0, "-z+z")
        b.box("Trim", 3.85, 6.05, 1.45, 2.05, 1.0, 1.05)
        b.box("Ironwork", 5.2, 5.6, 1.6, 1.95, 1.05, 1.32, "-z")
        p.shelves(b, 3.5, 5.9, d - 0.3, d, 1.0, 4)
        b.box("Stock", 6.2, 6.5, d - 0.5, d, G + 0.1, 1.3, "+y-z")
        p.tube_light(b, 4.4, 6.0, 1.3, 2.74)
        b.light(5.4, 1.2, 2.4, 6.0, (250, 240, 214))

    b.part("Walls")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, 0, 0, turn):
            lo, hi = (Y0, Y1) if s > 0 else (-Y1, -Y0)
            us = (-1.5, 1.2, 3.9) if s > 0 else (-3.8, -0.6, 2.6)
            holes = [p.barn_sash(b, u, 1.45, 1.7, 1.45, (4, 3), lit=(s > 0 and u == us[0])) for u in us]
            out = [(lo, -1.5), (hi, -1.5), (hi, H), (lo, H)]
            b.sheet("Block", out, holes, 0, 0.16)
            f = lo if s > 0 else hi - 0.28  # the front wall's end
            b.sheet("Block", rect(f, f + 0.28, H, 5.10), (), 0)
            if s < 0:
                p.meter_and_mast(b, -5.2, 1.6, 4.5)
            else:
                p.downpipe(b, 5.7, -0.05, H - 0.02, -0.02, mat="Zinc")
                b.tube("Zinc", [(-4.4, 0, 2.9), (-4.4, -0.22, 2.9), (-4.4, -0.22, 5.6)], 0.09, 6, False)
    with b.at(0, Y1, 0, 180):
        holes = [p.barn_sash(b, u, 1.45, 1.7, 1.45, (4, 3)) for u in (-5.9, -2.6, 4.2)]
        holes.append(p.door(b, 1.0, G, 1.0, 2.08, "plank", "Door", casing=0.08, head=False))
        b.sheet("Block", rect(-X, X, -1.5, H), holes, 0, 0.16)
        p.jar_lamp(b, 1.85, 2.3)
        for x, m in ((2.15, "PoleBlue"), (2.78, "Ironwork")):  # waste oil
            drum(b, x, -0.31, 0.0, m)
        b.box("Ironwork", -1.45, -0.80, -0.52, -0.10, 0.10, 0.52, "-z")  # an engine that never went back in
        b.box("Zinc", -1.38, -0.87, -0.46, -0.16, 0.52, 0.64, "-z")
        for i in range(3):
            b.tube("Ironwork", [(-1.30 + i * 0.18, -0.54, 0.44), (-1.30 + i * 0.18, -0.62, 0.30)], 0.03, 4, False)
        b.box("Timber", -1.6, -0.65, -0.55, -0.05, 0.0, 0.10, "-z")
        p.cylinder_tank(b, 6.0, -0.22, 0.0, 0.14, 1.4, "Accent")
        p.cylinder_tank(b, 6.34, -0.22, 0.0, 0.14, 1.4, "PoleBlue")
        for u in (-X + 0.3, X - 0.3):
            p.downpipe(b, u, -0.05, H - 0.02, -0.02, mat="Zinc")
    b.part("Roof")
    b.face("Tar", [(-X, Y0 + 0.28, H - 0.02), (X, Y0 + 0.28, H - 0.02), (X, Y1, H - 0.02), (-X, Y1, H - 0.02)], out=(0, 0, 1))
    b.box("Zinc", -X - 0.05, X + 0.05, Y0 + 0.28, Y1 + 0.05, H - 0.06, H + 0.07, "-y+z")
    back = [(X, H), (X, 5.10), (5.2, 5.10), (5.2, 5.55), (2.7, 5.55), (2.7, 6.02), (-3.6, 6.02), (-3.6, 5.55), (-6.2, 5.55), (-6.2, 5.10), (-X, 5.10), (-X, H)]
    b.face("Tar", [(x, Y0 + 0.27, z) for x, z in back], out=(0, 1, 0))
    p.chimney(b, 5.6, 2.4, H - 0.1, 5.95, 0.50, 0.50, "Block", flues=0)
    b.lathe("Zinc", [(0.22, H), (0.22, 5.35), (0.34, 5.38), (0.0, 5.6)], -2.7, 1.0, 9, caps=False)

    b.part("Apron")
    b.face("Stonework", [(-X, -6.44, 0.02), (3.0, -6.44, 0.02), (3.0, Y0 + 0.24, G), (-X, Y0 + 0.24, G)], out=(0, 0, 1))
    b.box("Stonework", 3.0, X, -6.44, Y0 + 0.1, -0.5, G + 0.04, "+y-z")
    tyres(b, 3.05, Y0 - 0.33, 0.04, 4, 0.31)
    drum(b, 8.1, Y0 - 0.31, G + 0.04)
    for x in (-4.65, -0.85):
        bollard(b, x, Y0 - 0.28)
    b.solid(-X, bays[1] - bw / 2, Y0, Y1, -1.5, 5.0)
    b.solid(bays[1] + bw / 2, X, Y0, Y1, -1.5, 5.0)
    b.solid(bays[1] - bw / 2, bays[1] + bw / 2, Y0 + 2.4, Y1, -1.5, 5.0)


def bags(b, x, y, z, n, along=0.72, mat="White"):
    """Stack of filled paper sacks, each a little askew."""
    for i in range(n):
        k = 0.03 * ((i * 7) % 3 - 1)
        b.box(mat if i % 4 else "Paper", x - along / 2 + k, x + along / 2 + k, y - 0.21, y + 0.21, z + i * 0.125, z + i * 0.125 + 0.118, "-z" if i else "")


def pallet(b, x, y, z, w=1.2, d=1.0):
    for i in range(5):
        u = y - d / 2 + (d - 0.10) * i / 4
        b.box("Timber", x - w / 2, x + w / 2, u, u + 0.10, z + 0.10, z + 0.125, "-z")
    for s in (-1, 0, 1):
        b.box("Timber", x + s * (w / 2 - 0.05) - 0.04, x + s * (w / 2 - 0.05) + 0.04, y - d / 2, y + d / 2, z, z + 0.10, "-z+z")


def depot(b):
    """Freight depot of about 1968: block below, ribbed steel above, four dock doors at truck height, office at one end."""
    X, Y0, Y1, H, G = 15.15, -7.95, 9.85, 7.35, 0.08
    dock, deck = 1.20, -9.35  # height of the platform and its front edge
    b.colour("Tin", (196, 206, 208))
    b.same = {"Deck": "Stonework", "Brick": "Block"}
    b.colour("Block", (214, 212, 202))
    b.colour("Door", (36, 70, 120))
    b.colour("Fascia", (36, 70, 120))
    b.colour("Trim", (218, 218, 212))
    b.colour("Room", (150, 148, 138))
    docks, dw, dh = (-12.1, -7.6, -3.1, 1.4), 2.75, 2.95
    low = 2.35
    b.part("Front")
    with b.at(0, Y0, 0):
        holes = [rect(x - dw / 2, x + dw / 2, dock, dock + dh) for x in docks]
        man = p.door(b, 4.05, dock, 0.95, 2.1, "half", "Door", casing=0.07, lit=True, head=False)
        off = [p.masonry_window(b, x, 1.05, 1.75, 1.25, ((2, 1), (2, 1)), "blind", lit=l, hood=None) for x, l in ((10.45, True), (13.25, False))]
        ent = p.door(b, 8.35, G, 1.0, 2.12, "half", "Door", casing=0.08, lit=True, head=False)
        hs = holes + [man, ent] + off
        cut = [[(x, z) for x, z in h] for h in hs]
        part = lambda h, lo, hi: [(x, min(max(z, lo), hi)) for x, z in h]
        b.sheet("Block", rect(-X, X, -1.5, low), [q for q in (part(h, -1.4, low) for h in cut) if max(z for _, z in q) - min(z for _, z in q) > 0.01], 0, 0.0, [("Block", 0.05), ("Block", 0.65)])
        b.sheet("Tin", rect(-X, X, low, H), [q for q in (part(h, low, H) for h in cut) if max(z for _, z in q) - min(z for _, z in q) > 0.01], -0.03)
        b.box("Zinc", 5.2, X, -0.06, 0, low - 0.03, low + 0.03, "+y")
        p.ribs(b, "Tin", -X, X, low + 0.03, H, -0.03, 0.9, [(x - dw / 2 - 0.3, x + dw / 2 + 0.3, 0, dock + dh + 0.95) for x in docks] + [(3.4, 4.7, 0, 3.45), (6.5, 14.3, 4.3, 6.0)])
        p.corner_boards(b, -X, X, low, H, 0.12, 0.07)
        for i, x in enumerate(docks):
            a, c, t = x - dw / 2, x + dw / 2, dock + dh
            for s, u in ((1, a), (-1, c)):
                b.face("Dark", [(u, -0.03, dock), (u, 0.24, dock), (u, 0.24, t), (u, -0.03, t)], out=(s, 0, 0))
                b.box("Dark", *sorted((u - s * 0.24, u)), -0.17, 0, dock + 0.06, t, "+y")  # rubber seals
                b.box("SafetyYellow", *sorted((u - s * 0.30, u - s * 0.24)), -0.05, 0, dock, t, "+y-z")
            b.box("Dark", a - 0.24, c + 0.24, -0.17, 0, t, t + 0.34, "+y")
            b.face("Dark", [(a, -0.03, t), (c, -0.03, t), (c, 0.24, t), (a, 0.24, t)], out=(0, 0, -1))
            if i != 2:
                p.rollup_door(b, x, dock, dw, dh, 5, (2,), "Trim", deep=0.20)
                b.face("Dark", [(a, 0.25, dock + 1.0), (c, 0.25, dock + 1.0), (c, 0.25, dock + 2.0), (a, 0.25, dock + 2.0)], out=(0, -1, 0))
            b.box("White", x - 0.21, x + 0.21, -0.05, 0, t + 0.48, t + 0.90, "+y")
            b.text("Fascia", str(i + 1), x, t + 0.69, 0.30, -0.054, "Arial Bold.ttf")
            if i < 3:  # lamp on a swinging arm for the inside of the trailers
                k = c + 0.85
                b.box("Ironwork", k - 0.12, k + 0.12, -0.16, 0, 4.55, 4.72, "+y")
                b.box("LampWarm", k - 0.10, k + 0.10, -0.17, -0.06, 4.44, 4.55, "+z")
                b.light(k, -0.6, 4.2, 7.0, (255, 226, 176))
        # canopy over the platform, hung on rods
        cz = 5.75
        for a, c in ((-X, 5.35),):
            b.box("Fascia", a, c, -1.62, -1.56, cz - 0.10, cz + 0.22, "")
            b.box("Fascia", a, a + 0.05, -1.56, 0, cz - 0.10, cz + 0.22, "+y-y")
            b.box("Fascia", c - 0.05, c, -1.56, 0, cz - 0.10, cz + 0.22, "+y-y")
            b.face("Tin", [(a, -1.62, cz + 0.05), (c, -1.62, cz + 0.05), (c, 0, cz + 0.24), (a, 0, cz + 0.24)], out=(0, 0, 1))
            b.face("Trim", [(a, -1.56, cz), (c, -1.56, cz), (c, 0, cz), (a, 0, cz)], out=(0, 0, -1))
            for i in range(6):
                u = a + 0.3 + (c - a - 0.6) * i / 5
                b.tube("Ironwork", [(u, -1.50, cz + 0.12), (u, 0, cz + 1.05)], 0.018, 4, False)
        p.place(b, "freight", 6.55, 4.35, -0.03, 0.06, "Zinc", 1.75)
        for x in (8.2, 12.5):
            p.gooseneck(b, x, 6.25, -0.03, 0.75, reach=6.0)
        p.jar_lamp(b, 9.15, 2.22)
        p.place(b, "office", 8.05, 2.40, -0.035, 0.02, "Zinc") 
        for x in (10.45, 13.25):
            b.box("Fascia", x - 0.98, x + 0.98, -0.34, 0, 2.42, 2.52, "+y")
        b.box("Stonework", 7.6, 9.1, -1.15, 0, -0.4, G, "+y-z")
    b.part("Platform")
    x1 = 5.35
    b.box("Stonework", -X, x1, deck, Y0, -1.5, dock, "+y-z")
    b.box("SafetyYellow", -X, x1, deck - 0.02, deck + 0.10, dock - 0.12, dock + 0.004, "+y-z")
    for x in docks:  # bumpers and the leveller plate
        for s in (-1, 1):
            b.box("Ironwork", x + s * 0.95 - 0.13, x + s * 0.95 + 0.13, deck - 0.12, deck, dock - 0.62, dock - 0.16, "+y")
        b.face("Zinc", [(x - 0.95, deck + 0.12, dock + 0.006), (x + 0.95, deck + 0.12, dock + 0.006), (x + 0.95, Y0 - 0.02, dock + 0.006), (x - 0.95, Y0 - 0.02, dock + 0.006)], out=(0, 0, 1))
    with b.at(x1, Y0 - 0.72, 0, 0):
        n = 6
        for i in range(n):  # steps down to the office side
            b.box("Stonework", i * 0.29, (i + 1) * 0.29, -0.62, 0.62, -0.4, dock - (i + 1) * dock / (n + 1), "-x-z")
        for y in (-0.62, 0.62):
            b.tube("SafetyYellow", [(-0.05, y, dock), (-0.05, y, dock + 1.0), (n * 0.29 - 0.1, y, 1.08), (n * 0.29 - 0.1, y, 0.08)], 0.022, 4, False)
    for x in (-5.35, -9.85):
        pallet(b, x, Y0 - 0.55, dock)
    b.box("Paper", -5.8, -5.0, Y0 - 0.98, Y0 - 0.15, dock + 0.125, dock + 0.95, "-z")
    b.box("Paper", -5.7, -5.2, Y0 - 0.85, Y0 - 0.25, dock + 0.95, dock + 1.4, "-z")
    bags(b, -9.85, Y0 - 0.35, dock + 0.125, 5)
    bags(b, -9.85, Y0 - 0.80, dock + 0.125, 4)
    b.part("Inside")
    with b.at(0, Y0, 0):
        x, d = docks[2], 8.0
        a, c = x - 2.9, x + 2.9
        p.interior(b, a, c, 0.26, d, dock, 5.6, floor="Stonework")
        t = dock + dh
        b.face("Room", [(a, 0.27, t), (c, 0.27, t), (c, 0.27, 5.6), (a, 0.27, 5.6)], out=(0, 1, 0))
        for s in (-1, 1):  # racks of cartons
            lo, hi = sorted((x + s * 1.75, x + s * 2.85))
            for lv in range(3):
                z = dock + 0.12 + lv * 1.35
                b.box("SafetyYellow", lo, hi, 2.2, 7.6, z - 0.10, z, "")
                for j in range(4):
                    y = 2.3 + j * 1.32
                    h = (0.95, 0.70, 1.05, 0.82)[(j + lv * 2 + (s > 0)) % 4]
                    b.box("Paper" if (j + lv) % 3 else "White", lo + 0.1, hi - 0.08, y, y + 1.12, z, z + h, "-z")
            for y in (2.15, 4.85, 7.55):
                b.box("PoleBlue", x + s * 1.75 - 0.04, x + s * 1.75 + 0.04, y, y + 0.08, dock, 5.2, "-z")
        # fork truck waiting at the back
        b.box("SafetyYellow", x - 0.5, x + 0.5, 5.2, 6.7, dock + 0.25, dock + 0.95, "-z")
        b.box("Dark", x - 0.42, x + 0.42, 5.15, 6.6, dock + 0.08, dock + 0.3, "-z")
        for s in (-1, 1):
            b.box("Ironwork", x + s * 0.32 - 0.05, x + s * 0.32 + 0.05, 5.0, 5.12, dock + 0.05, dock + 2.1, "-z")
            b.box("Ironwork", x + s * 0.25 - 0.05, x + s * 0.25 + 0.05, 4.1, 5.0, dock + 0.06, dock + 0.11, "")
            for y in (5.35, 6.5):
                b.box("Ironwork", x + s * 0.44 - 0.03, x + s * 0.44 + 0.03, y, y + 0.06, dock + 0.9, dock + 2.05, "-z+z")
        b.box("Ironwork", x - 0.5, x + 0.5, 5.3, 6.6, dock + 2.02, dock + 2.09, "")
        for y in (1.4, 4.2):
            p.tube_light(b, x - 0.8, x + 0.8, y, 5.56)
        b.light(x, 2.0, 4.6, 9.0, (240, 244, 232))
    b.part("Walls")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, 0, 0, turn):
            lo, hi = (Y0, Y1) if s > 0 else (-Y1, -Y0)
            holes = [p.masonry_window(b, u, 1.05, 1.75, 1.25, ((2, 1), (2, 1)), "blind", lit=u < -4, hood=None) for u in ((-6.0, -2.9) if s > 0 else ())]
            cut = [[(x, min(z, low)) for x, z in h] for h in holes]
            b.sheet("Block", rect(lo, hi, -1.5, low), cut, 0, 0.0, [("Block", 0.05), ("Block", 0.65)])
            b.sheet("Tin", rect(lo, hi, low, H), [], -0.03)
            p.ribs(b, "Tin", lo, hi, low + 0.03, H, -0.03, 0.9, [(u - 0.65, u + 0.65, 5.25, 6.45) for u in (-3.0, 3.0)])
            p.corner_boards(b, lo, hi, low, H, 0.12, 0.07)
            b.box("Zinc", lo, hi, -0.06, 0, low - 0.03, low + 0.03, "+y")
            for u in ((-6.0, -2.9) if s > 0 else ()):
                b.box("Trim", u - 0.95, u + 0.95, -0.05, 0.0, low - 0.04, low + 0.08, "+y")
            for u in (-3.0, 3.0):  # louvred extractor openings high up
                b.box("Zinc", u - 0.62, u + 0.62, -0.12, -0.03, 5.3, 6.4, "+y")
                b.face("Grille", [(u - 0.52, -0.125, 5.4), (u + 0.52, -0.125, 5.4), (u + 0.52, -0.125, 6.3), (u - 0.52, -0.125, 6.3)], out=(0, -1, 0))
            if s < 0:
                p.meter_and_mast(b, 5.8, 1.6, 6.6)
                b.box("Zinc", 6.2, 6.75, -0.26, 0, 1.1, 2.0, "+y")
    with b.at(0, Y1, 0, 180):
        holes = [p.door(b, x, G, 1.0, 2.1, "plank", "Door", casing=0.08, head=False) for x in (-10.0, 6.0)]
        b.sheet("Block", rect(-X, X, -1.5, low), holes, 0, 0.0, [("Block", 0.05), ("Block", 0.65)])
        b.sheet("Tin", rect(-X, X, low, H), (), -0.03)
        p.ribs(b, "Tin", -X, X, low + 0.03, H, -0.03, 0.9)
        p.corner_boards(b, -X, X, low, H, 0.12, 0.07)
        b.box("Zinc", -X, X, -0.06, 0, low - 0.03, low + 0.03, "+y")
        for x in (-14.6, -5.0, 5.0, 14.6):
            p.downpipe(b, x, -0.12, H - 0.05, -0.05, mat="Zinc", r=0.05)
        for x in (-9.1, 6.9):
            p.jar_lamp(b, x, 2.28)
        for i, x in enumerate((0.6, 1.25, 1.9)):
            drum(b, x, -0.31, 0, ("PoleBlue", "Ironwork", "Accent")[i])
    b.part("Roof")
    b.face("Tar", [(-X, Y0, H - 0.12), (X, Y0, H - 0.12), (X, Y1, H - 0.12), (-X, Y1, H - 0.12)], out=(0, 0, 1))
    b.box("Fascia", -X - 0.08, X + 0.08, Y0 - 0.08, Y0 + 0.12, H - 0.05, H + 0.20, "")
    b.box("Fascia", -X - 0.08, X + 0.08, Y1 - 0.12, Y1 + 0.08, H - 0.05, H + 0.20, "")
    for s in (-1, 1):
        b.box("Fascia", *sorted((s * (X - 0.12), s * (X + 0.08))), Y0 + 0.12, Y1 - 0.12, H - 0.05, H + 0.20, "-y+y")
    for x, y in ((-9.0, 1.0), (0.0, 1.0), (9.0, 1.0)):
        b.lathe("Zinc", [(0.42, H - 0.12), (0.42, H + 0.50), (0.62, H + 0.55), (0.55, H + 0.85), (0.0, H + 1.0)], x, y, 9, caps=False)
    b.box("Zinc", 10.4, 12.3, -4.6, -3.1, H, H + 0.95, "-z")
    b.solid(-X, X, Y0, Y1, -1.5, H)
    b.solid(-X, x1, deck, Y0, -1.5, dock)


def feed_store(b):
    """Feed mill and store: red boarded building with a raised loading porch, a taller mill behind, steel bins and a grain leg."""
    F, X0, X1, Y0, Y1, plate = 1.05, -8.15, 4.05, -8.55, 6.3, 4.95
    cx, w, L, cy = (X0 + X1) / 2, X1 - X0, Y1 - Y0, (Y0 + Y1) / 2
    front = -11.0
    b.colour("Wall", (122, 52, 44))
    b.colour("Trim", (222, 218, 204))
    b.colour("Door", (224, 220, 206))
    b.colour("Letters", (232, 226, 206))
    b.colour("Room", (150, 130, 100))
    b.same = {"Planks": "Deck"}
    roof = p.Gable(L, w, plate, 0.50, eave=0.40, rake=0.35, thick=0.13, board=0.18)
    b.part("Front")
    with b.at(cx, Y0, 0):
        h = w / 2
        dx0, dx1, dt = 1.35, 4.05, F + 2.75  # sliding freight door, half open
        holes = [rect(dx0, dx1, F, dt), p.door(b, -1.0, F, 0.98, 2.1, "half", "Door", casing=0.12, lit=None, head=False)]
        a, c, z0, z1 = -5.1, -2.2, F + 0.85, F + 2.35
        for i in range(2):
            u, v = a + (c - a) * i / 2, a + (c - a) * (i + 1) / 2
            p.pane(b, u, v, z0, z1, 0.03, "Trim", 0.05, 0.05)
            p.bar(b, "Trim", (u + v) / 2 - 0.013, (u + v) / 2 + 0.013, z0, z1, 0.045)
            p.bar(b, "Trim", u, v, (z0 + z1) / 2 - 0.013, (z0 + z1) / 2 + 0.013, 0.044)
        for q in ((a - 0.12, a), (c, c + 0.12)):
            b.box("Trim", *q, -0.03, 0.05, z0, z1, "+y-z+z")
        b.box("Trim", a - 0.16, c + 0.16, -0.06, 0.05, z1, z1 + 0.13, "+y")
        b.box("Trim", a - 0.16, c + 0.16, -0.08, 0.05, z0 - 0.07, z0, "+y")
        holes.append(rect(a - 0.05, c + 0.05, z0 - 0.04, z1 + 0.05))
        holes.append(p.window(b, 0, plate + 1.15, 0.85, 1.2, ((3, 2), (3, 2)), "none", lit=False, casing=0.12))
        b.sheet("Wall", roof.end_wall(F - 0.05), holes, 0, 0.10)
        p.corner_boards(b, -h, h, F - 0.05, roof.soffit, 0.17)
        p.plank_door(b, dx1 - 0.62, dx1 + 0.98, F + 0.03, dt + 0.10, -0.09, "Planks", "Trim", "z")
        b.box("Ironwork", dx0 - 0.2, h - 0.1, -0.11, 0, dt + 0.10, dt + 0.19, "+y")
        for s, u in ((1, dx0), (-1, dx1)):
            b.face("Trim", [(u, 0, F), (u, 0.22, F), (u, 0.22, dt), (u, 0, dt)], out=(s, 0, 0))
        b.face("Trim", [(dx0, 0, dt), (dx1, 0, dt), (dx1, 0.22, dt), (dx0, 0.22, dt)], out=(0, 0, -1))
        b.box("Trim", dx0 - 0.14, dx0, -0.03, 0, F, dt + 0.1, "+y-z")
        for n, x, z in (("hours", -0.82, F + 1.35), ("seed", -4.95, F + 0.98), ("eggs", -3.45, F + 1.0)):
            p.place(b, n, x, z, 0.045 if n != "hours" else 0.06)
        p.place(b, "feed", -1.1, plate - 0.14, 0.0, 0.05, "Trim", 1.0)
        p.gooseneck(b, 1.45, plate + 1.0, out=0.6, reach=4.5)
        p.gooseneck(b, -1.45, plate + 1.0, out=0.6, reach=4.5)
    b.part("Porch")
    zr0, zr1 = 4.05, 4.45
    p.porch_roof(b, X0 - 0.1, X1 + 0.1, front, Y0, zr0, zr1, 0.0, "TinRust", False, False, 0.20)
    b.box("Deck", X0, X1, front, Y0, F - 0.07, F, "+y-z")
    b.box("Timber", X0, X1, front + 0.03, front + 0.10, F - 0.32, F - 0.07, "+y+z")
    n = 5
    for i in range(n):
        x = X0 + 0.15 + (w - 0.3) * i / (n - 1)
        b.box("Trim", x - 0.08, x + 0.08, front + 0.12, front + 0.28, F, zr0 - 0.20, "-z+z")
        for s in (-1, 1):
            if X0 < x + s * 0.4 < X1:
                b.face("Trim", [(x + s * 0.08, front + 0.20, 3.20), (x + s * 0.68, front + 0.20, 3.85), (x + s * 0.55, front + 0.20, 3.85), (x + s * 0.08, front + 0.20, 3.34)], out=(0, -1, 0))
        b.box("Stonework", x - 0.2, x + 0.2, front + 0.08, front + 0.48, -1.5, F - 0.3, "+z-z")
    b.face("Dark", [(X0, front + 0.9, -0.6), (X1, front + 0.9, -0.6), (X1, front + 0.9, F), (X0, front + 0.9, F)], out=(0, -1, 0))
    for s, x in ((-1, X0), (1, X1)):
        b.face("Dark", [(x - s * 0.5, front + 0.9, -0.6), (x - s * 0.5, Y0, -0.6), (x - s * 0.5, Y0, F), (x - s * 0.5, front + 0.9, F)], out=(s, 0, 0))
        b.box("Timber", x - 0.06, x + 0.06, front + 0.10, Y0, F - 0.32, F - 0.07, "+z-y+y")
    p.steps(b, -5.0, -3.3, front - 0.68, front, F, 4, "Timber", "Timber")
    for x in (-5.0, -3.3):
        b.tube("Ironwork", [(x, front - 0.64, 0.0), (x, front - 0.64, 1.05), (x, front + 0.14, F + 0.95)], 0.022, 4, False)
    for x in (-0.6, 1.2, 2.6):  # tyres hung as fenders where trucks back in
        with b.at(x, front, 0.55, 0, 90):
            b.lathe("Rubber", [(0.18, 0.0), (0.20, 0.13), (0.33, 0.13), (0.34, 0.0)], sides=9, caps=False)
    for x, k in ((-7.4, 8), (-6.55, 6)):  # feed in sacks
        pallet(b, x, -9.15, F, 0.95, 0.95)
        bags(b, x, -9.36, F + 0.125, k)
        bags(b, x, -8.92, F + 0.125, k - 1)
    b.box("Zinc", 2.9, 3.7, -9.3, -8.7, F, F + 0.62, "-z")  # stock tank and a scale
    b.box("Accent", -2.55, -1.95, -9.05, -8.65, F, F + 0.12, "-z")
    b.box("Accent", -2.32, -2.18, -8.75, -8.65, F + 0.12, F + 1.15, "-z")
    b.box("White", -2.45, -2.05, -8.80, -8.64, F + 1.15, F + 1.40, "")
    for x in (-4.4, 0.6):
        b.lathe("Ironwork", [(0.19, 3.60), (0.04, 3.74)], x, -9.8, 7, caps=False)
        b.lathe("LampWarm", [(0.0, 3.50), (0.08, 3.56), (0.05, 3.66)], x, -9.8, 7, caps=False)
        b.light(x, -9.8, 3.3, 6.0)
    b.part("Inside")
    with b.at(cx, Y0, 0):
        d = 5.0
        p.interior(b, -w / 2 + 0.2, w / 2 - 0.2, 0.08, d, F, 4.5)
        for i in range(4):
            bags(b, 1.55 + (i % 2) * 0.85, 2.4 + (i // 2) * 0.9, F + 0.02, (9, 7, 11, 10)[i])
        p.shelves(b, -5.6, -1.9, d - 0.4, d, F + 0.3, 6)
        p.shelves(b, -0.2, 1.1, d - 0.4, d, F + 0.3, 6)
        b.box("Timber", -4.8, -2.4, 2.1, 2.7, F, F + 1.0, "-z")
        b.box("Zinc", -3.1, -2.7, 2.2, 2.55, F + 1.0, F + 1.3, "-z")
        for x in (-3.4, 2.4):
            p.tube_light(b, x - 0.7, x + 0.7, 1.6, 4.48)
            b.light(x, 1.4, 3.5, 7.5, (250, 240, 214))
    b.part("Walls")
    bx, by, br, bz = 6.42, 1.6, 1.85, 6.9  # bin beside the mill
    for s, x, turn in ((1, X1, 90), (-1, X0, 270)):
        with b.at(x, cy, 0, turn):
            holes = [p.barn_sash(b, u, 2.75, 0.95, 0.95, (3, 2), lit=l) for u, l in (((-5.6, False), (5.4, False)) if s > 0 else ((-4.8, False), (-1.2, True), (2.4, True), (5.6, False)))]
            b.sheet("Wall", rect(-L / 2, L / 2, F - 0.05, plate), holes, 0, 0.10)
            b.sheet("Stonework", rect(-L / 2 + 0.05, L / 2 - 0.05, -1.5, F), (), 0.05)
            p.corner_boards(b, -L / 2, L / 2, F - 0.05, roof.soffit, 0.17)
            if s < 0:
                p.meter_and_mast(b, 4.0, 2.4, 4.6)
    # the mill: taller, in rusty tin, across the back
    mx0, mx1, my0, my1, mz = -6.6, 3.2, 6.3, 11.45, 7.35
    b.part("Mill")
    mroof = p.Gable(mx1 - mx0, my1 - my0, mz, 0.42, eave=0.25, rake=0.22, thick=0.10, board=0.12)
    mcx, mcy = (mx0 + mx1) / 2, (my0 + my1) / 2
    with b.at(mcx, mcy, 0):
        mroof.draw(b, roof="TinRust", ridge="TinRust", frieze=0.0)
        p.roof_seams(b, mroof)
        hw, hd = (mx1 - mx0) / 2, (my1 - my0) / 2
        with b.at(0, -hd, 0):
            b.sheet("Wall", rect(-hw, hw, plate - 0.4, mz), (), 0)
        with b.at(0, hd, 0, 180):
            hs = [p.barn_sash(b, u, 5.2, 0.95, 0.95, (3, 2)) for u in (-2.6, 2.6)] + [rect(-1.5, 1.5, F, F + 2.7)]
            p.rollup_door(b, 0, F, 3.0, 2.7, 4, (), "Trim", deep=0.12)
            p.lining(b, "Trim", -1.5, 1.5, F, F + 2.7, 0, 0.13)
            b.sheet("Wall", rect(-hw, hw, F - 0.05, mz), hs, 0, 0.10)
            b.sheet("Stonework", rect(-hw, hw, -1.5, F), (), 0.05)
            p.corner_boards(b, -hw, hw, F - 0.05, mroof.soffit, 0.17)
            p.jar_lamp(b, 1.9, F + 2.5)
        for s, turn in ((1, 90), (-1, 270)):
            with b.at(s * hw, 0, 0, turn):
                hs = [p.barn_sash(b, 0, 5.6, 0.95, 0.95, (3, 2), lit=s > 0)]
                b.sheet("Wall", mroof.end_wall(F - 0.05), hs, 0, 0.10)
                b.sheet("Stonework", rect(-hd, hd, -1.5, F), (), 0.05)
                p.corner_boards(b, -hd, hd, F - 0.05, mroof.soffit, 0.17)
    b.part("Roof")
    with b.at(cx, (Y0 + my0) / 2, 0, 90):
        rr = p.Gable(my0 - Y0, w, plate, 0.50, eave=0.40, rake=0.35, thick=0.13, board=0.18)
        rr.draw(b, roof="TinRust", ridge="TinRust", ends=(-1,), frieze=0.0)
        p.roof_seams(b, rr)
    with b.at(cx, Y1, 0, 180):  # wall ends either side of the mill
        for a, c in ((-w / 2, -(mx1 - cx)), (cx - mx0, w / 2)):
            b.sheet("Wall", [(a, F - 0.05), (c, F - 0.05), (c, plate + (w / 2 - abs(c)) * 0.5), (a, plate + (w / 2 - abs(a)) * 0.5)], (), 0)
            b.sheet("Stonework", rect(a, c, -1.5, F), (), 0.05)
    b.part("Bins")
    for y, z in ((by, bz), (by + 4.15, bz - 0.9)):
        b.lathe("Tin", [(br, 0.25), (br, z)], bx, y, 14, caps=False)
        b.lathe("Tin", [(br + 0.06, z - 0.03), (0.32, z + 1.02)], bx, y, 14, smooth=False, caps=False)
        b.lathe("Zinc", [(0.32, z + 1.02), (0.32, z + 1.14), (0.0, z + 1.22)], bx, y, 8, caps=False)
        b.lathe("Stonework", [(br + 0.18, -1.5), (br + 0.18, 0.25), (br - 0.05, 0.25)], bx, y, 14, caps=False)
        for i in range(5):
            b.lathe("Zinc", [(br + 0.004, 0.9 + i * 1.25), (br + 0.03, 0.93 + i * 1.25), (br + 0.004, 0.96 + i * 1.25)], bx, y, 14, caps=False)
        with b.at(bx, y, 0):  # ladder on the road side
            for s in (-0.2, 0.2):
                b.tube("Zinc", [(s, -br - 0.10, 0.5), (s, -br - 0.10, z)], 0.016, 3, False)
            for i in range(int(z / 0.45)):
                b.tube("Zinc", [(-0.2, -br - 0.10, 0.7 + i * 0.45), (0.2, -br - 0.10, 0.7 + i * 0.45)], 0.010, 3, False)
    # grain leg: two steel casings, head, spouts to the bins
    gx, gy, gz = 3.85, 3.75, 10.4
    for s in (-1, 1):
        b.box("Tin", gx + s * 0.32 - 0.15, gx + s * 0.32 + 0.15, gy - 0.18, gy + 0.18, plate, gz - 0.3, "-z+z")
    b.box("Zinc", gx - 0.56, gx + 0.56, gy - 0.28, gy + 0.28, gz - 0.35, gz + 0.35, "")
    b.lathe("Zinc", [(0.30, gz + 0.3), (0.24, gz + 0.62), (0.0, gz + 0.72)], gx, gy, 8, caps=False)
    for y, z in ((by, bz + 1.15), (by + 4.15, bz + 0.25)):
        b.tube("Zinc", [(gx + 0.45, gy, gz - 0.1), (bx, y, z)], 0.11, 6, False)
    for s in (-1, 1):  # platform and rail at the head, stays
        b.tube("Zinc", [(gx + s * 0.5, gy - 0.25, gz - 1.0), (gx + s * 0.8, gy - 0.75, gz - 1.0), (gx + s * 0.8, gy - 0.75, gz)], 0.018, 3, False)
    b.box("Zinc", gx - 0.85, gx + 0.85, gy - 0.85, gy - 0.18, gz - 1.04, gz - 1.0, "")
    b.tube("Zinc", [(gx - 0.8, gy - 0.8, gz), (gx + 0.8, gy - 0.8, gz)], 0.018, 3, False)
    b.solid(X0, X1, Y0, my1, -1.5, 6.0)
    b.solid(X0, X1, front, Y0, -1.5, F)
    b.solid(bx - br, bx + br, by - br, by + 4.15 + br, -1.5, 6.5)
