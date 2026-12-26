"""Farm buildings."""
import math

import buildings_parts as p
from buildings_kit import rect
from mathutils import Vector


def cupola(b, y, z, w=1.25, h=0.95):
    """Louvred ventilator on a ridge that runs along y, with a pyramid roof and a weathervane."""
    a = w / 2
    with b.at(0, y, 0):
        b.box("Trim", -a - 0.05, a + 0.05, -a - 0.05, a + 0.05, z - 0.55, z + 0.10, "-z")
        for turn in (0, 90, 180, 270):
            with b.at(0, 0, 0, turn):
                b.panels("Trim", -a, a, z + 0.10, z + h, -a, [(-a + 0.14, -0.05, z + 0.20, z + h - 0.10), (0.05, a - 0.14, z + 0.20, z + h - 0.10)], 0.04, 0.0, "Shutter")
        e, t = a + 0.20, z + h
        b.box("Trim", -e, e, -e, e, t, t + 0.08, "+z")
        apex = t + 0.62
        for sx, sy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            c = [(e * sx - e * sy, e * sy + e * sx), (e * sx + e * sy, e * sy - e * sx)]
            b.face("TinRust", [(c[0][0], c[0][1], t + 0.08), (c[1][0], c[1][1], t + 0.08), (0, 0, apex)], out=(sx, sy, 0.6))
        b.tube("Ironwork", [(0, 0, apex - 0.05), (0, 0, apex + 0.52)], 0.014, 5)
        b.lathe("Zinc", [(0.0, apex + 0.06), (0.05, apex + 0.10), (0.05, apex + 0.13), (0.0, apex + 0.17)], sides=7)
        v = apex + 0.36
        for s in (-1, 1):  # vane: an arrow with a horse on it
            f = lambda q: b.face("Ironwork", [(s * 0.004, y_, v + z_) for y_, z_ in q], out=(s, 0, 0))
            f([(-0.42, -0.008), (0.40, -0.008), (0.40, 0.010), (-0.42, 0.010)])
            f([(-0.42, -0.05), (-0.56, 0.0), (-0.42, 0.05)])
            f([(0.28, -0.06), (0.44, -0.06), (0.40, 0.0), (0.44, 0.06), (0.28, 0.06)])
            f([(-0.13, 0.09), (0.13, 0.08), (0.14, 0.16), (-0.12, 0.16)])
            f([(-0.12, 0.13), (-0.12, 0.16), (-0.18, 0.25), (-0.27, 0.21), (-0.26, 0.18), (-0.19, 0.18)])
            for u in (-0.12, 0.09):
                f([(u, 0.01), (u + 0.025, 0.01), (u + 0.035, 0.10), (u, 0.10)])
            f([(0.12, 0.14), (0.20, 0.05), (0.17, 0.04), (0.10, 0.12)])


def lightning_rod(b, y, z):
    b.tube("Ironwork", [(0, y, z - 0.05), (0, y, z + 0.72)], [0.012, 0.004], 4)
    b.lathe("Accent", [(0.0, z + 0.22), (0.05, z + 0.26), (0.05, z + 0.30), (0.0, z + 0.34)], 0, y, 7)
    for s in (-1, 1):
        b.tube("Ironwork", [(s * 0.13, y, z - 0.12), (0, y, z + 0.16)], 0.007, 3, False)


def bale(b, x, y, z, turn=0, size=(0.95, 0.46, 0.38)):
    w, d, h = (s / 2 for s in size)
    with b.at(x, y, z, turn):
        b.box("Hay", -w, w, -d, d, 0, h * 2, "-z")
        for u in (-w * 0.45, w * 0.45):
            b.box("Timber", u - 0.006, u + 0.006, -d - 0.004, d + 0.004, 0, h * 2 + 0.004, "-z-x+x")


def barn(b):
    """Gable-front bank barn, about 1884: boards on a rubble base, a stone ramp to the threshing floor, stable below."""
    b.same = {"Letters": "Trim", "Shutter": "Bits:louvre_white"}
    b.colour("Trim", (214, 208, 196))
    F, X, Y0, Y1 = 2.0, 6.30, -7.45, 12.45
    L, cy = Y1 - Y0, (Y0 + Y1) / 2
    roof = p.Gable(L, 2 * X, 6.55, 0.72, eave=0.39, rake=0.40, thick=0.12, board=0.20)
    bands = [("Fieldstone", F)]
    b.ground = F
    rng = b.rng

    def sag(v):  # a hundred years of snow
        k = max(0.0, min(1.0, (v.z - 7.2) / 4.0))
        t = max(-1.0, min(1.0, (v.y - cy) / (L / 2)))
        return Vector((v.x, v.y, v.z - k * (0.17 * (1 - t * t) + 0.03 * math.sin(v.y * 1.1))))

    b.warp = sag

    def gaps(where, holes):
        """Boards that have shrunk or gone: slots that show the dark inside."""
        for x, z, w, h in where:
            r = rect(x, x + w, z, z + h)
            p.room(b, x, x + w, z, z + h, 0.03, 0.22)
            for s, u in ((1, x), (-1, x + w)):
                b.face("Barnboard", [(u, 0, z), (u, 0.07, z), (u, 0.07, z + h), (u, 0, z + h)], out=(s, 0, 0))
            holes.append(r)

    b.part("Front")
    with b.at(0, Y0, 0):
        dw, dh = 4.7, 3.75
        opening = rect(-dw / 2, dw / 2, F, F + dh)
        holes = [opening]
        for x in (-4.55, 4.55):
            holes.append(p.barn_sash(b, x, 3.75, 0.85, 1.05, (3, 2), lit=x > 0))
        holes.append(p.barn_sash(b, -3.05, 7.15, 0.72, 0.85, (3, 2), broken=(1, 0)))
        holes.append(p.barn_sash(b, 3.05, 7.15, 0.72, 0.85, (3, 2)))
        hz0, hz1 = 7.0, 8.75
        gaps([(-5.62, 4.95, 0.035, 0.95), (3.72, 5.95, 0.03, 0.7), (1.62, 8.9, 0.035, 0.6), (-1.95, 6.1, 0.10, 0.75)], holes)
        b.sheet("Barnboard", roof.end_wall(-1.5), holes, 0, 0.10, bands)
        for s, u in ((1, -dw / 2), (-1, dw / 2)):
            b.box("Trim", *sorted((u, u - s * 0.02)), -0.02, 0.16, F, F + dh, "+y-z+z")
        b.face("Trim", [(-dw / 2, 0, F + dh), (dw / 2, 0, F + dh), (dw / 2, 0.16, F + dh), (-dw / 2, 0.16, F + dh)], out=(0, 0, -1))
        # threshing floor behind the doors
        for args in (("Deck", [(-dw / 2 - 1, -0.02, F), (dw / 2 + 1, -0.02, F), (dw / 2 + 1, 4.2, F), (-dw / 2 - 1, 4.2, F)], (0, 0, 1)),
                     ("WindowDark", [(-dw / 2 - 1, 4.2, F), (dw / 2 + 1, 4.2, F), (dw / 2 + 1, 4.2, F + dh + 0.5), (-dw / 2 - 1, 4.2, F + dh + 0.5)], (0, -1, 0)),
                     ("WindowDark", [(-dw / 2 - 1, 0.16, F), (-dw / 2 - 1, 4.2, F), (-dw / 2 - 1, 4.2, F + dh + 0.5), (-dw / 2 - 1, 0.16, F + dh + 0.5)], (1, 0, 0)),
                     ("WindowDark", [(dw / 2 + 1, 0.16, F), (dw / 2 + 1, 4.2, F), (dw / 2 + 1, 4.2, F + dh + 0.5), (dw / 2 + 1, 0.16, F + dh + 0.5)], (-1, 0, 0)),
                     ("WindowDark", [(-dw / 2 - 1, 0.16, F + dh + 0.5), (dw / 2 + 1, 0.16, F + dh + 0.5), (dw / 2 + 1, 4.2, F + dh + 0.5), (-dw / 2 - 1, 4.2, F + dh + 0.5)], (0, 0, -1))):
            b.face(args[0], args[1], out=args[2])
        b.box("Deck", 0.42, 0.64, 2.2, 2.42, F, F + dh + 0.5, "-z+z")
        for i in range(5):  # hay stacked at the back
            for j in range(3 - (i in (0, 4))):
                bale(b, -1.6 + i * 0.98 + rng.uniform(-0.03, 0.03), 3.4, F + j * 0.38, rng.uniform(-3, 3))
        # sliding doors on a hooded track; the right one stands open a little
        y = -0.12
        p.plank_door(b, -2.52, -0.03, F + 0.04, F + dh + 0.10, y, brace="x")
        p.plank_door(b, 0.85, 3.34, F + 0.04, F + dh + 0.10, y, brace="x")
        z = F + dh + 0.12
        b.box("Ironwork", -2.65, 4.95, y - 0.02, y + 0.05, z, z + 0.06, "+y")
        b.face("TinRust", [(-2.75, y - 0.13, z + 0.09), (5.05, y - 0.13, z + 0.09), (5.05, 0, z + 0.24), (-2.75, 0, z + 0.24)], out=(0, -0.5, 1))
        b.face("Trim", [(-2.75, y - 0.13, z + 0.02), (5.05, y - 0.13, z + 0.02), (5.05, y - 0.13, z + 0.09), (-2.75, y - 0.13, z + 0.09)], out=(0, -1, 0))
        b.face("Trim", [(-2.75, y - 0.13, z + 0.085), (5.05, y - 0.13, z + 0.085), (5.05, 0, z + 0.235), (-2.75, 0, z + 0.235)], out=(0, 0, -1))
        for u, s in ((-2.75, -1), (5.05, 1)):
            b.face("Trim", [(u, y - 0.13, z + 0.02), (u, y - 0.13, z + 0.09), (u, 0, z + 0.24), (u, 0, z + 0.02)], out=(s, 0, 0))
        for u in (-2.2, -0.35, 1.17, 3.02):
            b.box("Ironwork", u - 0.03, u + 0.03, y - 0.035, y - 0.026, z - 0.35, z + 0.03, "+y")
        # hay door, beam, pulley and rope
        for a, c in ((-0.78, -0.01), (0.01, 0.78)):
            p.plank_door(b, a, c, hz0, hz1, -0.055, wide=0.10, thick=0.05, brace="z")
        b.box("Trim", -0.92, 0.92, -0.075, 0, hz1 + 0.01, hz1 + 0.13, "+y")
        for s in (-1, 1):
            for zz in (hz0 + 0.3, hz1 - 0.3):
                b.box("Ironwork", *sorted((s * 0.80, s * 0.42)), -0.095, -0.083, zz - 0.02, zz + 0.02, "+y")
        bz = 10.05
        b.box("Deck", -0.09, 0.09, -1.35, 0, bz, bz + 0.20, "+y")
        for s in (-1, 1):
            b.tube("Deck", [(0, -0.95, bz + 0.02), (s * 0.55, -0.02, bz - 0.35)], 0.045, 4, False)
        b.tube("Ironwork", [(0, -1.22, bz), (0, -1.22, bz - 0.12)], 0.012, 4)
        with b.at(-0.035, -1.22, bz - 0.20, 90, 90):
            b.lathe("Ironwork", [(0.09, -0.035), (0.09, 0.035)], sides=8)
        b.tube("Hay", [(0.0, -1.31, bz - 0.2), (0.0, -1.31, 7.62)], 0.013, 4, False)
        b.tube("Ironwork", [(0, -1.31, 7.64), (0, -1.31, 7.50), (0.05, -1.31, 7.40), (0.0, -1.31, 7.33), (-0.06, -1.31, 7.39)], 0.012, 4)
        b.text("Letters", "1884", 0, 9.52, 0.34, -0.012, "Rockwell.ttc")
        p.gooseneck(b, 0.30, F + dh + 0.85, 0, 0.62)
        p.corner_boards(b, -X, X, F + 0.02, roof.soffit, 0.17)
        b.box("Trim", -X - 0.04, -dw / 2 - 0.02, -0.06, 0, F - 0.06, F + 0.10, "+y")
        b.box("Trim", dw / 2 + 0.02, X + 0.04, -0.06, 0, F - 0.06, F + 0.10, "+y")

    b.part("Sides")
    for s, turn in ((1, 90), (-1, 270)):
        with b.at(s * X, cy, 0, turn):
            h = L / 2
            holes = []
            for i, x in enumerate((-7.6, -4.6, 1.6, 4.2, 6.8) if s > 0 else (-7.8, -5.0, -2.2, 0.6, 3.4)):
                holes.append(p.barn_sash(b, x, 0.95, 0.80, 0.62, (3, 1) if i % 2 else (3, 2), lit=i in (1, 3), broken=(2, 0) if i == 2 and s > 0 else None))
            for x in (-6.2, 6.0):
                holes.append(p.barn_sash(b, x, 4.35, 0.80, 1.0, (3, 2)))
            gaps([(-3.4, 3.1, 0.035, 1.3), (2.35, 4.2, 0.13, 1.45), (3.9, 2.4, 0.03, 0.9), (-8.6, 4.8, 0.035, 1.1), (8.3, 3.4, 0.04, 1.6)], holes)
            if s > 0:  # stable door in two halves, the top one open
                x0, x1, z1 = -2.05, -0.85, 2.18
                holes.append(rect(x0 - 0.12, x1 + 0.12, 0.05, z1 + 0.16))
                p.room(b, x0, x1, 0.05, z1, 0.20, 1.2)
                p.lining(b, "Dark", x0, x1, 0.05, z1, 0.0, 0.25)
                b.box("Deck", x0 - 0.12, x1 + 0.12, -0.05, 0.22, z1, z1 + 0.18, "+y")
                for u in (x0 - 0.12, x1):
                    b.box("Trim", u, u + 0.12, -0.03, 0.20, 0.05, z1, "+y-z+z")
                p.plank_door(b, x0, x1, 0.08, 1.15, 0.02, wide=0.10)
                with b.at(x0 - 0.02, -0.03, 0, -168):
                    p.plank_door(b, 0, x1 - x0, 1.18, z1 - 0.02, 0.0, wide=0.10)
                b.face("Concrete", [(x0 - 0.4, -0.42, 0.03), (x1 + 0.4, -0.42, 0.03), (x1 + 0.4, 0.2, 0.06), (x0 - 0.4, 0.2, 0.06)], out=(0, 0, 1))
                bale(b, 0.15, -0.21, 0.0, 0)
                bale(b, 0.20, -0.21, 0.38, 0)
                p.jar_lamp(b, -0.30, 2.42, -0.02)
            else:  # wide sliding stable door
                holes.append(rect(6.0, 8.2, 0.05, 2.25))
                p.lining(b, "Fieldstone", 6.0, 8.2, 0.05, 2.25, 0, 0.2)
                p.room(b, 6.0, 8.2, 0.05, 2.25, 0.2, 1.2)
                p.lining(b, "Dark", 6.0, 8.2, 0.05, 2.25, 0.0, 0.25)
                p.plank_door(b, 5.55, 7.80, 0.08, 2.34, -0.10, brace="z")
                b.box("Ironwork", 4.1, 8.3, -0.12, -0.05, 2.36, 2.42, "+y")
                b.box("Trim", 4.0, 8.4, -0.17, 0, 2.43, 2.50, "+y")
                p.meter_and_mast(b, -9.2, 1.45, 5.6)
            b.sheet("Barnboard", rect(-h, h, -1.5, 6.55), holes, 0, 0.10, bands)
            p.corner_boards(b, -h, h, F + 0.02, roof.soffit, 0.17)
            b.box("Trim", *((-0.70, h + 0.04) if s > 0 else (-h - 0.04, 5.45)), -0.06, 0, F - 0.06, F + 0.10, "+y")
            if s > 0:
                b.box("Trim", -h - 0.04, -2.20, -0.06, 0, F - 0.06, F + 0.10, "+y")
    b.part("Back")
    with b.at(0, Y1, 0, 180):
        holes = [p.barn_sash(b, x, 3.9, 0.85, 1.05, (3, 2)) for x in (-4.2, 4.2)]
        holes += [p.barn_sash(b, x, 0.95, 0.80, 0.62, (3, 2)) for x in (-4.6, 4.6)]
        holes.append(p.barn_sash(b, 0, 8.6, 0.72, 0.85, (3, 2)))
        gaps([(-2.7, 5.1, 0.13, 1.6), (1.4, 6.4, 0.035, 1.2), (3.0, 3.0, 0.035, 0.9)], holes)
        holes.append(rect(-1.5, 1.5, 0.05, 2.2))
        p.lining(b, "Fieldstone", -1.5, 1.5, 0.05, 2.2, 0, 0.2)
        p.room(b, -1.5, 1.5, 0.05, 2.2, 0.2, 1.4)
        p.lining(b, "Dark", -1.5, 1.5, 0.05, 2.2, 0.0, 0.25)
        b.box("Deck", -1.58, 1.58, -0.05, 0.22, 2.2, 2.42, "+y")
        p.plank_door(b, -1.5, -0.02, 0.10, 2.2, 0.0, wide=0.12)
        with b.at(1.5, -0.02, 0, 128):
            p.plank_door(b, 0, 1.48, 0.10, 2.18, 0.0, wide=0.12)
        p.plank_door(b, -1.0, 1.0, 5.0, 6.9, -0.055, brace="z")
        b.sheet("Barnboard", roof.end_wall(-1.5), holes, 0, 0.10, bands)
        p.corner_boards(b, -X, X, F + 0.02, roof.soffit, 0.17)

    b.part("Roof")
    with b.at(0, cy, 0, 90):
        roof.draw(b, roof="TinRust", frieze=0.0, ridge="TinRust", steps=10)
        n = 26
        xs = [-L / 2 - 0.30 + (L + 0.6) * i / n for i in range(n + 1)]
        for s in (-1, 1):
            yy = s * (X + roof.eave + 0.028)
            p.seams(b, "TinRust", xs, (yy, roof.z(yy)), (0, roof.top), 0.034, 0.015)
    cupola(b, cy - 0.6, roof.top + 0.05)
    for y in (Y0 + 0.6, cy + 4.6, Y1 - 0.6):
        lightning_rod(b, y, roof.top)
    b.tube("Ironwork", [(-X - 0.42, Y1 - 0.75, 6.30), (-X - 0.06, Y1 - 0.75, 5.9), (-X - 0.06, Y1 - 0.75, 0.0)], 0.008, 3, False)

    b.part("Ramp")
    y0, y1, w0, w1 = -12.88, Y0, 3.55, 2.75
    n = 5
    for i in range(n):
        ta, tb = i / n, (i + 1) / n
        ya, yb = y0 + (y1 - y0) * ta, y0 + (y1 - y0) * tb
        h = lambda t: -0.06 + 2.03 * (1.06 * t - 0.06 * t * t)
        wa, wb = w0 + (w1 - w0) * ta, w0 + (w1 - w0) * tb
        b.face("Farmyard", [(-wa, ya, h(ta)), (wa, ya, h(ta)), (wb, yb, h(tb)), (-wb, yb, h(tb))], out=(0, 0, 1), smooth=True)
        for s in (-1, 1):
            t = 0.38
            top = lambda q: h(q) + 0.10 + 0.05 * ((round(q * n) * 7 + 3) % 4 - 1.5) / 1.5
            if i == n - 1:
                b.face("Fieldstone", [(s * wb, yb, F - 0.1), (s * (wb + t), yb, F - 0.1), (s * (wb + t), yb, top(tb)), (s * wb, yb, top(tb))], out=(0, 1, 0))
            b.face("Fieldstone", [(s * (wa + t), ya, -1.5), (s * (wb + t), yb, -1.5), (s * (wb + t), yb, top(tb)), (s * (wa + t), ya, top(ta))], out=(s, 0, 0))
            b.face("Fieldstone", [(s * wa, ya, top(ta)), (s * (wa + t), ya, top(ta)), (s * (wb + t), yb, top(tb)), (s * wb, yb, top(tb))], out=(0, 0, 1))
            b.face("Fieldstone", [(s * wa, ya, h(ta) - 0.05), (s * wb, yb, h(tb) - 0.05), (s * wb, yb, top(tb)), (s * wa, ya, top(ta))], out=(-s, 0, 0))
            if not i:
                b.face("Fieldstone", [(s * wa, ya, -1.5), (s * (wa + t), ya, -1.5), (s * (wa + t), ya, top(ta)), (s * wa, ya, top(ta))], out=(0, -1, 0))
    b.face("Farmyard", [(-w0, y0, -1.5), (w0, y0, -1.5), (w0, y0, -0.06), (-w0, y0, -0.06)], out=(0, -1, 0))

    b.solid(-X, X, Y0, Y1, -1.5, 8.5)
    for i in range(4):  # the ramp as four steps a car or player rides over
        ya = -12.2 + i * 1.19
        b.solid(-3.2, 3.2, ya, Y0, -1.5, 0.25 + i * 0.5)


def silo(b):
    """Concrete stave silo, about 1955: tall slabs held by steel hoops, a tin dome, a covered chute and the blower pipe."""
    R, top, n = 2.05, 15.55, 20
    y0 = -0.12
    at = lambda i, r=R: (r * math.cos(2 * math.pi * i / n), y0 + r * math.sin(2 * math.pi * i / n))
    b.ground = 0.25
    for z0, z1 in ((-1.5, 0.25), (0.25, 0.80), (0.80, 5.0), (5.0, 10.2), (10.2, top)):
        for i in range(n):
            (xa, ya), (xb, yb) = at(i), at(i + 1)
            u = [6 * i / n, 6 * (i + 1) / n]
            card = lambda k, z: (z / 2.25 + 0.03, u[k])  # the picture lies on its side
            b.face("Stave", [(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], out=(xa + xb, ya + yb - 2 * y0, 0), smooth=True, uv=[card(0, z0), card(1, z0), card(1, z1), card(0, z1)])
    # footing and hoops, closer together low down where the silage pushes hardest
    b.lathe("Stonework", [(R + 0.16, -1.5), (R + 0.16, 0.16), (R - 0.02, 0.20)], 0, y0, n, caps=False)
    z, step = 0.55, 0.50
    k = 0
    while z < top - 0.2:
        for i in range(n):
            (xa, ya), (xb, yb) = at(i, R + 0.022), at(i + 1, R + 0.022)
            b.face("Zinc", [(xa, ya, z), (xb, yb, z), (xb, yb, z + 0.035), (xa, ya, z + 0.035)], out=(xa + xb, ya + yb - 2 * y0, 0), smooth=True)
        a = 0.7 + (k % 3) * 0.14  # lugs that tighten them, stepped round the side
        x, y = (R + 0.05) * math.cos(a - 1.9), y0 + (R + 0.05) * math.sin(a - 1.9)
        b.box("Zinc", x - 0.07, x + 0.07, y - 0.05, y + 0.05, z - 0.02, z + 0.055, "+y")
        z += step
        step = min(0.86, step + 0.022)
        k += 1
    # dome: sheets with ribs
    prof = [(R + 0.10, top - 0.05), (R + 0.06, top + 0.10), (R * 0.90, top + 0.86), (R * 0.62, top + 1.48), (R * 0.26, top + 1.84), (0.0, top + 1.90)]
    for (ra, za), (rb, zb) in zip(prof, prof[1:]):
        for i in range(n):
            (xa, ya), (xb, yb), (xc, yc), (xd, yd) = at(i, ra), at(i + 1, ra), at(i + 1, rb), at(i, rb)
            b.face("Tin", [(xa, ya, za), (xb, yb, za), (xc, yc, zb), (xd, yd, zb)], out=(xa + xb, ya + yb - 2 * y0, 0.5), smooth=True)
            if i % 2 == 0 and rb > 0.3:
                for w in (-0.05, 0.05):
                    p1, p2, p3, p4 = at(i, ra + 0.035), at(i + w, ra), at(i + w * 0.8, rb), at(i, rb + 0.035)
                    b.face("Tin", [(*p2, za), (*p1, za + 0.02), (*p4, zb + 0.02), (*p3, zb)], out=(-w * p1[1] * 20 + p1[0] * 0.2, w * p1[0] * 20 + p1[1] * 0.2, 0.3))
    for i in range(n):  # underside of the eave
        (xa, ya), (xb, yb), (xc, yc), (xd, yd) = at(i, R + 0.10), at(i + 1, R + 0.10), at(i + 1, R - 0.02), at(i, R - 0.02)
        b.face("Zinc", [(xa, ya, top - 0.05), (xb, yb, top - 0.05), (xc, yc, top - 0.02), (xd, yd, top - 0.02)], out=(0, 0, -1))
    b.lathe("Zinc", [(0.30, top + 1.82), (0.30, top + 2.05), (0.36, top + 2.06), (0.0, top + 2.25)], 0, y0, 10, caps=False)
    # covered chute up the front, over the unloading doors, with a dormer at its head
    cw, cd = 0.42, 0.52
    f = y0 - R
    arc = [(-cw, f + 0.10), (-cw, f - cd * 0.45), (-cw * 0.62, f - cd * 0.88), (0, f - cd), (cw * 0.62, f - cd * 0.88), (cw, f - cd * 0.45), (cw, f + 0.10)]
    foot, head = 2.35, top + 0.35
    for (xa, ya), (xb, yb) in zip(arc, arc[1:]):
        b.face("Tin", [(xa, ya, foot), (xb, yb, foot), (xb, yb, head), (xa, ya, head)], out=(xa + xb, (ya + yb) / 2 - f - 0.1, 0), smooth=True)
        b.face("Tin", [(xa, ya, head), (xb, yb, head), (xb * 0.6, f + 0.9, head + 0.62), (xa * 0.6, f + 0.9, head + 0.62)], out=(xa + xb, -0.3, 1))
    b.face("Dark", [(x, y, foot + 0.02) for x, y in arc], out=(0, 0, -1))
    for i in range(1, 7):  # joints between its sheets
        z = foot + (head - foot) * i / 7
        for (xa, ya), (xb, yb) in zip(arc, arc[1:]):
            k = 1.03
            b.face("Zinc", [(xa * k, (ya - f) * k + f, z), (xb * k, (yb - f) * k + f, z), (xb * k, (yb - f) * k + f, z + 0.05), (xa * k, (ya - f) * k + f, z + 0.05)], out=(xa + xb, (ya + yb) / 2 - f, 0))
    # lowest doors and the ladder below the chute
    for z in (0.32, 1.02, 1.72):
        b.box("Planks", -0.30, 0.30, f - 0.05, f + 0.1, z, z + 0.62, "+y")
        b.box("Ironwork", -0.34, 0.34, f - 0.08, f - 0.05, z + 0.08, z + 0.12, "+y")
        b.box("Ironwork", -0.34, 0.34, f - 0.08, f - 0.05, z + 0.48, z + 0.52, "+y")
    # blower pipe: up the side, over the top and in at the dome
    a = 0.42
    px, py = (R + 0.30) * math.cos(a), y0 + (R + 0.30) * math.sin(a)
    qx, qy = 0.75 * math.cos(a), y0 + 0.75 * math.sin(a)
    b.tube("Zinc", [(px, py, 0.9), (px, py, top + 1.35), (px * 0.93, py * 0.93, top + 1.95), (px * 0.72, py * 0.72, top + 2.22), (qx, qy, top + 1.85)], 0.115, 7, False)
    b.tube("Zinc", [(px + 0.35, py + 0.05, 0.55), (px, py, 1.0)], [0.16, 0.12], 7)
    for z in (3.2, 6.4, 9.6, 12.8):
        b.box("Zinc", px - 0.20, px + 0.13, py - 0.14, py + 0.13, z, z + 0.05, "")
    b.tube("Zinc", [(0, y0, top + 2.2), (0, y0, 17.92)], 0.02, 3, False)
    b.solid(-1.65, 1.65, y0 - 1.65, y0 + 1.65, -1.5, 17.0)
    with b.at(0, y0, 0, 45):
        b.solid(-1.65, 1.65, -1.65, 1.65, -1.5, 16.6)
