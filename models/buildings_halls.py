"""Church, fire hall and the other public buildings."""
import math

import buildings_parts as p
from buildings_kit import rect


def arched(x, z, w, h, n=6):
    """Outline of an opening with a round head; h is up to the spring of the arch."""
    r = w / 2
    return [(x - r, z), (x + r, z)] + [(x + r * math.cos(math.pi * i / n), z + h + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def moulding(b, half, z, steps, mat="Trim"):
    """Square cornice round a tower of half width `half`: steps = [(out, height), ...] from the bottom up."""
    for out, high in steps:
        h = half + out
        b.box(mat, -h, h, -h, h, z, z + high)
        z += high
    return z


def church(b):
    """White meeting house of 1838: pedimented front with corner pilasters, square tower, louvred belfry, shingled spire."""
    F, X, Y0, Y1, plate = 0.85, 5.35, -8.85, 10.45, 7.05
    L, cy = Y1 - Y0, (Y0 + Y1) / 2
    roof = p.Gable(L, 2 * X, plate, 0.88, eave=0.42, rake=0.34, thick=0.16, board=0.24)
    b.colour("Door", (52, 58, 60))
    b.colour("Roof", (104, 106, 112))
    b.same = {"Deck": "Stonework"}
    tall = ((4, 3), (4, 3))

    b.part("Front")
    with b.at(0, Y0, 0):
        band = plate - 0.62  # entablature right across, making the gable a pediment
        holes = []
        dz, dw, dh = F, 1.75, 2.75
        # double door in a heavy surround
        for s in (-1, 1):
            b.panels("Door", *sorted((s * 0.005, s * dw / 2)), dz, dz + dh, 0.10, [(min(s * 0.13, s * (dw / 2 - 0.12)), max(s * 0.13, s * (dw / 2 - 0.12)), dz + a, dz + c) for a, c in ((0.25, 1.05), (1.20, 1.95), (2.08, 2.58))], 0.03, 0.03)
            b.box("Trim", s * dw / 2, s * (dw / 2 + 0.34), -0.12, 0.12, dz, dz + dh, "+y-z")
            b.box("Trim", s * (dw / 2 - 0.0), s * (dw / 2 + 0.38), -0.16, 0, dz, dz + 0.26, "+y-z")
            b.box("Trim", s * (dw / 2 - 0.03), s * (dw / 2 + 0.39), -0.17, 0, dz + dh - 0.14, dz + dh, "+y")
            p.knob(b, s * 0.10, 0.10, dz + 1.05)
        b.face("Dark", [(-dw / 2, 0.115, dz - 0.05), (dw / 2, 0.115, dz - 0.05), (dw / 2, 0.115, dz + dh), (-dw / 2, 0.115, dz + dh)], out=(0, -1, 0))  # seen in the gap between the leaves
        t = dz + dh
        b.box("Trim", -dw / 2 - 0.36, dw / 2 + 0.36, -0.14, 0.12, t, t + 0.42, "+y+z")
        b.box("Trim", -dw / 2 - 0.50, dw / 2 + 0.50, -0.30, 0, t + 0.42, t + 0.54, "+y")
        holes.append(rect(-dw / 2 - 0.3, dw / 2 + 0.3, dz, t + 0.45))
        holes.append(p.window(b, 0, t + 0.95, 1.25, 1.55, ((4, 2), (4, 2)), "stained", lit=True, casing=0.14))
        for s in (-1, 1):
            holes.append(p.window(b, s * 3.05, F + 0.95, 1.10, 3.75, tall, "stained", lit=s < 0, casing=0.14))
        b.sheet("Wall", rect(-X, X, F - 0.05, band), holes, 0, 0.10)
        for u, w in ((-X, 0.62), (X - 0.62, 0.62), (-1.95, 0.0), (1.95, 0.0)):  # corner pilasters
            if w:
                b.box("Trim", u, u + w, -0.10, 0, F - 0.05, band, "+y-z+z")
                b.box("Trim", u - 0.05, u + w + 0.05, -0.15, 0, F - 0.05, F + 0.25, "+y-z")
                b.box("Trim", u - 0.05, u + w + 0.05, -0.16, 0, band - 0.18, band, "+y+z")
        b.box("Trim", -X - 0.02, X + 0.02, -0.08, 0, band, plate - 0.16, "+y+z-x+x")
        b.box("Trim", -X - 0.40, X + 0.40, -0.36, 0, plate - 0.18, plate + 0.03, "+y")
        b.sheet("Wall", [(-X, plate + 0.03), (X, plate + 0.03), (0, roof.ridge)], (), -0.01, 0.35)
        fan = arched(0, plate + 1.05, 1.5, 0.0, 8)[2:]
        b.face("Bits:louvre_white", [(x, -0.03, z) for x, z in fan], out=(0, -1, 0))
        for a, c in zip(fan, fan[1:]):
            q = lambda pt, k: (pt[0] * k, -0.06, plate + 1.05 + (pt[1] - plate - 1.05) * k)
            b.face("Trim", [q(a, 1), q(c, 1), q(c, 1.16), q(a, 1.16)], out=(0, -1, 0))
        b.box("Trim", -0.9, 0.9, -0.09, 0, plate + 0.97, plate + 1.05, "+y")
        b.sheet("Fieldstone", rect(-X + 0.05, X - 0.05, -1.5, F), (), 0.05)
        b.text("Ironwork", "1838", 0, t + 0.21, 0.19, -0.145, "Georgia Bold.ttf")
        p.jar_lamp(b, -1.62, F + 2.3)
        p.jar_lamp(b, 1.62, F + 2.3)
        # broad stone steps with iron rails
        for i in range(4):
            b.box("Stonework", -1.75 - i * 0.02, 1.75 + i * 0.02, -0.80 - 0.33 * (i + 1), -0.80 - 0.33 * i if i else 0, -0.5, F - 0.04 - 0.19 * i, "+y-z")
        for s in (-1.6, 1.6):
            b.tube("Ironwork", [(s, -2.05, 0.1), (s, -2.05, 1.05), (s, -1.05, F + 0.90), (s, -0.1, F + 0.90)], 0.022, 4, False)
            for u in (-1.1, -0.45):
                b.tube("Ironwork", [(s, u, F - 0.05), (s, u, F + 0.90)], 0.015, 3, False)
    b.part("Sides")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, cy, 0, turn):
            holes = [p.window(b, -L / 2 + 2.45 + i * 3.42, F + 0.95, 1.10, 3.75, tall, "stained", lit=(i % 2 == 0), casing=0.14) for i in range(5)]
            b.sheet("Wall", rect(-L / 2, L / 2, F - 0.05, plate), holes, 0, 0.10)
            p.corner_boards(b, -L / 2, L / 2, F - 0.02, roof.soffit - 0.3, 0.34)
            b.box("Trim", -L / 2 - 0.04, L / 2 + 0.04, -0.06, 0, F - 0.22, F, "+y-z")
            b.sheet("Fieldstone", rect(-L / 2 + 0.05, L / 2 - 0.05, -1.5, F), (), 0.05)
            if s < 0:
                p.meter_and_mast(b, -L / 2 + 0.75, 1.7, 5.6)
    with b.at(0, Y1, 0, 180):
        holes = [p.window(b, x, F + 0.95, 1.10, 3.75, tall, "blind", casing=0.14, lit=x > 0) for x in (-2.7, 2.7)]
        holes.append(p.door(b, 0, F - 0.1, 0.95, 2.1, "four", casing=0.12))
        b.sheet("Wall", roof.end_wall(F - 0.05), holes, 0, 0.10)
        p.corner_boards(b, -X, X, F - 0.02, roof.soffit, 0.34)
        b.box("Trim", -X - 0.04, X + 0.04, -0.06, 0, F - 0.22, F, "+y-z")
        b.sheet("Fieldstone", rect(-X + 0.05, X - 0.05, -1.5, F), (), 0.05)
        b.box("Stonework", -0.75, 0.75, -0.42, 0, -0.5, F - 0.14, "+y-z")
        p.jar_lamp(b, 0.85, F + 1.9)
    with b.at(0, cy, 0, 90):
        roof.draw(b, returns=0.8, frieze=0.36)
        p.chimney(b, L / 2 - 1.6, 1.3, roof.z(1.6) - 0.3, 12.9, 0.62, 0.62, roof_at=roof.z)

    b.part("Tower")
    ty, h1 = Y0 + 2.05, 1.72  # middle, half width
    foot = lambda y: roof.z(y)
    z1 = 15.05
    with b.at(0, ty, 0):
        for turn in (0, 90, 180, 270):
            with b.at(0, 0, 0, turn), b.at(0, -h1, 0):
                if turn in (0, 180):  # above the slopes of the roof
                    out = [(-h1, foot(h1) - 0.1), (0, roof.top - 0.1), (h1, foot(h1) - 0.1), (h1, z1), (-h1, z1)]
                else:
                    out = rect(-h1, h1, foot(h1) - 0.1, z1)
                holes = [p.window(b, 0, 12.75, 0.80, 1.30, ((3, 2), (3, 2)), "none", casing=0.11)] if turn != 180 else []
                b.sheet("Wall", out, holes, 0, 0.35)
                p.corner_boards(b, -h1, h1, foot(h1) - 0.1, z1, 0.26, 0.04)
        z = moulding(b, h1, z1, ((0.08, 0.16), (0.30, 0.10), (0.36, 0.08)))
        # corner posts with balls, and a low balustrade
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * (h1 - 0.02), sy * (h1 - 0.02)
                b.box("Trim", x - 0.14, x + 0.14, y - 0.14, y + 0.14, z, z + 0.78, "-z")
                b.lathe("Trim", [(0.06, z + 0.78), (0.15, z + 0.92), (0.10, z + 1.04), (0.0, z + 1.30)], x, y, 7, caps=False)
        for turn in (0, 90, 180, 270):
            with b.at(0, 0, 0, turn):
                p.rail(b, -h1 + 0.12, h1 - 0.12, -h1 + 0.02, z - 0.06, 0.70, 0.24)
        # belfry: arched louvres between pilasters
        h2, z2, z3 = 1.36, z, z + 3.55
        b.face("Tar", [(-h1 - 0.3, -h1 - 0.3, z + 0.004), (h1 + 0.3, -h1 - 0.3, z + 0.004), (h1 + 0.3, h1 + 0.3, z + 0.004), (-h1 - 0.3, h1 + 0.3, z + 0.004)], out=(0, 0, 1))
        for turn in (0, 90, 180, 270):
            with b.at(0, 0, 0, turn), b.at(0, -h2, 0):
                hole = arched(0, z2 + 0.75, 1.25, 1.45, 8)
                b.sheet("Trim", rect(-h2, h2, z2, z3), [hole], 0)
                for (xa, za), (xb, zb) in zip(hole, hole[1:] + hole[:1]):
                    b.face("Trim", [(xa, 0, za), (xb, 0, zb), (xb, 0.12, zb), (xa, 0.12, za)])
                lo, hi = z2 + 0.75, z2 + 0.75 + 1.45
                b.face("Bits:louvre_white", [(-0.625, 0.12, lo), (0.625, 0.12, lo), (0.625, 0.12, lo + 1.05), (-0.625, 0.12, lo + 1.05)], out=(0, -1, 0))
                b.face("Bits:louvre_white", [(x, 0.12, v) for x, v in [(-0.625, lo + 1.05), (0.625, lo + 1.05)] + hole[2:]], out=(0, -1, 0))
                for u in (-h2, h2 - 0.30):
                    b.box("Trim", u, u + 0.30, -0.06, 0, z2, z3, "+y-z+z")
                b.box("Trim", -0.70, 0.70, -0.08, 0, z2 + 0.65, z2 + 0.75, "+y")
        z = moulding(b, h2, z3, ((0.07, 0.18), (0.24, 0.10), (0.30, 0.08)))
        # eight-sided spire on a flared skirt
        prof = [(1.62, z), (1.22, z + 0.34), (1.08, z + 0.95), (0.0, 28.05)]
        for (ra, za), (rb, zb) in zip(prof, prof[1:]):
            for i in range(8):
                a, c = math.pi / 4 * (i + 0.5), math.pi / 4 * (i + 1.5)
                q = [(ra * math.cos(a), ra * math.sin(a), za), (ra * math.cos(c), ra * math.sin(c), za), (rb * math.cos(c), rb * math.sin(c), zb), (rb * math.cos(a), rb * math.sin(a), zb)]
                b.face("Roof", q, out=(math.cos((a + c) / 2), math.sin((a + c) / 2), 0.3))
        # gilt ball and arrow vane
        b.colour("Letters", (196, 158, 74))
        b.lathe("Letters", [(0.05, 27.75), (0.07, 28.0), (0.17, 28.16), (0.17, 28.28), (0.0, 28.42)], 0, 0, 8, caps=False)
        b.tube("Letters", [(0, 0, 28.3), (0, 0, 29.12)], 0.022, 4, False)
        b.box("Letters", -0.55, 0.50, -0.012, 0.012, 28.78, 28.82)
        b.face("Letters", [(0.45, 0, 28.68), (0.72, 0, 28.80), (0.45, 0, 28.92)], out=(0, -1, 0))
        b.face("Letters", [(-0.80, 0, 28.66), (-0.45, 0, 28.80), (-0.80, 0, 28.94), (-0.66, 0, 28.80)], out=(0, -1, 0))
    # notice board on the grass
    b.part("Board")
    with b.at(-4.15, -10.5, 0, -8):
        x, z, w, h = p.place(b, "services", -0.65, 0.95, -0.06)
        b.box("Trim", x - 0.08, x + w + 0.08, -0.05, 0.05, z - 0.08, z + h + 0.34, "")
        b.text("Door", "FIRST CHURCH", 0, z + h + 0.17, 0.12, -0.054, "Georgia Bold.ttf")
        for u in (x - 0.02, x + w + 0.02):
            b.box("Trim", u - 0.06, u + 0.06, -0.06, 0.06, -0.4, z + h + 0.42, "-z")
    b.solid(-X, X, Y0, Y1, -1.5, 8.2)
    b.solid(-1.75, 1.75, Y0 - 1.2, Y0, -1.5, F - 0.1)
    b.solid(-h1, h1, ty - h1, ty + h1, 8.2, 20.0)


def fire_engine(b, x, y, z):
    """Nose of a 1970s pumper, looking out of its bay: y is the front of the bumper, the rest runs back into the dark."""
    r, w = "Accent", 1.15
    b.box(r, x - w, x + w, y + 0.42, y + 1.9, z + 0.55, z + 1.42, "+y-z")  # nose and doors
    b.box("Zinc", x - w - 0.06, x + w + 0.06, y + 0.18, y + 0.42, z + 0.42, z + 0.72, "+y")  # bumper
    b.box("Zinc", x - 0.55, x + 0.55, y + 0.395, y + 0.42, z + 0.82, z + 1.30, "+y")
    for i in range(5):
        b.box("Dark", x - 0.50, x + 0.50, y + 0.385, y + 0.395, z + 0.86 + i * 0.085, z + 0.90 + i * 0.085, "+y-x+x")
    for s in (-1, 1):
        for u in (0.72, 0.95):
            with b.at(x + s * u, y + 0.41, z + 1.10, 0, 90):
                b.lathe("Letters", [(0.09, 0.0), (0.09, 0.03), (0.0, 0.045)], sides=8, caps=False)
        b.box(r, x + s * w, x + s * (w - 0.08), y + 0.42, y + 0.72, z + 0.40, z + 0.60, "+z")
        with b.at(x + s * (w - 0.30), y + 1.28, z + 0.50, 90 * s, 90):  # front wheels
            b.lathe("Ironwork", [(0.40, 0.0), (0.50, 0.04), (0.50, 0.26), (0.40, 0.30), (0.26, 0.28)], sides=12, caps=False)
            b.lathe("Zinc", [(0.26, 0.28), (0.12, 0.22), (0.0, 0.26)], sides=8, caps=False)
        b.box("Dark", x + s * (w - 0.02), x + s * 0.2, y + 0.75, y + 0.78, z + 0.12, z + 0.6, "+z")
        b.box("Zinc", x + s * (w + 0.12), x + s * (w + 0.32), y + 0.62, y + 0.66, z + 1.45, z + 1.80, "")
    # windscreen leaning back, white roof
    b.face("Dark", [(x - w + 0.1, y + 0.46, z + 1.46), (x + w - 0.1, y + 0.46, z + 1.46), (x + w - 0.16, y + 0.62, z + 2.10), (x - w + 0.16, y + 0.62, z + 2.10)], out=(0, -1, 0))
    for u in (-w, -0.03, w - 0.1):
        b.face(r, [(x + u, y + 0.44, z + 1.42), (x + u + 0.1, y + 0.44, z + 1.42), (x + u + 0.1, y + 0.62, z + 2.14), (x + u, y + 0.62, z + 2.14)], out=(0, -1, 0))
    for s in (-1, 1):
        b.face(r, [(x + s * w, y + 0.44, z + 1.42), (x + s * w, y + 1.9, z + 1.42), (x + s * w, y + 1.9, z + 2.14), (x + s * w, y + 0.62, z + 2.14)], out=(s, 0, 0))
    b.box("White", x - w, x + w, y + 0.55, y + 1.9, z + 2.12, z + 2.28, "+y-z")
    b.box("Zinc", x - 0.62, x + 0.62, y + 0.85, y + 1.05, z + 2.28, z + 2.34, "-z")
    for s in (-1, 1):
        b.lathe("Accent", [(0.13, z + 2.34), (0.12, z + 2.50), (0.0, z + 2.55)], x + s * 0.45, y + 0.95, 8, caps=False)
    b.box(r, x - w, x + w, y + 1.95, y + 5.2, z + 0.55, z + 1.95, "+y-z")
    b.box("Zinc", x - w - 0.01, x + w + 0.01, y + 1.95, y + 5.2, z + 1.05, z + 1.55, "+y-z+z")


def fire_hall(b):
    """Village fire hall, 1931 with later doors: brick, low gable, three engine bays, meeting room, siren on a pole."""
    F, X, Y0, Y1, plate = 0.06, 9.85, -8.05, 8.05, 4.75
    pitch, ridge = 0.265, 4.75 + 9.85 * 0.265
    b.colour("Trim", (228, 226, 216))
    b.colour("Door", (134, 34, 30))
    b.colour("Accent", (142, 30, 26))
    b.colour("Letters", (228, 222, 204))
    b.colour("Room", (190, 184, 168))
    b.same = {"Deck": "Stonework"}
    bays, bw, bh = (-7.25, -3.05, 1.15), 3.45, 3.60
    b.part("Front")
    with b.at(0, Y0, 0):
        holes = [rect(x - bw / 2, x + bw / 2, F, bh) for x in bays]
        step = 0.42  # brick parapet standing a little above the roof
        top = lambda x: ridge + step - abs(x) * pitch
        out = [(-X, -1.5), (X, -1.5), (X, top(X)), (1.9, top(1.9)), (1.9, top(0) + 0.35), (-1.9, top(0) + 0.35), (-1.9, top(1.9)), (-X, top(X))]
        dx = 5.0
        holes.append(p.masonry_window(b, 7.75, 1.05, 1.70, 1.75, ((2, 2), (2, 2)), "blind", lit=True, hood="stone"))
        d = rect(dx - 0.60, dx + 0.60, F, 2.72)
        holes.append(d)
        b.sheet("Brick", out, holes, 0, 0.0, [("Brick", 0.03), ("Brick", 0.6)])
        p.lining(b, "Brick", dx - 0.60, dx + 0.60, F, 2.72, 0, 0.10)
        with b.at(0, 0.09, 0):
            p.door(b, dx, F, 1.06, 2.10, "half", "Door", casing=0.07, deep=0.03, lit=True, head=False)
            p.pane(b, dx - 0.6, dx + 0.6, 2.26, 2.72, 0.0, "Trim", 0.05)
            p.room(b, dx - 0.6, dx + 0.6, 2.26, 2.72, 0.05, lit=True)
        b.box("Stonework", dx - 0.80, dx + 0.80, -0.03, 0, 2.72, 2.96, "+y")
        for (xa, za), (xb, zb) in zip(out[2:-1], out[3:]):  # coping stones
            lo, hi = (xb, xa) if xa > xb else (xa, xb)
            if abs(xa - xb) < 0.01:
                continue
            zl, zh = (zb, za) if xa > xb else (za, zb)
            for m, q, n in (("Stonework", [(lo - 0.05, -0.08, zl), (hi + 0.05, -0.08, zh), (hi + 0.05, -0.08, zh + 0.14), (lo - 0.05, -0.08, zl + 0.14)], (0, -1, 0)),
                            ("Stonework", [(lo - 0.05, -0.08, zl + 0.14), (hi + 0.05, -0.08, zh + 0.14), (hi + 0.05, 0.34, zh + 0.14), (lo - 0.05, 0.34, zl + 0.14)], (0, 0, 1)),
                            ("Stonework", [(lo - 0.05, -0.08, zl), (hi + 0.05, -0.08, zh), (hi + 0.05, 0.0, zh), (lo - 0.05, 0.0, zl)], (0, 0, -1))):
                b.face(m, q, out=n)
        for s in (-1, 1):
            b.face("Brick", [(s * 1.9, 0, top(1.9)), (s * 1.9, 0.3, top(1.9)), (s * 1.9, 0.3, top(0) + 0.35), (s * 1.9, 0, top(0) + 0.35)], out=(s, 0, 0))
        b.face("Tar", [(x, 0.30, z) for x, z in out[2:]] , out=(0, 1, 0))
        b.box("Stonework", -X, X, -0.05, 0, bh + 0.62, bh + 0.80, "+y")
        for i, x in enumerate(bays):
            a, c = x - bw / 2, x + bw / 2
            for s, u in ((1, a), (-1, c)):
                b.face("Brick", [(u, 0, F), (u, 0.26, F), (u, 0.26, bh), (u, 0, bh)], out=(s, 0, 0))
                b.box("Stonework", *sorted((u, u - s * 0.20)), -0.05, 0.02, -0.2, 0.75, "+y-z")  # guard stones
            b.face("Brick", [(a, 0, bh), (c, 0, bh), (c, 0.26, bh), (a, 0.26, bh)], out=(0, 0, -1))
            b.box("Stonework", a - 0.15, c + 0.15, -0.025, 0, bh, bh + 0.30, "+y")
            if i != 1:
                p.rollup_door(b, x, F, bw, bh - F, 5, (2, 3), "Door", deep=0.22)
                b.face("Dark", [(a, 0.27, F + 0.6), (c, 0.27, F + 0.6), (c, 0.27, bh - 0.1), (a, 0.27, bh - 0.1)], out=(0, -1, 0))
            p.gooseneck(b, x, bh + 1.02, out=0.6, reach=5.5) if i != 1 else None
        second = b.kind == "fire_hall_2"
        b.text("Letters", "DYER CORNERS FIRE CO. NO. 2" if second else "PELL FALLS FIRE CO. NO. 1", -3.05, bh + 0.71 + 0.62, 0.40 if second else 0.42, -0.03, "Rockwell.ttc", 0.03)
        b.box("Stonework", -0.62, 0.62, -0.03, 0, 6.72, 7.18, "+y")
        b.text("Ironwork", "1948" if second else "1931", 0, 6.95, 0.24, -0.034, "Rockwell.ttc")
        with b.at(5.95, 0, 3.55, 0, 90):  # call bell over the door
            b.lathe("Accent", [(0.20, 0.0), (0.19, 0.08), (0.10, 0.13), (0.0, 0.14)], sides=10, caps=False)
        p.place(b, "noparking", 3.35, 1.25)
        p.jar_lamp(b, dx + 0.95, 2.35)
        b.box("Zinc", 6.15, 6.60, -0.16, 0, 0.9, 1.7, "+y")  # hose cabinet
    b.part("Inside")
    with b.at(0, Y0, 0):
        a, c, d = bays[1] - 2.05, bays[1] + 2.05, 8.5
        p.interior(b, a, c, 0.26, d, F, 4.2, floor="Stonework")
        b.face("Room", [(a, 0.27, bh), (c, 0.27, bh), (c, 0.27, 4.2), (a, 0.27, 4.2)], out=(0, 1, 0))
        fire_engine(b, bays[1], 1.3, F)
        for i in range(7):  # coats and helmets on the side wall
            y = 1.0 + i * 0.52
            b.box("Ironwork" if i % 3 else "SafetyYellow", a, a + 0.16, y, y + 0.34, 0.75, 1.62, "-x")
            b.lathe("Accent" if i == 2 else "SafetyYellow", [(0.17, 1.74), (0.12, 1.82), (0.0, 1.92)], a + 0.16, y + 0.17, 7, caps=False)
        p.tube_light(b, bays[1] - 0.8, bays[1] + 0.8, 1.0, 4.18)
        b.light(bays[1], 1.0, 3.6, 7.5, (240, 242, 230))
    b.part("Walls")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, 0, 0, turn):
            lo, hi = (Y0, Y1) if s > 0 else (-Y1, -Y0)
            us = (-5.4, -1.8, 1.8, 5.4)
            holes = [p.masonry_window(b, u, 1.25, 1.35, 1.75, ((2, 2), (2, 2)), "blind" if s > 0 else "none", lit=s > 0 and i < 2, hood="stone") for i, u in enumerate(us)]
            b.sheet("Brick", rect(lo, hi, -1.5, plate), holes, 0, 0.16)
            f = lo if s > 0 else hi - 0.30
            b.sheet("Brick", rect(f, f + 0.30, plate, plate + step), (), 0)
            if s < 0:
                p.meter_and_mast(b, 7.0, 1.6, 4.4)
            p.downpipe(b, (hi - 0.25) if s > 0 else (lo + 0.25), -0.20, plate - 0.05, -0.03, mat="Zinc")
    with b.at(0, Y1, 0, 180):
        holes = [p.door(b, -4.2, F, 1.0, 2.1, "plank", "Door", casing=0.08, head=False)]
        holes += [p.masonry_window(b, u, 1.25, 1.35, 1.75, ((2, 2), (2, 2)), "none", hood="stone") for u in (-7.4, 0.0, 3.4, 7.0)]
        b.sheet("Brick", [(-X, -1.5), (X, -1.5), (X, plate), (0, ridge), (-X, plate)], holes, 0, 0.16)
        p.jar_lamp(b, -3.35, 2.3)
    y0, y1 = Y0 + 0.30, Y1 + 0.28
    for s in (-1, 1):
        e = X + 0.30
        b.face("Roof", [(s * e, y0, plate + 0.10 - 0.30 * pitch), (s * e, y1, plate + 0.10 - 0.30 * pitch), (0, y1, ridge + 0.10), (0, y0, ridge + 0.10)], out=(0, 0, 1))
        z = plate + 0.10 - 0.30 * pitch
        b.box("Trim", s * e, s * (e - 0.04), y0, y1, z - 0.18, z, "+z-y" + ("-x" if s > 0 else "+x"))
        b.face("Trim", [(s * e, y0, z - 0.18), (s * e, y1, z - 0.18), (s * X, y1, z - 0.18), (s * X, y0, z - 0.18)], out=(0, 0, -1))
        b.face("Trim", [(s * e, y1, z - 0.18), (s * e, y1, z), (0, y1, ridge + 0.10), (0, y1, ridge - 0.10)], out=(0, 1, 0))
        b.face("Trim", [(s * e, y1, z - 0.18), (0, y1, ridge - 0.10), (0, Y1, ridge - 0.10), (s * e, Y1, z - 0.18)], out=(0, 0, -1))
    p.chimney(b, 6.8, 3.4, 5.3, 7.7, 0.75, 0.62)
    # siren on its steel pole at the corner
    b.part("Siren")
    sx, sy = 9.35, Y0 - 0.38
    b.tube("Ironwork", [(sx, sy, -0.5), (sx, sy, 7.55)], [0.10, 0.075], 7, False)
    b.lathe("Accent", [(0.10, 7.50), (0.34, 7.62), (0.34, 7.70), (0.16, 7.76), (0.16, 7.92), (0.34, 7.98), (0.34, 8.06), (0.18, 8.18), (0.0, 8.38)], sx, sy, 10, caps=False)
    for i in range(9):
        b.tube("Ironwork", [(sx - 0.22, sy, 2.4 + i * 0.55), (sx + 0.22, sy, 2.4 + i * 0.55)], 0.012, 3, False)
    b.box("Ironwork", sx - 0.13, sx + 0.13, sy - 0.20, sy - 0.08, 1.3, 1.75, "")
    b.face("Stonework", [(-X, -8.66, 0.02), (3.1, -8.66, 0.02), (3.1, Y0 + 0.25, F), (-X, Y0 + 0.25, F)], out=(0, 0, 1))
    b.solid(-X, bays[1] - bw / 2, Y0, Y1, -1.5, 6.0)
    b.solid(bays[1] + bw / 2, X, Y0, Y1, -1.5, 6.0)
    b.solid(bays[1] - bw / 2, bays[1] + bw / 2, Y0 + 1.4, Y1, -1.5, 6.0)
    b.solid(sx - 0.12, sx + 0.12, sy - 0.12, sy + 0.12, -0.5, 7.5)


def column(b, x, y, z0, z1, r=0.27, mat="Trim", sides=12):
    """Plain round column with base, slight taper and a square cap."""
    b.box(mat, x - r * 1.35, x + r * 1.35, y - r * 1.35, y + r * 1.35, z0, z0 + 0.12, "-z")
    b.lathe(mat, [(r * 1.28, z0 + 0.12), (r * 1.28, z0 + 0.20), (r, z0 + 0.28), (r * 0.98, z0 + (z1 - z0) * 0.4), (r * 0.84, z1 - 0.30), (r * 0.95, z1 - 0.26), (r * 0.86, z1 - 0.22), (r * 1.15, z1 - 0.12)], x, y, sides, caps=False)
    b.box(mat, x - r * 1.25, x + r * 1.25, y - r * 1.25, y + r * 1.25, z1 - 0.12, z1, "+z")


def globe_post(b, x, y, z=0.0, h=2.6):
    b.lathe("Ironwork", [(0.14, z), (0.13, z + 0.25), (0.05, z + 0.42), (0.04, z + h - 0.12), (0.10, z + h - 0.04), (0.10, z + h)], x, y, 7, caps=False)
    b.lathe("LampWarm", [(0.07, z + h), (0.16, z + h + 0.09), (0.17, z + h + 0.20), (0.09, z + h + 0.33), (0.0, z + h + 0.36)], x, y, 8, caps=False)
    b.light(x, y, z + h + 0.15, 7.0)


def flagpole(b, x, y, z0, z1):
    b.tube("White", [(x, y, z0), (x, y, z1 - 0.12)], [0.055, 0.032], 6, False)
    b.lathe("Letters", [(0.02, z1 - 0.12), (0.07, z1 - 0.06), (0.0, z1)], x, y, 6, caps=False)
    b.tube("Zinc", [(x + 0.07, y, z0 + 1.2), (x + 0.05, y, z1 - 0.15)], 0.005, 3, False)


def flag(b, x, y, z, w=1.1, h=0.62):
    """The county's flag, hanging in a light wind: blue over white with a red bar."""
    n = 5
    at = lambda i: (x + 0.06 + w * i / n, y + 0.10 * math.sin(i * 1.5), -0.10 * (i / n) ** 1.4)
    for i in range(n):
        (xa, ya, da), (xc, yc, dc) = at(i), at(i + 1)
        for m, lo, hi in (("White", 0.0, 0.36), ("Accent", 0.36, 0.46), ("PoleBlue", 0.46, 1.0)):
            b.face(m, [(xa, ya, z + h * lo + da), (xc, yc, z + h * lo + dc), (xc, yc, z + h * hi + dc), (xa, ya, z + h * hi + da)], out=(0, -1, 0))


def town_hall(b):
    """Town hall of 1848: brick temple front, four white columns, clock in the gable, small cupola."""
    F, X, Y0, Y1, plate = 0.98, 6.70, -4.15, 6.75, 7.75
    front, L, cy = -6.25, Y1 - Y0, (Y0 + Y1) / 2
    b.colour("Roof", (96, 100, 106))
    b.colour("Door", (44, 58, 52))
    b.colour("Letters", (196, 160, 78))
    b.same = {"Deck": "Stonework"}
    six = ((3, 2), (3, 2))
    roof = p.Gable(Y1 - front, 2 * X, plate, 0.44, eave=0.38, rake=0.30, thick=0.16, board=0.22)
    b.part("Front")
    with b.at(0, Y0, 0):
        holes = []
        dw, dz = 1.7, F + 2.45
        for s in (-1, 1):
            p.door(b, s * 0.43, F, 0.85, 2.45, "four", "Door", casing=0, deep=0.10)
            b.face("Dark", [(s * 0.02 - 0.03, 0.115, F - 0.05), (s * 0.02 + 0.03, 0.115, F - 0.05), (s * 0.02 + 0.03, 0.115, dz), (s * 0.02 - 0.03, 0.115, dz)], out=(0, -1, 0))
            b.box("Trim", s * 0.86, s * 1.18, -0.08, 0.12, F, dz + 0.55, "+y-z")
        b.box("Trim", -0.86, 0.86, 0.04, 0.12, dz, dz + 0.06, "+y")
        p.bar(b, "WindowGlass", -0.86, 0.86, dz + 0.06, dz + 0.55, 0.09)
        p.room(b, -0.86, 0.86, dz + 0.06, dz + 0.55, 0.10, lit=True)
        for i in range(1, 5):
            p.bar(b, "Trim", -0.86 + i * 0.344 - 0.012, -0.86 + i * 0.344 + 0.012, dz + 0.06, dz + 0.55, 0.08)
        b.box("Trim", -1.24, 1.24, -0.14, 0.12, dz + 0.55, dz + 0.86, "+y")
        b.box("Trim", -1.34, 1.34, -0.24, 0, dz + 0.86, dz + 0.95, "+y")
        holes.append(rect(-1.1, 1.1, F, dz + 0.6))
        for x, st, l in ((-4.4, "blind", True), (4.4, "blind", True)):
            holes.append(p.masonry_window(b, x, F + 0.75, 1.15, 2.0, six, st, lit=l, hood="stone"))
        for x, st, l in ((-4.4, "shade40", False), (0, "curtains", True), (4.4, "shade40", False)):
            holes.append(p.masonry_window(b, x, F + 4.15, 1.10, 1.75, six, st, lit=l, hood="stone"))
        b.sheet("Brick", rect(-X, X, -1.5, plate - 0.4), holes, 0, 0.0, [("Brick", 1.6)])
        p.place(b, "clerk", 1.32, F + 1.40, -0.02, 0.02)
        b.box("Trim", 2.05, 2.95, -0.07, 0, F + 1.1, F + 1.9, "+y")  # notice case
        b.face("White", [(2.11, -0.075, F + 1.16), (2.89, -0.075, F + 1.16), (2.89, -0.075, F + 1.84), (2.11, -0.075, F + 1.84)], out=(0, -1, 0))
        for i, (u, v, m) in enumerate(((2.2, 1.45, "Paper"), (2.5, 1.5, "SafetyYellow"), (2.2, 1.2, "PoleBlue"), (2.6, 1.22, "Paper"))):
            b.face(m, [(u, -0.079, F + v), (u + 0.22, -0.079, F + v), (u + 0.22, -0.079, F + v + 0.24), (u, -0.079, F + v + 0.24)], out=(0, -1, 0))
        # hanging lantern under the portico
        b.tube("Ironwork", [(0, -1.1, plate - 0.3), (0, -1.1, 5.2)], 0.012, 3, False)
        b.lathe("LampWarm", [(0.10, 4.62), (0.19, 5.05)], 0, -1.1, 6, caps=False)
        b.lathe("Ironwork", [(0.22, 5.05), (0.0, 5.26)], 0, -1.1, 6, caps=False)
        b.light(0, -1.1, 4.7, 8.0)
    b.part("Portico")
    b.box("Stonework", -X, X, front, Y0, -1.5, F, "+y-z")
    for i, x in enumerate((-X + 0.42, -2.25, 2.25, X - 0.42)):
        column(b, x, front + 0.48, F, plate - 0.62, 0.33)
    for s in (-1, 1):  # half columns against the wall
        b.box("Trim", *sorted((s * X, s * (X - 0.62))), Y0 - 0.12, Y0 + 0.05, F, plate - 0.4, "+y-z+z")
    b.box("Trim", -X, X, front + 0.02, Y0, plate - 0.62, plate - 0.02, "+y+z-z")  # entablature
    b.box("Trim", -X - 0.05, X + 0.05, front - 0.04, Y0, plate - 0.32, plate - 0.26, "+y")
    b.face("Trim", [(-X, front + 0.02, plate - 0.62), (X, front + 0.02, plate - 0.62), (X, Y0, plate - 0.62), (-X, Y0, plate - 0.62)], out=(0, 0, -1))
    b.text("Ironwork", "TOWN OF PELL FALLS", 0, plate - 0.46, 0.24, front + 0.014, "Georgia Bold.ttf")
    for i in range(5):  # stone steps the width of the middle bay
        b.box("Stonework", -2.6, 2.6, front - 0.235 * (i + 1), front - 0.235 * i, -0.5, F - 0.163 * (i + 1), "+y-z")
    for s in (-1, 1):
        b.box("Stonework", *sorted((s * 2.6, s * 3.0)), front - 1.0, front, -0.5, F - 0.15, "+y-z")
        globe_post(b, s * 2.8, front - 0.72, F - 0.15, 1.7)
        u = s * 1.1
        b.tube("Ironwork", [(u, front - 1.12, 0.1), (u, front - 1.12, 1.0), (u, front - 0.05, F + 0.92), (u, front - 0.05, F)], 0.022, 4, False)
    b.part("Pediment")
    with b.at(0, front + 0.02, 0):
        zc = plate + 1.18
        b.box("Trim", -X - 0.3, X + 0.3, -0.30, 0, plate - 0.10, plate + 0.03, "+y")
        b.sheet("Wall", [(-X, plate + 0.03), (X, plate + 0.03), (0, roof.ridge)], (), 0, 0.3)
        p.place_round(b, "clock", 0, zc, 0.80, -0.06)
        n = 20
        ring = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
        for (a, c), (d, e) in zip(ring, ring[1:] + ring[:1]):
            b.face("Trim", [(a * 0.78, -0.075, zc + c * 0.78), (d * 0.78, -0.075, zc + e * 0.78), (d * 0.96, -0.075, zc + e * 0.96), (a * 0.96, -0.075, zc + c * 0.96)], out=(0, -1, 0))
            b.face("Trim", [(a * 0.96, -0.075, zc + c * 0.96), (d * 0.96, -0.075, zc + e * 0.96), (d * 0.96, 0, zc + e * 0.96), (a * 0.96, 0, zc + c * 0.96)])
    b.part("Sides")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, cy, 0, turn):
            us = (-3.9, -1.3, 1.3, 3.9)
            holes = [p.masonry_window(b, u, F + 0.75, 1.10, 1.95, six, "blind", lit=(i + (s > 0)) % 3 == 0, hood="stone") for i, u in enumerate(us)]
            holes += [p.masonry_window(b, u, F + 4.15, 1.10, 1.75, six, "shade40", lit=False, hood="stone", ac=(i == 1 and s > 0)) for i, u in enumerate(us)]
            b.sheet("Brick", rect(-L / 2, L / 2, F, plate), holes, 0, 0.20)
            b.sheet("Stonework", rect(-L / 2 - 0.05, L / 2 + 0.05, -1.5, F), (), -0.05)
            b.face("Stonework", [(-L / 2, -0.05, F), (L / 2, -0.05, F), (L / 2, 0, F), (-L / 2, 0, F)], out=(0, 0, 1))
            p.downpipe(b, L / 2 - 0.25, -0.34, plate - 0.02, -0.05, mat="Zinc", r=0.045)
            if s < 0:
                p.meter_and_mast(b, -L / 2 + 0.5, 1.8, 6.6)
    with b.at(0, Y1, 0, 180):
        holes = [p.masonry_window(b, u, z, 1.10, 1.75, six, "blind", lit=(u < 0 and z < 3), hood="stone") for u in (-3.6, 3.6) for z in (F + 0.8, F + 4.15)]
        holes.append(p.door(b, 0, F, 1.0, 2.1, "half", "Door", casing=0.10, lit=True, head=False))
        b.sheet("Brick", [(-X, F), (X, F), (X, plate), (0, roof.ridge), (-X, plate)], holes, 0, 0.20)
        b.sheet("Stonework", rect(-X - 0.05, X + 0.05, -1.5, F), (), -0.05)
        p.steps(b, -0.75, 0.75, -0.42, -0.05, F, 3, "Stonework", "Stonework")
        p.jar_lamp(b, 0.85, F + 1.9)
    b.part("Roof")
    with b.at(0, (front + 0.02 + Y1) / 2, 0, 90):
        roof.draw(b, returns=0.0, frieze=0.30)
        p.chimney(b, 4.6, 2.6, roof.z(2.6) - 0.4, 11.6, 0.62, 0.62, roof_at=roof.z)
    b.part("Cupola")
    with b.at(0, -2.6, 0):
        z0, h = roof.top - 0.75, 1.02
        for turn in (0, 90, 180, 270):
            with b.at(0, 0, 0, turn), b.at(0, -h - 0.12, 0):
                b.sheet("Wall", rect(-h - 0.12, h + 0.12, z0, z0 + 1.35), (), 0)
        z1 = moulding(b, h + 0.12, z0 + 1.35, ((0.06, 0.08), (0.16, 0.07)))
        for turn in (0, 90, 180, 270):
            with b.at(0, 0, 0, turn), b.at(0, -h, 0):
                hole = arched(0, z1 + 0.28, 0.95, 0.85, 6)
                b.sheet("Trim", rect(-h, h, z1, z1 + 1.85), [hole], 0)
                for (xa, za), (xb, zb) in zip(hole, hole[1:] + hole[:1]):
                    b.face("Trim", [(xa, 0, za), (xb, 0, zb), (xb, 0.10, zb), (xa, 0.10, za)])
                b.face("Bits:louvre_white", [(-0.475, 0.10, z1 + 0.28), (0.475, 0.10, z1 + 0.28), (0.475, 0.10, z1 + 1.13), (-0.475, 0.10, z1 + 1.13)], out=(0, -1, 0))
                b.face("Dark", [(x, 0.10, v) for x, v in [(-0.475, z1 + 1.13), (0.475, z1 + 1.13)] + hole[2:]], out=(0, -1, 0))
                for u in (-h, h - 0.2):
                    b.box("Trim", u, u + 0.2, -0.05, 0, z1, z1 + 1.85, "+y-z+z")
        z2 = moulding(b, h, z1 + 1.85, ((0.06, 0.10), (0.20, 0.09)))
        dome = [(1.05, z2), (1.0, z2 + 0.25), (0.78, z2 + 0.58), (0.42, z2 + 0.80), (0.10, z2 + 0.90)]
        b.colour("Zinc", (138, 146, 142))
        b.lathe("Zinc", dome, 0, 0, 12, caps=False)
        b.lathe("Letters", [(0.10, z2 + 0.88), (0.05, z2 + 1.0), (0.12, z2 + 1.12), (0.0, z2 + 1.24)], 0, 0, 7, caps=False)
        b.tube("Letters", [(0, 0, z2 + 1.2), (0, 0, 15.12)], 0.02, 3, False)
    b.solid(-X, X, Y0, Y1, -1.5, 9.0)
    b.solid(-X, X, front, Y0, -1.5, F)
    b.solid(-X, X, front, Y0, plate - 0.6, 9.0)
    b.solid(-2.6, 2.6, front - 1.0, front, -0.5, F * 0.5)
    b.solid(-X, -X + 0.8, front, front + 0.8, F, plate)
    b.solid(X - 0.8, X, front, front + 0.8, F, plate)


def school_window(b, x, z, w, h, lit=False, shade=0.35, n=3):
    """Bank of tall school windows sharing one sill and head: n sashes side by side, blinds pulled to different heights."""
    x0, x1, z1, deep = x - w / 2, x + w / 2, z + h, 0.14
    p.lining(b, "BrickDark", x0, x1, z, z1, 0, deep + 0.10)
    b.box("Stonework", x0 - 0.08, x1 + 0.08, -0.07, deep, z - 0.14, z, "+y")
    b.box("Stonework", x0 - 0.12, x1 + 0.12, -0.02, 0, z1, z1 + 0.22, "+y")
    sw = w / n
    f = 0.06
    b.sheet("Trim", rect(x0, x1, z, z1), [rect(x0 + i * sw + f, x0 + (i + 1) * sw - f, z + f, z1 - f) for i in range(n)], deep)
    b.face("WindowGlass", [(x0, deep + 0.03, z), (x1, deep + 0.03, z), (x1, deep + 0.03, z1), (x0, deep + 0.03, z1)], out=(0, -1, 0))
    b.face("WindowLit" if lit else "Dark", [(x0, deep + 0.10, z), (x1, deep + 0.10, z), (x1, deep + 0.10, z1), (x0, deep + 0.10, z1)], out=(0, -1, 0))
    for k in (0.33, 0.67):
        p.bar(b, "Trim", x0 + f, x1 - f, z + h * k - 0.025, z + h * k + 0.025, deep + 0.01)
    for i in range(n):
        d = h * (shade + 0.13 * ((i * 7 + int(x * 3)) % 3 - 1))
        b.face("CurtainLit:blind" if lit else "Bits:blind", [(x0 + i * sw + f, deep + 0.06, z1 - d), (x0 + (i + 1) * sw - f, deep + 0.06, z1 - d), (x0 + (i + 1) * sw - f, deep + 0.06, z1), (x0 + i * sw + f, deep + 0.06, z1)], out=(0, -1, 0))
    return rect(x0, x1, z, z1)


def school(b):
    """Central school of 1934: long two-floor brick front, stone doorway in the middle, gymnasium at one end."""
    X0, XG, X1, Y0, Y1, H, G = -26.3, 11.4, 26.3, -8.3, 9.6, 8.15, 0.55
    mx = (X0 + XG) / 2  # middle of the classroom block
    b.colour("Door", (112, 34, 32))
    b.colour("Trim", (222, 220, 208))
    b.colour("Letters", (206, 200, 184))
    b.same = {"Deck": "Stonework", "BrickDark": "Brick"}
    up, dn = 4.95, 1.25
    b.part("Front")
    with b.at(0, Y0, 0):
        holes = []
        us = [mx + s * k for s in (-1, 1) for k in (5.35, 10.15, 14.95)]
        for i, u in enumerate(sorted(us)):
            for z in (dn, up):
                holes.append(school_window(b, u, z, 3.7, 2.25, lit=(i, z) in ((1, up), (4, dn)), n=4))
        b.sheet("Brick", rect(X0, XG, -1.5, H), holes, 0, 0.0, [("Brick", 0.9)])
        b.box("Stonework", X0, mx - 2.5, -0.06, 0, -0.6, G + 0.05, "+y-z")
        b.box("Stonework", mx + 2.5, XG, -0.06, 0, -0.6, G + 0.05, "+y-z")
        for a, c in ((X0, mx - 2.4), (mx + 2.4, XG)):
            b.box("Stonework", a, c, -0.05, 0, 4.35, 4.55, "+y")
            b.box("Stonework", a, c, -0.10, 0.35, H, H + 0.16, "")
    b.part("Entrance")
    ey = -10.0
    with b.at(mx, ey, 0):  # projecting bay with a stone doorway
        w, top = 2.45, 8.95
        dh = 3.45
        holes = [rect(-1.45, 1.45, G, G + dh)]
        with b.at(0, 0.35, 0):
            for s in (-1, 1):
                p.door(b, s * 0.52, G, 1.0, 2.2, "half", "Door", casing=0, deep=0.0, lit=True)
                p.pane(b, *sorted((s * 1.02, s * 1.45)), G, G + 2.2, 0.0, "Trim", 0.05)
            p.pane(b, -1.45, 1.45, G + 2.2, G + dh, 0.0, "Trim", 0.07)
            b.face("WindowLit", [(-1.45, 0.12, G), (1.45, 0.12, G), (1.45, 0.12, G + dh), (-1.45, 0.12, G + dh)], out=(0, -1, 0))
            for x in (-0.72, 0, 0.72):
                p.bar(b, "Trim", x - 0.02, x + 0.02, G + 2.2, G + dh, -0.005)
        p.lining(b, "Stonework", -1.45, 1.45, G, G + dh, 0, 0.36)
        for s in (-1, 1):
            b.box("Stonework", *sorted((s * 1.45, s * 1.95)), -0.10, 0, G, G + dh + 0.1, "+y-z")
        b.box("Stonework", -2.1, 2.1, -0.16, 0, G + dh, G + dh + 0.85, "+y")
        b.box("Stonework", -2.2, 2.2, -0.26, 0, G + dh + 0.85, G + dh + 0.97, "+y")
        b.text("Ironwork", "PELL FALLS SCHOOL", 0, G + dh + 0.42, 0.30, -0.166, "Georgia Bold.ttf")
        holes += [school_window(b, 0, 5.45, 2.3, 2.0, lit=True, n=3)]
        b.sheet("Brick", [(-w, -1.5), (w, -1.5), (w, top - 0.5), (1.1, top - 0.5), (1.1, top), (-1.1, top), (-1.1, top - 0.5), (-w, top - 0.5)], holes, 0, 0.0, [("Brick", 0.9)])
        for q in ((-w, -1.1, top - 0.5), (-1.1, 1.1, top), (1.1, w, top - 0.5)):
            b.box("Stonework", q[0] - 0.05, q[1] + 0.05, -0.08, 0.4, q[2], q[2] + 0.14, "")
        b.box("Stonework", -0.55, 0.55, -0.05, 0, 7.98, 8.42, "+y")
        b.text("Ironwork", "1934", 0, 8.20, 0.26, -0.055, "Georgia Bold.ttf")
        for s in (-1, 1):
            globe_post(b, s * 1.95, -0.85, G - 0.05, 1.9)
        for i in range(3):
            b.box("Stonework", -2.3, 2.3, -1.10 - 0.24 * i, 0 if i == 0 else -1.10 - 0.24 * (i - 1), -0.5, G - 0.03 - 0.16 * i, "+y-z")
        for s, turn in ((1, 90), (-1, 270)):
            with b.at(s * w, (Y0 - ey) / 2, 0, turn):
                d = (Y0 - ey) / 2
                b.sheet("Brick", rect(-d, d, -1.5, top - 0.5), (), 0, 0.0)
        b.box("Tar", -w, w, 0.3, 1.9, H, top - 0.42, "-z-y")
    b.part("Gym")
    gf, gb, GH = -9.4, 11.3, 9.36
    with b.at(0, gf, 0):
        gx = (XG + X1) / 2
        holes = [school_window(b, gx + k, 4.9, 2.9, 2.6, lit=(k == 0), n=3, shade=0.0) for k in (-4.4, 0, 4.4)]
        d = rect(gx - 1.0, gx + 1.0, 0.1, 2.35)
        p.lining(b, "Brick", *(d[0][0], d[1][0]), 0.1, 2.35, 0, 0.12)
        for s in (-1, 1):
            p.door(b, gx + s * 0.5, 0.1, 0.98, 2.2, "four", "Door", casing=0, deep=0.10)
            b.face("Dark", [(gx + s * 0.5 - 0.51, 0.115, 0.05), (gx + s * 0.5 + 0.51, 0.115, 0.05), (gx + s * 0.5 + 0.51, 0.115, 2.35), (gx + s * 0.5 - 0.51, 0.115, 2.35)], out=(0, -1, 0))
        b.sheet("Brick", rect(XG, X1, -1.5, GH - 0.16), holes + [d], 0, 0.0, [("Brick", 0.9)])
        for k in (-6.9, -2.2, 2.2, 6.9):  # pilasters
            b.box("Brick", gx + k - 0.3, gx + k + 0.3, -0.16, 0, -0.6, 8.0, "+y-z+z")
            b.box("Stonework", gx + k - 0.34, gx + k + 0.34, -0.20, 0, 8.0, 8.16, "+y")
        b.box("Stonework", XG - 0.05, X1 + 0.05, -0.10, 0.35, GH - 0.16, GH, "")
        b.text("Letters", "GYMNASIUM", gx, 8.62, 0.40, -0.02, "Georgia Bold.ttf", 0.02)
        p.gooseneck(b, gx, 3.1, out=0.5)
    for s, x, turn, a, c in ((1, X1, 90, gf, gb), (-1, XG, 270, -gb, -gf)):
        with b.at(x, 0, 0, turn):
            hs = [school_window(b, u, 4.9, 2.9, 2.6, n=3, shade=0.0) for u in ((-5.2, 1.0, 7.2) if s > 0 else ())]
            b.sheet("Brick", rect(a, c, -1.5, GH - 0.16), hs, 0, 0.0, [("Brick", 0.9)])
            b.box("Stonework", a, c, -0.08, 0.35, GH - 0.16, GH, "")
    with b.at(0, gb, 0, 180):
        b.sheet("Brick", rect(-X1, -XG, -1.5, GH - 0.16), (), 0, 0.0, [("Brick", 0.9)])
        b.box("Stonework", -X1, -XG, -0.08, 0.35, GH - 0.16, GH, "")
    b.face("Tar", [(XG, gf, GH - 0.35), (X1, gf, GH - 0.35), (X1, gb, GH - 0.35), (XG, gb, GH - 0.35)], out=(0, 0, 1))
    b.part("Back")
    with b.at(X0, 0, 0, 270):
        hs = [school_window(b, u, z, 2.8, 2.25, lit=False) for u in (-5.6, 4.4) for z in (dn, up)]
        d = p.door(b, -0.6, G, 1.1, 2.2, "half", "Door", casing=0.08, lit=True, head=False)
        b.sheet("Brick", rect(-Y1, -Y0, -1.5, H), hs + [d], 0, 0.0, [("Brick", 0.9)])
        b.box("Stonework", -Y1, -Y0, -0.10, 0.35, H, H + 0.16, "")
        b.box("Stonework", -1.4, 0.2, -0.32, 0, -0.5, G - 0.05, "+y-z")
        p.jar_lamp(b, 0.35, 2.4)
    with b.at(0, Y1, 0, 180):
        us = [-mx + k for k in (-14.5, -9.0, -3.5, 3.5, 9.0, 14.5)]
        hs = [school_window(b, u, z, 3.7, 2.25, lit=(i == 2 and z == dn), n=4) for i, u in enumerate(us) for z in (dn, up)]
        d = p.door(b, -mx, G, 1.2, 2.2, "half", "Door", casing=0.08, lit=True, head=False)
        b.sheet("Brick", rect(-XG, -X0, -1.5, H), hs + [d], 0, 0.0, [("Brick", 0.9)])
        b.box("Stonework", -XG, -X0, -0.10, 0.35, H, H + 0.16, "")
        b.box("Stonework", -mx - 0.9, -mx + 0.9, -0.9, 0, -0.5, G - 0.05, "+y-z")
        for u in (-8.0, 1.0, 12.5, 23.5):
            p.downpipe(b, u, -0.10, H - 0.05, -0.05, mat="Zinc", r=0.05)
    b.face("Tar", [(X0, Y0, H - 0.1), (XG, Y0, H - 0.1), (XG, Y1, H - 0.1), (X0, Y1, H - 0.1)], out=(0, 0, 1))
    b.box("Brick", 8.4, 9.8, 5.5, 6.9, H - 0.1, 9.52, "-z")  # boiler stack
    for x in (-20.0, -12.0, -2.0):
        b.lathe("Zinc", [(0.35, H - 0.1), (0.35, H + 0.75), (0.5, H + 0.8), (0.0, H + 1.1)], x, 2.0, 8, caps=False)
    flagpole(b, mx - 6.0, -11.2, -0.3, 9.3)
    flag(b, mx - 6.0, -11.2, 8.45)
    b.solid(X0, XG, Y0, Y1, -1.5, H)
    b.solid(XG, X1, gf, gb, -1.5, GH)
    b.solid(mx - 2.45, mx + 2.45, ey, Y0, -1.5, 8.5)
    b.solid(mx - 2.3, mx + 2.3, ey - 1.5, ey, -0.5, 0.35)
    b.solid(mx - 6.1, mx - 5.9, -11.3, -11.1, -0.3, 9.0)


def library(b):
    """Free library of 1907: one tall floor of split fieldstone with cut trim, hipped roof, arched doorway."""
    F, X, Y0, Y1, plate = 0.85, 4.95, -3.95, 5.35, 4.55
    b.colour("Roof", (92, 100, 104))
    b.colour("Door", (92, 58, 36))
    b.colour("Trim", (206, 202, 186))
    b.colour("Room", (122, 88, 58))
    b.colour("Letters", (62, 58, 52))
    b.same = {"Brick": "Fieldstone", "Deck": "Stonework"}
    tall = ((3, 2), (3, 3))
    b.part("Front")

    def quoins(u, s, z0, z1):  # cut corner stones, long and short
        for i in range(int((z1 - z0) / 0.34)):
            w = 0.46 if i % 2 else 0.28
            b.box("Stonework", *sorted((u, u - s * w)), -0.035, 0, z0 + i * 0.34 + 0.01, z0 + (i + 1) * 0.34 - 0.01, "+y")

    with b.at(0, Y0, 0):
        holes = [p.masonry_window(b, u, F + 0.85, 1.25, 2.15, tall, "none", lit=u < 0, hood="stone", brick="Fieldstone") for u in (-3.35, 3.35)]
        b.sheet("Fieldstone", [(-X, -1.5), (X, -1.5), (X, plate), (-X, plate)], holes, 0, 0.0, [("Fieldstone", 1.6)])
        b.box("Stonework", -X - 0.05, X + 0.05, -0.08, 0, F - 0.16, F, "+y")
        quoins(-X, -1, F, plate - 0.3)
        quoins(X, 1, F, plate - 0.3)
    b.part("Entrance")
    ey, w = -5.05, 1.75
    pr = p.Gable(3.0, 2 * w, 4.55, 0.95, eave=0.10, rake=0.12, thick=0.12, board=0.12)
    with b.at(0, ey, 0):
        hole = arched(0, F, 1.7, 1.95, 8)
        out = pr.end_wall(-1.5)
        b.sheet("Fieldstone", out, [hole], 0, 0.0, [("Fieldstone", 1.6)])
        r = 0.85
        for (xa, za), (xb, zb) in zip(hole, hole[1:] + hole[:1]):
            if za > F or zb > F:
                b.face("Stonework", [(xa, 0, za), (xb, 0, zb), (xb, 0.55, zb), (xa, 0.55, za)])
        m = F + 1.95
        for i in range(9):  # ring of wedge stones
            a, c = math.pi * i / 9 + 0.015, math.pi * (i + 1) / 9 - 0.015
            o = 1.30 if i != 4 else 1.40
            q = [(r * math.cos(a), r * math.sin(a)), (o * math.cos(a), o * math.sin(a)), (o * math.cos(c), o * math.sin(c)), (r * math.cos(c), r * math.sin(c))]
            b.face("Stonework", [(u, -0.05, m + v) for u, v in q], out=(0, -1, 0))
            for (u0, v0), (u1, v1) in zip(q, q[1:] + q[:1]):
                b.face("Stonework", [(u0, -0.05, m + v0), (u1, -0.05, m + v1), (u1, 0, m + v1), (u0, 0, m + v0)])
        with b.at(0, 0.5, 0):
            for s in (-1, 1):
                p.door(b, s * 0.43, F, 0.85, 2.05, "half", "Door", casing=0, deep=0.0, lit=True)
            top = [(u, v) for u, v in hole if v >= m - 0.01]
            b.face("WindowGlass", [(-r, 0.01, F + 2.05), (r, 0.01, F + 2.05)] + [(u, 0.01, v) for u, v in top if v > F + 2.06], out=(0, -1, 0))
            b.face("WindowLit", [(-r, 0.06, F + 2.05), (r, 0.06, F + 2.05)] + [(u, 0.06, v) for u, v in top if v > F + 2.06], out=(0, -1, 0))
            p.bar(b, "Trim", -r, r, F + 2.03, F + 2.11, -0.005)
            for k in (0.25, 0.5, 0.75):
                a = math.pi * k
                b.tube("Trim", [(0, 0, F + 2.1), (r * math.cos(a), 0, m + r * math.sin(a))], 0.018, 3, False)
        b.box("Stonework", -1.42, 1.42, -0.06, 0, 4.42, 4.82, "+y")
        b.text("Letters", "FREE LIBRARY", 0, 4.62, 0.24, -0.066, "Georgia Bold.ttf")
        quoins(-w, -1, F, 4.2)
        quoins(w, 1, F, 4.2)
        for i in range(4):
            b.box("Stonework", -1.35, 1.35, -0.27 * (i + 1), -0.27 * i, -0.5, F - 0.17 * (i + 1) + 0.1, "+y-z")
        for s in (-1, 1):
            b.box("Stonework", *sorted((s * 1.35, s * 1.75)), -1.0, 0, -0.5, F, "+y-z")
            globe_post(b, s * 1.55, -0.72, F, 1.35)
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * w, (ey + Y0) / 2, 0, turn):
            d = (Y0 - ey) / 2
            b.sheet("Fieldstone", rect(-d, d, -1.5, 4.55), (), 0)
    b.part("Walls")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, (Y0 + Y1) / 2, 0, turn):
            L = Y1 - Y0
            holes = [p.masonry_window(b, u, F + 0.85, 1.25, 2.15, tall, "none" if s < 0 else "shade30", lit=(s < 0 and u < 1), hood="stone", brick="Fieldstone") for u in (-3.0, 0, 3.0)]
            b.sheet("Fieldstone", rect(-L / 2, L / 2, -1.5, plate), holes, 0, 0.0, [("Fieldstone", 1.6)])
            b.box("Stonework", -L / 2, L / 2, -0.08, 0, F - 0.16, F, "+y")
            quoins(-L / 2, -1, F, plate - 0.3)
            quoins(L / 2, 1, F, plate - 0.3)
    with b.at(0, Y1, 0, 180):
        holes = [p.masonry_window(b, u, F + 0.95, 1.1, 1.6, tall, "shade30", lit=u > 0, hood="stone", brick="Fieldstone") for u in (-3.2, 3.2)]
        holes.append(p.door(b, 0, F, 0.95, 2.05, "four", "Door", casing=0.09, head=False))
        b.sheet("Fieldstone", rect(-X, X, -1.5, plate), holes, 0, 0.0, [("Fieldstone", 1.6)])
        p.steps(b, -0.7, 0.7, -0.62, 0, F, 3, "Stonework", "Stonework")
        p.jar_lamp(b, 0.8, F + 1.9)
        p.meter_and_mast(b, 4.4, 1.7, 4.1)
    b.part("Roof")
    e, ze, zt = 0.52, plate - 0.02, 7.30
    ax, ay0, ay1 = X + e, Y0 - e, Y1 + e
    mid = (Y0 + Y1) / 2
    rx = 1.4
    k = [(-ax, ay0), (ax, ay0), (ax, ay1), (-ax, ay1)]
    b.face("Roof", [(-ax, ay0, ze + 0.16), (ax, ay0, ze + 0.16), (rx, mid, zt), (-rx, mid, zt)], out=(0, -1, 1))
    b.face("Roof", [(-ax, ay1, ze + 0.16), (ax, ay1, ze + 0.16), (rx, mid, zt), (-rx, mid, zt)], out=(0, 1, 1))
    for s in (-1, 1):
        b.face("Roof", [(s * ax, ay0, ze + 0.16), (s * ax, ay1, ze + 0.16), (s * rx, mid, zt)], out=(s, 0, 1))
        for y in (ay0, ay1):  # copper hips
            b.tube("Zinc", [(s * ax, y, ze + 0.17), (s * rx, mid, zt + 0.01)], 0.05, 4, False)
    b.tube("Zinc", [(-rx, mid, zt + 0.01), (rx, mid, zt + 0.01)], 0.06, 4)
    b.box("Trim", -ax, ax, ay0, ay1, ze - 0.02, ze + 0.16, "+z-z")
    b.face("Trim", [(-ax, ay0, ze - 0.02), (ax, ay0, ze - 0.02), (ax, ay1, ze - 0.02), (-ax, ay1, ze - 0.02)], out=(0, 0, -1))
    for s in (-1, 1):  # rafter tails
        for i in range(9):
            y = Y0 + (Y1 - Y0) * i / 8
            b.box("Trim", *sorted((s * X, s * (ax - 0.06))), y - 0.05, y + 0.05, ze - 0.14, ze - 0.02, "+z")
    with b.at(0, ey + 1.5, 0, 90):
        pr.draw(b, ends=(-1,), frieze=0.0)
    p.chimney(b, 2.9, 3.0, 5.6, 7.84, 0.75, 0.6, "Fieldstone")
    b.box("PoleBlue", 2.5, 3.15, -5.0, -4.45, 0, 1.2, "-z")  # book drop
    b.box("Dark", 2.58, 3.07, -5.01, -5.0, 0.92, 1.05, "+y")
    b.solid(-X, X, Y0, Y1, -1.5, 6.0)
    b.solid(-w, w, ey, Y0, -1.5, 6.0)
    b.solid(-1.75, 1.75, ey - 1.05, ey, -0.5, F * 0.6)


def post_office(b):
    """Post office of about 1961: low box of brick with a flat roof, wall of aluminium windows, flagpole, dock at the side."""
    X, Y0, Y1, H, G = 6.05, -5.35, 6.75, 4.05, 0.18
    b.colour("Trim", (198, 202, 202))
    b.colour("Fascia", (222, 222, 216))
    b.colour("Door", (36, 66, 120))
    b.colour("Letters", (206, 210, 210))
    b.colour("Room", (196, 190, 172))
    gx0, gx1, dx, gt = -4.9, 1.0, 2.05, 2.95
    b.part("Front")
    with b.at(0, Y0, 0):
        holes = [rect(gx0, dx + 0.55, G, gt)]
        b.sheet("Brick", rect(-X, X, -1.5, H - 0.4), holes, 0, 0.0, [("Brick", 0.7)])
        p.lining(b, "Trim", gx0, dx + 0.55, G, gt, 0, 0.12)
        n = 4
        for i in range(n):
            a, c = gx0 + (gx1 - gx0) * i / n, gx0 + (gx1 - gx0) * (i + 1) / n
            p.pane(b, a, c, G + 0.75, gt, 0.08, "Trim", 0.04, 0.05)
            b.box("PoleBlue", a + 0.03, c - 0.03, 0.09, 0.12, G + 0.04, G + 0.74, "+y")  # enamel panels below
            b.box("Trim", a, c, 0.08, 0.12, G, G + 0.04, "+y")
        with b.at(0, 0.07, 0):
            p.door(b, dx, G, 1.0, 2.15, "glass", "Trim", casing=0, deep=0.0, lit=None)
            p.pane(b, gx1, dx - 0.5, G, gt, 0.0, "Trim", 0.05)
            p.pane(b, dx - 0.5, dx + 0.55, G + 2.15, gt, 0.0, "Trim", 0.05)
        b.text("Letters", "UNITED STATES POST OFFICE", -0.9, 3.33, 0.26, -0.035, "Arial Bold.ttf", 0.025, 0.95)
        b.text("Letters", "PELL FALLS, N.Y.", 4.35, 2.45, 0.17, -0.025, "Arial Bold.ttf", 0.018)
        p.place(b, "window", dx - 0.15, 1.45, 0.06)
        # tall slab of stone beside the door, with a planter at its foot
        b.box("Fieldstone", 2.75, 3.25, -0.9, 0.0, -0.5, 4.6, "+y-z")
        b.box("Brick", 3.25, X, -0.75, 0, -0.5, 0.55, "+y-z-x+z")
        b.box("Stonework", 3.25, X + 0.04, -0.80, -0.66, 0.55, 0.62, "-z")
        b.face("Bark", [(3.25, -0.66, 0.5), (X, -0.66, 0.5), (X, 0, 0.5), (3.25, 0, 0.5)], out=(0, 0, 1))
        b.box("LampWarm", 0.4, 1.7, -0.75, -0.45, H - 0.43, H - 0.405, "+z")
        b.light(1.2, -0.6, 3.4, 6.5, (244, 244, 230))
    b.part("Roof")
    f = Y0 - 1.15
    b.box("Fascia", -X - 0.2, X + 0.2, f, f + 0.05, H - 0.40, H + 0.12, "+y")
    for s in (-1, 1):
        b.box("Fascia", *sorted((s * (X + 0.2), s * (X + 0.15))), f + 0.05, Y1 + 0.2, H - 0.40, H + 0.12, "-y")
    b.box("Fascia", -X - 0.15, X + 0.15, Y1 + 0.15, Y1 + 0.2, H - 0.40, H + 0.12, "-x+x-y")
    b.box("Trim", -X - 0.23, X + 0.23, f - 0.03, f + 0.05, H + 0.12, H + 0.18, "")
    b.face("Fascia", [(-X - 0.2, f, H - 0.40), (X + 0.2, f, H - 0.40), (X + 0.2, Y1 + 0.2, H - 0.40), (-X - 0.2, Y1 + 0.2, H - 0.40)], out=(0, 0, -1))
    b.face("Tar", [(-X - 0.2, f + 0.05, H + 0.02), (X + 0.2, f + 0.05, H + 0.02), (X + 0.2, Y1 + 0.2, H + 0.02), (-X - 0.2, Y1 + 0.2, H + 0.02)], out=(0, 0, 1))
    b.box("Zinc", -2.6, -1.0, 1.5, 2.9, H, H + 0.95, "-z")
    b.box("Stonework", -X, X, f + 0.1, Y0 + 0.06, -0.5, G, "+y-z")
    b.part("Inside")
    with b.at(0, Y0, 0):
        a, c, d = -5.7, 2.9, 4.2
        p.interior(b, a, c, 0.12, d, G, 3.4, floor="Lino")
        b.box("Timber", -1.6, 2.4, 2.9, 3.5, G, G + 1.05, "-z")
        b.box("Zinc", -1.7, 2.5, 2.8, 3.55, G + 1.05, G + 1.10, "")
        b.box("Room", -1.6, 2.4, 3.0, 3.1, 2.55, 3.4, "+z")
        for i in range(3):
            b.box("Ironwork", -1.0 + i * 1.3, -0.65 + i * 1.3, 3.0, 3.3, G + 1.1, G + 1.45, "-z")
        # wall of brass boxes
        b.box("Letters", -5.6, -1.9, 3.2, 3.3, G + 0.6, 2.4, "+y")
        for i in range(1, 7):
            b.box("Dark", -5.6, -1.9, 3.19, 3.2, G + 0.6 + i * 0.23, G + 0.615 + i * 0.23, "+y-x+x")
        for i in range(1, 14):
            u = -5.6 + i * 0.264
            b.box("Dark", u, u + 0.015, 3.19, 3.2, G + 0.6, 2.4, "+y-z+z")
        b.box("Trim", -4.6, -3.0, 1.0, 1.5, G + 0.95, G + 1.0, "")
        for u in (-4.5, -3.1):
            b.box("Trim", u - 0.03, u + 0.03, 1.2, 1.3, G, G + 0.95, "-z+z")
        for u in (-4.0, 0.5):
            p.tube_light(b, u - 0.8, u + 0.8, 1.8, 3.38)
        b.light(-1.5, 1.4, 2.9, 7.5, (244, 246, 236))
    b.part("Walls")
    with b.at(X, 0, 0, 90):
        dk = rect(1.6, 4.4, 0.95, 3.35)
        p.rollup_door(b, 3.0, 0.95, 2.8, 2.4, 5, (3,), "Trim", deep=0.16)
        b.face("Dark", [(1.6, 0.21, 2.2), (4.4, 0.21, 2.2), (4.4, 0.21, 3.1), (1.6, 0.21, 3.1)], out=(0, -1, 0))
        p.lining(b, "Brick", 1.6, 4.4, 0.95, 3.35, 0, 0.2)
        d = p.door(b, 5.6, 0.95, 0.95, 2.1, "half", "Door", casing=0.07, lit=True, head=False)
        hs = [p.masonry_window(b, -2.6, 1.6, 1.5, 1.1, ((2, 1), (2, 1)), "blind", lit=True)]
        b.sheet("Brick", rect(Y0, Y1, -1.5, H - 0.4), [dk, d] + hs, 0, 0.0, [("Brick", 0.7)])
        for s in (-1, 1):
            b.box("Ironwork", 3.0 + s * 1.05 - 0.12, 3.0 + s * 1.05 + 0.12, -0.14, 0, 0.4, 0.9, "+y")
        p.jar_lamp(b, 4.95, 2.75)
        b.text("Letters", "MAIL DOCK", 3.0, 3.5, 0.13, -0.004, "Arial Bold.ttf")
    with b.at(-X, 0, 0, 270):
        hs = [p.masonry_window(b, u, 1.6, 1.5, 1.1, ((2, 1), (2, 1)), "blind", lit=False) for u in (-4.6, -1.6, 1.4)]
        b.sheet("Brick", rect(-Y1, -Y0, -1.5, H - 0.4), hs, 0, 0.0, [("Brick", 0.7)])
        p.meter_and_mast(b, -5.9, 1.5, 3.3)
    with b.at(0, Y1, 0, 180):
        hs = [p.masonry_window(b, u, 1.6, 1.5, 1.1, ((2, 1), (2, 1)), "blind", lit=u > 0) for u in (-3.6, 0, 3.6)]
        b.sheet("Brick", rect(-X, X, -1.5, H - 0.4), hs, 0, 0.0, [("Brick", 0.7)])
    # letter boxes and flag
    for x in (-5.3, -4.55):
        with b.at(x, Y0 - 0.95, G):
            b.box("PoleBlue", -0.27, 0.27, -0.25, 0.25, 0.10, 1.0, "+z")
            n = 5
            pts = [(-0.25 * math.cos(math.pi * i / n), 1.0 + 0.25 * math.sin(math.pi * i / n)) for i in range(n + 1)]
            for (ya, za), (yb, zb) in zip(pts, pts[1:]):
                b.face("PoleBlue", [(-0.27, ya, za), (0.27, ya, za), (0.27, yb, zb), (-0.27, yb, zb)], out=(0, ya + yb, 1))
            for s in (-1, 1):
                b.face("PoleBlue", [(s * 0.27, y, z) for y, z in pts], out=(s, 0, 0))
                b.box("Ironwork", s * 0.22 - 0.03, s * 0.22 + 0.03, -0.22, 0.22, 0, 0.10, "+z-z")
            p.place(b, "mail", -0.24, 0.48, -0.256, scale=0.8)
    flagpole(b, 5.6, -6.85, -0.3, 6.16)
    b.solid(-X, X, Y0, Y1, -1.5, H)
    b.solid(-X - 0.2, X + 0.2, f, Y0, H - 0.4, H + 0.1)
    b.solid(5.45, 5.75, -7.0, -6.7, -0.3, 6.0)


def theatre(b):
    """Picture house of 1928: brick front with cast trim, one screen, a canopy of lamps over the pavement, tall upright sign."""
    X, Y0, Y1, G = 6.55, -9.75, 11.45, 0.12
    top, body = 11.15, 9.1
    b.colour("Door", (120, 34, 32))
    b.colour("Trim", (214, 206, 186))
    b.colour("Fascia", (30, 58, 84))
    b.colour("Accent", (166, 38, 32))
    b.colour("Letters", (240, 206, 116))
    b.colour("Room", (150, 60, 50))
    b.same = {"Deck": "Stonework", "BrickDark": "Brick"}
    lob = 4.7  # half width of the lobby recess
    b.part("Front")
    with b.at(0, Y0, 0):
        holes = [rect(-lob, lob, G, 3.15)]
        for x in (-3.6, 0, 3.6):
            holes.append(p.masonry_window(b, x, 5.95, 1.35, 2.2, ((3, 3), (3, 2)), "shade40" if x else "curtains", lit=(x == 0), hood="cap", arch=0.0))
        step = [(-X, -1.5), (X, -1.5), (X, 10.05), (3.1, 10.05), (3.1, 10.65), (1.5, 10.65), (1.5, top), (-1.5, top), (-1.5, 10.65), (-3.1, 10.65), (-3.1, 10.05), (-X, 10.05)]
        b.sheet("Brick", step, holes, 0, 0.0, [("Brick", 0.7), ("Brick", 4.8)])
        for a, c, z in ((-X, -3.1, 10.05), (-3.1, -1.5, 10.65), (-1.5, 1.5, top), (1.5, 3.1, 10.65), (3.1, X, 10.05)):
            b.box("Stonework", a - 0.06, c + 0.06, -0.10, 0.36, z, z + 0.16, "")
        for x, s, lo, hi in ((-3.1, -1, 10.05, 10.65), (-1.5, -1, 10.65, top), (1.5, 1, 10.65, top), (3.1, 1, 10.05, 10.65)):
            b.face("Brick", [(x, 0, lo), (x, 0.35, lo), (x, 0.35, hi), (x, 0, hi)], out=(s, 0, 0))
        for x in (-X + 0.35, -1.8, 1.8, X - 0.35):  # brick piers with cast caps
            b.box("Brick", x - 0.32, x + 0.32, -0.14, 0, 4.9, 9.2, "+y-z+z")
            b.box("Stonework", x - 0.38, x + 0.38, -0.20, 0, 9.2, 9.42, "+y")
            b.box("Stonework", x - 0.38, x + 0.38, -0.20, 0, 5.0, 5.2, "+y")
        b.box("Stonework", -X, X, -0.06, 0, 9.42, 9.58, "+y")
        b.box("Stonework", -1.25, 1.25, -0.06, 0, 9.78, 10.42, "+y")
        b.text("Ironwork", "PELL 1928", 0, 10.10, 0.30, -0.066, "Copperplate.ttc")
        for s in (-1, 1):  # tiled piers either side of the lobby
            b.box("Fascia", *sorted((s * lob, s * X)), -0.03, 0, -0.5, 1.0, "+y-z")
            u = s * (lob + X) / 2
            b.box("Letters", u - 0.45, u + 0.45, -0.10, 0, 1.18, 2.50, "+y")  # poster case
            p.place(b, "show", u - 0.38, 1.28, -0.105, scale=1.09)
    b.part("Lobby")
    with b.at(0, Y0, 0):
        d = 1.7
        b.face("Stonework", [(-lob, 0, G), (lob, 0, G), (lob, d, G), (-lob, d, G)], out=(0, 0, 1))
        b.face("Trim", [(-lob, 0, 3.15), (lob, 0, 3.15), (lob, d, 3.15), (-lob, d, 3.15)], out=(0, 0, -1))
        for s in (-1, 1):
            b.face("Accent", [(s * lob, 0, G), (s * lob, d, G), (s * lob, d, 3.15), (s * lob, 0, 3.15)], out=(-s, 0, 0))
            with b.at(s * lob, d / 2, 0, -90 * s):
                b.box("Letters", -0.42, 0.42, -0.06, 0, 0.95, 2.3, "+y")
                p.place(b, "show", -0.37, 1.06, -0.065, scale=1.06)
        with b.at(0, d, 0):
            hs = []
            for s in (-1, 1):
                for u in (1.75, 2.72, 3.69):
                    p.door(b, s * u, G, 0.92, 2.15, "glass", "Door", casing=0, deep=0.0, lit=None)
                    hs.append(rect(s * u - 0.46, s * u + 0.46, G, G + 2.15))
            b.sheet("Trim", rect(-lob, lob, G, 3.15), hs, 0)
            b.face("Room", [(-lob, 2.6, G), (lob, 2.6, G), (lob, 2.6, 2.6), (-lob, 2.6, 2.6)], out=(0, -1, 0))
            b.face("Accent", [(-lob, 0.03, G), (lob, 0.03, G), (lob, 2.6, G), (-lob, 2.6, G)], out=(0, 0, 1))
            b.face("Room", [(-lob, 0.03, 2.6), (lob, 0.03, 2.6), (lob, 2.6, 2.6), (-lob, 2.6, 2.6)], out=(0, 0, -1))
            for s in (-1, 1):
                b.face("Room", [(s * lob, 0.03, G), (s * lob, 2.6, G), (s * lob, 2.6, 2.6), (s * lob, 0.03, 2.6)], out=(-s, 0, 0))
            b.box("Timber", 1.4, 4.2, 1.7, 2.2, G, G + 1.05, "-z")  # sweets counter
            p.shelves(b, 1.5, 4.1, 2.35, 2.6, G + 0.6, 4)
            b.box("LampWarm", 1.6, 4.0, 1.95, 2.05, 2.54, 2.59, "+z")
            b.light(0, 1.2, 2.2, 6.0, (255, 226, 180))
        # ticket booth: half round with a glass front
        n = 6
        ring = [(0.95 * math.cos(math.pi + math.pi * i / n), d - 0.55 + 0.95 * math.sin(math.pi + math.pi * i / n)) for i in range(n + 1)]
        for i, ((xa, ya), (xb, yb)) in enumerate(zip(ring, ring[1:])):
            o = (xa + xb, (ya + yb) / 2 - d + 0.55, 0)
            for m, lo, hi in (("Fascia", G, G + 0.95), ("Letters", G + 0.95, G + 1.02), ("WindowGlass", G + 1.02, 2.35), ("Fascia", 2.35, 3.15)):
                b.face(m, [(xa, ya, lo), (xb, yb, lo), (xb, yb, hi), (xa, ya, hi)], out=o)
            b.tube("Letters", [(xa, ya, G + 1.0), (xa, ya, 2.35)], 0.02, 4, False)
        for s in (-1, 1):
            b.face("Fascia", [(s * 0.95, d - 0.55, G), (s * 0.95, d, G), (s * 0.95, d, 3.15), (s * 0.95, d - 0.55, 3.15)], out=(s, 0, 0))
        b.face("WindowLit", [(-0.9, d - 0.35, G + 0.9), (0.9, d - 0.35, G + 0.9), (0.9, d - 0.35, 2.4), (-0.9, d - 0.35, 2.4)], out=(0, -1, 0))
        b.text("Letters", "TICKETS", 0, 2.62, 0.16, d - 1.51, "Copperplate.ttc")
    b.part("Canopy")
    z0, z1, o, wf, wb = 3.35, 4.62, -1.95, 2.3, 5.2  # wedge: wide at the wall, narrower at the front
    pts = [(-wb, 0), (-wf, o), (wf, o), (wb, 0)]
    with b.at(0, Y0, 0):
        b.face("Trim", [(x, y, z0) for x, y in pts], out=(0, 0, -1))
        b.face("Tar", [(x, y, z1 - 0.05) for x, y in pts], out=(0, 0, 1))
        for i, ((xa, ya), (xb, yb)) in enumerate(zip(pts, pts[1:])):
            L = math.hypot(xb - xa, yb - ya)
            with b.at((xa + xb) / 2, (ya + yb) / 2, 0, math.degrees(math.atan2(yb - ya, xb - xa))):
                h = L / 2
                b.box("Fascia", -h, h, 0, 0.05, z0, z1, "+y-z")
                for lo, hi in ((z0, z0 + 0.10), (z1 - 0.12, z1)):
                    b.box("Letters", -h, h, -0.05, 0, lo, hi, "+y")
                w = min(L - 0.24, 4.4 * 0.92)
                p.place(b, "marquee", -w / 2, z0 + 0.17, -0.01, scale=w / 4.4)
                m = round(L / 0.24)
                for j in range(m):  # running lamps
                    u = -h + L * (j + 0.5) / m
                    for zz in (z0 + 0.05, z1 - 0.06):
                        b.box("LampWarm", u - 0.03, u + 0.03, -0.085, -0.05, zz - 0.03, zz + 0.03, "+y")
        for i in range(5):  # lamps under the canopy
            for j in range(2):
                k = 1 - j * 0.45
                b.lathe("LampWarm", [(0.0, z0 - 0.09), (0.07, z0 - 0.05), (0.06, z0)], (-3.8 + i * 1.9) * k, -0.45 - j * 0.9, 6, caps=False)
        b.light(-2.4, -0.9, 3.0, 7.0, (255, 226, 170))
        b.light(2.4, -0.9, 3.0, 7.0, (255, 226, 170))
        b.light(0, -2.6, 4.0, 7.5, (255, 236, 200))
        for s in (-1, 1):  # chains that hold it up
            b.tube("Ironwork", [(s * 2.0, -1.7, z1), (s * 2.6, 0, 6.7)], 0.02, 4, False)
    # upright sign with the house's name
    with b.at(0, Y0, 0):
        zs0, zs1, th = 5.0, 12.2, 0.42
        b.box("Fascia", -th / 2, th / 2, -1.30, -0.20, zs0, zs1, "")
        b.box("Accent", -th / 2 - 0.05, th / 2 + 0.05, -1.36, -0.14, zs1, zs1 + 0.12, "")
        for z in (5.6, 8.2, 10.8):
            b.box("Ironwork", -0.05, 0.05, -0.2, 0, z, z + 0.08, "+y")
        for s, turn in ((1, 90), (-1, 270)):
            with b.at(s * th / 2, -0.75, 0, turn):
                for i, c in enumerate("PELL"):
                    b.text("LampWarm", c, 0, zs1 - 0.95 - i * 1.65, 1.05, -0.03, "Futura.ttc", 0.0)
                for u in (-0.52, 0.52):
                    for i in range(16):
                        z = zs0 + 0.25 + i * 0.45
                        b.box("LampWarm", u - 0.03, u + 0.03, -0.035, 0, z - 0.03, z + 0.03, "+y")
        b.light(0, -1.6, 8.0, 6.5, (255, 214, 150))
    b.part("Hall")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, 0, 0, turn):
            lo, hi = (Y0, Y1) if s > 0 else (-Y1, -Y0)
            d1 = p.door(b, (4.5 if s > 0 else -4.5), G, 1.6, 2.15, "plank", "Door", casing=0.08, head=False)
            hs = [d1]
            f = lo if s > 0 else hi
            hs += [p.masonry_window(b, f + s * 1.9, z, 1.1, 1.9, ((2, 2), (2, 2)), "shade40", lit=False) for z in (5.4,)]
            b.sheet("Brick", rect(lo, hi, -1.5, body), hs, 0, 0.0, [("Brick", 0.7), ("Brick", 4.8)])
            b.sheet("Brick", rect(*sorted((f, f + s * 0.35)), body, 10.05), (), 0)
            for i in range(5):
                u = f + s * (4.4 + i * 4.0)
                b.box("Brick", u - 0.3, u + 0.3, -0.18, 0, -1.0, body - 0.5, "+y-z")
            b.box("Stonework", lo, hi, -0.08, 0.3, body, body + 0.14, "")
            p.jar_lamp(b, (4.5 if s > 0 else -4.5) + 1.1, 2.5)
            p.downpipe(b, (Y1 - 0.5) * s, -0.1, body - 0.05, -0.05, mat="Zinc", r=0.05)
            if s < 0:
                p.meter_and_mast(b, hi - 0.9, 1.6, 6.4)
    with b.at(0, Y1, 0, 180):
        d1 = p.door(b, -3.6, G, 1.6, 2.15, "plank", "Door", casing=0.08, head=False)
        b.sheet("Brick", rect(-X, X, -1.5, body), [d1], 0, 0.0, [("Brick", 0.7), ("Brick", 4.8)])
        b.box("Stonework", -X, X, -0.08, 0.3, body, body + 0.14, "")
        p.jar_lamp(b, -2.5, 2.5)
        for s in (-0.22, 0.22):
            b.tube("Ironwork", [(3.5 + s, -0.18, 1.8), (3.5 + s, -0.18, body + 0.9), (3.5 + s, 0.3, body + 0.9)], 0.02, 3, False)
        for i in range(17):
            b.tube("Ironwork", [(3.28, -0.18, 2.0 + i * 0.42), (3.72, -0.18, 2.0 + i * 0.42)], 0.012, 3, False)
    b.face("Tar", [(-X, Y0 + 0.35, body - 0.1), (X, Y0 + 0.35, body - 0.1), (X, Y1, body - 0.1), (-X, Y1, body - 0.1)], out=(0, 0, 1))
    back = [(X, body - 0.1), (X, 10.05), (3.1, 10.05), (3.1, 10.65), (1.5, 10.65), (1.5, top), (-1.5, top), (-1.5, 10.65), (-3.1, 10.65), (-3.1, 10.05), (-X, 10.05), (-X, body - 0.1)]
    b.face("Tar", [(x, Y0 + 0.35, z) for x, z in back], out=(0, 1, 0))
    b.box("Zinc", -1.6, 1.6, 2.0, 4.6, body - 0.1, body + 1.3, "-z")
    b.lathe("Zinc", [(0.3, body - 0.1), (0.3, body + 0.9), (0.45, body + 0.95), (0.0, body + 1.3)], 4.0, -4.0, 8, caps=False)
    b.solid(-X, X, Y0 + 1.7, Y1, -1.5, body + 0.5)
    b.solid(-X, -lob, Y0, Y0 + 1.7, -1.5, 9.5)
    b.solid(lob, X, Y0, Y0 + 1.7, -1.5, 9.5)
    b.solid(-lob, lob, Y0, Y0 + 1.7, 3.2, 9.5)
    b.solid(-3.6, 3.6, Y0 - 1.9, Y0, z0, z1)
    b.solid(-0.25, 0.25, Y0 - 1.3, Y0, 5.0, 12.2)
