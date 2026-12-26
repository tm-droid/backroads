"""Houses."""
import math

import buildings_parts as p
from buildings_kit import rect


def entry(b, z, w=0.94, h=2.08, lit=True):
    """Greek Revival front door: pilasters, sidelights, a row of small panes above, and a plain heavy lintel."""
    s, m = 0.27, 0.075  # sidelight and post widths
    x0, x1 = -w / 2, w / 2
    outer = x1 + m + s + m
    top = z + h + 0.30
    p.door(b, 0, z, w, h, "four", casing=0, deep=0.09)
    for e in (-1, 1):
        a, c = sorted((e * (x1 + m), e * (x1 + m + s)))
        for u, v in ((e * x1, e * (x1 + m)), (e * (outer - m), e * outer)):
            b.box("Trim", u, v, -0.01, 0.11, z, z + h, "+y-z+z")
        b.panels("Trim", a, c, z, z + 0.62, 0.05, [(a + 0.05, c - 0.05, z + 0.12, z + 0.54)], 0.015, 0.015)
        p.sash(b, a, c, z + 0.62, z + h, 0.05, (1, 4), stile=0.03, top=0.03, foot=0.03, fine=False)
        p.room(b, a, c, z + 0.62, z + h, 0.075, 0.25, lit)
        b.face("CurtainLit" if lit else "Curtain", [(a, 0.11, z + 0.62), (c, 0.11, z + 0.62), (c, 0.11, z + h), (a, 0.11, z + h)], out=(0, -1, 0))
        u, v = sorted((e * outer, e * (outer + 0.19)))  # pilaster with base and cap
        b.box("Trim", u, v, -0.055, 0.05, z, top, "+y-z+z")
        b.box("Trim", u - 0.02, v + 0.02, -0.08, 0, z, z + 0.16, "+y-z")
        b.box("Trim", u - 0.025, v + 0.025, -0.085, 0, top - 0.10, top, "+y+z")
    b.box("Trim", -outer, outer, -0.01, 0.11, z + h, z + h + 0.06, "+y-x+x")
    p.sash(b, -outer, outer, z + h + 0.06, top, 0.05, (5, 1), stile=0.03, top=0.03, foot=0.02, fine=False)
    p.room(b, -outer, outer, z + h + 0.06, top, 0.075, 0.25, lit)
    o = outer + 0.19
    b.box("Trim", -o, o, -0.06, 0.05, top, top + 0.22, "+y+z")
    b.box("Trim", -o - 0.07, o + 0.07, -0.14, 0, top + 0.22, top + 0.29, "+y")
    b.box("Deck", -outer, outer, -0.08, 0.09, z - 0.04, z + 0.018, "+y")
    return rect(-o, o, z, top + 0.24)


def chair(b, x, y, z, turn=0):
    """Porch rocker."""
    with b.at(x, y, z, turn):
        m = "Door"
        for s in (-0.25, 0.25):
            b.tube(m, [(s, -0.38, 0.09), (s, -0.1, 0.03), (s, 0.2, 0.04), (s, 0.46, 0.13)], 0.02, 3, False)
            b.tube(m, [(s, -0.20, 0.05), (s, -0.20, 0.62)], 0.018, 4, False)
            b.tube(m, [(s, 0.18, 0.05), (s, 0.22, 0.42), (s, 0.36, 1.08)], 0.02, 3, False)
            b.box(m, s - 0.045, s + 0.045, -0.26, 0.24, 0.62, 0.645)
        b.box(m, -0.25, 0.25, -0.22, 0.22, 0.39, 0.42)
        for i in range(5):
            u = -0.18 + i * 0.09
            b.face(m, [(u - 0.03, 0.225, 0.44), (u + 0.03, 0.225, 0.44), (u + 0.03, 0.345, 1.02), (u - 0.03, 0.345, 1.02)], out=(0, -1, 0))
        b.box(m, -0.27, 0.27, 0.335, 0.365, 1.00, 1.09)


def farmhouse(b):
    """Five bays under a side gable, about 1845; the kitchen wing is lower, older and has a tin roof."""
    F = 0.55  # floor above the ground
    X, Y0, Y1 = 4.95, -3.75, 2.35
    cy, D = (Y0 + Y1) / 2, Y1 - Y0
    roof = p.Gable(2 * X, D, 5.95, 0.75, eave=0.34, rake=0.34)
    low = []

    b.part("MainWalls")
    with b.at(0, Y0, 0):  # front
        holes = [entry(b, F)]
        for i, x in enumerate((-3.88, -1.94, 1.94, 3.88)):
            holes.append(p.window(b, x, F + 0.62, 0.86, 1.58, ((3, 2), (3, 2)), ("swept", "curtains", "shade30", "swept")[i], lit=i in (0, 3)))
        for i, x in enumerate((-3.88, -1.94, 0, 1.94, 3.88)):
            holes.append(p.window(b, x, 3.72, 0.80, 1.42, ((3, 2), (3, 2)), ("shade50", "swept", "half", "swept", "shade35")[i], lit=i == 1, shutters=True))
        b.sheet("Wall", rect(-X, X, F - 0.05, 5.95), holes, 0, 0.10, low)
        p.corner_boards(b, -X, X, F - 0.02, roof.soffit - 0.2)
        b.box("Trim", -X - 0.03, X + 0.03, -0.045, 0, F - 0.16, F, "+y")
        b.sheet("Fieldstone", rect(-X + 0.04, X - 0.04, -1.5, F - 0.1), (), 0.04)
        p.jar_lamp(b, 1.24, 2.35)
        b.box("Ironwork", -1.35, -1.13, -0.10, 0, 1.62, 1.80, "+y")  # letter box
    with b.at(0, Y1, 0, 180):  # back
        holes = [p.window(b, -2.9, 1.3, 0.80, 1.35, ((2, 1), (2, 1)), "half", lit=True), p.window(b, -3.6, 3.75, 0.80, 1.40, ((2, 1), (2, 1)), "shade60", lit=True), p.window(b, 3.9, 3.95, 0.72, 1.20, ((2, 1), (2, 1)), "curtains")]
        b.sheet("Wall", rect(-X, X, F - 0.05, 5.95), holes, 0, 0.10, low)
        p.corner_boards(b, -X, X, F - 0.02, roof.soffit - 0.2)
        b.box("Trim", -X - 0.03, X + 0.03, -0.045, 0, F - 0.16, F, "+y")
        b.sheet("Fieldstone", rect(-X + 0.04, X - 0.04, -1.5, F - 0.1), (), 0.04)
    for s, turn in ((1, 90), (-1, 270)):  # gable ends
        with b.at(s * X, cy, 0, turn):
            holes = []
            for x, st, l in ((-1.5, "swept", s > 0), (1.5, "curtains", False)):
                holes.append(p.window(b, x, F + 0.62, 0.86, 1.58, ((2, 1), (2, 1)), st, lit=l))
                holes.append(p.window(b, x, 3.72, 0.86, 1.42, ((2, 1), (2, 1)), "shade40" if x > 0 else "swept", lit=not l and x > 0, ac=s > 0 and x < 0))
            holes.append(p.window(b, 0, 6.12, 0.62, 0.86, ((2, 1), (2, 1)), "none", casing=0.09))
            b.sheet("Wall", roof.end_wall(F - 0.05), holes, 0, 0.10, low)
            p.corner_boards(b, -D / 2, D / 2, F - 0.02, roof.soffit)
            b.box("Trim", -D / 2 - 0.03, D / 2 + 0.03, -0.045, 0, F - 0.16, F, "+y")
            cellar = [rect(-1.95, -1.25, 0.08, 0.36)] if s < 0 else []
            b.sheet("Fieldstone", rect(-D / 2 + 0.04, D / 2 - 0.04, -1.5, F - 0.1), cellar, 0.04)
            if s < 0:
                p.lining(b, "Fieldstone", -1.95, -1.25, 0.08, 0.36, 0.04, 0.10)
                p.sash(b, -1.95, -1.25, 0.08, 0.36, 0.09, (2, 1), stile=0.03, top=0.03, foot=0.03, fine=False)
                p.room(b, -1.95, -1.25, 0.08, 0.36, 0.05, 0.3)
                p.meter_and_mast(b, -2.62, 1.55, 5.2)

    b.part("MainRoof")
    with b.at(0, cy, 0):
        roof.draw(b, returns=0.55, frieze=0.26)
        for s in (-1, 1):
            p.chimney(b, s * 4.42, 0.0, roof.top - 0.55, 9.36, 0.58, 0.74, roof_at=roof.z)
        p.aerial(b, -3.92, 0.18, roof.top - 0.2, 9.50)
    b.part("Gutters")
    with b.at(0, Y0 - roof.eave, 0):
        p.gutter(b, -X - 0.30, X + 0.30, 0, roof.edge - 0.03)
    with b.at(0, Y0, 0):
        p.downpipe(b, X - 0.07, -roof.eave - 0.05, roof.edge - 0.07, -0.05, 3.55, kick=0.1)
    with b.at(0, Y1, 0, 180):
        with b.at(0, -roof.eave, 0):
            p.gutter(b, -X - 0.30, X + 0.30, 0, roof.edge - 0.03)
        p.downpipe(b, -X + 0.22, -roof.eave - 0.05, roof.edge - 0.07)

    b.part("Porch")
    front, deck = -5.72, F - 0.03
    eave = -5.98
    b.box("Deck", -X, X, front, Y0, deck - 0.035, deck, "+y")
    b.box("Trim", -X + 0.03, X - 0.03, front + 0.04, Y0, deck - 0.20, deck - 0.035, "+y+z-z")
    posts = (-4.82, -2.95, -1.12, 1.12, 2.95, 4.82)
    beam = 2.80
    with b.at(0, front + 0.05, 0):
        for a, c in zip(posts, posts[1:]):
            if a != -1.12:
                p.lattice(b, a + 0.12, c - 0.12, -0.02, deck - 0.20, 0.03)
        for x in posts:
            b.box("Fieldstone", x - 0.13, x + 0.13, 0.0, 0.26, -1.5, deck - 0.20, "+z-z")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * (X - 0.04), 0, 0, turn):
            a, c = sorted((front * s, Y0 * s))
            p.lattice(b, a + (0.32 if s > 0 else 0.05), c - (0.05 if s > 0 else 0.32), -0.02, deck - 0.20, 0.02)
            p.rail(b, a + (0.20 if s > 0 else 0.02), c - (0.02 if s > 0 else 0.20), 0.09, deck)
    for i, x in enumerate(posts):
        y = front + 0.14
        p.turned_post(b, x, y, deck, beam)
        for s in (-1, 1):
            if -4.9 < x + s * 0.2 < 4.9:
                p.bracket(b, x + s * 0.06, y, beam, 0.34, 0.34, s)
        if i < 5 and i != 2:
            p.rail(b, x + 0.06, posts[i + 1] - 0.06, y, deck)
    b.box("Trim", -X + 0.03, X - 0.03, front + 0.05, front + 0.23, beam, beam + 0.20, "")
    b.text("Ironwork", "214", 0, beam + 0.055, 0.085, front + 0.046, "Georgia Bold.ttf")
    for s in (-1, 1):
        b.box("Trim", s * (X - 0.10) - 0.07, s * (X - 0.10) + 0.07, front + 0.23, Y0, beam, beam + 0.20, "-y+y")
    # hipped tin roof with a boarded ceiling
    e, top, ex, ix = beam + 0.24, 3.48, 5.20, 4.30
    b.face("Trim", [(-ex, eave, beam + 0.12), (ex, eave, beam + 0.12), (ex, Y0, beam + 0.12), (-ex, Y0, beam + 0.12)], out=(0, 0, -1))
    b.box("Trim", -ex, ex, eave, Y0, beam + 0.12, e, "+y-z+z")
    b.face("Tin", [(-ex - 0.03, eave - 0.03, e), (ex + 0.03, eave - 0.03, e), (ix, Y0, top), (-ix, Y0, top)], out=(0, 0, 1))
    for s in (-1, 1):
        b.face("Tin", [(s * (ex + 0.03), eave - 0.03, e), (s * (ex + 0.03), Y0, e), (s * ix, Y0, top)], out=(s * 0.3, 0, 1))
        b.face("Trim", [(s * (ex + 0.03), Y0, e), (s * ix, Y0, top), (s * ix, Y0, e)], out=(0, 1, 0))
        b.box("Tin", *sorted((s * (ex + 0.03), s * ex)), eave - 0.03, Y0, e - 0.03, e, "+y+z")
        b.tube("Tin", [(s * (ex + 0.03), eave - 0.03, e + 0.01), (s * ix, Y0, top + 0.01)], 0.022, 4, False)
    b.box("Tin", -ex - 0.03, ex + 0.03, eave - 0.03, eave, e - 0.03, e, "+y+z")
    slope = (top - e) / (Y0 - eave + 0.03)
    n = 11
    for i in range(n + 1):
        x = -ex + 2 * ex * i / n
        t = min(1.0, (ex + 0.03 - abs(x)) / (ex + 0.03 - ix))
        yt = eave - 0.03 + (Y0 - eave + 0.03) * t
        p.seams(b, "Tin", [x], (eave - 0.03, e), (yt, e + (yt - eave + 0.03) * slope), 0.026, 0.012)
    b.box("Tin", -ix, ix, Y0 - 0.03, Y0, top - 0.02, top + 0.12, "+y-z")
    with b.at(0, eave, 0):
        p.gutter(b, -ex + 0.02, ex - 0.02, 0, e - 0.02, r=0.05)
    p.steps(b, -0.98, 0.98, -6.41, front, deck, 2)
    for s in (-1, 1):  # iron handrail by the steps
        x = s * 0.92
        b.tube("Ironwork", [(x, -6.32, 0.10), (x, -6.32, 0.92), (x, front + 0.02, 1.30)], 0.018, 4, False)
        b.tube("Ironwork", [(x, -6.0, 0.3), (x, -6.0, 1.09)], 0.013, 3, False)
    chair(b, -3.0, -4.55, deck, 14)
    b.lathe("Zinc", [(0.16, deck), (0.17, deck + 0.38), (0.10, deck + 0.50), (0.11, deck + 0.62), (0.12, deck + 0.63), (0.0, deck + 0.65)], 1.62, -4.05, 8, caps=False)  # milk can

    b.part("Wing")
    wx0, wx1, wy1 = -4.55, 1.15, 6.10
    wc, wd = (wx0 + wx1) / 2, wx1 - wx0
    G = 0.38
    wing = p.Gable(wy1 - Y1, wd, 3.15, 0.62, eave=0.26, rake=0.28, board=0.17)
    L = wy1 - Y1
    with b.at(wx1, Y1 + L / 2, 0, 90):  # yard side: kitchen door and window
        holes = [p.door(b, -0.95, G, 0.86, 2.02, "half", lit=True), p.window(b, 0.75, 1.32, 0.80, 1.15, ((2, 1), (2, 1)), "half", lit=True)]
        p.screen_door(b, -0.95, G + 0.02, 0.84, 1.98)
        b.sheet("Wall", rect(-L / 2, L / 2, G - 0.05, 3.15), holes, 0, 0.10, low)
        p.corner_boards(b, -L / 2 + 0.2, L / 2, G, wing.soffit)
        b.sheet("Fieldstone", rect(-L / 2, L / 2 - 0.03, -1.5, G), (), 0.03)
        p.jar_lamp(b, -0.28, 2.05)
        b.box("Fieldstone", -1.60, -0.30, -0.95, 0, -0.5, G - 0.06, "+y-z")
        b.box("Fieldstone", -1.60, -0.30, -1.25, -0.95, -0.5, 0.17, "+y-z")
        for s in (-1.56, -0.34):
            b.tube("Ironwork", [(s, -1.18, 0.17), (s, -1.18, 0.98), (s, -0.05, 1.22)], 0.016, 4, False)
        # little tin hood over the door on two knee braces
        for s in (-1.55, -0.35):
            b.tube("Trim", [(s, -0.02, 2.22), (s, -0.66, 2.68)], 0.035, 4, False)
        b.face("Tin", [(-1.72, -0.85, 2.70), (-0.18, -0.85, 2.70), (-0.18, 0, 2.93), (-1.72, 0, 2.93)], out=(0, 0, 1))
        b.face("Trim", [(-1.72, -0.85, 2.62), (-0.18, -0.85, 2.62), (-0.18, 0, 2.85), (-1.72, 0, 2.85)], out=(0, 0, -1))
        b.face("Trim", [(-1.72, -0.85, 2.62), (-0.18, -0.85, 2.62), (-0.18, -0.85, 2.70), (-1.72, -0.85, 2.70)], out=(0, -1, 0))
        for s, x in ((-1, -1.72), (1, -0.18)):
            b.face("Trim", [(x, -0.85, 2.62), (x, -0.85, 2.70), (x, 0, 2.93), (x, 0, 2.85)], out=(s, 0, 0))
        p.wood_pile(b, 0.12, 1.72, -0.50, -0.08, 1.12, b.rng)
        p.downpipe(b, L / 2 - 0.10, -wing.eave - 0.04, wing.edge - 0.05)
    with b.at(wx0, Y1 + L / 2, 0, 270):
        holes = [p.window(b, -1.0, 1.25, 0.80, 1.25, ((2, 1), (2, 1)), "swept"), p.window(b, 0.9, 1.25, 0.80, 1.25, ((2, 1), (2, 1)), "shade30", lit=True)]
        b.sheet("Wall", rect(-L / 2, L / 2, G - 0.05, 3.15), holes, 0, 0.10, low)
        p.corner_boards(b, -L / 2, L / 2 - 0.2, G, wing.soffit)
        b.sheet("Fieldstone", rect(-L / 2 + 0.03, L / 2, -1.5, G), (), 0.03)
    with b.at(wc, wy1, 0, 180):
        holes = [p.window(b, -1.2, 1.25, 0.80, 1.25, ((2, 1), (2, 1)), "curtains", lit=True), p.window(b, 1.3, 1.25, 0.80, 1.25, ((2, 1), (2, 1)), "shade55"), p.window(b, 0, 3.25, 0.60, 0.75, ((2, 1), (2, 1)), "none", casing=0.09)]
        b.sheet("Wall", wing.end_wall(G - 0.05), holes, 0, 0.10, low)
        p.corner_boards(b, -wd / 2, wd / 2, G, wing.soffit)
        b.sheet("Fieldstone", rect(-wd / 2 + 0.03, wd / 2 - 0.03, -1.5, G), (), 0.03)
        p.cylinder_tank(b, -0.35, -0.23, 0.06, 0.18)
        b.box("Fieldstone", -0.62, 0.35, -0.50, -0.02, -0.3, 0.06, "-z")
        b.tube("Ironwork", [(-0.35, -0.23, 1.30), (-0.20, -0.02, 1.42)], 0.010, 3, False)
    with b.at(wc, Y1 + L / 2, 0, 90):
        wing.draw(b, roof="Tin", frieze=0.0, ridge="Tin", ends=(1,))
        n = 7
        xs = [-L / 2 + 0.12 + (L + 0.10) * i / n for i in range(n + 1)]
        for s in (-1, 1):
            yy = s * (wd / 2 + wing.eave + 0.028)
            p.seams(b, "Tin", xs, (yy, wing.z(yy)), (0, wing.top), 0.030, 0.014)
        p.chimney(b, 0.9, 0.0, wing.top - 0.4, 6.1, 0.56, 0.56, roof_at=wing.z, flues=0)
    b.part("Yard")
    with b.at(0, Y1, 0), b.at(0, 0, 0, 180):
        p.bulkhead(b, -4.75, -3.45, 0, 0.95, 1.55, base="Fieldstone")

    b.solid(-X, X, Y0, Y1, -1.5, 8.4)
    b.solid(wx0, wx1, Y1, wy1, -1.5, 4.6)
    b.solid(-X, X, front, Y0, -1.5, deck)
    b.solid(-0.98, 0.98, -6.41, front, -1.5, 0.30)


def village_house(b):
    """Front-gabled house on a village street, about 1900: two over one, shingled gable, porch with a swing."""
    F, X0, X1, Y0, Y1 = 0.62, -4.16, 3.12, -3.95, 3.95
    cx, W, L = (X0 + X1) / 2, X1 - X0, Y1 - Y0
    roof = p.Gable(L, W, 5.72, 0.80, eave=0.30, rake=0.34)
    b.colour("Door", (92, 40, 36))
    b.colour("Roof", (108, 112, 118))
    one = ((1, 1), (1, 1))
    band = 5.62

    def gable(holes, attic):
        lo, hi = -W / 2, W / 2
        b.sheet("Wall", rect(lo, hi, F - 0.05, band), holes, 0, 0.10)
        b.sheet("Shingles", [(lo, band), (hi, band), (hi, roof.plate), (0, roof.ridge), (lo, roof.plate)], attic, 0, 0.10)
        b.box("Trim", lo, hi, -0.05, 0, band - 0.10, band + 0.06, "+y-x+x")
        p.corner_boards(b, lo, hi, F - 0.02, band - 0.10)
        b.box("Trim", lo - 0.03, hi + 0.03, -0.045, 0, F - 0.16, F, "+y-z")

    with b.at(cx, Y0, 0):  # street front
        dx = -2.45
        holes = [p.door(b, dx, F, 0.92, 2.08, "half", casing=0.12, lit=True)]
        for x, st in ((0.35, "swept"), (2.05, "curtains")):
            holes.append(p.window(b, x, F + 0.55, 0.96, 1.62, one, st, lit=x < 1, fine=True))
        for x, st, l in ((-2.3, "shade45", False), (0, "half", False), (2.3, "swept", True)):
            holes.append(p.window(b, x, 3.72, 0.82, 1.42, one, st, lit=l))
        attic = [p.window(b, x, 6.18, 0.60, 1.10, ((2, 2), (1, 1)), "shade30", casing=0.09) for x in (-0.42, 0.42)]
        gable(holes, attic)
        b.sheet("Brick", rect(-W / 2 + 0.04, W / 2 - 0.04, -1.5, F - 0.1), (), 0.04)
        p.jar_lamp(b, dx + 0.86, F + 1.75)
        b.box("Ironwork", dx + 0.74, dx + 0.98, -0.10, 0, F + 1.05, F + 1.28, "+y")
        b.text("Ironwork", "38", dx, F + 2.30, 0.10, -0.034, "Georgia Bold.ttf")
    with b.at(cx, Y1, 0, 180):  # back
        holes = [p.window(b, x, 3.80, 0.78, 1.30, one, st, lit=l) for x, st, l in ((-2.2, "shade60", True), (2.75, "curtains", False))]
        holes += [p.window(b, -2.35, F + 0.8, 0.80, 1.35, one, "half")]
        gable(holes, [p.window(b, 0, 6.18, 0.60, 1.0, one, "none", casing=0.09)])
        b.sheet("Brick", rect(-W / 2 + 0.04, W / 2 - 0.04, -1.5, F - 0.1), (), 0.04)
    for s, turn in ((1, 90), (-1, 270)):  # eaves sides
        with b.at(X1 if s > 0 else X0, 0, 0, turn):
            holes = [p.window(b, -2.6, 3.72, 0.80, 1.42, one, "swept", lit=s < 0), p.window(b, 0.5, 3.95, 0.66, 1.15, one, "shade75", ac=s < 0), p.window(b, 2.7, 3.72, 0.80, 1.42, one, "shade35")]
            if s < 0:
                holes += [p.window(b, x, F + 0.55, 0.88, 1.58, one, st, lit=l) for x, st, l in ((2.55, "curtains", True), (0.6, "swept", False), (-2.5, "half", True))]
                p.meter_and_mast(b, -1.05, 1.6, 5.1)
            else:
                holes += [p.window(b, -2.55, F + 0.55, 0.88, 1.58, one, "curtains", lit=True)]
            b.sheet("Wall", rect(-L / 2, L / 2, F - 0.05, roof.plate), holes, 0, 0.10)
            p.corner_boards(b, -L / 2, L / 2, F - 0.02, roof.soffit - 0.2)
            b.box("Trim", -L / 2 - 0.03, L / 2 + 0.03, -0.045, 0, F - 0.16, F, "+y-z")
            b.sheet("Brick", rect(-L / 2 + 0.04, L / 2 - 0.04, -1.5, F - 0.1), (), 0.04)
            for x in (-3.3, 3.3):  # cellar lights
                p.bar(b, "Trim", x - 0.36, x + 0.36, 0.10, 0.42, 0.030)
                for u in (x - 0.31, x + 0.02):
                    p.bar(b, "Dark", u, u + 0.29, 0.15, 0.37, 0.024)
    with b.at(cx, 0, 0, 90):
        roof.draw(b, returns=0.5, frieze=0.22)
        p.chimney(b, 1.1, 0.0, roof.top - 0.5, 9.50, 0.62, 0.62, roof_at=roof.z)
        p.aerial(b, 1.55, 0.0, roof.top - 0.1, 9.46)
        b.tube("Zinc", [(-1.4, -1.6, roof.z(1.6) - 0.05), (-1.4, -1.6, roof.z(1.6) + 0.32)], 0.045, 5, False)
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(X1 if s > 0 else X0, 0, 0, turn):
            with b.at(0, -roof.eave, 0):
                p.gutter(b, -L / 2 - 0.28, L / 2 + 0.28, 0, roof.edge - 0.03)
            p.downpipe(b, s * (L / 2 - 0.12), -roof.eave - 0.05, roof.edge - 0.07)

    # porch across the front
    front, deck, beam, eave = -5.78, F - 0.03, 2.92, -6.02
    b.box("Deck", X0 + 0.02, X1 - 0.02, front, Y0, deck - 0.035, deck, "+y")
    b.box("Trim", X0 + 0.05, X1 - 0.05, front + 0.04, Y0, deck - 0.22, deck - 0.035, "+y+z-z")
    posts = [X0 + 0.14, -3.02 - 0.14 + 0.12, -1.52, 0.80, X1 - 0.14]
    gap = 1  # the bay with the steps
    dx = cx - 2.45
    posts[1], posts[2] = dx - 0.72 + 0.0, dx + 0.78
    if posts[1] - posts[0] < 0.5:
        posts.pop(1)
        gap = 0
    for i, x in enumerate(posts):
        y = front + 0.14
        p.turned_post(b, x, y, deck, beam)
        for s in (-1, 1):
            if X0 < x + s * 0.4 < X1:
                p.bracket(b, x + s * 0.06, y, beam, 0.30, 0.36, s)
        if i < len(posts) - 1 and i != gap:
            p.rail(b, x + 0.06, posts[i + 1] - 0.06, y, deck)
            with b.at(0, front + 0.05, 0):
                p.lattice(b, x + 0.10, posts[i + 1] - 0.10, 0.0, deck - 0.22, 0.03)
        b.box("Brick", x - 0.13, x + 0.13, front + 0.05, front + 0.31, -1.5, deck - 0.2, "+z-z")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(X1 - 0.05 if s > 0 else X0 + 0.05, 0, 0, turn):
            a, c = sorted((front * s, Y0 * s))
            p.rail(b, a + (0.20 if s > 0 else 0.02), c - (0.02 if s > 0 else 0.20), 0.09, deck)
            p.lattice(b, a + (0.32 if s > 0 else 0.05), c - (0.05 if s > 0 else 0.32), 0.0, deck - 0.22, 0.02)
    b.box("Trim", X0 + 0.05, X1 - 0.05, front + 0.05, front + 0.23, beam, beam + 0.18, "+z-x+x")
    for s, x in ((-1, X0 + 0.05), (1, X1 - 0.05)):
        b.box("Trim", x, x - s * 0.14, front + 0.05, Y0, beam, beam + 0.18, "-y+y+z")
    p.porch_roof(b, X0 - 0.22, X1 + 0.22, eave, Y0, beam + 0.30, 3.52, 0.95)
    with b.at(0, eave, 0):
        p.gutter(b, X0 - 0.20, X1 + 0.20, 0, beam + 0.28, r=0.05)
    a, c = posts[gap] + 0.08, posts[gap + 1] - 0.08
    p.steps(b, a, c, -6.40, front, deck, 2)
    b.tube("Ironwork", [(c - 0.05, -6.34, 0.12), (c - 0.05, -6.34, 0.96), (c - 0.05, front + 0.02, 1.38)], 0.02, 4, False)
    # porch swing on chains
    sx, sy = 1.95, -4.75
    b.box("Timber", sx - 0.62, sx + 0.62, sy - 0.24, sy + 0.24, deck + 0.42, deck + 0.46)
    b.box("Timber", sx - 0.62, sx + 0.62, sy + 0.24, sy + 0.28, deck + 0.50, deck + 1.0)
    for s in (-1, 1):
        for y in (sy - 0.2, sy + 0.26):
            b.tube("Ironwork", [(sx + s * 0.60, y, deck + 0.44), (sx + s * 0.60, sy + 0.05, beam + 0.12)], 0.008, 3, False)
        b.box("Timber", sx + s * 0.62 - 0.03, sx + s * 0.62 + 0.03, sy - 0.24, sy + 0.26, deck + 0.64, deck + 0.68)

    # side entry, one storey, added later
    ax, a0, a1 = 4.18, -0.95, 2.35
    with b.at(ax, 0, 0, 90):
        holes = [p.window(b, 1.45, F + 0.75, 1.05, 1.15, ((3, 2), (3, 2)), "blind", lit=True)]
        holes.append(p.window(b, -0.05, F + 0.75, 1.05, 1.15, ((3, 2), (3, 2)), "blind"))
        b.sheet("Wall", rect(a0, a1, F - 0.05, 2.78), holes, 0, 0.10)
        p.corner_boards(b, a0, a1, F - 0.02, 2.78)
        b.sheet("Brick", rect(a0 + 0.03, a1 - 0.03, -1.5, F), (), 0.03)
    with b.at((X1 + ax) / 2, a0, 0):
        h = (ax - X1) / 2
        d = p.door(b, 0, F, 0.80, 1.98, "half", casing=0.09, head=False, lit=False)
        b.sheet("Wall", [(-h, F - 0.05), (h, F - 0.05), (h, 2.78), (-h, 3.12)], [d], 0)
        b.sheet("Brick", rect(-h, h - 0.03, -1.5, F), (), 0.03)
        p.steps(b, -0.48, 0.48, -0.95, 0, F - 0.03, 3, "Deck", "Trim")
    with b.at((X1 + ax) / 2, a1, 0, 180):
        b.sheet("Wall", [(-h, F - 0.05), (h, F - 0.05), (h, 3.12), (-h, 2.78)], (), 0)
        b.sheet("Brick", rect(-h + 0.03, h, -1.5, F), (), 0.03)
    e = ax + 0.24
    b.face("Roof", [(e, a0 - 0.2, 2.78), (e, a1 + 0.2, 2.78), (X1, a1 + 0.2, 3.24), (X1, a0 - 0.2, 3.24)], out=(0, 0, 1))
    b.face("Trim", [(e, a0 - 0.2, 2.64), (e, a1 + 0.2, 2.64), (e, a1 + 0.2, 2.78), (e, a0 - 0.2, 2.78)], out=(1, 0, 0))
    b.face("Trim", [(e, a0 - 0.2, 2.64), (e, a1 + 0.2, 2.64), (X1, a1 + 0.2, 2.86), (X1, a0 - 0.2, 2.86)], out=(0, 0, -1))
    for s, y in ((-1, a0 - 0.2), (1, a1 + 0.2)):
        b.face("Trim", [(e, y, 2.64), (e, y, 2.78), (X1, y, 3.24), (X1, y, 3.08)], out=(0, s, 0))

    # kitchen ell at the back
    k0, k1, ky = -3.55, 1.55, 6.12
    kw, kc, G = k1 - k0, (k0 + k1) / 2, F - 0.12
    ell = p.Gable(ky - Y1, kw, 2.95, 0.50, eave=0.24, rake=0.26, board=0.16)
    with b.at(kc, ky, 0, 180):
        holes = [p.window(b, -1.5, 1.35, 0.80, 1.15, one, "half", lit=True), p.window(b, 1.5, 1.35, 0.80, 1.15, one, "shade30")]
        b.sheet("Wall", ell.end_wall(G - 0.05), holes, 0, 0.10)
        p.corner_boards(b, -kw / 2, kw / 2, G, ell.soffit)
        b.sheet("Brick", rect(-kw / 2 + 0.03, kw / 2 - 0.03, -1.5, G), (), 0.03)
        b.box("Stonework", -0.35, 0.35, -0.45, -0.02, -0.3, 0.06, "-z")
        p.cylinder_tank(b, 0, -0.24, 0.06, 0.18)
    q = (ky - Y1) / 2
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(k1 if s > 0 else k0, Y1 + q, 0, turn):
            holes = []
            if s > 0:
                holes = [p.door(b, 0.1, G, 0.86, 2.0, "half", lit=True, casing=0.10)]
                p.screen_door(b, 0.1, G + 0.02, 0.84, 1.96)
                p.jar_lamp(b, 0.78, 2.1)
                b.box("Stonework", -0.5, 0.75, -0.9, 0, -0.5, G - 0.05, "+y-z")
                b.box("Stonework", -0.5, 0.75, -1.2, -0.9, -0.5, 0.22, "+y-z")
            b.sheet("Wall", rect(-q, q, G - 0.05, 2.95), holes, 0, 0.10)
            b.sheet("Brick", rect(-q, q - 0.03, -1.5, G) if s > 0 else rect(-q + 0.03, q, -1.5, G), (), 0.03)
    with b.at(kc, Y1 + q, 0, 90):
        ell.draw(b, frieze=0.0, ends=(1,))
        b.tube("Zinc", [(0.2, 1.0, ell.z(1.0)), (0.2, 1.0, 4.75)], 0.08, 7, False)
        b.lathe("Zinc", [(0.15, 4.72), (0.0, 4.86)], 0.2, 1.0, 7, caps=False)
    for x in (2.05, 2.62):
        p.bin_can(b, x, 4.35)
    b.solid(X0, X1, Y0, Y1, -1.5, 7.9)
    b.solid(X1, ax, a0, a1, -1.5, 3.0)
    b.solid(k0, k1, Y1, ky, -1.5, 3.8)
    b.solid(X0, X1, front, Y0, -1.5, deck)


def dormer(b, x, y, z, w, zt, pitch, slope, window, wall="Wall", mat="Roof"):
    """Gabled dormer in the frame of the wall below: its face stands at y, where the roof is at height z and climbs by slope per
    metre. zt is the top of its side walls. window(b) draws the window centred on x = 0 and returns the hole."""
    h = w / 2
    top = zt + h * pitch
    back = lambda at: y + (at - z) / slope
    with b.at(x, y, 0):
        b.sheet(wall, [(-h, z - 0.05), (h, z - 0.05), (h, zt), (0, top), (-h, zt)], [window(b)], 0)
        for s in (-1, 1):
            b.box("Trim", s * h, s * (h - 0.09), -0.02, 0, z - 0.02, zt, "+y-z+z")
            b.face(wall, [(s * h, 0, z - 0.05), (s * h, 0, zt), (s * h, back(zt) - y, zt)], out=(s, 0, 0))
    e, r, t = 0.16, 0.18, 0.09  # eaves, overhang in front, thickness
    for s in (-1, 1):
        lo = zt - e * pitch
        a = [(x + s * (h + e), y - r, lo + t), (x, y - r, top + t), (x, back(top + t), top + t), (x + s * (h + e), back(lo + t), lo + t)]
        b.face(mat, a, out=(0, 0, 1))
        b.face("Trim", [a[0], a[1], (x, y - r, top + t - 0.13), (x + s * (h + e), y - r, lo + t - 0.13)], out=(0, -1, 0))
        b.face("Trim", [(x + s * (h + e), y - r, lo + t - 0.13), a[0], a[3], (a[3][0], a[3][1], lo + t - 0.13)], out=(s, 0, 0))
        b.face("Trim", [(x + s * (h + e), y - r, lo + t - 0.13), (x, y - r, top + t - 0.13), (x, y, top + t - 0.13), (x + s * (h + e), y, lo + t - 0.13)], out=(0, 0, -1))


def cape_house(b):
    """Cape Cod house of about 1940: cedar shingles gone grey, two dormers, shutters, brick steps."""
    F, X, D = 0.48, 4.95, 7.30
    Y0, Y1 = -3.50, 3.80
    cy = (Y0 + Y1) / 2
    roof = p.Gable(2 * X, D, 2.98, 0.94, eave=0.20, rake=0.16, board=0.16)
    b.colour("Shingles", (168, 170, 166))
    b.colour("Door", (120, 34, 32))
    b.colour("Roof", (96, 92, 92))
    b.colour("Block", (190, 188, 180))
    b.same = {"Shutter": "Bits:louvre_black", "Fieldstone": "Block"}
    six = ((3, 2), (3, 2))
    with b.at(0, Y0, 0):
        holes = [p.door(b, 0, F, 0.92, 2.06, "six", casing=0.02, deep=0.08, head=False)]
        for s in (-1, 1):  # surround: pilasters and a flat cap
            b.box("Trim", s * 0.48, s * 0.68, -0.06, 0.02, F, F + 2.16, "+y-z")
            b.box("Trim", s * 0.46, s * 0.70, -0.08, 0, F, F + 0.18, "+y-z")
        b.box("Trim", -0.74, 0.74, -0.10, 0, F + 2.12, F + 2.36, "+y")
        b.box("Trim", -0.82, 0.82, -0.18, 0, F + 2.36, F + 2.42, "+y")
        for x, st, l in ((-3.78, "swept", True), (-1.82, "curtains", True), (1.82, "swept", False), (3.78, "shade30", False)):
            holes.append(p.window(b, x, F + 0.72, 0.84, 1.42, six, st, lit=l, shutters=True, head=None))
        b.sheet("Shingles", rect(-X, X, F - 0.05, 2.98), holes, 0, 0.10)
        p.corner_boards(b, -X, X, F - 0.02, roof.soffit - 0.12, 0.11)
        b.sheet("Block", rect(-X + 0.03, X - 0.03, -1.5, F), (), 0.03)
        for s in (-1, 1):  # coach lamps
            x = s * 0.58
            b.box("Ironwork", x - 0.045, x + 0.045, -0.08, -0.06, F + 1.58, F + 1.82, "+y")
            b.lathe("LampWarm", [(0.032, F + 1.58), (0.062, F + 1.82)], x, -0.16, 5, caps=False)
            b.lathe("Ironwork", [(0.078, F + 1.82), (0.0, F + 1.94)], x, -0.16, 5, caps=False)
        b.light(0.58, -0.35, F + 1.7, 4.0)
        b.text("Ironwork", "9", 0, F + 2.24, 0.13, -0.104, "Georgia Bold.ttf")
        # brick steps with an iron rail
        b.box("Brick", -0.95, 0.95, -0.86, 0, -0.5, F - 0.04, "+y-z")
        b.box("Brick", -0.95, 0.95, -1.17, -0.86, -0.5, 0.22, "+y-z")
        for s in (-0.88, 0.88):
            b.tube("Ironwork", [(s, -1.11, 0.2), (s, -1.11, 1.04), (s, -0.76, 1.32), (s, -0.04, 1.32)], 0.018, 4, False)
            b.tube("Ironwork", [(s, -0.76, F), (s, -0.76, 1.32)], 0.014, 3, False)
        slope = lambda y: roof.plate + roof.thick + y * roof.pitch
        for x, l in ((-2.35, True), (2.35, False)):
            dormer(b, x, 0.62, slope(0.62), 1.42, 4.98, 0.80, roof.pitch, lambda bb, l=l: p.window(bb, 0, 3.94, 0.74, 1.02, six, "curtains", lit=l, casing=0.09, head=None), "Shingles")
    with b.at(0, Y1, 0, 180):
        holes = [p.door(b, -1.0, F, 0.86, 2.02, "half", lit=True, casing=0.10)]
        for x, w, z, h, st, l in ((-3.3, 1.5, F + 1.0, 1.1, "half", True), (1.1, 0.62, F + 1.25, 0.9, "shade70", False), (3.4, 0.84, F + 0.75, 1.4, "curtains", False)):
            holes.append(p.window(b, x, z, w, h, ((2, 1), (2, 1)), st, lit=l, head=None))
        p.screen_door(b, -1.0, F + 0.02, 0.84, 1.98)
        b.sheet("Shingles", rect(-X, X, F - 0.05, 2.98), holes, 0, 0.10)
        p.corner_boards(b, -X, X, F - 0.02, roof.soffit - 0.12, 0.11)
        b.sheet("Block", rect(-X + 0.03, X - 0.03, -1.5, F), (), 0.03)
        p.jar_lamp(b, -0.32, F + 1.72)
        p.steps(b, -1.55, -0.45, -0.60, 0, F - 0.03, 2, "Timber", "Timber")
        p.bulkhead(b, 1.6, 2.7, 0, 0.62, 0.72, base="Block")
        # shed dormer for the bath
        s0, zr = 0.9, slope(0.9)
        with b.at(0.5, s0, 0):
            hs = [p.window(b, u, 4.05, 0.62, 0.86, ((1, 1), (1, 1)), st, lit=l, casing=0.08, head=None) for u, st, l in ((-1.0, "shade80", True), (1.0, "curtains", False))]
            b.sheet("Shingles", rect(-1.9, 1.9, zr - 0.05, 5.14), hs, 0)
            top = 5.14
            k = 0.40  # its own slope
            for s in (-1, 1):
                y9 = (top - zr) / (roof.pitch - k)
                b.face("Shingles", [(s * 1.9, 0, zr - 0.05), (s * 1.9, 0, top), (s * 1.9, y9, top + y9 * k)], out=(s, 0, 0))
                lo, y8 = top + 0.09 - 0.2 * k, (top + 0.09 - zr) / (roof.pitch - k)
                b.face("Trim", [(s * 2.05, -0.2, lo - 0.14), (s * 2.05, -0.2, lo), (s * 2.05, y8, top + 0.09 + y8 * k), (s * 2.05, y8 - 0.25, top - 0.05 + (y8 - 0.25) * k)], out=(s, 0, 0))
                b.face("Trim", [(s * 1.9, -0.2, lo - 0.14), (s * 2.05, -0.2, lo - 0.14), (s * 2.05, y8 - 0.25, top - 0.05 + (y8 - 0.25) * k), (s * 1.9, y8 - 0.25, top - 0.05 + (y8 - 0.25) * k)], out=(0, 0, -1))
            yk = (top + 0.09 - zr) / (roof.pitch - k)
            b.face("Roof", [(-2.05, -0.2, top + 0.09 - 0.2 * k), (2.05, -0.2, top + 0.09 - 0.2 * k), (2.05, yk, top + 0.09 + yk * k), (-2.05, yk, top + 0.09 + yk * k)], out=(0, 0, 1))
            b.box("Trim", -2.05, 2.05, -0.2, 0, top - 0.09, top + 0.01, "+y+z")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, cy, 0, turn):
            holes = [p.window(b, x, F + 0.72, 0.84, 1.42, six if s > 0 else ((2, 1), (2, 1)), st, lit=l, head=None) for x, st, l in ((-2.0, "swept", s > 0), (1.9, "shade40", False))]
            holes.append(p.window(b, 0.0, 3.85, 0.80, 1.20, six, "curtains", lit=s < 0, head=None, ac=s > 0))
            b.sheet("Shingles", roof.end_wall(F - 0.05), holes, 0, 0.10)
            p.corner_boards(b, -D / 2, D / 2, F - 0.02, roof.soffit, 0.11)
            b.sheet("Block", rect(-D / 2 + 0.03, D / 2 - 0.03, -1.5, F), (), 0.03)
            for x in (-1.1, 1.0):
                p.bar(b, "Trim", x - 0.36, x + 0.36, 0.06, 0.36, 0.024)
                p.bar(b, "Dark", x - 0.31, x + 0.31, 0.11, 0.31, 0.018)
            if s < 0:
                p.meter_and_mast(b, 2.9, 1.5, 3.3)
                for u in (-2.9, -2.72):  # oil filler and vent
                    b.tube("Ironwork", [(u, -0.06, 0), (u, -0.06, 0.75)], 0.03, 4)
    with b.at(0, cy, 0):
        roof.draw(b, frieze=0.10)
        p.chimney(b, -0.55, 0.35, roof.top - 0.9, 7.28, 0.78, 0.62, roof_at=roof.z)
        p.aerial(b, 3.0, 0.1, roof.top - 0.1, 7.26)
        for s, turn in ((1, 0), (-1, 180)):
            with b.at(0, 0, 0, turn), b.at(0, -D / 2 - roof.eave, 0):
                p.gutter(b, -X - 0.12, X + 0.12, 0, roof.edge - 0.02, r=0.055)
                p.downpipe(b, X - 0.06, -0.05, roof.edge - 0.05, roof.eave - 0.04)
    b.solid(-X, X, Y0, Y1, -1.5, 5.6)
    b.solid(-0.95, 0.95, Y0 - 1.17, Y0, -1.5, F - 0.04)


def ranch_house(b):
    """Ranch house of about 1962: tan boards over a brick skirt, picture window, carport on steel posts."""
    F, X0, X1, Y0, Y1 = 0.34, -7.18, 3.30, -3.75, 3.70
    CX, plate = 7.18, 2.78
    cx, L, D, cy = (X0 + CX) / 2, CX - X0, Y1 - Y0, (Y0 + Y1) / 2
    roof = p.Gable(L, D, plate, 0.36, eave=0.55, rake=0.35, thick=0.12, board=0.16)
    b.colour("Wall", (206, 184, 146))
    b.colour("Trim", (234, 230, 218))
    b.colour("Roof", (128, 112, 96))
    b.colour("Door", (70, 92, 84))
    b.same = {"Fieldstone": "Stonework", "Shutter": "Bits:louvre_red"}
    skirt = 1.02
    two = ((1, 2), (1, 2))
    b.part("Walls")
    with b.at(0, Y0, 0):
        holes = [p.door(b, -0.75, F, 0.92, 2.05, "four", casing=0.10, head=False, lit=True)]
        for i in range(3):  # three small lights stepping down the door
            p.bar(b, "Dark", -1.00 + i * 0.18, -0.88 + i * 0.18, F + 1.60 - i * 0.17, F + 1.83 - i * 0.17, 0.066)
        x0, x1, z0, z1 = -5.0, -1.95, skirt + 0.02, 2.55  # picture window: a big pane between two that open
        b.box("Trim", x0 - 0.08, x1 + 0.08, -0.07, 0.1, z0 - 0.05, z0, "+y-z")
        b.sheet("Trim", rect(x0 - 0.08, x1 + 0.08, z0, z1 + 0.10), [rect(x0, x1, z0 + 0.005, z1)], -0.025)
        p.lining(b, "Trim", x0, x1, z0, z1, -0.025, 0.20)
        for a, c in ((x0, x0 + 0.68), (x1 - 0.68, x1)):
            p.plain_sash(b, a, c, z0, z1, 0.05, two, "Trim", foot=0.05)
        p.pane(b, x0 + 0.68, x1 - 0.68, z0, z1, 0.05, "Trim", 0.05, 0.03)
        p.room(b, x0, x1, z0, z1, 0.16, lit=True)
        p.dressing(b, x0, x1, z0, z1, "swept", 0.17, True)
        b.lathe("LampWarm", [(0.16, z0 + 0.42), (0.10, z0 + 0.68)], -2.95, 0.12, 7, caps=False)  # table lamp in the window
        b.box("Trim", -2.98, -2.92, 0.10, 0.14, z0, z0 + 0.42, "+y")
        holes.append(rect(x0 - 0.05, x1 + 0.05, z0 - 0.02, z1 + 0.07))
        holes += [p.window(b, x, skirt + 0.25, 1.15, 1.15, two, st, lit=l, head=None, shutters=True, casing=0.08) for x, st, l in ((1.7, "curtains", False),)]
        b.sheet("Wall", rect(X0, X1, F - 0.05, plate), holes + [rect(X0 - 0.0, -1.42, F - 0.05, skirt)], 0, 0.0, [("Wall", F + 0.4)])
        b.box("Brick", X0 - 0.06, -1.42, -0.10, 0, -1.5, skirt, "+y+z-z")  # brick wainscot
        b.face("Brick", [(X0 - 0.06, 0, -1.5), (X0, 0, -1.5), (X0, 0, skirt), (X0 - 0.06, 0, skirt)], out=(0, 1, 0))
        b.box("Stonework", X0 - 0.08, -1.40, -0.13, 0, skirt, skirt + 0.05, "+y-z")
        b.sheet("Stonework", rect(-1.42, X1, -1.5, F), (), 0.03)
        p.corner_boards(b, X0, X1, F, plate - 0.1, 0.09)
        p.jar_lamp(b, -0.05, 2.15)
        b.text("Ironwork", "1147", -0.02, 1.72, 0.10, -0.006, "Arial Bold.ttf")
        # planter, stoop and its iron post
        b.box("Brick", -5.2, -1.75, -0.72, -0.10, -0.4, 0.42, "+y-z+z")
        for q in ((-5.2, -1.75, -0.72, -0.62), (-5.2, -5.1, -0.62, -0.10), (-1.85, -1.75, -0.62, -0.10)):
            b.box("Stone", *q, 0.42, 0.47, "-z")
        b.face("Stone", [(-5.2, -0.62, 0.3), (-1.75, -0.62, 0.3), (-1.75, -0.62, 0.43), (-5.2, -0.62, 0.43)], out=(0, 1, 0))
        b.face("Bark", [(-5.1, -0.62, 0.38), (-1.85, -0.62, 0.38), (-1.85, -0.1, 0.38), (-5.1, -0.1, 0.38)], out=(0, 0, 1))
        b.box("Stonework", -1.55, 0.25, -0.88, 0, -0.5, F - 0.03, "+y-z")
        for u in (0.10, 0.24):
            b.box("Ironwork", u - 0.012, u + 0.012, -0.52, -0.50, F, 2.62, "+z-z")
        for i in range(7):
            z = F + 0.15 + i * 0.32
            b.tube("Ironwork", [(0.11, -0.51, z), (0.23, -0.51, z + 0.30)] if i % 2 else [(0.23, -0.51, z), (0.11, -0.51, z + 0.30)], 0.008, 3, False)
    with b.at(0, Y1, 0, 180):
        holes = [p.window(b, x, 1.30, w, 1.10, two, st, lit=l, head=None, casing=0.08) for x, w, st, l in ((-1.9, 0.9, "half", True), (4.0, 1.15, "shade50", False), (6.1, 1.15, "curtains", False))]
        holes.append(p.window(b, 2.6, 1.75, 0.62, 0.65, ((1, 1), (1, 1)), "shade80", lit=True, head=None, casing=0.08))
        a, c = -0.3, 1.6  # sliding door to the deck
        b.sheet("Trim", rect(a, c, F, 2.42), [rect(a + 0.06, (a + c) / 2 - 0.03, F + 0.08, 2.36), rect((a + c) / 2 + 0.03, c - 0.06, F + 0.08, 2.36)], 0.0)
        p.bar(b, "WindowGlass", a, c, F, 2.42, 0.02)
        p.lining(b, "Trim", a, c, F, 2.42, 0, 0.16)
        p.room(b, a, c, F, 2.42, 0.12, lit=True)
        p.dressing(b, a, c, F, 2.42, "curtains", 0.13, True)
        holes.append(rect(a, c, F, 2.42))
        b.sheet("Wall", rect(-X1, -X0, F - 0.05, plate), holes, 0, 0.10)
        b.sheet("Stonework", rect(-X1, -X0, -1.5, F), (), 0.03)
        p.corner_boards(b, -X1, -X0, F, plate - 0.1, 0.09)
        b.box("Deck", -1.0, 2.9, -0.66, 0, F - 0.08, F - 0.03, "+y-z")
        b.box("Timber", -1.0, 2.9, -0.66, 0, -0.1, F - 0.08, "+y-z+z")
        p.jar_lamp(b, 1.95, 2.05)
    with b.at(X0, cy, 0, 270):
        holes = [p.window(b, x, 1.30, 1.15, 1.15, two, st, lit=l, head=None, casing=0.08, ac=k) for x, st, l, k in ((-1.8, "curtains", True, False), (1.7, "shade30", False, True))]
        b.sheet("Wall", roof.end_wall(F - 0.05), holes, 0, 0.10)
        b.sheet("Stonework", rect(-D / 2 + 0.02, D / 2 - 0.02, -1.5, F), (), 0.03)
        p.corner_boards(b, -D / 2, D / 2, F, roof.soffit, 0.09)
        p.bar(b, "Trim", -0.22, 0.22, 3.02, 3.42, -0.01)
        p.bar(b, "Grille", -0.17, 0.17, 3.06, 3.38, -0.015)
        p.meter_and_mast(b, 3.0, 1.5, 2.9)
    b.part("Carport")
    with b.at(X1, cy, 0, 90):  # house wall inside the carport, with the kitchen door
        holes = [p.door(b, 0.6, F, 0.86, 2.0, "half", lit=True, casing=0.08, head=False), p.window(b, -1.7, 1.35, 0.85, 1.0, two, "half", lit=True, head=None, casing=0.08)]
        b.sheet("Wall", rect(-D / 2, D / 2, F - 0.05, plate), holes, 0)
        b.sheet("Stonework", rect(-D / 2, D / 2, -1.5, F), (), 0.03)
        p.steps(b, 0.05, 1.15, -0.62, 0, F - 0.03, 1, "Stonework", "Stonework")
        p.jar_lamp(b, 1.32, 2.12)
        b.box("White", 2.05, 3.0, -0.72, -0.04, 0.10, 0.98, "+y-z")  # chest freezer
        b.box("Zinc", 2.03, 3.02, -0.74, -0.03, 0.98, 1.06, "+y")
    b.face("Stonework", [(X1, Y0 - 0.4, 0.05), (CX + 0.15, Y0 - 0.4, 0.05), (CX + 0.15, Y1, 0.05), (X1, Y1, 0.05)], out=(0, 0, 1))
    b.box("Stonework", X1, CX + 0.15, Y0 - 0.4, Y1, -0.5, 0.05, "+z-z-x")
    for y in (Y0 + 0.10, cy, Y1 - 2.3):
        b.box("Trim", CX - 0.16, CX - 0.06, y - 0.05, y + 0.05, 0.05, plate - 0.02, "+z-z")
    b.box("Trim", CX - 0.2, CX, Y0, Y1, plate - 0.18, plate + 0.02, "+z")
    b.box("Trim", X1, CX, Y0, Y0 + 0.14, plate - 0.18, plate + 0.02, "+z-x")
    b.face("Trim", [(X1, Y0, plate + 0.0), (CX, Y0, plate + 0.0), (CX, Y1, plate + 0.0), (X1, Y1, plate + 0.0)], out=(0, 0, -1))
    # store at the back of the carport
    s0 = Y1 - 1.9
    with b.at(0, s0, 0):
        d = p.door(b, 5.9, 0.08, 0.86, 1.98, "plank", "Trim", casing=0.07, head=False)
        b.sheet("Wall", rect(X1, CX, -0.2, plate), [d], 0)
        b.tube("Ironwork", [(4.4, -0.10, 0.9), (4.4, -0.10, 1.9)], 0.02, 3, False)  # rake and hose on the wall
        b.box("Ironwork", 4.2, 4.6, -0.12, -0.06, 1.88, 1.93, "")
    with b.at(CX, cy, 0, 90):
        b.sheet("Wall", rect(s0 - cy, D / 2, -1.5, plate), (), 0)
        b.sheet("Wall", [(-D / 2, plate), (D / 2, plate), (0, roof.ridge)], (), 0)
    with b.at(0, Y1, 0, 180):
        b.sheet("Wall", rect(-CX, -X1, -1.5, plate), (), 0)
    tx, ty = 5.6, 0.2  # ride-on mower under a tarp's worth of dust
    b.box("Accent", tx - 0.28, tx + 0.28, ty - 0.75, ty - 0.05, 0.42, 0.78, "-z")
    b.box("Accent", tx - 0.42, tx + 0.42, ty + 0.05, ty + 0.75, 0.40, 0.58, "-z")
    b.box("Ironwork", tx - 0.22, tx + 0.22, ty + 0.18, ty + 0.60, 0.62, 0.72, "-z")
    b.box("Ironwork", tx - 0.22, tx + 0.22, ty + 0.55, ty + 0.62, 0.72, 1.05, "-z")
    b.box("Accent", tx - 0.55, tx + 0.55, ty - 0.35, ty + 0.35, 0.18, 0.32, "-z")
    b.tube("Ironwork", [(tx, ty - 0.10, 0.75), (tx, ty + 0.06, 1.02)], 0.02, 4, False)
    for s in (-1, 1):
        for y, r in ((ty - 0.55, 0.17), (ty + 0.42, 0.26)):
            with b.at(tx + s * 0.36, y, 0.05 + r, 90 * s, 90):
                b.lathe("Ironwork", [(r, 0.0), (r, 0.16), (r * 0.5, 0.17), (0.0, 0.14)], sides=9, caps=False)
    b.part("Roof")
    with b.at(cx, cy, 0):
        roof.draw(b, frieze=0.0)
        k = X0 + 4.4 - cx
        p.chimney(b, k, 0.7, roof.z(0.7) - 0.4, 5.02, 1.05, 0.55, roof_at=roof.z, flues=2)
        # satellite dish on its mast behind the ridge
        dx = 3.6 - cx + 0.4
        b.tube("Zinc", [(dx, 0.5, roof.z(0.5) - 0.05), (dx, 0.5, roof.z(0.5) + 0.55)], 0.025, 4, False)
        with b.at(dx, 0.40, roof.z(0.5) + 0.62, 24, 62):
            b.lathe("Stone", [(0.0, 0.0), (0.16, 0.02), (0.30, 0.08)], sides=11, caps=False)
            b.tube("Zinc", [(0, 0.26, 0.06), (0, 0.10, 0.36)], 0.012, 3, False)
        for s, turn in ((1, 0), (-1, 180)):
            with b.at(0, 0, 0, turn), b.at(0, -D / 2 - roof.eave, 0):
                p.gutter(b, -L / 2 - 0.30, L / 2 + 0.30, 0, roof.edge - 0.02, r=0.055)
        with b.at(0, -D / 2, 0):
            p.downpipe(b, -L / 2 + 0.06, -roof.eave - 0.05, roof.edge - 0.05, -0.12)
    b.solid(X0, X1, Y0, Y1, -1.5, 3.8)
    b.solid(X1, CX, s0, Y1, -1.5, plate)
    b.solid(X1, CX, Y0, Y1, plate - 0.15, plate + 0.3)
    b.solid(CX - 0.18, CX - 0.04, Y0, s0, 0, 1.0)


def camp(b):
    """Summer camp by a lake: brown boards, a screened porch, green roof, stovepipe, canoe on trestles."""
    F, X, Y0, Y1 = 0.58, 3.10, -2.15, 4.35
    cy, L = (Y0 + Y1) / 2, Y1 - Y0
    front = -4.42
    b.colour("Planks", (106, 88, 72))
    b.colour("Timber", (96, 82, 66))
    b.colour("Trim", (74, 98, 72))
    b.colour("Door", (74, 98, 72))
    b.colour("Roof", (86, 98, 84))
    roof = p.Gable(L, 2 * X, 2.95, 0.56, eave=0.42, rake=0.40, thick=0.10, board=0.13)
    one = ((2, 1), (2, 1))
    with b.at(0, front, 0):  # screened porch: posts, rails and screen
        out = [(-X, F - 0.05), (X, F - 0.05), (X, 2.95), (0, 2.95 + X * 0.56), (-X, 2.95)]
        bays = [rect(a + 0.05, c - 0.05, F + 0.95, 2.62) for a, c in ((-X + 0.06, -1.72), (-1.72, -0.52), (0.52, 1.72), (1.72, X - 0.06))]
        door = rect(-0.44, 0.44, F, 2.62)
        b.sheet("Planks", out, bays + [door], 0, 0.0, [("Planks", F + 0.45)])
        b.sheet("Planks", out, bays + [door], 0.06, out=1)
        for (a, d), _, (c, e), _ in bays:
            p.lining(b, "Trim", a, c, d, e, 0, 0.06)
            p.bar(b, "WindowGlass", a, c, d, e, 0.04)
            p.bar(b, "Trim", (a + c) / 2 - 0.02, (a + c) / 2 + 0.02, d, e, 0.03)
            b.box("Trim", a - 0.03, c + 0.03, -0.04, 0, d - 0.06, d, "+y-z")
        p.screen_door(b, 0, F, 0.88, 2.04, 0.0, "Trim")
        p.bar(b, "WindowGlass", -0.44, 0.44, F + 2.04, 2.62, 0.03)
        b.box("Trim", -0.44, 0.44, -0.01, 0.03, F + 2.02, F + 2.08, "+y")
        # the camp's name on a slab over the door, antlers above
        b.box("Timber", -0.95, 0.95, -0.05, 0, 2.74, 3.06, "+y")
        b.text("Letters", "CAMP TAMARACK", 0, 2.90, 0.13, -0.054, "Rockwell.ttc")
        for s in (-1, 1):
            b.tube("Letters", [(0, -0.05, 3.42), (s * 0.16, -0.12, 3.52), (s * 0.30, -0.16, 3.72)], 0.014, 3, False)
            b.tube("Letters", [(s * 0.18, -0.13, 3.54), (s * 0.18, -0.20, 3.74)], 0.012, 3, False)
        b.box("Timber", -0.07, 0.07, -0.03, 0, 3.30, 3.48, "+y")
    p.steps(b, -0.62, 0.62, front - 0.34, front, F, 2, "Timber", "Timber")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, 0, 0, turn):
            lo, hi = (front, Y0) if s > 0 else (-Y0, -front)
            h = rect(lo + 0.12, hi - 0.10, F + 0.95, 2.62)
            b.sheet("Planks", rect(lo, hi, F - 0.05, 2.95), [h], 0, 0.0, [("Planks", F + 0.45)])
            b.sheet("Planks", rect(lo, hi, F, 2.95), [h], 0.06, out=1)
            (a, d), _, (c, e), _ = h
            p.lining(b, "Trim", a, c, d, e, 0, 0.06)
            p.bar(b, "WindowGlass", a, c, d, e, 0.04)
            for k in (1, 2):
                u = a + (c - a) * k / 3
                p.bar(b, "Trim", u - 0.03, u + 0.03, d, e, 0.03)
            lo, hi = (Y0, Y1) if s > 0 else (-Y1, -Y0)
            holes = [p.window(b, u, F + 0.85, 0.85, 1.15, one, st, lit=l, head=None, casing=0.09) for u, st, l in ((lo + 1.4, "curtains", s > 0), (lo + 4.6, "half", s < 0))]
            b.sheet("Planks", rect(lo, hi, F - 0.05, 2.95), holes, 0, 0.10)
            for k in range(4):  # piers, with lattice boards between
                u = (front if s > 0 else -Y1) + (Y1 - front) * k / 3
                b.box("Fieldstone", max(u - 0.2, (front if s > 0 else -Y1)), min(u + 0.2, (Y1 if s > 0 else -front)), 0.0, 0.4, -1.5, F - 0.18, "+z-z")
            b.box("Timber", (front if s > 0 else -Y1), (Y1 if s > 0 else -front), -0.02, 0.1, F - 0.20, F - 0.02, "+y+z")
            b.face("Dark", [((front if s > 0 else -Y1), 0.5, -0.6), ((Y1 if s > 0 else -front), 0.5, -0.6), ((Y1 if s > 0 else -front), 0.5, F), ((front if s > 0 else -Y1), 0.5, F)], out=(0, -1, 0))
    with b.at(0, front, 0):
        b.box("Timber", -X, X, -0.02, 0.1, F - 0.20, F - 0.02, "+y+z")
        for x in (-X + 0.2, X - 0.2):
            b.box("Fieldstone", x - 0.2, x + 0.2, 0, 0.4, -1.5, F - 0.18, "+z-z")
        b.face("Dark", [(-X, 0.5, -0.6), (X, 0.5, -0.6), (X, 0.5, F), (-X, 0.5, F)], out=(0, -1, 0))
    b.part("PorchInside")
    b.face("Deck", [(-X, front, F), (X, front, F), (X, Y0, F), (-X, Y0, F)], out=(0, 0, 1))
    with b.at(0, Y0, 0):  # the camp's own front wall
        holes = [p.door(b, -0.9, F, 0.86, 2.0, "half", lit=True, casing=0.09, head=False), p.window(b, 1.35, F + 0.8, 1.2, 1.2, ((3, 1), (3, 1)), "curtains", lit=True, head=None, casing=0.09)]
        b.sheet("Planks", rect(-X, X, F, 2.95), holes, 0)
        b.face("Planks", [(-X, 0, 2.95), (X, 0, 2.95), (0, 0, 2.95 + X * 0.56)], out=(0, -1, 0))
        p.jar_lamp(b, -0.2, 2.3)
    chair(b, 1.8, -3.35, F, -18)
    b.box("Timber", -2.6, -1.4, -3.0, -2.45, F + 0.40, F + 0.45, "-z")
    b.box("Timber", -2.6, -1.4, -2.45, -2.40, F + 0.45, F + 0.9, "-z")
    with b.at(0, Y1, 0, 180):
        holes = [p.window(b, x, F + 0.95, 0.8, 1.05, one, st, lit=l, head=None, casing=0.09) for x, st, l in ((-1.5, "shade50", False), (1.5, "curtains", True))]
        b.sheet("Planks", roof.end_wall(F - 0.05), holes, 0, 0.10)
        b.sheet("Fieldstone", rect(-X + 0.03, X - 0.03, -1.5, F), (), 0.03)
        p.meter_and_mast(b, 2.6, 1.6, 2.8)
        p.cylinder_tank(b, 0.1, -0.24, 0.0, 0.17, 1.1, "Zinc")
    with b.at(0, (front + Y1) / 2, 0, 90):
        whole = p.Gable(Y1 - front, 2 * X, 2.95, 0.56, eave=0.42, rake=0.36, thick=0.10, board=0.13)
        whole.draw(b, frieze=0.0)
    b.tube("Zinc", [(1.2, 1.6, whole.z(1.2) - 0.1), (1.2, 1.6, 5.34)], 0.085, 8, False)
    b.lathe("Zinc", [(0.085, 5.30), (0.16, 5.46), (0.0, 5.60)], 1.2, 1.6, 8, caps=False)
    b.lathe("Zinc", [(0.20, whole.z(1.2) - 0.02), (0.09, whole.z(1.2) + 0.12)], 1.2, 1.6, 8, caps=False)
    # canoe upside down on trestles beside the wall, and the wood pile
    cxx = X + 0.54
    for y in (0.3, 2.9):
        b.box("Timber", cxx - 0.40, cxx + 0.36, y - 0.04, y + 0.04, 0.62, 0.70, "")
        for s in (-1, 1):
            b.tube("Timber", [(cxx + s * 0.34, y, 0), (cxx + s * 0.10, y, 0.66)], 0.03, 4, False)
    n = 8
    ring = lambda t: (0.36 * math.sin(math.pi * t) ** 0.55, 0.30 * (1 + 0.35 * (2 * t - 1) ** 4))
    for i in range(n):
        ta, tc = i / n, (i + 1) / n
        ya, yc = -0.65 + 4.5 * ta, -0.65 + 4.5 * tc
        (wa, ha), (wc, hc) = ring(ta), ring(tc)
        pa = [(cxx - wa, ya, 0.70), (cxx - wa * 0.8, ya, 0.70 + ha * 0.7), (cxx, ya, 0.70 + ha), (cxx + wa * 0.8, ya, 0.70 + ha * 0.7), (cxx + wa, ya, 0.70)]
        pc = [(cxx - wc, yc, 0.70), (cxx - wc * 0.8, yc, 0.70 + hc * 0.7), (cxx, yc, 0.70 + hc), (cxx + wc * 0.8, yc, 0.70 + hc * 0.7), (cxx + wc, yc, 0.70)]
        for j in range(4):
            b.face("Accent", [pa[j], pa[j + 1], pc[j + 1], pc[j]], out=(j - 1.5, 0, 0.6), smooth=True)
    with b.at(-X, 1.0, 0, 270):
        p.wood_pile(b, -1.9, 0.2, -0.50, -0.06, 1.05, b.rng)
    b.solid(-X, X, front, Y1, -1.5, 3.9)
    b.solid(X, X + 0.9, -0.6, 3.8, 0, 1.0)
