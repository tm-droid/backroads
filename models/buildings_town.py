"""Places to eat, sleep and shop."""
import math

import buildings_parts as p
from buildings_kit import rect


def stool(b, x, y, z, seat="Accent"):
    b.lathe("Zinc", [(0.17, z), (0.04, z + 0.05), (0.035, z + 0.62)], x, y, 7, caps=False)
    b.lathe(seat, [(0.10, z + 0.62), (0.185, z + 0.64), (0.185, z + 0.70), (0.0, z + 0.72)], x, y, 9, caps=False)


def diner(b):
    """Stainless dining car set on a block foundation about 1953, with a tiled entry and a block kitchen built on behind."""
    X, F0, B0, F = 8.02, -3.20, 0.95, 0.62  # half length, front, back, floor
    b.colour("Trim", (222, 222, 216))
    b.colour("Fascia", (150, 30, 28))
    b.colour("Door", (150, 152, 152))
    b.colour("Room", (214, 204, 178))
    b.colour("Block", (220, 214, 196))
    b.colour("BrickPaint", (142, 44, 38))  # glazed tile
    b.same = {"Deck": "Stonework"}
    v0, v1, VY = -0.15, 2.05, -4.16  # entry
    kx, ky, H = 6.6, 4.16, 3.22  # kitchen
    cy, hy = (F0 + B0) / 2, (B0 - F0) / 2
    R, arc = 0.62, 4

    def ring(o):
        """Outline of the car, o inside its skin: front left round to front right, then the back."""
        r, q = max(R - o, 0.02), []
        x, y = X - o, hy - o
        for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for i in range(arc + 1):
                a = math.radians(a0 + 90 * i / arc)
                q.append((sx * (x - r) + r * math.cos(a), cy + sy * (y - r) + r * math.sin(a)))
            if (sx, sy) == (-1, -1):
                q += [(v0, cy - y), (v1, cy - y)]
        return q

    N = len(ring(0))

    def loft(mat, o0, z0, o1, z1, back=True, entry=True):
        """Skin between two outlines at two heights, all the way round."""
        a, c = ring(o0), ring(o1)
        for i in range(N):
            j = (i + 1) % N
            if not entry and abs(a[i][0] - v0) < 0.01 and abs(a[j][0] - v1) < 0.01:
                continue
            far = math.hypot(a[i][0] - a[j][0], a[i][1] - a[j][1]) > 1.2
            if not back and far and min(a[i][1], a[j][1]) > 0:  # behind, only what sticks out past the kitchen
                for s, k in ((1, i), (-1, j)):
                    q = [(*a[k], z0), (s * kx, a[k][1], z0), (s * kx, c[k][1], z1), (*c[k], z1)]
                    b.face(mat, q if s > 0 else [q[1], q[0], q[3], q[2]])
                continue
            b.face(mat, [(*a[i], z0), (*a[j], z0), (*c[j], z1), (*c[i], z1)], smooth=not far)

    b.part("Car")
    loft("Block", 0.10, -1.5, 0.10, F - 0.10, back=False, entry=False)
    loft("Ironwork", 0.10, F - 0.10, 0.0, F - 0.10, back=False, entry=False)
    loft("Ironwork", 0.0, F - 0.10, 0.0, F - 0.04, back=False, entry=False)
    z, h = F - 0.04, 0.082  # fluted skirt
    for i in range(9):
        loft("Stainless", 0.0, z, -0.022, z + h / 2, back=False, entry=False)
        loft("Stainless", -0.022, z + h / 2, 0.0, z + h, back=False, entry=False)
        z += h
    sill, head = z + 0.05, 2.42
    loft("Zinc", 0.0, z, -0.03, z + 0.01, back=False, entry=False)
    loft("Zinc", -0.03, z + 0.01, -0.03, sill, back=False, entry=False)
    # window band: steel posts between panes on the straights, plain curved steel at the corners
    def windows(x0, x1, n):
        w = (x1 - x0) / n
        holes = [rect(x0 + i * w + 0.045, x0 + (i + 1) * w - 0.045, sill + 0.05, head - 0.05) for i in range(n)]
        b.sheet("Zinc", rect(x0, x1, sill, head), holes, 0)
        for (a, d), _, (c, e), _ in holes:
            p.lining(b, "Zinc", a, c, d, e, 0, 0.05)
            b.face("WindowGlass", [(a, 0.05, d), (c, 0.05, d), (c, 0.05, e), (a, 0.05, e)], out=(0, -1, 0))
            p.bar(b, "Zinc", a, c, e - 0.42, e - 0.39, 0.04)
        for i in range(n + 1):
            p.bar(b, "Stainless", max(x0, x0 + i * w - 0.03), min(x1, x0 + i * w + 0.03), sill, head, -0.006)

    with b.at(0, F0, 0):
        windows(-X + R, v0, 7)
        windows(v1, X - R, 5)
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, cy, 0, turn):
            windows(-hy + R, hy - R, 3)
    for sx in (-1, 1):
        for yc, sy in ((F0 + R, -1), (B0 - R, 1)):
            pts = [(sx * (X - R + R * math.cos(math.pi / 2 * i / arc)), yc + sy * R * math.sin(math.pi / 2 * i / arc)) for i in range(arc + 1)]
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                b.face("Stainless", [(xa, ya, sill), (xb, yb, sill), (xb, yb, head), (xa, ya, head)], out=(sx, sy, 0), smooth=True)
        b.face("Stainless", [(sx * kx, B0, sill), (sx * (X - R), B0, sill), (sx * (X - R), B0, head), (sx * kx, B0, head)], out=(0, 1, 0))
    # above the glass: steel, two red enamel stripes, a rolled eave
    e = head
    for m, up, o in (("Stainless", 0.10, 0), ("Fascia", 0.17, 0), ("Stainless", 0.05, 0), ("Fascia", 0.05, 0), ("Stainless", 0.08, 0)):
        loft(m, o, e, o, e + up)
        e += up
    loft("Zinc", 0.0, e, -0.10, e + 0.02)
    loft("Zinc", -0.10, e + 0.02, -0.10, e + 0.09)
    prof = [(-0.10, e + 0.09), (0.25, e + 0.30), (0.75, e + 0.52), (1.35, e + 0.67), (hy - 0.03, e + 0.72)]
    for (o0, z0), (o1, z1) in zip(prof, prof[1:]):
        loft("Tin", o0, z0, o1, z1)
    top = prof[-1][1]
    for x in (-5.4, -1.8, 5.2):  # roof vents
        b.lathe("Zinc", [(0.14, top - 0.1), (0.14, top + 0.16), (0.24, top + 0.18), (0.0, top + 0.32)], x, cy + 0.3, 8, caps=False)

    b.part("Inside")
    i0, i1, floor = F0 + 0.06, B0 - 0.05, F
    b.face("Lino", [(x, y, floor) for x, y in ring(0.08)], out=(0, 0, 1))
    b.face("Trim", [(x, y, 2.62) for x, y in ring(0.08)], out=(0, 0, -1))
    loft("Room", 0.07, floor, 0.07, sill, entry=False)  # lining, or one could look out through the far side
    loft("Room", 0.07, head, 0.07, 2.62)
    q = [v for v in ring(0.07) if v[1] > B0 - R - 0.01]
    for v, w in zip(q, q[1:] + q[:1]):
        b.face("Room", [(*v, sill), (*w, sill), (*w, head), (*v, head)])
    c0, c1 = -5.6, 4.9  # counter, its stools, steel back bar with pie case, urns and the hatch
    b.box("Fascia", c0, c1, -1.42, -0.98, floor, floor + 0.98, "-z+z")
    b.box("Trim", c0 - 0.05, c1 + 0.05, -1.60, -0.95, floor + 0.98, floor + 1.03, "-z")
    b.box("Zinc", c0 - 0.05, c1 + 0.05, -1.61, -1.60, floor + 0.97, floor + 1.035, "+y")
    for i in range(12):
        stool(b, c0 + 0.45 + i * 0.86, -1.95, floor)
    b.box("Stainless", c0, c1, i1 - 0.62, i1, floor, floor + 0.95, "+y-z")
    b.box("Stainless", c0, -1.2, i1 - 0.10, i1, floor + 0.95, 2.05, "+y-z")
    for x in (-4.6, -4.15, 1.6):
        b.lathe("Zinc", [(0.15, floor + 0.95), (0.15, floor + 1.45), (0.05, floor + 1.55), (0.0, floor + 1.56)], x, i1 - 0.34, 8, caps=False)
    b.face("Dark", [(-0.9, i1 - 0.012, floor + 1.02), (0.9, i1 - 0.012, floor + 1.02), (0.9, i1 - 0.012, 1.98), (-0.9, i1 - 0.012, 1.98)], out=(0, -1, 0))
    b.face("Stock", [(2.2, i1 - 0.25, floor + 1.0), (4.7, i1 - 0.25, floor + 1.0), (4.7, i1 - 0.25, floor + 1.62), (2.2, i1 - 0.25, floor + 1.62)], out=(0, -1, 0))
    with b.at(0, i1, 0):
        for x in (-3.4, 1.15, 3.1):
            p.place(b, "menu", x - 0.45, 2.0 if x > 0 else 1.75, -0.015 if x > 0 else -0.13, scale=0.72)
    for x in (-7.2, 5.7, 6.95):  # booths at the ends
        for s in (-1, 1):
            b.box("Accent", x + s * 0.55 - 0.07, x + s * 0.55 + 0.07, i0 + 0.15, -1.75, floor, floor + 1.05, "-z-y")
        b.box("Trim", x - 0.32, x + 0.32, i0 + 0.12, -1.75, floor + 0.72, floor + 0.76)
    for x in (-6, -3, 0, 3, 6):
        p.tube_light(b, x - 0.7, x + 0.7, -1.9, 2.61)
    for x in (-5.0, 0.4, 5.4):
        b.light(x, -2.0, 2.3, 7.5, (255, 236, 200))

    b.part("Entry")
    vm, vh = (v0 + v1) / 2, 3.02
    with b.at(vm, VY, 0):
        w = (v1 - v0) / 2
        d = p.door(b, 0.38, F, 0.92, 2.06, "glass", "Door", casing=0, deep=0.05, lit=None)
        g = rect(-w + 0.16, -0.24, 1.42, 2.62)
        b.sheet("BrickPaint", rect(-w, w, -1.5, vh), [d, g], 0, 0.12)
        b.sheet("Room", rect(-w + 0.06, w - 0.06, F, vh), [rect(-0.08, 0.84, F, F + 2.06), g], 0.07)
        p.pane(b, -w + 0.16, -0.24, 1.42, 2.62, 0.02, "Zinc", 0.045)
        p.lining(b, "BrickPaint", 0.38 - 0.46, 0.38 + 0.46, F, F + 2.06, 0, 0.05)
        p.place(b, "hours", 0.16, 1.62, 0.055)
        p.place(b, "open", -w + 0.18, 2.02, 0.045)
    for s, x in ((-1, v0), (1, v1)):
        with b.at(x, (VY + F0) / 2, 0, 90 * s):
            q = (F0 - VY) / 2
            g = rect(-q + 0.18, q - 0.14, 1.42, 2.62)
            b.sheet("BrickPaint", rect(-q, q, -1.5, vh), [g], 0)
            b.sheet("Room", rect(-q, q, F, vh), [g], 0.06)
            p.pane(b, -q + 0.18, q - 0.14, 1.42, 2.62, 0.02, "Zinc", 0.045)
    b.face("Lino", [(v0, VY, F), (v1, VY, F), (v1, F0, F), (v0, F0, F)], out=(0, 0, 1))
    b.box("Fascia", v0 - 0.10, v1 + 0.10, VY - 0.04 + 0.02, F0, vh, vh + 0.24, "+y")
    b.box("Zinc", v0 - 0.12, v1 + 0.12, VY - 0.04, F0, vh + 0.24, vh + 0.29, "+y-z")
    p.place(b, "eat", vm - 0.38, vh + 0.40, VY + 0.35)
    b.box("Zinc", vm - 0.41, vm + 0.41, VY + 0.35, VY + 0.47, vh + 0.37, vh + 0.85, "-y")
    b.light(vm, VY + 0.5, 2.7, 4.0)
    b.lathe("LampWarm", [(0.0, vh - 0.10), (0.12, vh - 0.05), (0.14, vh)], vm, VY + 0.5, 8, caps=False)
    # steps to the door along the front, with a steel rail
    x0, x1 = vm + 0.38 - 0.62, v1 + 0.10
    b.box("Stonework", x0, x1, -4.20, VY, -0.6, F - 0.02, "+y-z")
    for i, z in enumerate((0.40, 0.20)):
        b.box("Stonework", x1, x1 + 0.30 * (i + 1), -4.20, F0 - 0.02, -0.6 + i * 0.01, z, "-x+y-z")

    for x in (x1 - 0.06, x1 + 0.56):
        b.tube("Zinc", [(x, -4.12, 0.1), (x, -4.12, F + 0.86 if x < x1 else 1.10)], 0.02, 4, False)
    b.tube("Zinc", [(x0 + 0.05, -4.12, F + 0.86), (x1 - 0.06, -4.12, F + 0.86), (x1 + 0.56, -4.12, 1.08)], 0.022, 4, False)

    b.part("Sign")  # long board on legs along the roof
    zs = 4.02
    for x in (-5.35, -2.45):
        b.box("Ironwork", x - 0.04, x + 0.04, F0 + 0.62, F0 + 0.70, 3.0, zs + 0.72, "-z")
        b.tube("Ironwork", [(x, F0 + 0.70, zs + 0.5), (x, F0 + 1.55, 3.45)], 0.02, 3, False)
    with b.at(-3.9, F0 + 0.60, 0):
        p.place(b, "diner", -1.8, zs)
        b.box("Zinc", -1.84, 1.84, -0.012, 0.10, zs - 0.04, zs + 0.74, "-y")
    b.light(-3.9, F0 - 0.4, zs + 0.2, 4.0, (255, 170, 130))

    b.part("Kitchen")
    with b.at(0, ky, 0, 180):
        holes = [p.door(b, 1.8, 0.30, 0.95, 2.05, "plank", "Trim", casing=0.07, head=False), p.barn_sash(b, 4.6, 1.7, 1.1, 0.8, (3, 2)), p.barn_sash(b, -0.6, 1.9, 0.8, 0.6, (2, 2), lit=True)]
        b.sheet("Block", rect(-kx, kx, -1.5, H), holes, 0, 0.16)
        p.jar_lamp(b, 2.62, 2.25)
        b.box("Stonework", 1.15, 2.45, -0.04, 0, -0.5, 0.28, "+y-z")
        b.box("Zinc", -3.4, -2.7, -0.03, 0, 1.9, 2.5, "+y")  # kitchen fan
        b.face("Grille", [(-3.33, -0.034, 1.97), (-2.77, -0.034, 1.97), (-2.77, -0.034, 2.43), (-3.33, -0.034, 2.43)], out=(0, -1, 0))
        p.downpipe(b, 5.9, -0.06, H - 0.02, -0.02, mat="Zinc", kick=0.02)
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * kx, (B0 + ky) / 2, 0, turn):
            q = (ky - B0) / 2
            holes = [p.barn_sash(b, 0.2, 1.7, 1.1, 0.8, (3, 2), lit=s > 0)]
            b.sheet("Block", rect(-q, q, -1.5, H), holes, 0, 0.16)
            if s < 0:
                p.meter_and_mast(b, -0.95, 1.5, 3.2)
            else:
                p.cylinder_tank(b, 1.1, -0.24, 0.05, 0.19)
                p.cylinder_tank(b, -0.8, -0.24, 0.05, 0.19)
    b.box("Trim", -kx - 0.06, kx + 0.06, B0, ky + 0.02, H - 0.04, H + 0.12, "-y-z+z")
    b.face("Tar", [(-kx, B0 - 0.2, H + 0.10), (kx, B0 - 0.2, H + 0.10), (kx, ky, H + 0.10), (-kx, ky, H + 0.10)], out=(0, 0, 1))
    b.box("Zinc", -3.9, -2.9, 2.2, 3.2, H + 0.1, H + 0.75, "-z")
    b.lathe("Zinc", [(0.30, H + 0.75), (0.34, H + 0.95), (0.0, H + 1.12)], -3.4, 2.7, 9, caps=False)
    b.tube("Zinc", [(2.0, 2.4, H), (2.0, 2.4, 4.70)], 0.10, 7, False)
    b.lathe("Zinc", [(0.19, 4.66), (0.0, 4.80)], 2.0, 2.4, 7, caps=False)
    p.bin_can(b, 7.05, 3.7)
    p.bin_can(b, 7.55, 3.5)
    b.solid(-X, X, F0, B0, -1.5, 3.6)
    b.solid(v0, v1, VY, F0, -1.5, 3.2)
    b.solid(-kx, kx, B0, ky, -1.5, 3.3)
