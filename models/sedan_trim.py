"""Lamps, grille, number plates, wipers, cowl and the other small outside parts of the sedan."""
import math

import numpy as np
from mathutils import Matrix, Vector

from cabin import foot_t, screen_point
from kit import box, join, obj
from sedan_body import TAIL_Z, seat_on
from sedan_kit import R, T, block, bolt, cord, grid_text, hoop, moving, pad, sheet, spin
from sedan_surf import ARCH_R, AXLE, BACK, FRONT, around, body, bumper, crease, gradient, grow, house, line, mirrored, on_front, on_rear, on_side, on_top, panel, ring, snap  # noqa: F401


def shifted(p, lift, sdf=body):
    """Points moved along the skin's outward direction."""
    p = np.asarray(p, float)
    return p + gradient(sdf, p) * lift


def span(z, x0, y1=None, x1=None, front=True, sdf=body):
    """Points at one height from x0 outwards, to x1 or round the corner to the flank at y1."""
    face = on_front if front else on_rear
    if x1 is not None:
        return face([(x, z) for x in np.linspace(x0, x1, max(2, int((x1 - x0) / 0.05) + 1))], sdf)
    a = around(z, y1, sdf, front, 14, 14)[::-1]
    a = a[a[:, 0] > x0 + 0.012]
    return np.vstack([face([(x0, z)], sdf), a])


def trimmed(q, d):
    """A path with d taken off each end."""
    q = np.asarray(q, float)
    for _ in range(2):
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        start = np.array([np.interp(d, L, q[:, i]) for i in range(3)])
        q = np.vstack([start, q[L > d + 0.004]])[::-1]
    return q


def thin(q, tol=0.0005):
    """Drop the points of a path that lie on a straight run."""
    q = np.asarray(q, float)
    if len(q) < 3:
        return q
    a, b = q[0], q[-1]
    d = (b - a) / max(np.linalg.norm(b - a), 1e-9)
    off = np.linalg.norm((q - a) - ((q - a) @ d)[:, None] * d, axis=1)
    i = int(np.argmax(off))
    if off[i] < tol:
        return np.array([a, b])
    return np.vstack([thin(q[: i + 1], tol)[:-1], thin(q[i:], tol)])


def patch(z0, z1, x0, y1=None, x1=None, front=True, sdf=body):
    """Outline of a lens between two heights."""
    lo, hi = span(z0, x0, y1, x1, front, sdf), span(z1, x0, y1, x1, front, sdf)
    zs = np.linspace(z0, z1, 5)[1:-1]  # the ends follow the body's bulge
    far = np.vstack([span(z, x0, y1, x1, front, sdf)[-1] for z in zs])
    near_ = np.vstack([span(z, x0, y1, x1, front, sdf)[0] for z in zs])
    return np.vstack([lo, far, hi[::-1], near_[::-1]])


def well(name, outline, chart, a, b, material, sdf=body):
    """Side walls of a lamp or grille opening, facing inwards, from depth a to depth b."""
    p = np.asarray(outline)
    p = np.vstack([p, p[:1]])
    rows = [[Vector(q) for q in shifted(p, -d, sdf)] for d in (a, b)]
    c = p[:-1].mean(0)
    ob = sheet(name, rows, material, (0, 0, 1))
    # turn every wall towards the middle
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.dot(Vector(c) - f.calc_center_median()) < 0])
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def bowl(name, loop_, depth, material, seat=0.16, rings=(1.0, 0.86, 0.66, 0.42, 0.18)):
    """Reflector dish behind a rounded opening, open towards the front of the car (or the back)."""
    p = [Vector(q) for q in loop_]
    c = sum(p, Vector()) / len(p)
    out = Vector((0, 1 if c.y > 0 else -1, 0))
    rows = []
    for s in rings:
        rows.append([Vector((c.x + (q.x - c.x) * s, q.y * s + c.y * (1 - s), c.z + (q.z - c.z) * s)) - out * depth * (1 - s * s) for q in p + p[:1]])
    ob = sheet(name, rows, material, out, 80)
    return ob, c - out * depth * 0.96


# ------------------------------------------------------------------ front lamps
FL, FH = 0.607, 0.7365  # lamp and grille height
GX = 0.345


def front_lamps():
    split, y1 = 0.632, 2.004
    # one clear lens over both beams, then the amber corner
    clear = patch(FL, FH, GX + 0.008, x1=split - 0.003)
    amber = patch(FL, FH, split + 0.003, y1=y1)
    # chart that follows the nose; the wrap is well inside its reach
    lens = [panel("Lens", FRONT, clear, "GlassLens", grid=(0.07, 0.07), deep=0.004, lift=-0.0015, gap=0.0008, hem=0.0015)]
    v, f = [], []
    for i in range(15):  # fluting moulded into the inside of the glass
        x = GX + 0.030 + i * 0.0178
        q = shifted(on_front([(x - 0.0012, FL + 0.010), (x + 0.0012, FL + 0.010), (x + 0.0012, FH - 0.010), (x - 0.0012, FH - 0.010)]), -0.0055)
        b = len(v)
        v += [Vector(p) for p in q]
        f.append((b + 3, b + 2, b + 1, b))
    lens.append(obj("Lens", v, f, "GlassLens", solid=-1))
    lens = join("LampLens_R", lens)
    mirrored(lens, "LampLens_L")
    ind = panel("LampIndR", FRONT, amber, "LampInd", pts=[span(FL + (FH - FL) * k, split + 0.003, y1=y1) for k in (0.2, 0.5, 0.8)], deep=0.012, lift=-0.0015, gap=0.0008, hem=0.0015, side="PlasticBlack")
    ribs = []
    for i in range(6):
        z = FL + 0.018 + i * 0.0187
        q = thin(trimmed(span(z, split + 0.003, y1=y1 + 0.012), 0.012))
        ribs.append(sheet("rib", [[Vector(p) for p in shifted(q + (0, 0, s * 0.0011), -0.0014 if s else 0.0002)] for s in (-1, 0, 1)], "LampInd", (0.6, 0.6, 0), 80))
    ind = join("LampIndR", [ind] + ribs)
    left = mirrored(ind, "LampIndL")
    # bezel with two dishes: dipped beam outside, main beam inside
    cells = {"LampHigh": (0.365, 0.462), "LampHead": (0.474, 0.622)}
    holes = {k: ring([(a, FL + 0.010), (b, FL + 0.010), (b, FH - 0.010), (a, FH - 0.010)], 0.016, 0.09, 3) for k, (a, b) in cells.items()}
    bez = [panel("LampBezel", FRONT, clear, "Reflector", holes=[on_front(h) for h in holes.values()], grid=(0.2, 0.2), deep=0.002, lift=-0.022, gap=0, hem=0.001, rim=False), well("LampBezel", clear, FRONT, 0.003, 0.024, "PlasticBlack")]
    bez.append(panel("LampBezel", FRONT, amber, "PlasticBlack", grid=(0.2, 0.2), deep=0.002, lift=-0.016, gap=0, hem=0.001, rim=False))
    b = join("LampBezel_R", bez)
    mirrored(b, "LampBezel_L")
    for k, h in holes.items():
        dish, c = bowl(k, shifted(on_front(h), -0.022), 0.070, k)
        g = T(c) @ R(-90, "X")  # z forwards
        bulb = spin(k, [(0.011, 0), (0.011, 0.010), (0.0062, 0.012), (0.0058, 0.034), (0.003, 0.040), (0, 0.041)], g, k, 10)
        cap = spin(k, [(0, 0.056), (0.0085, 0.054), (0.0090, 0.044)], g, k, 10)
        r = join(k + "R", [dish, bulb, cap])
        l_ = mirrored(r, k + "L")
        join(k, [r, l_])
    # park lamps let into the bumper
    parts = []
    for s in (1, -1):
        o = on_front(ring([(s * 0.502, 0.352), (s * 0.658, 0.352), (s * 0.658, 0.418), (s * 0.502, 0.418)], 0.009, 0.06), bumper)
        parts.append(panel("LampPark", FRONT, o, "LampPark", sdf=bumper, grid=(0.2, 0.2), deep=0.020, lift=-0.006, gap=0.0008, hem=0.002, side="PlasticBlack"))
        for i in range(8):
            x = s * (0.518 + i * 0.0178)
            q = shifted(on_front([(x - 0.0011, 0.358), (x + 0.0011, 0.358), (x + 0.0011, 0.412), (x - 0.0011, 0.412)], bumper), -0.0052, bumper)
            parts.append(obj("LampPark", [Vector(p) for p in q], [(3, 2, 1, 0)], "LampPark", solid=-1))
    join("LampPark", parts)
    return left


def grille():
    """Slats set back in a painted frame with a bright top edge."""
    o = on_front(ring([(-GX, FL), (GX, FL), (GX, FH), (-GX, FH)], 0.008, 0.07))
    hole = on_front(ring([(-GX + 0.013, FL + 0.013), (GX - 0.013, FL + 0.013), (GX - 0.013, FH - 0.016), (-GX + 0.013, FH - 0.016)], 0.010, 0.07))
    parts = [panel("Grille", FRONT, o, "Paint", holes=[hole], grid=(9, 9), deep=0.030, gap=0.001, hem=0.003, lift=0.002, side="PaintDark")]
    parts.append(well("Grille", hole, FRONT, -0.001, 0.050, "PlasticBlack"))
    xs = np.linspace(-GX + 0.010, GX - 0.010, 9)
    for i in range(5):
        z = FL + 0.0265 + i * 0.0190
        q = on_front([(x, z) for x in xs])
        rows = []
        for dy, dz in ((-0.028, 0.0060), (-0.010, 0.0042), (-0.0055, 0.0004), (-0.012, -0.0040)):
            rows.append([Vector((p[0], p[1] + dy, p[2] + dz)) for p in q])
        parts.append(sheet("Grille", rows, "PlasticBlack", (0, 1, 0), 60))
    for x in np.linspace(-0.23, 0.23, 5):
        y = on_front([(x, 0.67)])[0][1]
        parts.append(box("Grille", (0.005, 0.016, FH - FL - 0.02), T((x, y - 0.024, (FL + FH) / 2)), "PlasticBlack", 0))
    trim = [[Vector(p) + Vector((0, dy, dz)) for p in on_front([(x, FH - 0.0085) for x in np.linspace(-GX + 0.02, GX - 0.02, 13)])] for dy, dz in ((0.0015, 0.0035), (0.0045, 0.0025), (0.0050, -0.0015), (0.0015, -0.0040))]
    parts.append(sheet("Grille", trim, "Chrome", (0, 1, 0.2), 70))
    parts.append(panel("Grille", FRONT, o, "Void", grid=(9, 9), deep=0.002, lift=-0.052, gap=0, hem=0.001, rim=False))
    join("Grille", parts)
    # lower intake: three slats and a dark back
    parts = [panel("Intake", FRONT, on_front(ring([(-0.45, 0.252), (0.45, 0.252), (0.43, 0.348), (-0.43, 0.348)], 0.012, 0.09), bumper), "Void", sdf=bumper, grid=(9, 9), deep=0.002, lift=-0.050, gap=0, hem=0.001, rim=False)]
    for i in range(3):
        z = 0.281 + i * 0.0195
        q = on_front([(x, z) for x in np.linspace(-0.445, 0.445, 11)], bumper)
        parts.append(sheet("Intake", [[Vector((p[0], p[1] + dy, p[2] + dz)) for p in q] for dy, dz in ((-0.045, 0.004), (-0.017, 0.003), (-0.014, 0), (-0.017, -0.003), (-0.045, -0.004))], "PlasticBlack", (0, 1, 0), 60))
    join("Intake", parts)


# ------------------------------------------------------------------ tail lamps
def tail_lamps():
    y1, x0, mid = -2.104, 0.4425, 0.762
    z0, z1 = 0.642, TAIL_Z - 0.006
    cells = (
        ("LampReverse", patch(mid + 0.004, z1, x0, x1=0.553, front=False), "LampReverse"),
        ("LampIndRear", patch(mid + 0.004, z1, 0.561, y1=y1, front=False), "LampInd"),
        ("LampBrake", patch(z0, mid - 0.004, x0, x1=0.611, front=False), "LampBrake"),
        ("LampTail", patch(z0, mid - 0.004, 0.619, y1=y1 - 0.004, front=False), "LampTail"),
    )
    made = {}
    for nm, o, m in cells:
        lo, hi = o[:, 2].min(), o[:, 2].max()
        low = o[np.abs(o[:, 2] - lo) < 0.003]
        across = [snap(np.column_stack([low[:, 0], low[:, 1], np.full(len(low), lo + (hi - lo) * k)])) for k in (0.25, 0.75)]
        a = panel(nm, BACK, o, m, pts=across, deep=0.010, lift=0.0010, gap=0.0006, hem=0.0030, side="PlasticBlack")
        parts = [a]
        n = int((hi - lo) / 0.0125)
        half = len(low)
        for i in range(1, n):  # moulded ribs that catch the light
            z = lo + (hi - lo) * i / n
            q = snap(np.column_stack([low[:, 0], low[:, 1], np.full(half, z)]))
            q = thin(trimmed(q, 0.008))
            parts.append(sheet(nm, [[Vector(p) for p in shifted(q + (0, 0, s * 0.0016), h)] for s, h in ((-1, 0.0008), (0, 0.0024), (1, 0.0008))], m, (0.3, -1, 0), 80))
        a = join(nm, parts)
        made[nm] = (a, mirrored(a, nm + "_l"))
    for nm in ("LampReverse", "LampBrake", "LampTail"):
        join(nm, list(made[nm]))
    ir, il = made["LampIndRear"]
    import bpy

    join("LampIndR", [bpy.data.objects["LampIndR"], ir])
    join("LampIndL", [bpy.data.objects["LampIndL"], il])
    # black housing showing between the lenses
    o = patch(0.634, TAIL_Z - 0.0015, x0 - 0.002, y1=y1 + 0.004, front=False)
    h = panel("TailHousing_R", BACK, o, "PlasticBlack", grid=(0.08, 0.2), deep=0.030, lift=-0.004, gap=0.0006, hem=0.002)
    mirrored(h, "TailHousing_L")


# ------------------------------------------------------------------ number plates
def plate(name, frame):
    """305 x 152 mm plate of the made-up county: a green ridge line over white, dark green figures."""
    w, h = 0.305, 0.152
    parts = [block(name, (w, h, 0.003), frame, "PlateWhite", 0.0012)]
    x = [-0.148, -0.110, -0.075, -0.040, -0.005, 0.030, 0.062, 0.100, 0.148]
    y = [0.040, 0.050, 0.045, 0.058, 0.047, 0.061, 0.050, 0.055, 0.044]
    v = [(a, b, 0.0019) for a, b in zip(x, y)] + [(a, 0.0725, 0.0019) for a in x]
    n = len(x)
    parts.append(obj(name, v, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], "PlateGreen", frame, solid=-1))
    parts.append(grid_text(name, "CORBIN COUNTY", 0.0135, frame @ T((0, 0.0645, 0.0024)), "PlateWhite"))
    t = grid_text(name, "BR 4072", 0.088, frame @ T((0, -0.010, 0.0024)), "PlateGreen", res=2)
    # tall, narrow figures
    c = frame.inverted()
    for q in t.data.vertices:
        p = c @ q.co
        q.co = frame @ Vector((p.x * 0.72, -0.010 + (p.y + 0.010) * 1.02, p.z))
    parts.append(t)
    parts.append(grid_text(name, "HILLS  RIVERS  ROADS", 0.0095, frame @ T((0, -0.0640, 0.0024)), "PlateGreen"))
    parts += [bolt(name, frame @ T((sx * 0.0889, 0.0665 * 0.93, 0.0015)), 0.0045, 0.003) for sx in (-1, 1)]
    return join(name, parts)


def plates():
    f = seat_on(on_front([(0, 0.462)], bumper)[0], (-1, 0, 0), bumper)
    if f.col[1].z < 0:
        f = f @ R(180, "Z")
    f = Matrix.Translation(f.translation) @ R(180, "Z") @ R(90, "X")
    block("PlateHolder_F", (0.312, 0.160, 0.020), f @ T((0, 0, 0.004)), "PlasticBlack", 0.004)
    plate("Plate_F", f @ T((0, 0, 0.0155)))
    p = on_rear([(0, 0.748)])[0]
    f = Matrix.Translation(p) @ R(90, "X") @ R(5, "X")  # the lid leans out towards its top edge
    parts = [box("PlateSurround", (0.350, 0.196, 0.022), f @ T((0, 0.002, -0.002)), "PlasticBlack", 0.004, 1, cuts=[box("c", (0.318, 0.162, 0.05), f @ T((0, 0.0, 0.026)), "Void", 0.0)])]
    # shade over the plate with the two small lamps under it, and the lid's lock and pull
    parts.append(block("PlateSurround", (0.380, 0.026, 0.034), f @ T((0, 0.110, 0.010)), "PlasticBlack", 0.006))
    parts.append(spin("PlateSurround", [(0.013, 0), (0.0125, 0.004), (0.009, 0.005), (0, 0.005)], f @ T((0.205, 0.060, 0.000)), "Steel", 16))
    k = join("PlateSurround", parts)
    plate("Plate_R", f @ T((0, 0, 0.004)))
    lamps = [block("LampPlate", (0.040, 0.004, 0.014), f @ T((s * 0.080, 0.0955, 0.016)), "LampPlate", 0.001) for s in (-1, 1)]
    lamps = join("LampPlate", lamps)
    import bpy

    for ob in (k, lamps, bpy.data.objects["Plate_R"]):  # these ride on the boot lid
        moving(ob, (0.0, -1.800, 0.975), "x", (-1, 0, 0), "Boot")


# ------------------------------------------------------------------ cowl, wipers, small parts
def cowl(s):
    """Black plastic between bonnet and screen, with its air slots, and the strip under the rear glass."""
    us = np.linspace(-0.965, 0.965, 15)
    foot = np.array([screen_point(u, foot_t(u) - 0.022) for u in us])
    back = [Vector(p) + Vector((0, 0.002, 0.004)) for p in foot]
    side = s["cowl_side"][-1]
    xs = us / 0.965 * (side[0] - 0.012)
    low = [Vector((x, 1.075 - 0.045 * (x / 0.7) ** 2, 0.898 - 0.012 * (x / 0.7) ** 2)) for x in xs]
    fr = [Vector((x, 1.215 - 0.037 * (x / 0.716) ** 2, 0.890 - 0.020 * (x / 0.7) ** 2)) for x in xs]
    sheet("Cowl", [back, low, fr], "PlasticBlack", (0, 0, 1), 50)
    v, f = [], []
    for i in range(34):
        x = -0.60 + i * 0.0364
        if abs(x + 0.53) < 0.03 or abs(x - 0.02) < 0.03:
            continue
        z = 0.8965 - 0.0135 * (x / 0.7) ** 2
        y = 1.105 - 0.043 * (x / 0.7) ** 2
        b = len(v)
        v += [(x, y - 0.018, z + 0.0014), (x + 0.018, y - 0.018, z + 0.0014), (x + 0.018, y + 0.022, z - 0.0012), (x, y + 0.022, z - 0.0012)]
        f.append((b, b + 1, b + 2, b + 3))
    obj("CowlSlots", v, f, "Void", solid=-1)
    # rear deck filler
    q = s["rs_foot"]
    full = np.vstack([q, (q * (-1, 1, 1))[::-1][1:]])
    a = [Vector(p) - Vector((0, 0, 0.010)) for p in full]
    c = [Vector((p[0] * 1.02, -1.850, 0.985)) for p in full]
    m = [Vector((p[0] * 1.01, -1.795, 0.994)) for p in full]
    sheet("DeckFiller", [a, m, c], "PlasticBlack", (0, 0, 1), 50)
    # and the riser inside, from the glass down to the parcel shelf
    e = full[::2]
    sheet("ShelfBack", [[Vector(p) + Vector((0, 0.010, 0.004)) for p in e], [Vector((p[0] * 1.02, p[1] - 0.020, 0.950)) for p in e]], "Carpet", (0, 1, 0), 60, both=True)


def wipers():
    """Two arms with blades, parked along the foot of the screen, tips towards the passenger."""
    n = Vector((0, 0.57, 0.8216))
    for nm, x0, L, t0, t1 in (("Wiper_L", -0.530, 0.52, 0.050, 0.034), ("Wiper_R", 0.020, 0.50, 0.034, 0.052)):
        def on(x, t, h):
            p = snap([screen_point(x / 0.655, t)], house)[0]
            return Vector(p) + Vector(gradient(house, p[None])[0]) * h

        piv = Vector((x0, 1.078 - 0.050 * (x0 / 0.7) ** 2, 0.909 - 0.012 * (x0 / 0.7) ** 2))
        parts = [spin("w", [(0.017, -0.012), (0.017, 0.010), (0.013, 0.016), (0, 0.017)], T(piv) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4(), "PlasticBlack", 14)]
        mid = on(x0 + L * 0.50, (t0 + t1) / 2, 0.020)
        parts.append(cord("w", [piv + n * 0.008, piv.lerp(mid, 0.35) + n * 0.012, mid], [0.0085, 0.0070, 0.0042], "PlasticBlack", 8, 6, flat=0.6))
        xs = np.linspace(x0 + 0.02, x0 + L, 7)
        # blade: bridge, spine and the rubber edge touching the glass
        rows = []
        for w, h in ((-0.0045, 0.0085), (0.0, 0.0125), (0.0045, 0.0085), (0.0012, 0.0004), (-0.0012, 0.0004), (-0.0045, 0.0085)):
            row = []
            for x in xs:
                t = t0 + (t1 - t0) * (x - xs[0]) / (xs[-1] - xs[0])
                p = on(x, t, h)
                up = (on(x, t + 0.02, h) - on(x, t - 0.02, h)).normalized()
                row.append(p + up * w)
            rows.append(row)
        parts.append(sheet("w", rows, "Rubber", n, 40))
        spine = [on(x, t0 + (t1 - t0) * (x - xs[0]) / (xs[-1] - xs[0]), 0.014 + 0.008 * (1 - ((i - 3) / 3) ** 2)) for i, x in enumerate(xs)]
        parts.append(cord("w", spine, 0.0028, "PlasticBlack", 9, 4))
        moving(join(nm, parts), piv, "z", -n)


def small_parts():
    # washer jets on the bonnet
    for s in (-1, 1):
        f = seat_on(on_top([(s * 0.23, 1.255)])[0], (1, 0, 0))
        w = block("Washer", (0.026, 0.016, 0.009), f @ T((0, 0, 0.004)), "PlasticBlack", 0.004)
        w.name = "WasherJet_" + ("L" if s < 0 else "R")
        moving(w, (0, 1.150, 0.925), "x", (1, 0, 0), "Bonnet")
    # aerial on the passenger-side wing
    p = Vector(on_top([(0.748, 1.075)])[0])
    d = Vector((0.03, -0.42, 1)).normalized()
    a = [spin("Aerial", [(0.017, -0.002), (0.016, 0.006), (0.009, 0.016), (0.006, 0.020), (0, 0.020)], T(p), "PlasticBlack", 14)]
    a.append(cord("Aerial", [p + d * 0.010, p + d * 0.40, p + d * 0.76], [0.0026, 0.0020, 0.0014], "Chrome", 4, 6))
    a.append(spin("Aerial", [(0, 0.004), (0.003, 0.002), (0.003, -0.003), (0, -0.004)], T(p + d * 0.76), "Chrome", 6))
    join("Aerial", a)
    # lower lips of the bumpers: black skirt, tow eye
    hoop("TowEye_F", (0.33, 2.205, 0.196), (0, 1, 0), (0, 0, 1), 0.024, 0.0065, "Underbody", 14, 5)
    hoop("TowEye_R", (-0.36, -2.300, 0.222), (0, 1, 0), (0, 0, 1), 0.024, 0.0065, "Underbody", 14, 5)
    # mud flaps
    for s in (-1, 1):
        for axle in (AXLE, -AXLE):  # follows the arch down, then hangs straight
            rows = [[Vector((s * x, axle - math.sqrt(0.350**2 - (max(z, 0.200) - 0.325) ** 2), z)) for x in (0.650, 0.735, w)] for z, w in ((0.345, 0.822), (0.255, 0.812), (0.200, 0.800), (0.115, 0.795))]
            sheet("MudFlap", rows, "Rubber", (0, -1, 0), both=True)
    # side repeater on each front wing
    f = seat_on(on_side([(1.005 + 0.03, 0.735)])[0], (0, 1, 0))
    r = pad("Repeater", 0.056, 0.024, 0.012, 0.005, "LampInd", f @ T((0, 0, 0.002)), None, 2, 1)
    import bpy

    l_ = mirrored(r, "rl")
    join("LampIndR", [bpy.data.objects["LampIndR"], r])
    join("LampIndL", [bpy.data.objects["LampIndL"], l_])


def build(s):
    front_lamps()
    grille()
    tail_lamps()
    plates()
    cowl(s)
    wipers()
    small_parts()
