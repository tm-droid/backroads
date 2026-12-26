"""Lamps, nose, number plates, cowl, wipers and the other small outside parts of the hatchback."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from cabin import foot_t
from hatchback_body import BONNET_PIVOT, GATE_PIVOT, LAMP_Y, NOSE_Z, TAIL_TOP, TAIL_X, TAIL_Y, gate_v, mv, seat_on
from hatchback_surf import ARCH_C, AXLE, BACK, FRONT, GATE, SCREEN, SIDE, around, bumper, gradient, house, mirrored, on_front, on_gate, on_rear, on_side, on_top, panel, plain, ring, screen_point, snap
from kit import box, join, obj
from sedan_kit import R, T, block, bolt, cord, grid_text, hoop, sheet, spin
from sedan_trim import bowl, shifted, thin, trimmed, well


def span(z, x0, y1=None, x1=None, front=True, sdf=plain):
    """Points at one height from x0 outwards, to x1 or round the corner to the flank at y1."""
    face = on_front if front else on_rear
    if x1 is not None:
        return face([(x, z) for x in np.linspace(x0, x1, max(2, int((x1 - x0) / 0.05) + 1))], sdf)
    a = around(z, y1, sdf, front, 14, 14)[::-1]
    a = a[a[:, 0] > x0 + 0.012]
    return np.vstack([face([(x0, z)], sdf), a])


def patch(z0, z1, x0, y1=None, x1=None, front=True, sdf=plain):
    """Outline of a lens between two heights."""
    lo, hi = span(z0, x0, y1, x1, front, sdf), span(z1, x0, y1, x1, front, sdf)
    zs = np.linspace(z0, z1, 5)[1:-1]
    far = np.vstack([span(z, x0, y1, x1, front, sdf)[-1] for z in zs])
    near_ = np.vstack([span(z, x0, y1, x1, front, sdf)[0] for z in zs])
    return np.vstack([lo, far, hi[::-1], near_[::-1]])


def fluted(name, mat_, quads, sdf):
    """Moulded ribs on the inside of a lens."""
    v, f = [], []
    for q in quads:
        b = len(v)
        v += [Vector(p) for p in q]
        f.append((b + 3, b + 2, b + 1, b))
    return obj(name, v, f, mat_, solid=-1)


FL, FH = 0.586, NOSE_Z - 0.006
LX, SPLIT = 0.388, 0.628


# ------------------------------------------------------------------ front lamps
def front_lamps():
    y1 = LAMP_Y + 0.004
    clear = patch(FL, FH, LX, x1=SPLIT - 0.002)
    corner = patch(FL, FH, SPLIT + 0.002, y1=y1)
    quads = []
    for i in range(12):  # upright flutes over the dipped beam, wide spreader bars over the main beam
        x = 0.512 + i * 0.0090
        quads.append(shifted(on_front([(x - 0.0009, FL + 0.010), (x + 0.0009, FL + 0.010), (x + 0.0009, FH - 0.012), (x - 0.0009, FH - 0.012)], plain), -0.0055, plain))
    for i in range(4):
        z = FL + 0.024 + i * 0.020
        quads.append(shifted(on_front([(0.405, z), (0.492, z), (0.492, z + 0.0018), (0.405, z + 0.0018)], plain), -0.0055, plain))
    lens = [panel("Lens", FRONT, clear, "GlassLens", sdf=plain, grid=(0.07, 0.07), deep=0.004, lift=-0.0012, gap=0.0008, hem=0.0018), fluted("Lens", "GlassLens", quads, plain)]
    lens = join("LampLens_R", lens)
    old = mirrored(lens, "LampLens_L")
    old.data.materials.clear()
    old.data.materials.append(bpy.data.materials["GlassLensOld"])
    # side lamp in the corner, clear, with its ribs
    park = panel("LampPark", FRONT, corner, "LampPark", sdf=plain, pts=[span(FL + (FH - FL) * k, SPLIT + 0.002, y1=y1) for k in (0.25, 0.5, 0.75)], deep=0.012, lift=-0.0012, gap=0.0008, hem=0.0018, side="PlasticBlack")
    ribs = []
    for i in range(7):
        z = FL + 0.013 + i * 0.0145
        q = thin(np.vstack([trimmed(span(z, SPLIT + 0.002, y1=y1), 0.010)[:1], trimmed(span(z, SPLIT + 0.002, y1=y1), 0.034)[1:]]))  # stop short of the flank
        ribs.append(sheet("rib", [[Vector(p) for p in shifted(q + (0, 0, s * 0.0010), -0.0022 if s else -0.0002, plain)] for s in (-1, 0, 1)], "LampPark", (0.6, 0.6, 0), 80))
    park = join("LampPark", [park] + ribs)
    join("LampPark", [park, mirrored(park, "pl")])
    # reflectors on the bumper ends, as sold here: amber in front, red behind
    for y, z, m in ((1.655, 0.420, "LensAmber"), (-1.640, 0.432, "LensRed")):
        o = on_side(ring([(y - 0.036, z - 0.014), (y + 0.036, z - 0.014), (y + 0.036, z + 0.014), (y - 0.036, z + 0.014)], 0.004, 0.05), bumper)
        mirrored(panel("SideReflector_R", SIDE, o, m, sdf=bumper, deep=0.006, lift=0.0030, gap=0, hem=0.0015), "SideReflector_L")
    # bezel with two dishes: main beam inside, dipped beam outside
    cells = {"LampHigh": (LX + 0.012, 0.496), "LampHead": (0.506, SPLIT - 0.012)}
    holes = {k: ring([(a, FL + 0.010), (b, FL + 0.010), (b, FH - 0.010), (a, FH - 0.010)], 0.020 if k == "LampHead" else 0.036, 0.09, 3) for k, (a, b) in cells.items()}
    bez = [panel("LampBezel", FRONT, clear, "Reflector", sdf=plain, holes=[on_front(h, plain) for h in holes.values()], grid=(0.2, 0.2), deep=0.002, lift=-0.022, gap=0, hem=0.001, rim=False), well("LampBezel", clear, FRONT, 0.003, 0.024, "PlasticBlack", plain)]
    bez.append(panel("LampBezel", FRONT, corner, "PlasticFaded", sdf=plain, grid=(0.2, 0.2), deep=0.002, lift=-0.018, gap=0, hem=0.001, rim=False))
    b = join("LampBezel_R", bez)
    mirrored(b, "LampBezel_L")
    for k, h in holes.items():
        dish, c = bowl(k, shifted(on_front(h, plain), -0.022, plain), 0.062, k)
        g = T(c) @ R(-90, "X")
        bulb = spin(k, [(0.010, 0), (0.010, 0.010), (0.0058, 0.012), (0.0054, 0.032), (0.003, 0.038), (0, 0.039)], g, k, 10)
        cap = spin(k, [(0, 0.052), (0.0080, 0.050), (0.0085, 0.041)], g, k, 10)
        r = join(k + "R", [dish, bulb, cap])
        join(k, [r, mirrored(r, k + "L")])
    # Flashers sunk into the bumper, amber
    def flasher(s):
        o = on_front(ring([(s * 0.432, 0.387), (s * 0.586, 0.387), (s * 0.586, 0.448), (s * 0.432, 0.448)], 0.009, 0.06), bumper)
        p = [panel("LampInd", FRONT, o, "LampInd", sdf=bumper, grid=(0.2, 0.2), deep=0.020, lift=-0.005, gap=0.0008, hem=0.002, side="PlasticBlack")]
        for i in range(9):
            x = s * (0.445 + i * 0.0160)
            p.append(fluted("LampInd", "LampInd", [shifted(on_front([(x - 0.0010, 0.393), (x + 0.0010, 0.393), (x + 0.0010, 0.442), (x - 0.0010, 0.442)][:: s], bumper), -0.0042, bumper)], bumper))
        return p

    join("LampIndR", flasher(1))
    join("LampIndL", flasher(-1))


def nose():
    """Painted panel between the lamps with one thin air slot; the real intake is in the bumper."""
    o = on_front(ring([(-LX + 0.008, FL - 0.008), (LX - 0.008, FL - 0.008), (LX - 0.008, NOSE_Z - 0.0035), (-LX + 0.008, NOSE_Z - 0.0035)], 0.006, 0.08))
    hole = on_front(ring([(-0.305, 0.618), (0.305, 0.618), (0.297, 0.660), (-0.297, 0.660)], 0.012, 0.07))
    parts = [panel("Grille", FRONT, o, "Paint", holes=[hole], grid=(0.09, 0.05), deep=0.028, gap=0.001, hem=0.003, side="PaintDark"), well("Grille", hole, FRONT, -0.0005, 0.045, "PlasticBlack")]
    for i, z in enumerate((0.6315, 0.6460)):
        q = on_front([(x, z) for x in np.linspace(-0.300, 0.300, 9)])
        parts.append(sheet("Grille", [[Vector((p[0], p[1] + dy, p[2] + dz)) for p in q] for dy, dz in ((-0.026, 0.0040), (-0.008, 0.0028), (-0.0045, 0.0), (-0.010, -0.0028))], "PlasticBlack", (0, 1, 0), 60))
    for x in np.linspace(-0.24, 0.24, 7):
        y = on_front([(x, 0.64)])[0][1]
        parts.append(box("Grille", (0.004, 0.014, 0.040), T((x, y - 0.022, 0.639)), "PlasticBlack", 0))
    parts.append(panel("Grille", FRONT, o, "Void", grid=(9, 9), deep=0.002, lift=-0.047, gap=0, hem=0.001, rim=False))
    join("Grille", parts)
    # intake: egg-crate bars, one of them snapped
    parts = [panel("Intake", FRONT, on_front(ring([(-0.375, 0.258), (0.375, 0.258), (0.385, 0.382), (-0.385, 0.382)], 0.014, 0.09), bumper), "Void", sdf=bumper, grid=(9, 9), deep=0.002, lift=-0.052, gap=0, hem=0.001, rim=False)]
    for i in range(3):
        z = 0.294 + i * 0.026
        for x0, x1 in ((-0.372, 0.372),) if i != 1 else ((-0.372, 0.118), (0.196, 0.372)):
            q = on_front([(x, z) for x in np.linspace(x0, x1, 9)], bumper)
            parts.append(sheet("Intake", [[Vector((p[0], p[1] + dy, p[2] + dz)) for p in q] for dy, dz in ((-0.040, 0.005), (-0.012, 0.0040), (-0.008, 0), (-0.012, -0.0040), (-0.040, -0.005))], "PlasticBlack", (0, 1, 0), 60))
    for x in (-0.28, -0.14, 0, 0.14, 0.28):
        y = on_front([(x, 0.32)], bumper)[0][1]
        parts.append(box("Intake", (0.007, 0.026, 0.108), T((x, y - 0.026, 0.320)), "PlasticBlack", 0))
    join("Intake", parts)


# ------------------------------------------------------------------ tail lamps
def tail_lamps():
    y1, x0 = TAIL_Y + 0.0035, TAIL_X + 0.002
    z0, z1 = 0.606, TAIL_TOP - 0.005
    cells = (("LampReverse", z0, 0.664, "LampReverse"), ("LampIndRear", 0.670, 0.736, "LampInd"), ("LampTail", 0.742, 0.806, "LampTail"), ("LampBrake", 0.812, z1, "LampBrake"))
    made = {}
    for nm, lo, hi, m in cells:
        o = patch(lo, hi, x0, y1=y1, front=False)
        across = [span(lo + (hi - lo) * k, x0, y1=y1, front=False) for k in (0.25, 0.5, 0.75)]
        parts = [panel(nm, BACK, o, m, sdf=plain, pts=across, deep=0.010, lift=0.0014, gap=0.0004, hem=0.0032, side="PlasticBlack")]
        n = int((hi - lo) / 0.0105)
        for i in range(1, n):
            z = lo + (hi - lo) * i / n
            q = thin(trimmed(span(z, x0, y1=y1, front=False), 0.008))
            parts.append(sheet(nm, [[Vector(p) for p in shifted(q + (0, 0, s * 0.0015), h, plain)] for s, h in ((-1, 0.0010), (0, 0.0020), (1, 0.0010))], m, (0.3, -1, 0), 80))
        a = join(nm, parts)
        made[nm] = (a, mirrored(a, nm + "_l"))
    for nm in ("LampReverse", "LampBrake", "LampTail"):
        join(nm, list(made[nm]))
    ir, il = made["LampIndRear"]
    join("LampIndR", [bpy.data.objects["LampIndR"], ir])
    join("LampIndL", [bpy.data.objects["LampIndL"], il])
    o = patch(0.602, TAIL_TOP - 0.0015, x0 - 0.0005, y1=y1 - 0.002, front=False)
    h = panel("TailHousing_R", BACK, o, "PlasticBlack", sdf=plain, grid=(0.045, 0.09), deep=0.010, lift=-0.0270, gap=0.0004, hem=0.002)
    mirrored(h, "TailHousing_L")


# ------------------------------------------------------------------ number plates
def plate(name, frame):
    """305 x 152 mm plate of the made-up county: a green ridge line over white, dark green figures."""
    w, h = 0.305, 0.152
    parts = [block(name, (w, h, 0.003), frame, "PlateWhite", 0.0012)]
    x = [-0.148, -0.110, -0.075, -0.040, -0.005, 0.030, 0.062, 0.100, 0.148]
    y = [0.040, 0.050, 0.045, 0.058, 0.047, 0.061, 0.050, 0.055, 0.044]
    n = len(x)
    parts.append(obj(name, [(a, b, 0.0019) for a, b in zip(x, y)] + [(a, 0.0725, 0.0019) for a in x], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], "PlateGreen", frame, solid=-1))
    parts.append(grid_text(name, "CORBIN COUNTY", 0.0135, frame @ T((0, 0.0645, 0.0024)), "PlateWhite"))
    t = grid_text(name, "BR 2618", 0.088, frame @ T((0, -0.010, 0.0024)), "PlateGreen", res=2)
    c = frame.inverted()
    for q in t.data.vertices:  # tall, narrow figures
        p = c @ q.co
        q.co = frame @ Vector((p.x * 0.72, -0.010 + (p.y + 0.010) * 1.02, p.z))
    parts.append(t)
    parts.append(grid_text(name, "HILLS  RIVERS  ROADS", 0.0095, frame @ T((0, -0.0640, 0.0024)), "PlateGreen"))
    parts += [bolt(name, frame @ T((sx * 0.0889, 0.0620, 0.0015)), 0.0045, 0.003, m) for sx, m in ((-1, "Rust"), (1, "Steel"))]
    return join(name, parts)


def plates():
    p = on_front([(0, 0.462)], bumper)[0]
    f = Matrix.Translation(p) @ R(180, "Z") @ R(90, "X") @ R(-1.2, "Z")
    block("PlateHolder_F", (0.312, 0.160, 0.026), f @ T((0, 0, 0.006)), "PlasticBlack", 0.004)
    plate("Plate_F", f @ T((0, 0, 0.0205)))
    # Rear: sunk in a black surround on the hatch, a lamp each side above it, then the pull and the lock
    p, lo, hi = (Vector(on_rear([(0, z)])[0]) for z in (0.712, 0.632, 0.792))
    y = (hi - lo).normalized()  # lies along the slope of the panel
    f = Matrix((Vector((1, 0, 0)), y, Vector((1, 0, 0)).cross(y))).transposed().to_4x4()
    f.translation = p + f.col[2].xyz * max(0, (lo - p).dot(f.col[2].xyz))
    parts = [box("PlateSurround", (0.420, 0.176, 0.018), f @ T((0, 0.002, -0.001)), "PlasticBlack", 0.004, 1, cuts=[box("c", (0.324, 0.160, 0.05), f @ T((0, -0.004, 0.024)), "Void", 0.0)])]
    q = f @ T((0, 0.103, 0.012))
    parts.append(block("PlateSurround", (0.420, 0.030, 0.034), q, "PlasticBlack", 0.008))
    parts.append(block("PlateSurround", (0.120, 0.016, 0.016), q @ T((0, -0.012, 0.004)), "Void", 0.002))
    parts.append(spin("PlateSurround", [(0.0135, 0), (0.0130, 0.004), (0.0095, 0.005), (0, 0.005)], f @ T((0, 0.138, 0.0055)), "Steel", 16))
    parts.append(box("PlateSurround", (0.0016, 0.009, 0.0004), f @ T((0, 0.138, 0.0107)), "Void", 0))
    k = join("Tailgate.PlateSurround", parts)
    pl = plate("Plate_R", f @ T((0, -0.004, 0.002)))
    lamps = join("LampPlate", [block("LampPlate", (0.040, 0.005, 0.014), f @ T((s * 0.105, 0.0865, 0.016)), "LampPlate", 0.001) for s in (-1, 1)])
    # Blank rubber plug where dearer cars have a rear wiper; the darker ghost of a badge that fell off
    g = on_gate([(0.0, gate_v(0.875))])[0]
    plug = spin("Tailgate.WiperPlug", [(0.016, 0.0002), (0.0155, 0.0025), (0.011, 0.0042), (0, 0.0045)], seat_on(g, (1, 0, 0)), "Rubber", 16)
    v = gate_v(0.838)
    ghost = panel("Tailgate.BadgeGhost", GATE, on_gate(ring([(-0.535, v - 0.011), (-0.395, v - 0.011), (-0.395, v + 0.011), (-0.535, v + 0.011)], 0.0105, 0.2, 3)), "PaintOdd", grid=(9, 9), deep=0.0003, lift=0.0006, gap=0, hem=0.0002, rim=False)
    pins = join("Tailgate.BadgePins", [spin("p", [(0.0026, 0.0009), (0, 0.0009)], seat_on(on_gate([(x, v)])[0], (1, 0, 0)), "Void", 8) for x in (-0.515, -0.415)])
    for ob in (k, plug, ghost, pins):
        mv(ob, GATE_PIVOT, (-1, 0, 0))
    for ob in (pl, lamps):
        mv(ob, GATE_PIVOT, (-1, 0, 0), "Tailgate")


# ------------------------------------------------------------------ cowl, wipers, small parts
def cowl(s):
    """Black plastic between bonnet and screen, with its air slots and a few leaves."""
    us = np.linspace(-0.965, 0.965, 15)
    foot = np.array([screen_point(u, foot_t(u) - 0.022) for u in us])
    side = s["cowl_side"][-1]
    xs = us / 0.965 * (side[0] - 0.010)
    back = [Vector(p) + Vector((0, 0.002, 0.004)) for p in foot]
    low = [Vector((x, 0.992 - 0.046 * (x / 0.66) ** 2, 0.851 - 0.012 * (x / 0.66) ** 2)) for x in xs]
    fr = [Vector((x, 1.120 - 0.036 * (x / 0.66) ** 2, 0.836 - 0.020 * (x / 0.66) ** 2)) for x in xs]
    sheet("Cowl", [back, low, fr], "PlasticBlack", (0, 0, 1), 50)
    at = lambda x, t: low[0].lerp(low[0], 0) if False else Vector((x, 0.992 - 0.046 * (x / 0.66) ** 2 + 0.128 * t, 0.851 - 0.012 * (x / 0.66) ** 2 - 0.015 * t - 0.008 * t * (x / 0.66) ** 2))  # noqa: E731
    v, f = [], []
    for i in range(26):
        x = -0.53 + i * 0.0424
        if abs(x + 0.49) < 0.035 or abs(x - 0.015) < 0.035:
            continue
        b = len(v)
        for x_, t in ((x, 0.10), (x + 0.024, 0.10), (x + 0.024, 0.42), (x, 0.42)):
            v.append(at(x_, t) + Vector((0, 0, 0.0016)))
        f.append((b, b + 1, b + 2, b + 3))
    obj("CowlSlots", v, f, "Void", solid=-1)
    v, f, mt = [], [], []
    for x, t, a, k in ((0.585, 0.28, 20, 1.0), (0.555, 0.36, 75, 0.8), (-0.575, 0.30, -30, 0.9), (0.60, 0.45, 130, 0.7)):
        c, b = at(x, t) + Vector((0, 0, 0.004)), len(v)
        d, e = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0.12)) * 0.020 * k, Vector((-math.sin(math.radians(a)), math.cos(math.radians(a)), -0.1)) * 0.011 * k
        v += [c - d, c - d * 0.2 - e, c + d, c - d * 0.1 + e * 1.1 + Vector((0, 0, 0.004))]
        f.append((b, b + 1, b + 2, b + 3))
    obj("Leaves", v, f, "Hardboard", solid=-1)


def wipers():
    """Two arms with blades, parked along the foot of the screen, tips towards the passenger."""
    n = Vector((0, 0.60, 0.80)).normalized()
    for nm, x0, L, t0, t1 in (("Wiper_L", -0.490, 0.49, 0.058, 0.036), ("Wiper_R", 0.015, 0.45, 0.036, 0.062)):
        def on(x, t, h):
            p = snap([screen_point(x / 0.640, t)], house)[0]
            return Vector(p) + Vector(gradient(house, p[None])[0]) * h

        piv = Vector((x0, 0.995 - 0.046 * (x0 / 0.66) ** 2, 0.860 - 0.012 * (x0 / 0.66) ** 2))
        parts = [spin("w", [(0.015, -0.012), (0.015, 0.010), (0.011, 0.015), (0, 0.016)], T(piv) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4(), "PlasticBlack", 14)]
        mid = on(x0 + L * 0.50, (t0 + t1) / 2, 0.020)
        parts.append(cord("w", [piv + n * 0.008, piv.lerp(mid, 0.35) + n * 0.012, mid], [0.0080, 0.0062, 0.0040], "PlasticBlack", 8, 6, flat=0.6))
        xs = np.linspace(x0 + 0.02, x0 + L, 7)
        rows = []
        for w, h in ((-0.0045, 0.0085), (0.0, 0.0120), (0.0045, 0.0085), (0.0012, 0.0004), (-0.0012, 0.0004), (-0.0045, 0.0085)):
            row = []
            for x in xs:
                t = t0 + (t1 - t0) * (x - xs[0]) / (xs[-1] - xs[0])
                row.append(on(x, t, h) + (on(x, t + 0.02, h) - on(x, t - 0.02, h)).normalized() * w)
            rows.append(row)
        parts.append(sheet("w", rows, "Rubber", n, 40))
        spine = [on(x, t0 + (t1 - t0) * (x - xs[0]) / (xs[-1] - xs[0]), 0.013 + 0.008 * (1 - ((i - 3) / 3) ** 2)) for i, x in enumerate(xs)]
        parts.append(cord("w", spine, 0.0026, "PlasticBlack", 9, 4))
        mv(join(nm, parts), piv, -n, use="wipers", open_deg=92 if nm.endswith("L") else 86)


def small_parts():
    f = seat_on(on_top([(-0.02, 1.150)])[0], (1, 0, 0))
    w = join("WasherJet", [block("w", (0.030, 0.018, 0.009), f @ T((0, 0, 0.0035)), "PlasticBlack", 0.004), box("w", (0.012, 0.0012, 0.003), f @ T((0, 0.0092 if f.col[1].y < 0 else -0.0092, 0.005)), "Void", 0)])
    mv(w, BONNET_PIVOT, (1, 0, 0), "Bonnet")
    # Pull-out aerial up the driver's screen pillar, bent once in a car wash
    q = [Vector(on_side([(y, z)])[0]) for y, z in ((0.722, 0.985), (0.450, 1.196))]
    q = [Vector((-p.x - 0.0085, p.y + 0.024, p.z + 0.020)) for p in q]
    d = (q[1] - q[0]).normalized()
    a = [cord("Aerial", [q[0] - d * 0.012, q[0], q[0] + d * 0.20, q[0] + d * 0.212], [0.0045, 0.0062, 0.0062, 0.0040], "PlasticBlack", 6, 8)]
    a.append(cord("Aerial", [q[0] + d * 0.21, q[1], q[1] + d * 0.16 + Vector((-0.010, 0, 0.004)), q[1] + d * 0.34 + Vector((-0.050, 0, 0.020))], [0.0024, 0.0021, 0.0017, 0.0013], "Steel", 9, 5))
    tip = q[1] + d * 0.34 + Vector((-0.050, 0, 0.020))
    a.append(spin("Aerial", [(0, 0.0045), (0.0035, 0.002), (0.0035, -0.003), (0, -0.0045)], T(tip), "PlasticBlack", 6))
    a += [block("Aerial", (0.016, 0.020, 0.012), T(q[0] + d * k + Vector((0.008, -0.004, -0.004))), "PlasticBlack", 0.003) for k in (0.02, 0.19)]
    join("Aerial", a)
    hoop("TowEye_F", (0.31, 1.880, 0.190), (0, 1, 0), (0, 0, 1), 0.022, 0.0060, "Rust", 14, 5)
    hoop("TowEye_R", (0.34, -1.800, 0.205), (0, 1, 0), (0, 0, 1), 0.022, 0.0060, "Underbody", 14, 5)
    for s in (-1, 1):  # flaps behind the rear wheels only; the left one is torn short
        zs = ((0.330, 0.775), (0.245, 0.768), (0.190, 0.758), (0.112 if s > 0 else 0.150, 0.752))
        rows = [[Vector((s * x, -AXLE - math.sqrt(0.348**2 - (max(z, 0.190) - ARCH_C) ** 2), z + (0.016 if s < 0 and i == 3 and j == 1 else 0))) for j, x in enumerate((0.612, 0.695, w))] for i, (z, w) in enumerate(zs)]
        sheet("MudFlap", rows, "Rubber", (0, -1, 0), both=True)


def stickers():
    """Dealer's strip and a faded round sticker in the tailgate glass."""
    def on(u, t, h=0.0012):
        p = snap([screen_point(u, t, SCREEN if False else __import__("hatchback_surf").REAR)], house)[0]
        g = Vector(gradient(house, p[None])[0])
        up = Vector((0, 0.58, 0.81))
        up = (up - g * up.dot(g)).normalized()
        m = Matrix((up.cross(g), up, g)).transposed().to_4x4()
        m.translation = Vector(p) + g * h
        return m

    f = on(0.62, 0.215)
    a = [obj("s", [(-0.075, -0.016, 0), (0.075, -0.016, 0), (0.075, 0.016, 0), (-0.075, 0.016, 0)], [(0, 1, 2, 3)], "Paper", f, solid=-1), grid_text("s", "WCBN 98.3 FM", 0.0150, f @ T((0, 0, 0.0005)), "PaperBlue")]
    f = on(-0.70, 0.24)
    a += [spin("s", [(0.031, 0.0), (0, 0.0)], f, "PaperBlue", 20), spin("s", [(0.026, 0.0004), (0, 0.0004)], f, "Paper", 20)]
    a.append(obj("s", [(-0.020, -0.010, 0.0008), (0.020, -0.010, 0.0008), (0.010, 0.008, 0.0008), (0.003, -0.001, 0.0008), (-0.006, 0.013, 0.0008)], [(0, 1, 2, 3, 4)], "PlateGreen", f, solid=-1))
    mv(join("Tailgate.Stickers", a), GATE_PIVOT, (-1, 0, 0))


def build(s):
    front_lamps()
    nose()
    tail_lamps()
    plates()
    cowl(s)
    wipers()
    small_parts()
    stickers()
