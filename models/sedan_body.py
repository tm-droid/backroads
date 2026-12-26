"""Body panels, glass, bumpers and outside trim of the sedan. Seams are shared curves, so gaps are even."""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from cabin import REAR, foot_t, screen_point
from kit import box, join, obj, slot
from sedan_kit import R, T, block, bolt, cord, grid_text, moving, pad, sheet, spin, usable  # noqa: F401
from sedan_surf import (ARCH_C, ARCH_R, AXLE, NOSE, SIDE, TAIL, TOP, arc, around, bend, flow, crease_line, drape, body, bumper, flip, gradient, grow, house, line, mirrored, on_front, on_rear, on_side, on_top, panel, ring, snap, step)

SILL, SILL_LOW = 0.258, 0.165
BELT = 0.950
B_GAP = -0.345
DOOR_ARCH = 0.408
NOSE_Z, TAIL_Z = 0.742, 0.872  # bonnet front edge, top of the tail lamps
LID_X = 0.650


def at_arch(r, z, axle, side):
    """y where a circle round the wheel centre crosses height z; side +1 is the front of the circle."""
    return axle + side * math.sqrt(r * r - (z - ARCH_C) ** 2)


def ang(r, z):
    return math.degrees(math.asin((z - ARCH_C) / r))


# ------------------------------------------------------------------ seams (right-hand side, 3D points on the skin)
def seams():
    s = {}
    yz = lambda p, gap=0.06: on_side(line(p, gap))  # noqa: E731
    s["door_front"] = yz([(0.905, SILL), (0.905, 0.60), (0.905, 0.925)])
    s["door_sill_f"] = yz([(0.905, SILL), (B_GAP, SILL)], 0.10)
    s["door_sill_r"] = yz([(B_GAP, SILL), (at_arch(DOOR_ARCH, SILL, -AXLE, 1), SILL)], 0.10)
    s["pillar"] = on_side(np.vstack([bend([(0.905, 0.925), (0.893, 0.941), (0.845, 0.964)], 4)[:-1], line([(0.845, 0.964), (0.345, 1.309)], 0.08), bend([(0.345, 1.309), (0.300, 1.334), (0.240, 1.3425)], 4)[1:]]))
    s["top_f"] = on_side(bend([(0.240, 1.3425), (0.05, 1.351), (-0.15, 1.355), (-0.338, 1.3565)], 7))
    s["top_r"] = on_side(bend([(-0.338, 1.3565), (-0.60, 1.354), (-0.85, 1.346), (-1.00, 1.334), (-1.065, 1.312)], 10))
    s["door_back"] = on_side(bend([(-1.065, 1.312), (-1.115, 1.272), (-1.27, 1.115), (-1.40, 0.985), (-1.432, 0.940), (-1.430, 0.88), (-1.412, 0.80), (-1.393, 0.7285)], 18))
    s["door_arch"] = on_side(arc(-AXLE, ARCH_C, DOOR_ARCH, 98.2, ang(DOOR_ARCH, SILL), 15))
    # screens
    s["ws_side"] = snap([screen_point(0.965, t) for t in np.linspace(0.075, 0.965, 11)], house)
    s["ws_top"] = snap([screen_point(u, 0.965) for u in np.linspace(0.965, 0, 8)], house)
    s["ws_foot"] = snap([screen_point(u, foot_t(u)) for u in (0.965, 0.92, 0.84, 0.72, 0.55, 0.36, 0.18, 0)], house)
    s["rs_side"] = snap([screen_point(0.965, t, REAR) for t in np.linspace(0.095, 0.955, 9)], house)
    s["rs_top"] = snap([screen_point(u, 0.955, REAR) for u in np.linspace(0.965, 0, 8)], house)
    s["rs_foot"] = snap([screen_point(u, 0.095, REAR) for u in np.linspace(0.965, 0, 8)], house)
    f, r = s["ws_side"][-1], s["rs_side"][-1]
    s["ditch"] = np.vstack([f[None], on_top(bend([(f[0], f[1]), (0.548, 0.10), (0.552, -0.45), (0.548, -0.95), (r[0], r[1])], 14))[1:-1], r[None]])
    # bonnet
    w0 = on_top(s["ws_side"][:1, :2])[0]
    s["foot"] = np.vstack([s["door_front"][-1:], on_top(line([s["door_front"][-1][:2], w0[:2]], 0.045))[1:]])
    s["cowl_side"] = on_top(line([w0[:2], (0.716, 1.128)], 0.06))
    s["bonnet_side"] = np.vstack([on_top(bend([(0.716, 1.128), (0.714, 1.35), (0.706, 1.60), (0.692, 1.85), (0.670, 2.02)], 10)), on_front([(0.661, 0.758), (0.655, NOSE_Z)])])
    s["bonnet_back"] = on_top([(x, 1.165 - 0.037 * (x / 0.716) ** 2) for x in np.linspace(0, 0.716, 9)])
    s["bonnet_nose"] = on_front([(x, NOSE_Z) for x in np.linspace(0.655, 0, 9)])
    # front lamp opening, wrapping onto the flank
    s["lamp_top"] = flank_to(around(NOSE_Z, 2.0, corner=14), 0.655)
    s["lamp_back"] = np.vstack([s["lamp_top"][-1:], on_side([(2.0005, z) for z in (0.710, 0.680, 0.640, 0.600)])])
    s["wing_low"] = on_side(line([(s["lamp_back"][-1][1], 0.600), (at_arch(ARCH_R, 0.600, AXLE, 1), 0.600)], 0.09))
    s["arch_f"] = on_side(arc(AXLE, ARCH_C, ARCH_R, ang(ARCH_R, 0.600), 180 - ang(ARCH_R, SILL), 25))
    s["wing_sill"] = yz([(at_arch(ARCH_R, SILL, AXLE, -1), SILL), (0.905, SILL)])
    # tail
    foot = on_top(s["rs_side"][:1, :2])[0]
    s["deck_side"] = on_top(line([foot[:2], (LID_X, -1.812)], 0.05))
    s["lid_side"] = np.vstack([on_top(bend([(LID_X, -1.812), (LID_X + 0.002, -2.0), (LID_X, -2.17), (LID_X - 0.004, -2.255)], 6)), on_rear([(LID_X - 0.008, 0.955), (LID_X - 0.010, 0.915), (LID_X - 0.012, TAIL_Z)])])
    s["tail_top"] = flank_to(around(TAIL_Z, -2.095, front=False, corner=14), LID_X - 0.012)
    s["tail_back"] = on_side(line([(-2.095, TAIL_Z), (-2.115, 0.622)], 0.07))
    s["quarter_low"] = on_side(line([(-2.115, 0.622), (at_arch(ARCH_R, 0.622, -AXLE, -1), 0.622)], 0.09))
    s["arch_r"] = on_side(arc(-AXLE, ARCH_C, ARCH_R, 180 - ang(ARCH_R, 0.622), ang(ARCH_R, SILL_LOW), 26))
    s["sill_low"] = on_side(line([(at_arch(ARCH_R, SILL_LOW, -AXLE, 1), SILL_LOW), (at_arch(ARCH_R, SILL_LOW, AXLE, -1), SILL_LOW)], 0.12))
    s["arch_stub"] = on_side(arc(AXLE, ARCH_C, ARCH_R, 180 - ang(ARCH_R, SILL_LOW), 180 - ang(ARCH_R, SILL), 3))
    s["lid_front"] = on_top([(x, -1.812) for x in np.linspace(LID_X, 0, 8)])
    s["lid_low"] = on_rear(line([(LID_X - 0.012, TAIL_Z), (0.437, TAIL_Z), (0.437, 0.640), (0, 0.640)], 0.08))
    return s


def flank_to(path, x):
    """The part of a wrap-round line lying outside x, from there back to the flank."""
    i = int(np.argmax(path[:, 0] < x))
    a, b = path[i - 1], path[i]
    p = a + (b - a) * (a[0] - x) / (a[0] - b[0])
    rest = path[:i][::-1]
    return np.vstack([snap(p), rest[np.linalg.norm(rest - p, axis=1) > 0.012]])


def loop(*parts):
    """Chain seams nose to tail, turning each round when needed."""
    out = [np.asarray(parts[0])]
    if len(parts) > 1:
        a, b = out[0], np.asarray(parts[1])
        if min(np.linalg.norm(a[0] - b[0]), np.linalg.norm(a[0] - b[-1])) < min(np.linalg.norm(a[-1] - b[0]), np.linalg.norm(a[-1] - b[-1])):
            out[0] = a[::-1]
    for p in parts[1:]:
        p, end = np.asarray(p), out[-1][-1]
        if np.linalg.norm(p[-1] - end) < np.linalg.norm(p[0] - end):
            p = p[::-1]
        if np.linalg.norm(p[0] - end) > 0.03:
            raise ValueError(f"seams do not meet: {p[0]} and {end}")
        out.append(p[1:])
    if np.linalg.norm(out[-1][-1] - out[0][0]) < 0.02:  # closed: drop the repeated corner
        out[-1] = out[-1][:-1]
    return np.vstack(out)


def whole(half):
    """A half outline running from the centre line and back to it, completed on the left."""
    h = np.asarray(half)
    return np.vstack([h, flip(h[::-1])])


def flanged(p):
    """Where a turned flange may show under the next panel: not in the wheel arches, under the car or below the glass."""
    r = np.minimum(np.hypot(p[:, 1] - AXLE, p[:, 2] - ARCH_C), np.hypot(p[:, 1] + AXLE, p[:, 2] - ARCH_C))
    return (r > ARCH_R + 0.030) & (p[:, 2] > SILL_LOW + 0.02)


# where vertex rows sit: fractions of the way from the upper seam to the flank's crease, and heights below the crease
PLAIN = (0.10, 0.22, 0.34, 0.46, 0.58, 0.69, 0.79, 0.88, 0.96, 1.0)
NEAR_GLASS = (0.05, 0.11, 0.18, 0.27, 0.38, 0.52, 0.70, 0.90)
BELOW = (-0.013, -0.06, -0.12, -0.19, -0.27, -0.36, -0.46)
HINGE = {"F": (0.905, 0.60), "R": (-0.350, 0.60)}
NUMBER = {("F", -1): 1, ("F", 1): 2, ("R", -1): 3, ("R", 1): 4}


def pair(ob, name, left):
    """Name the right-hand part and make its twin."""
    ob.name = name
    return ob, mirrored(ob, left)


# ------------------------------------------------------------------ panels
def panels(s):
    out = {}
    # Side of the shell: screen pillar, roof rail, rear pillar and quarter, sill
    c = loop(s["ws_side"], s["ditch"], s["rs_side"], s["deck_side"], s["lid_side"], s["tail_top"], s["tail_back"], s["quarter_low"], s["arch_r"], s["sill_low"], s["arch_stub"], s["wing_sill"], s["door_sill_f"], s["door_sill_r"], s["door_arch"], s["door_back"], s["top_r"], s["top_f"], s["pillar"], s["foot"])
    flap = on_side(ring([(-1.80, 0.700), (-1.945, 0.700), (-1.945, 0.835), (-1.80, 0.835)], 0.022, 0.06))
    # Vertices follow the shapes: across the pillars and the shoulder from seam to seam, along the roof rail
    back = s["door_back"][s["door_back"][:, 2] > 0.900]
    quarter = np.vstack([s["lid_side"][:-3], s["deck_side"][1:], s["rs_side"]])
    foot = np.vstack([crease_line(-2.30, back[-1][1] - 0.006), back])
    post, screen = s["pillar"][3:], s["ws_side"]
    rail = np.vstack([s["top_f"], s["top_r"][1:]])
    pts = [
        drape(np.arange(-2.28, -1.82, 0.050), quarter, foot, PLAIN),
        drape(np.concatenate([np.arange(-1.80, -1.40, 0.034), np.arange(-1.385, -1.10, 0.045)]), quarter, foot, NEAR_GLASS),
        drape(np.arange(-1.80, -1.55, 0.034), quarter, foot, (0.61, 0.80, 0.96)),  # boot shoulder running into the pillar
        drape(np.arange(0.44, 0.885, 0.045), screen, post, NEAR_GLASS),
        drape(np.arange(-1.04, 0.40, 0.09), s["ditch"], rail, (0.12, 0.35, 0.62, 0.86)),
        tail_bend((0.665, 0.700, 0.735)),
        flow(np.arange(-2.28, -1.42, 0.075), BELOW),
        flow(np.arange(-1.66, -1.02, 0.08), (-0.17,)),
        on_side([(y, 0.215) for y in np.arange(-0.9, 0.9, 0.16)]),
    ]
    panel("BodySide_R", SIDE, c, "Paint", holes=[flap], pts=pts, deep=0.062, side="PaintDark", lip=0.028, lip_if=flanged, lip_back=0.955)
    b = panel("tmp", SIDE, c, "Paint", pts=pts, deep=0.062, side="PaintDark", lip=0.028, lip_if=flanged, lip_back=0.955)
    mirrored(b, "BodySide_L")
    for nm in ("BodySide_R", "BodySide_L"):  # edges round the glass are covered by black seals
        side = bpy.data.objects[nm]
        i, j = slot(side, "PaintDark"), slot(side, "PlasticBlack")
        for q in side.data.polygons:
            if q.material_index == i and q.center.z > 0.955 and q.center.y > -1.80:
                q.material_index = j
    bpy.data.objects.remove(b, do_unlink=True)
    f = panel("FuelFlap", SIDE, flap, "Paint", grid=(0.06, 0.05), deep=0.012, side="PaintDark", back="PaintDark")
    moving(f, on_side([(-1.80, 0.77)])[0], "z", use="fuel")
    # Roof and its rain strips
    panel("Roof", TOP, whole(loop(s["ws_top"][::-1], s["ditch"], s["rs_top"])), "Paint", grid=(0.13, 0.14), deep=0.012, side="PaintDark")
    strip = np.array(s["ditch"])
    for k in (1, -1):
        e = strip * (k, 1, 1)
        n = gradient(body, snap(e))
        rows_ = [[Vector(q + np.array([k * off, 0, 0]) + m * h) for q, m in zip(e, n)] for off, h in ((-0.0065, 0.0008), (-0.0035, 0.0042), (0.0035, 0.0042), (0.0065, 0.0008))]
        sheet("RoofStrip", rows_, "PlasticBlack", (0, 0, 1), 80)
    # Wings
    w = loop(s["door_front"], s["foot"], s["cowl_side"], s["bonnet_side"], s["lamp_top"], s["lamp_back"], s["wing_low"], s["arch_f"], s["wing_sill"])
    pair(panel("Wing", SIDE, w, "Paint", pts=[drape(np.arange(0.945, 2.09, 0.050), np.vstack([s["foot"][1:], s["cowl_side"][1:], s["bonnet_side"][1:-2]]), crease_line(0.90, 2.10), PLAIN), flow(np.arange(0.945, 2.12, 0.075), BELOW)], deep=0.062, side="PaintDark", lip=0.028, lip_if=flanged), "Wing_R", "Wing_L")
    # Bonnet: skin, and a pressed inner frame
    bon = whole(loop(s["bonnet_back"], s["bonnet_side"], s["bonnet_nose"]))
    rows_ = []
    for y in (1.18, 1.27, 1.38, 1.50, 1.62, 1.74, 1.85, 1.94, 2.01, 2.06, 2.095, 2.118):  # bonnet rows, columns along its two folds
        f = 0.40 + 0.17 * float(step(2.25, 1.05, y))
        e = float(np.interp(y, s["bonnet_side"][:, 1], s["bonnet_side"][:, 0]))
        xs = [0.0, f * 0.35, f * 0.70, f - 0.036, f - 0.016, f, f + 0.016, f + 0.036, (f + 0.036 + e) / 2 + 0.01, e - 0.022]
        rows_ += [(k * x, y) for x in xs for k in ((-1, 1) if x else (1,))]
    b = panel("Bonnet", TOP, bon, "Paint", pts=[on_top(rows_)], deep=0.020, side="PaintDark")
    moving(join("Bonnet", [b, bonnet_inner(bon)]), (0, 1.150, 0.925), "x", (1, 0, 0), use="bonnet")
    # Boot lid
    lid = whole(loop(s["lid_front"], s["lid_side"], s["lid_low"]))
    cols = (-0.632, -0.605, -0.56, -0.49, -0.38, -0.20, 0, 0.20, 0.38, 0.49, 0.56, 0.605, 0.632)
    flat_ = TOP.lift(np.array([(x, v) for v in (-1.88, -1.98, -2.07, -2.13, -2.17, -2.34, -2.40, -2.46) for x in cols]), body)
    d = panel("Boot", TOP, lid, "Paint", pts=[flat_, tail_bend(sorted(cols + (-0.435, 0.435)))], deep=0.022, side="PaintDark", back="PaintDark")
    moving(d, (0.0, -1.800, 0.975), "x", (-1, 0, 0), use="boot")
    # Doors
    door = {}
    front = loop(on_side(line([(0.905, BELT - 0.025), (0.905, SILL)], 0.07)), s["door_sill_f"], on_side(line([(B_GAP, SILL), (B_GAP, BELT)], 0.09)), on_side(line([(B_GAP, BELT), (0.86, BELT), (0.905, BELT - 0.025)], 0.09)))
    back_low = s["door_back"][s["door_back"][:, 2] < BELT - 0.004]
    y1 = float(np.interp(BELT, s["door_back"][::-1, 2], s["door_back"][::-1, 1]))
    rear = loop(on_side(line([(B_GAP, BELT), (B_GAP, SILL)], 0.09)), s["door_sill_r"], s["door_arch"], np.vstack([back_low[::-1], on_side([(y1, BELT)])]), on_side(line([(y1, BELT), (B_GAP, BELT)], 0.09)))
    for nm, o in (("F", front), ("R", rear)):
        door[nm] = panel("Door", SIDE, o, "Paint", pts=[flow(np.arange(-1.41, 0.9, 0.11), (-0.60, -0.44, -0.28, -0.15, -0.055, -0.013, 0.004, 0.026, 0.052))], deep=0.060, side="PaintDark", back="PaintDark")
    # Window frames in black, on the same doors
    up = s["pillar"][s["pillar"][:, 2] > BELT + 0.002]
    yp = float(np.interp(BELT, s["pillar"][:, 2], s["pillar"][:, 1]))
    f0 = loop(on_side(line([(B_GAP, BELT), (yp, BELT)], 0.12)), np.vstack([on_side([(yp, BELT)]), up]), s["top_f"], on_side(line([(-0.338, 1.3565), (B_GAP, BELT)], 0.12)))
    f1 = loop(on_side(line([(B_GAP, BELT), (-0.338, 1.3565)], 0.12)), s["top_r"], np.vstack([s["door_back"][s["door_back"][:, 2] > BELT + 0.004], on_side([(y1, BELT)])]), on_side(line([(y1, BELT), (B_GAP, BELT)], 0.12)))
    win = windows()
    fr = panel("Frame", SIDE, f0, "PlasticBlack", holes=[on_side(win["F"])], grid=(9, 9), deep=0.030, back="PlasticBlack", lift=0.0006)
    rr = panel("Frame", SIDE, f1, "PlasticBlack", holes=[on_side(win["R"]), on_side(win["Q"])], grid=(9, 9), deep=0.030, back="PlasticBlack", lift=0.0006)
    out["door"], out["frame"] = door, {"F": fr, "R": rr}
    return out


def turn_over(ob):
    """Make an open sheet face the other way."""
    n = [[-ob.data.corner_normals[i].vector for i in q.loop_indices] for q in ob.data.polygons]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    flat = [None] * len(ob.data.loops)
    for q, o in zip(ob.data.polygons, n):
        for i, k in zip(q.loop_indices, [o[0]] + o[:0:-1]):
            flat[i] = tuple(k)
    ob.data.normals_split_custom_set(flat)
    return ob


def tail_bend(xs):
    """Rows along the bend from boot top to tail, each at one slope, so that reflections run level across it."""
    out = []
    for slope in (0.97, 0.85, 0.60, 0.30, 0.10, -0.03, -0.065):
        lo, hi = np.full(len(xs), -2.32), np.full(len(xs), -2.17)  # tail side, top side
        for _ in range(18):
            mid = (lo + hi) / 2
            up = gradient(body, TOP.lift(np.column_stack([xs, mid]), body))[:, 2] > slope
            lo, hi = np.where(up, lo, mid), np.where(up, mid, hi)
        out.append(TOP.lift(np.column_stack([xs, (lo + hi) / 2]), body))
    return np.vstack(out)


def bonnet_inner(outline):
    """Underside of the bonnet: a pressed frame with felt in the hollows between its ribs."""
    far = [outline[0]]
    for q in outline[1:]:  # an inset this deep needs an outline without tiny steps at the corners
        if min(np.linalg.norm(q - far[-1]), np.linalg.norm(q - far[0])) > 0.055 or len(far) == 1:
            far.append(q)
    outline = np.array(far)
    holes = []
    for k in (-1, 1):
        for q in (((0.075, 1.26), (0.30, 1.24), (0.30, 1.62), (0.075, 1.62)), ((0.36, 1.235), (0.60, 1.21), (0.59, 1.60), (0.36, 1.62)), ((0.075, 1.68), (0.30, 1.68), (0.27, 2.03), (0.075, 2.05)), ((0.36, 1.68), (0.585, 1.66), (0.565, 1.95), (0.33, 2.02))):
            holes.append(on_top(ring([(k * x, y) for x, y in q], 0.03, 0.3, 1)))
    frame = panel("Bonnet", TOP, grow(outline, TOP, -0.0025), "PaintDark", holes=holes, grid=(0.3, 0.3), deep=-0.012, lift=-0.0195, gap=0, hem=0.004, rim=False)
    felt = panel("Bonnet", TOP, grow(outline, TOP, -0.045), "Underbody", grid=(0.2, 0.2), deep=0.002, lift=-0.014, gap=0, rim=False)
    # both face the engine
    return join("Bonnet", [turn_over(frame), turn_over(felt)])


def windows():
    """Window openings, (y, z). The front one stops short of the pillar: a black plate there carries the mirror."""
    w = {}
    w["F"] = ring([(0.655, 0.968), (0.655, 1.049), (0.290, 1.3015), (0.05, 1.314), (-0.292, 1.3195), (-0.297, 0.968)], [0.014, 0.020, 0.05, 0, 0.020, 0.014], 0.16, 3)
    w["R"] = ring([(-0.393, 0.968), (-0.388, 1.3190), (-0.75, 1.3120), (-0.985, 1.2945), (-1.100, 1.186), (-1.100, 0.968)], [0.014, 0.020, 0.2, 0.05, 0.016, 0.014], 0.16, 3)
    w["Q"] = ring([(-1.128, 0.968), (-1.128, 1.160), (-1.330, 0.968)], [0.014, 0.016, 0.016], 0.16, 3)
    return w


def glass(s):
    win = windows()
    kids = {}
    for nm in "FRQ":
        edge = on_side(win[nm], house)
        g = panel("Glass", SIDE, grow(edge, SIDE, 0.009, house), "Glass", sdf=house, grid=(0.4, 0.2), deep=0.0042, lift=-0.0125, gap=0, hem=0.0008, side="GlassTint", back="Glass")
        # rubber bead between glass and frame
        bead = panel("Seal", SIDE, edge, "Rubber", sdf=house, holes=[grow(edge, SIDE, -0.006, house)], grid=(9, 9), deep=0.010, lift=-0.0045, gap=0, hem=0.0012, rim=False)
        kids[nm] = (g, bead)
    # Windscreen and rear glass with rubber surrounds, and a tinted band along the top
    for nm, side, top_, foot in (("Windscreen", "ws_side", "ws_top", "ws_foot"), ("RearGlass", "rs_side", "rs_top", "rs_foot")):
        o = whole(loop(s[foot][::-1], s[side], s[top_]))
        panel(nm, TOP, o, "Glass", sdf=house, grid=(0.15, 0.13), deep=0.005, lift=-0.0030, gap=0.004, hem=0.001, side="GlassTint", back="Glass")
        panel(nm + "Seal", TOP, o, "Rubber", sdf=house, holes=[grow(o, TOP, -0.013, house)], grid=(9, 9), deep=0.010, lift=0.0012, gap=0.0005, hem=0.0025, rim=False)
    band = [screen_point(u, 0.80) for u in np.linspace(-0.94, 0.94, 15)] + [screen_point(u, 0.95) for u in np.linspace(0.94, -0.94, 15)]
    panel("ScreenBand", TOP, snap(band, house), "GlassTint", sdf=house, grid=(0.12, 0.2), deep=0.0002, lift=-0.0010, gap=0, hem=0.0001, rim=False)
    # Rear heater lines
    v, f = [], []
    for i in range(11):
        q = snap([screen_point(u, 0.12 + 0.068 * i, REAR) for u in np.linspace(-0.88, 0.88, 5)], house)
        up = np.array([0, 0.77, 0.64]) * 0.0009
        b = len(v)
        for a, m in zip(q, gradient(house, q)):
            v += [Vector(a - m * 0.0092 - up), Vector(a - m * 0.0092 + up)]
        f += [t for k in range(4) for t in ((b + 2 * k, b + 2 * k + 1, b + 2 * k + 3, b + 2 * k + 2), (b + 2 * k + 2, b + 2 * k + 3, b + 2 * k + 1, b + 2 * k))]
    obj("RearHeater", v, f, "Rubber", solid=-1)
    return kids


# ------------------------------------------------------------------ outside trim
def seat_on(p, along=(0, 1, 0), sdf=body, lift=0.0):
    """Frame at a skin point: x along the car (or as given), z straight out."""
    p = np.asarray(p, float)
    n = Vector(gradient(sdf, p[None])[0])
    x = Vector(along)
    x = (x - n * x.dot(n)).normalized()
    y = n.cross(x)
    m = Matrix((x, y, n)).transposed().to_4x4()
    m.translation = Vector(p) + n * lift
    return m


def moulding(name, y0, y1, sdf=body, z=(0.470, 0.530)):
    """Black rub strip along the flank."""
    o = on_side(np.vstack([line([(y0, z[0]), (y1, z[0])], 0.16), line([(y1, z[1]), (y0, z[1])], 0.16)]), sdf)
    return panel(name, SIDE, o, "PlasticBlack", sdf=sdf, grid=(0.2, 0.2), deep=0.0015, lift=0.0085, gap=0, hem=0.005)


def doors(parts, kids):
    """Gather what moves with each door, on both sides."""
    rail = {"F": (0.893, -0.334), "R": (-0.356, at_arch(DOOR_ARCH + 0.008, 0.470, -AXLE, 1))}
    spots = {"F": -0.225, "R": -1.300}
    for d in "FR":
        bits = {"": parts["door"][d], ".Frame": parts["frame"][d], ".Moulding": moulding("m", *rail[d])}
        # outside handle: dark cup in the skin, a flap to pull, a lock on the front doors
        f = seat_on(on_side([(spots[d], 0.812)])[0], (0, -1, 0))
        up = 1 if f.col[1].z > 0 else -1
        h = [block("h", (0.150, 0.052, 0.012), f @ T((0, 0, 0.001)), "PlasticBlack", 0.004)]
        h.append(block("h", (0.108, 0.036, 0.004), f @ T((0.010, -0.002 * up, 0.0062)), "Void", 0.001))
        h.append(block("h", (0.104, 0.024, 0.012), f @ T((0.010, 0.006 * up, 0.011)) @ R(-10 * up, "X"), "PlasticBlack", 0.0045))
        if d == "F":
            h.append(spin("h", [(0.0085, 0), (0.0080, 0.003), (0.006, 0.0035), (0, 0.0035)], f @ T((-0.060, 0, 0.007)), "Steel", 14))
            h.append(box("h", (0.0014, 0.007, 0.0004), f @ T((-0.060, 0, 0.0107)), "Void", 0))
        bits[".Handle"] = join("h", h)
        x_in, y_in, y_out = 0.795, (0.898 if d == "F" else B_GAP - 0.010), (B_GAP + 0.012 if d == "F" else -1.408)
        bits[".Hinges"] = join("k", [block("k", (0.050, 0.030, 0.060), T((x_in, y_in, z)), "PaintDark", 0.005) for z in (0.42, 0.74)])
        bits[".Latch"] = block("l", (0.030, 0.014, 0.050), T((x_in, y_out, 0.66 if d == "F" else 0.83)), "Steel", 0.003)
        bits[".Seal"] = kids["F"][1] if d == "F" else join("s", [kids["R"][1], kids["Q"][1]])
        if d == "R":
            bits[".QuarterGlass"] = kids["Q"][0]
        y, z = HINGE[d]
        x = float(on_side([(y, z)])[0][0]) - 0.012
        for k, v in bits.items():
            v.name = f"Door_{d}R{k}"
            w = mirrored(v, f"Door_{d}L{k}")
            for ob, sx in ((v, 1), (w, -1)):
                moving(ob, (sx * x, y, z), "z", (0, 0, sx), use=f"door{NUMBER[d, sx]}" if k in ("", ".Handle") else None)
        g = kids[d][0]
        g.name = f"Window_{d}R"
        for ob, sx in ((g, 1), (mirrored(g, f"Window_{d}L"), -1)):
            moving(ob, (sx * 0.74, 0.18 if d == "F" else -0.75, 0.96), "z", (sx * 0.348, 0, -1), "Door_" + d + ("R" if sx > 0 else "L"))
            ob["slide"] = 0.36  # metres down along axis_dir when fully open


def bumpers():
    # Front: one piece from arch to arch, with an air intake and two lamp openings
    yf, yr = at_arch(ARCH_R, 0.582, AXLE, 1), at_arch(ARCH_R, 0.604, -AXLE, -1)
    low = 0.215
    ya = at_arch(ARCH_R, low, AXLE, 1)
    side = on_side(arc(AXLE, ARCH_C, ARCH_R, ang(ARCH_R, low), ang(ARCH_R, 0.582), 7), bumper)
    under, ledge = around(low, ya, bumper)[::-1], around(0.582, yf, bumper)
    holes = [on_front(ring([(-0.44, 0.262), (0.44, 0.262), (0.42, 0.338), (-0.42, 0.338)], 0.012, 0.08), bumper)]
    for k in (-1, 1):
        holes.append(on_front(ring([(k * 0.500, 0.350), (k * 0.660, 0.350), (k * 0.660, 0.420), (k * 0.500, 0.420)], 0.010, 0.06), bumper))
    panel("Bumper_F", NOSE, whole(loop(under, side, ledge)), "Paint", sdf=bumper, holes=holes, grid=(0.075, 0.075), deep=0.030, gap=0.001, hem=0.004, side="PaintDark")
    # Rear
    low = 0.245
    ya = at_arch(ARCH_R, low, -AXLE, -1)
    side = on_side(arc(-AXLE, ARCH_C, ARCH_R, 180 - ang(ARCH_R, low), 180 - ang(ARCH_R, 0.604), 7), bumper)
    under, ledge = around(low, ya, bumper, False)[::-1], around(0.604, yr, bumper, False)
    panel("Bumper_R", TAIL, whole(loop(under, side, ledge)), "Paint", sdf=bumper, grid=(0.075, 0.075), deep=0.030, gap=0.001, hem=0.004, side="PaintDark")
    # Painted shelf from each bumper back to the body, and a dark filler under the lamps
    for nm, front, zb, z0, y0 in (("Bumper_F", True, 0.582, 0.590, yf), ("Bumper_R", False, 0.604, 0.612, yr)):
        a = around(zb, y0, bumper, front)
        a = np.vstack([flip(a), a[::-1][1:]]) - (0, 0, 0.0012)
        c = a.copy()
        for _ in range(14):  # straight back to the body at the same height
            g = gradient(body, c)
            g[:, 2] = 0
            g /= np.linalg.norm(g, axis=1)[:, None]
            c -= g * (body(c) + 0.020)[:, None] * 0.9
        b = a + (c - a) * 0.10 + (0, 0, 0.0035)
        c[:, 2] = z0 + 0.002
        sh = sheet(nm + "Shelf", [[Vector(q) for q in l] for l in (a, b, c)], "Paint", (0, 0, 1), 60)
        sheet(nm + "Filler", [[Vector(q) + Vector((0, 0, h)) for q in c] for h in (-0.045, 0.026)], "PlasticBlack", (0, 1 if front else -1, 0), 60)
        join(nm, [bpy.data.objects[nm], sh])
    # Black strips, in line with the ones on the doors
    for nm, ch, front, y0 in (("BumperStrip_F", NOSE, True, at_arch(ARCH_R + 0.012, 0.500, AXLE, 1)), ("BumperStrip_R", TAIL, False, at_arch(ARCH_R + 0.012, 0.500, -AXLE, -1))):
        half = np.vstack([around(0.470, y0, bumper, front)[::-1], around(0.530, y0, bumper, front)])
        panel(nm, ch, whole(half), "PlasticBlack", sdf=bumper, grid=(0.09, 0.2), deep=0.0015, lift=0.0085, gap=0, hem=0.005)
    pair(moulding("m", 0.915, at_arch(ARCH_R + 0.010, 0.500, AXLE, -1)), "WingMoulding_R", "WingMoulding_L")


def mirrors():
    """Door mirrors: a black plate at the window corner, an arm and a rounded shell with the glass set in."""
    y0, z0, n = 0.735, 1.000, 16
    p = on_side([(y0, z0)])[0]
    v = []
    prof = ((0.0, 0.030, 0.026, 0.0), (0.030, 0.034, 0.032, 0.004), (0.050, 0.050, 0.054, 0.006), (0.075, 0.056, 0.066, 0.006), (0.150, 0.058, 0.069, 0.000), (0.215, 0.054, 0.064, -0.010), (0.240, 0.040, 0.050, -0.018), (0.247, 0.020, 0.028, -0.022))
    for t, w, h, dy in prof:
        for k in range(n):
            a = 2 * math.pi * k / n
            ca, sa = math.cos(a), math.sin(a)
            y = max(-w * 0.62, w * abs(ca) ** 0.8 * (1 if ca > 0 else -1))  # flat at the back, rounded at the front
            v.append(Vector((p[0] - 0.008 + t, y0 + dy + y, z0 + 0.022 * min(1, t / 0.08) + h * abs(sa) ** 0.75 * (1 if sa > 0 else -1))))
    f = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(prof) - 1) for i in range(n)] + [tuple(range(len(v) - n, len(v)))]
    m = [obj("Mirror", v, f, "PlasticBlack", angle=50)]
    g = T((p[0] + 0.142, y0 - 0.0375, z0 + 0.022)) @ R(-3, "Z") @ R(90, "X")
    m.append(block("Mirror", (0.186, 0.118, 0.006), g, "PlasticBlack", 0.002))
    m.append(block("Mirror", (0.176, 0.108, 0.003), g @ T((0, 0, 0.0032)), "Mirror", 0.0010))
    m.append(block("Mirror", (0.010, 0.060, 0.045), T((p[0] - 0.004, y0 + 0.002, z0 - 0.002)) @ R(-19, "Y"), "PlasticBlack", 0.004))
    m = join("Mirror_R", m)
    for ob, sx in ((m, 1), (mirrored(m, "Mirror_L"), -1)):
        moving(ob, (sx * p[0], y0, z0), "z", (0, 0, sx), "Door_F" + ("R" if sx > 0 else "L"))


def posts(s):
    """Painted post behind the gap between the front and rear doors, sill to roof, with its two hinges' plates."""
    zs = [0.20, 0.45, 0.70, 0.90, 0.955, 1.10, 1.24, 1.345]
    rows = []
    for dy, lift in ((-0.062, -0.080), (-0.045, -0.066), (0.045, -0.066), (0.062, -0.080)):
        q = on_side([(B_GAP + 0.018 * max(0, z - BELT) + dy, z) for z in zs])
        up = np.array([0.030 if z > BELT else 0.0 for z in zs])[:, None]  # the window frames are thinner than the doors
        rows.append([Vector(a) for a in q + gradient(body, q) * (lift + up)])
    a = sheet("Post_R", rows, "PaintDark", (1, 0, 0), 40, both=True)
    mirrored(a, "Post_L")


def build():
    s = seams()
    posts(s)
    parts = panels(s)
    doors(parts, glass(s))
    bumpers()
    mirrors()
    return s
