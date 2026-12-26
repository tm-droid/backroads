"""Body panels, doors, tailgate, glass, bumpers, mirrors and rust of the hatchback. Seams are shared curves, so gaps are even."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector

import sedan_surf as base
from cabin import foot_t
from hatchback_surf import (ARCH_C, ARCH_R, AXLE, GATE, NOSE, REAR, SIDE, TAIL, TOP, arc, around, bend, body, bumper, dedupe, drape, flank, flip, gradient, grow, house, line, lip_rows, mirrored, on_front, on_gate, on_rear, on_side, on_top, panel, ring, screen_point, snap)
from kit import box, join, obj, slot
from sedan_body import loop, turn_over, whole
from sedan_kit import R, T, block, sheet, spin

SILL, SILL_LOW = 0.250, 0.162
BELT = 0.925
DOOR_F, DOOR_B = 0.775, -0.500
NOSE_Z = 0.704
LAMP_X, LAMP_Y = 0.600, 1.632  # where the bonnet ends across the nose, and how far the lamp wraps round
TAIL_LOW, TAIL_TOP = 0.600, 0.884
TAIL_X, TAIL_Y = 0.612, -1.690
GATE_PIVOT = (0.0, -1.400, 1.340)
GATE_OPEN = 78.0
BONNET_PIVOT = (0.0, 1.052, 0.862)


def mv(ob, pivot, axis_dir, parent=None, use=None, **k):
    """Record how a part moves: pivot, direction, and open_deg, travel, sweep or top as given. Plus always does what the name says."""
    d = Vector(axis_dir).normalized()
    ob["pivot"] = tuple(float(c) for c in pivot)
    ob["axis"] = "xyz"[max(range(3), key=lambda i: abs(d[i]))]
    ob["axis_dir"] = tuple(round(float(c), 6) for c in d)
    if parent:
        ob["parent_part"] = parent
    if use:
        ob["use"] = use
    if "travel" in k:
        ob["move"] = "slide"
    for a, b in k.items():
        ob[a] = float(b)
    return ob


def at_arch(r, z, axle, side):
    """y where a circle round the wheel centre crosses height z; side +1 is the front of the circle."""
    return axle + side * math.sqrt(r * r - (z - ARCH_C) ** 2)


def ang(r, z):
    return math.degrees(math.asin((z - ARCH_C) / r))


def gate_v(z):
    """How far up the tailgate's own slope a height lies."""
    return float(GATE.flat(on_rear([(0.30, z)]))[0][1])


def flank_to(path, x):
    """The part of a wrap-round line lying outside x, from there back to the flank."""
    i = int(np.argmax(path[:, 0] < x))
    a, b = path[i - 1], path[i]
    p = a + (b - a) * (a[0] - x) / (a[0] - b[0])
    rest = path[:i][::-1]
    return np.vstack([snap(p), rest[np.linalg.norm(rest - p, axis=1) > 0.012]])


# ------------------------------------------------------------------ seams (right-hand side, 3D points on the skin)
def seams():
    s = {}
    yz = lambda p, gap=0.06: on_side(line(p, gap))  # noqa: E731
    s["door_front"] = yz([(DOOR_F, SILL), (DOOR_F, 0.60), (DOOR_F, 0.888)])
    s["door_sill"] = yz([(DOOR_F, SILL), (DOOR_B + 0.070, SILL)], 0.10)
    s["pillar"] = on_side(np.vstack([bend([(DOOR_F, 0.888), (0.764, 0.907), (0.728, 0.937)], 4)[:-1], line([(0.728, 0.937), (0.303, 1.264)], 0.08), bend([(0.303, 1.264), (0.262, 1.290), (0.200, 1.303)], 4)[1:]]))
    s["top"] = on_side(bend([(0.200, 1.303), (0.03, 1.311), (-0.20, 1.3155), (-0.476, 1.3155)], 7))
    s["door_back"] = on_side(np.vstack([line([(-0.476, 1.3155), (DOOR_B, 0.940), (DOOR_B, 0.330)], 0.075), bend([(DOOR_B, 0.330), (-0.492, 0.288), (-0.468, 0.260), (DOOR_B + 0.070, SILL)], 5)[1:]]))
    # screens
    s["ws_side"] = snap([screen_point(0.965, t) for t in np.linspace(0.060, 0.965, 11)], house)
    s["ws_top"] = snap([screen_point(u, 0.965) for u in np.linspace(0.965, 0, 8)], house)
    s["ws_foot"] = snap([screen_point(u, foot_t(u)) for u in (0.965, 0.92, 0.84, 0.72, 0.55, 0.36, 0.18, 0)], house)
    # tailgate, drawn in its own flat map
    v0, v1, v2, v3 = (gate_v(z) for z in (TAIL_LOW, TAIL_TOP, 0.925, 0.970))
    vt = float(GATE.flat(on_top([(0.0, -1.412)]))[0][1])
    s["gate_lamp"] = on_gate(line([(0.602, v0), (TAIL_X, v1)], 0.07))
    s["gate_side"] = on_gate(np.vstack([bend([(TAIL_X, v1), (0.627, v2), (0.624, v3)], 4)[:-1], line([(0.624, v3), (0.538, vt - 0.050)], 0.05)]))
    s["gate_corner"] = on_gate(bend([(0.538, vt - 0.050), (0.527, vt - 0.018), (0.500, vt - 0.003), (0.460, vt)], 5))
    s["gate_top"] = on_gate([(x, vt) for x in np.linspace(0.460, 0, 6)])
    s["gate_low"] = on_gate([(x, v0) for x in np.linspace(0.602, 0, 9)])
    f, r = s["ws_side"][-1], s["gate_corner"][0]
    s["ditch"] = np.vstack([f[None], on_top(bend([(f[0], f[1]), (0.532, 0.05), (0.538, -0.45), (0.538, -0.95), (0.538, -1.24), (r[0], r[1])], 14))[1:-1], r[None]])
    # bonnet
    w0 = on_top(s["ws_side"][:1, :2])[0]
    s["foot"] = np.vstack([s["door_front"][-1:], on_top(line([s["door_front"][-1][:2], w0[:2]], 0.045))[1:]])
    s["cowl_side"] = on_top(line([w0[:2], (0.660, 1.030)], 0.06))
    s["bonnet_side"] = np.vstack([on_top(bend([(0.660, 1.030), (0.660, 1.20), (0.655, 1.42), (0.641, 1.60), (0.622, 1.725)], 10)), on_front([(LAMP_X, NOSE_Z)])])
    s["bonnet_back"] = on_top([(x, 1.066 - 0.036 * (x / 0.660) ** 2) for x in np.linspace(0, 0.660, 9)])
    s["bonnet_nose"] = on_front([(x, NOSE_Z) for x in np.linspace(LAMP_X, 0, 9)])
    # front lamp opening, wrapping onto the flank
    s["lamp_top"] = flank_to(around(NOSE_Z, LAMP_Y, corner=14), LAMP_X)
    s["lamp_back"] = np.vstack([s["lamp_top"][-1:], on_side([(LAMP_Y + 0.001, z) for z in (0.676, 0.646, 0.616, 0.582)])])
    s["wing_low"] = on_side(line([(LAMP_Y + 0.001, 0.582), (at_arch(ARCH_R, 0.582, AXLE, 1), 0.582)], 0.09))
    s["arch_f"] = on_side(arc(AXLE, ARCH_C, ARCH_R, ang(ARCH_R, 0.582), 180 - ang(ARCH_R, SILL), 25))
    s["wing_sill"] = yz([(at_arch(ARCH_R, SILL, AXLE, -1), SILL), (DOOR_F, SILL)])
    # tail
    s["tail_top"] = flank_to(around(TAIL_TOP, TAIL_Y, front=False, corner=14), TAIL_X)
    s["tail_back"] = on_side(line([(TAIL_Y, TAIL_TOP), (TAIL_Y - 0.004, TAIL_LOW)], 0.07))
    s["quarter_low"] = on_side(line([(TAIL_Y - 0.004, TAIL_LOW), (at_arch(ARCH_R, TAIL_LOW, -AXLE, -1), TAIL_LOW)], 0.09))
    s["arch_r"] = on_side(arc(-AXLE, ARCH_C, ARCH_R, 180 - ang(ARCH_R, TAIL_LOW), ang(ARCH_R, SILL_LOW), 26))
    s["sill_low"] = on_side(line([(at_arch(ARCH_R, SILL_LOW, -AXLE, 1), SILL_LOW), (at_arch(ARCH_R, SILL_LOW, AXLE, -1), SILL_LOW)], 0.12))
    s["arch_stub"] = on_side(arc(AXLE, ARCH_C, ARCH_R, 180 - ang(ARCH_R, SILL_LOW), 180 - ang(ARCH_R, SILL), 3))
    return s


def windows():
    """Window openings, (y, z)."""
    return {
        "F": ring([(0.548, 0.944), (0.548, 1.026), (0.243, 1.261), (0.03, 1.276), (-0.436, 1.281), (-0.446, 0.944)], [0.014, 0.020, 0.05, 0, 0.022, 0.014], 0.16, 3),
        "Q": ring([(-0.572, 0.956), (-0.558, 1.279), (-1.02, 1.266), (-1.205, 1.236), (-1.392, 0.956)], [0.016, 0.022, 0.2, 0.060, 0.045], 0.16, 7),
        "QO": ring([(-0.522, 0.936), (-0.502, 1.303), (-1.02, 1.289), (-1.228, 1.256), (-1.440, 0.936)], [0.006, 0.006, 0.2, 0.075, 0.055], 0.09, 7),
    }


def flanged(p):
    """Where a turned flange may show under the next panel: not in the wheel arches, under the car or below the glass."""
    r = np.minimum(np.hypot(p[:, 1] - AXLE, p[:, 2] - ARCH_C), np.hypot(p[:, 1] + AXLE, p[:, 2] - ARCH_C))
    return (r > ARCH_R + 0.030) & (p[:, 2] > SILL_LOW + 0.02) & (p[:, 1] > -1.40)


UPPER = (0.206, 0.182, 0.155, 0.110, 0.060, 0.024, 0.004, -0.011, -0.034)  # rows round the pressed line
LOWER = (-0.10, -0.19, -0.29, -0.39, -0.445)
NEAR = (0.05, 0.13, 0.25, 0.42, 0.62, 0.82, 0.95)


def clear(p, r=ARCH_R + 0.142):
    """Drop points that would crowd the rings laid round the wheel arches."""
    p = np.asarray(p, float).reshape(-1, 3)
    return p[np.minimum(np.hypot(p[:, 1] - AXLE, p[:, 2] - ARCH_C), np.hypot(p[:, 1] + AXLE, p[:, 2] - ARCH_C)) > r]


RINGS = tuple(ARCH_R + d for d in (0.009, 0.024, 0.042, 0.062, 0.084, 0.106, 0.128))


def panels(s):
    out = {}
    win = windows()
    # Side of the shell: screen pillar, roof rail, rear quarter and pillar, sill
    c = loop(s["ws_side"], s["ditch"], s["gate_side"], s["tail_top"], s["tail_back"], s["quarter_low"], s["arch_r"], s["sill_low"], s["arch_stub"], s["wing_sill"], s["door_sill"], s["door_back"], s["top"], s["pillar"], s["foot"])
    flap = on_side(ring([(-1.265, 0.752), (-1.395, 0.752), (-1.395, 0.868), (-1.265, 0.868)], 0.024, 0.06))
    qo = on_side(win["QO"])
    up = s["gate_side"]
    rear_edge = on_side(bend([(-1.440, 0.930), (-1.452, 0.955), (-1.350, 1.110), (-1.262, 1.235), (-1.215, 1.275)], 10))
    pts = [
        drape(np.arange(0.34, 0.75, 0.045), s["ws_side"], s["pillar"][3:], NEAR),
        drape(np.arange(-0.42, 0.29, 0.10), s["ditch"], s["top"], (0.12, 0.35, 0.62, 0.86)),
        drape(np.arange(-1.18, -0.50, 0.10), s["ditch"], on_side([(y, 1.306 - 0.010 * (y + 0.5) ** 2) for y in np.linspace(-0.4, -1.3, 8)]), (0.12, 0.35, 0.62, 0.84)),
        base.between(up, rear_edge, (0.04, 0.10, 0.18, 0.28, 0.40, 0.55, 0.72, 0.88), np.linspace(0.08, 0.96, 10), body),
        clear(flank(np.arange(-1.62, -0.51, 0.075), UPPER)),
        lip_rows(-AXLE, RINGS, -8, 117, 20),
        clear(flank(np.arange(-0.80, -0.51, 0.09), LOWER)),
        np.vstack([around(z, -1.42, front=False, corner=9)[1:11] for z in (0.900, 0.918, 0.940, 0.965)]),
        on_side([(y, 0.210) for y in np.arange(-0.8, 0.8, 0.2)]),
    ]
    opts = dict(pts=pts, deep=0.058, side="PaintDark", lip=0.024, lip_if=flanged, lip_back=0.94)
    panel("BodySide_R", SIDE, c, "Paint", holes=[flap, qo], **opts)
    b = panel("tmp", SIDE, c, "Paint", holes=[qo], **opts)
    mirrored(b, "BodySide_L")
    bpy.data.objects.remove(b, do_unlink=True)
    for nm in ("BodySide_R", "BodySide_L"):
        side = bpy.data.objects[nm]
        i, j, k = slot(side, "PaintDark"), slot(side, "PlasticBlack"), slot(side, "Paint")
        for q in side.data.polygons:
            z, y = q.center.z, q.center.y
            if q.material_index == i and z > 0.945 and y > -1.46:  # edges round the glass are covered by black seals
                q.material_index = j
            elif q.material_index == i and y > 0.55 and z > 0.60:  # seen at the feet of the screen pillars from the seats
                q.material_index = j
            elif q.material_index == k and -0.530 < y < -0.470 and 0.930 < z < 1.300:  # blackout tape down the middle post
                q.material_index = j
    f = panel("FuelFlap", SIDE, flap, "Paint", grid=(0.05, 0.05), deep=0.012, side="PaintDark", back="PaintDark")
    dent = spin("d", [(0.017, 0.0004), (0.013, -0.002), (0, -0.003)], seat_on(on_side([(-1.375, 0.81)])[0]), "PaintDark", 12, 60)
    mv(join("FuelFlap", [f, dent]), on_side([(-1.267, 0.81)])[0], (0, 0, 1), use="fuel", open_deg=100)
    # Roof and its rain strips
    roof_pts = on_top([(k * x, y) for y in (0.26, 0.12, -0.05, -0.25, -0.45, -0.65, -0.85, -1.05, -1.22, -1.32, -1.372) for x in (0, 0.17, 0.33, 0.45, 0.505) for k in ((-1, 1) if x else (1,))])
    panel("Roof", TOP, whole(loop(s["ws_top"][::-1], s["ditch"], s["gate_corner"], s["gate_top"])), "Paint", pts=[roof_pts], deep=0.020, side="PaintDark")
    strip = np.array(s["ditch"])
    for k in (1, -1):
        e = strip * (k, 1, 1)
        n = gradient(body, snap(e))
        rows_ = [[Vector(q + np.array([k * off, 0, 0]) + m * h) for q, m in zip(e, n)] for off, h in ((-0.0070, 0.0006), (-0.0045, 0.0034), (0.0045, 0.0034), (0.0070, 0.0006))]
        sheet("RoofStrip", rows_, "Rubber", (0, 0, 1), 80)
    # Wings: the right one came off another car
    w = loop(s["door_front"], s["foot"], s["cowl_side"], s["bonnet_side"], s["lamp_top"], s["lamp_back"], s["wing_low"], s["arch_f"], s["wing_sill"])
    inner = np.vstack([s["foot"][1:], s["cowl_side"][1:], s["bonnet_side"][1:-1]])
    low = on_side([(y, base.np.interp(y, (0.7, 1.4, 1.65), (0.790, 0.765, 0.715))) for y in np.linspace(0.70, 1.66, 20)])
    pts = [clear(drape(np.arange(0.815, 1.74, 0.050), inner, low, (0.06, 0.16, 0.30, 0.46, 0.62, 0.78, 0.92))), clear(flank(np.arange(0.81, 1.65, 0.066), (0.055, 0.024, 0.004, -0.011, -0.034))), lip_rows(AXLE, RINGS, 58, 184, 20)]
    r = panel("Wing_R", SIDE, w, "Paint", pts=pts, deep=0.058, side="PaintDark", lip=0.024, lip_if=flanged)
    i, j = slot(r, "PaintDark"), slot(r, "PlasticBlack")
    for q in r.data.polygons:
        if q.material_index == i and q.center.y < 1.02 and q.center.z > 0.60:
            q.material_index = j
    mirrored(r, "Wing_L")
    r.data.materials[0] = bpy.data.materials["PaintOdd"]
    # Bonnet: skin, and its pressed inner frame in bare body colour
    bon = whole(loop(s["bonnet_back"], s["bonnet_side"], s["bonnet_nose"]))
    rows_ = []
    for y in (1.09, 1.17, 1.27, 1.38, 1.50, 1.61, 1.69, 1.745, 1.785, 1.815, 1.837, 1.850):
        f = 0.30 + 0.10 * float(base.step(1.85, 1.0, y))
        e = float(np.interp(y, s["bonnet_side"][:, 1], s["bonnet_side"][:, 0]))
        xs = [0.0, f * 0.36, f * 0.72, f - 0.024, f - 0.010, f + 0.010, f + 0.024, (f + e) / 2 + 0.01, e - 0.020]
        rows_ += [(k * x, y) for x in xs for k in ((-1, 1) if x else (1,))]
    b = panel("Bonnet", TOP, bon, "Paint", pts=[on_top(rows_)], deep=0.018, side="PaintDark")
    mv(join("Bonnet", [b, bonnet_inner(bon)]), BONNET_PIVOT, (1, 0, 0), use="bonnet", open_deg=54)
    out["gate"] = tailgate(s)
    # Doors
    y_low = s["door_back"][s["door_back"][:, 2] < BELT - 0.004]
    door = loop(on_side(line([(DOOR_F, 0.888), (DOOR_F, SILL)], 0.07)), s["door_sill"], np.vstack([y_low[::-1], on_side([(DOOR_B, BELT)])]), on_side(np.vstack([line([(DOOR_B, BELT), (0.742, BELT)], 0.060), [(0.764, 0.907), (DOOR_F, 0.888)]])))
    out["door"] = panel("Door", SIDE, door, "Paint", pts=[flank(np.arange(-0.46, 0.76, 0.115), UPPER + LOWER), flank(np.arange(-0.46, 0.76, 0.0575), (0.2155,))], deep=0.032, side="PaintDark", back="PaintDark")
    up_f = s["pillar"][s["pillar"][:, 2] > BELT + 0.002]
    yp = float(np.interp(BELT, s["pillar"][:, 2], s["pillar"][:, 1]))
    up_b = s["door_back"][s["door_back"][:, 2] > BELT + 0.004]
    fr = loop(on_side(line([(DOOR_B, BELT), (yp, BELT)], 0.12)), np.vstack([on_side([(yp, BELT)]), up_f]), s["top"], np.vstack([up_b, on_side([(DOOR_B, BELT)])]))
    out["frame"] = panel("Frame", SIDE, fr, "PlasticBlack", holes=[on_side(win["F"])], grid=(9, 9), deep=0.028, back="PlasticBlack", lift=0.0006)
    # Black surround of the fixed rear side window
    q = panel("QuarterFrame_R", SIDE, qo, "PlasticBlack", holes=[on_side(win["Q"])], grid=(9, 9), deep=0.022, back="PlasticBlack", lift=0.0004)
    mirrored(q, "QuarterFrame_L")
    return out


def bonnet_inner(outline):
    """Underside of the bonnet: a pressed frame with open hollows. No sound felt at this price."""
    far = [outline[0]]
    for q in outline[1:]:
        if min(np.linalg.norm(q - far[-1]), np.linalg.norm(q - far[0])) > 0.055 or len(far) == 1:
            far.append(q)
    outline = np.array(far)
    holes = []
    for k in (-1, 1):
        for q in (((0.045, 1.16), (0.27, 1.14), (0.20, 1.66), (0.045, 1.66)), ((0.33, 1.135), (0.56, 1.11), (0.55, 1.32), (0.31, 1.32)), ((0.30, 1.385), (0.54, 1.385), (0.515, 1.64), (0.265, 1.66))):
            holes.append(on_top(ring([(k * x, y) for x, y in q], 0.035, 0.3, 2)))
    frame = panel("Bonnet", TOP, grow(outline, TOP, -0.0025), "PaintDark", holes=holes, grid=(0.3, 0.3), deep=-0.012, lift=-0.0185, gap=0, hem=0.004, rim=False)
    skin = panel("Bonnet", TOP, grow(outline, TOP, -0.045), "PaintDark", grid=(0.2, 0.2), deep=0.002, lift=-0.0060, gap=0, rim=False)
    return join("Bonnet", [turn_over(frame), turn_over(skin)])


def gate_glass():
    return snap([screen_point(u, t, REAR) for u, t in ring([(-0.965, 0.115), (0.965, 0.115), (0.965, 0.905), (-0.965, 0.905)], 0.075, 0.24, 3)], house)


def tailgate(s):
    """Rear hatch: skin with its glass, pressed inner frame. Everything here swings about the roof hinge."""
    edge = whole(loop(s["gate_top"][::-1], s["gate_corner"], s["gate_side"], s["gate_lamp"], s["gate_low"]))
    g = gate_glass()
    v = lambda z: gate_v(z)  # noqa: E731
    xs = (0, 0.16, 0.32, 0.46, 0.55, 0.585)
    low = on_gate([(k * x, v(z)) for z in (0.622, 0.66, 0.70, 0.74, 0.79, 0.84, 0.872, 0.892, 0.908, 0.924) for x in xs for k in ((-1, 1) if x else (1,))])
    skin = panel("Tailgate", GATE, edge, "Paint", holes=[g], pts=[low], deep=0.030, side="PaintDark", back="PaintDark")
    mv(skin, GATE_PIVOT, (-1, 0, 0), use="boot", open_deg=GATE_OPEN)
    parts = {"Glass": panel("g", GATE, grow(g, GATE, 0.010, house), "Glass", sdf=house, grid=(0.16, 0.14), deep=0.004, lift=-0.0040, gap=0, hem=0.001, side="GlassTint", back="Glass")}
    parts["Seal"] = panel("g", GATE, grow(g, GATE, 0.007, house), "Rubber", sdf=house, holes=[grow(g, GATE, -0.011, house)], grid=(9, 9), deep=0.012, lift=0.0016, gap=0, hem=0.0025, rim=True)
    # Heater lines, two of them scratched through
    vv, f = [], []
    for i in range(9):
        t = 0.20 + 0.078 * i
        spans = [(-0.88, 0.88)] if i not in (2, 6) else [(-0.88, 0.22), (0.27, 0.88)] if i == 2 else [(-0.88, -0.41), (-0.38, 0.88)]
        for a, b_ in spans:
            q = snap([screen_point(u, t, REAR) for u in np.linspace(a, b_, 4)], house)
            up = np.array([0, 0.58, 0.81]) * 0.0009
            b = len(vv)
            for p, m in zip(q, gradient(house, q)):
                vv += [Vector(p - m * 0.0092 - up), Vector(p - m * 0.0092 + up)]
            f += [t_ for k in range(3) for t_ in ((b + 2 * k, b + 2 * k + 1, b + 2 * k + 3, b + 2 * k + 2), (b + 2 * k + 2, b + 2 * k + 3, b + 2 * k + 1, b + 2 * k))]
    parts["Heater"] = obj("h", vv, f, "Steel", solid=-1)
    for k, o in parts.items():
        o.name = "Tailgate." + k
        mv(o, GATE_PIVOT, (-1, 0, 0))
    return skin


# ------------------------------------------------------------------ glass
def glass(s):
    win = windows()
    kids = {}
    for nm in "FQ":
        edge = on_side(win[nm], house)
        g = panel("Glass", SIDE, grow(edge, SIDE, 0.009, house), "Glass", sdf=house, grid=(0.4, 0.2), deep=0.0040, lift=-0.0125, gap=0, hem=0.0008, side="GlassTint", back="Glass")
        bead = panel("Seal", SIDE, edge, "Rubber", sdf=house, holes=[grow(edge, SIDE, -0.006, house)], grid=(9, 9), deep=0.010, lift=-0.0045, gap=0, hem=0.0012, rim=False)
        kids[nm] = (g, bead)
    for g, nm in zip(kids["Q"], ("QuarterGlass", "QuarterSeal")):
        g.name = nm + "_R"
        mirrored(g, nm + "_L")
    o = whole(loop(s["ws_foot"][::-1], s["ws_side"], s["ws_top"]))
    panel("Windscreen", TOP, o, "Glass", sdf=house, grid=(0.15, 0.13), deep=0.005, lift=-0.0030, gap=0.004, hem=0.001, side="GlassTint", back="Glass")
    panel("WindscreenSeal", TOP, o, "Rubber", sdf=house, holes=[grow(o, TOP, -0.013, house)], grid=(9, 9), deep=0.010, lift=0.0012, gap=0.0005, hem=0.0025, rim=False)
    # Stone chip with a crack that has crept away from it, low on the passenger side
    q = [Vector(snap([screen_point(u, t)], house)[0]) for u, t in ((0.52, 0.30), (0.585, 0.285), (0.635, 0.315), (0.71, 0.30), (0.775, 0.33))]
    n = Vector(gradient(house, np.array([q[0]]))[0])
    rows = [[p - n * 0.0022 + Vector((0, -0.0006 * k, 0.0005 * k)) * (1 if i < 4 else 0.2) for i, p in enumerate(q)] for k in (-1, 1)]
    crack = sheet("c", rows, "DialWhite", n, both=True)
    star = [q[0] - n * 0.0022 + (Vector((math.cos(a), -0.8 * math.sin(a), 0.6 * math.sin(a))) * (0.0052 if i % 2 else 0.0018)) for i, a in enumerate(2 * math.pi * k / 14 for k in range(14))]
    join("ScreenChip", [crack, obj("c", star, [tuple(range(14)), tuple(range(13, -1, -1))], "PlateWhite", solid=-1)])
    return kids


# ------------------------------------------------------------------ outside trim
def seat_on(p, along=(0, 1, 0), sdf=body, lift=0.0):
    """Frame at a skin point: x along the car (or as given), z straight out."""
    p = np.asarray(p, float)
    n = Vector(gradient(sdf, p[None])[0])
    x = Vector(along)
    x = (x - n * x.dot(n)).normalized()
    m = Matrix((x, n.cross(x), n)).transposed().to_4x4()
    m.translation = Vector(p) + n * lift
    return m


HINGE = (DOOR_F - 0.004, 0.60)


def doors(parts, kids):
    """Gather what moves with each door, on both sides."""
    bits = {"": parts["door"], ".Frame": parts["frame"]}
    i, j = slot(parts["door"], "PaintDark"), slot(parts["door"], "PlasticBlack")
    for q in parts["door"].data.polygons:
        if q.material_index == i and q.center.z > 0.86:
            q.material_index = j
    # outside handle: a black lift-up flap over a dished cup, key lock below it
    f = seat_on(on_side([(-0.385, 0.806)])[0], (0, -1, 0))
    f = f if f.col[1].z > 0 else f @ R(180, "X") @ R(180, "Y")
    h = [block("h", (0.128, 0.060, 0.010), f, "PlasticBlack", 0.004), block("h", (0.100, 0.026, 0.004), f @ T((0, -0.012, 0.0042)), "Void", 0.001), block("h", (0.108, 0.026, 0.011), f @ T((0, 0.014, 0.008)) @ R(8, "X"), "PlasticBlack", 0.005)]
    lk = f @ T((-0.012, -0.058, 0.001))
    h += [spin("h", [(0.0115, 0), (0.0108, 0.0030), (0.0085, 0.0036), (0, 0.0036)], lk, "Steel", 14), box("h", (0.0014, 0.008, 0.0004), lk @ T((0, 0, 0.0038)), "Void", 0)]
    bits[".Handle"] = join("h", h)
    bits[".Hinges"] = join("k", [block("k", (0.050, 0.030, 0.060), T((0.735, DOOR_F - 0.006, z)), "PaintDark", 0.005) for z in (0.40, 0.72)])
    bits[".Latch"] = join("k", [block("l", (0.030, 0.012, 0.052), T((0.735, DOOR_B + 0.010, 0.62)), "Steel", 0.003), box("l", (0.012, 0.004, 0.030), T((0.735, DOOR_B + 0.003, 0.62)), "Void", 0)])
    bits[".Seal"] = kids["F"][1]
    y, z = HINGE
    x = float(on_side([(y, z)])[0][0]) - 0.012
    for k, v in bits.items():
        v.name = "Door_FR" + k
        w = mirrored(v, "Door_FL" + k)
        for ob, sx in ((v, 1), (w, -1)):
            mv(ob, (sx * x, y, z), (0, 0, sx), use=f"door{1 if sx < 0 else 2}" if k in ("", ".Handle") else None, open_deg=66)
    g = kids["F"][0]
    g.name = "Window_FR"
    for ob, sx in ((g, 1), (mirrored(g, "Window_FL"), -1)):
        mv(ob, (sx * 0.70, 0.05, 0.95), (sx * 0.336, 0, -1), "Door_F" + ("R" if sx > 0 else "L"), travel=0.352)


def bumpers():
    """Black plastic, chalky with age. One piece each, from arch to arch."""
    yf, yr = at_arch(ARCH_R + 0.004, 0.560, AXLE, 1), at_arch(ARCH_R + 0.004, 0.578, -AXLE, -1)
    low, r_ = 0.212, ARCH_R + 0.004
    side = on_side(arc(AXLE, ARCH_C, r_, ang(r_, low), ang(r_, 0.560), 8), bumper)
    under, ledge = around(low, at_arch(r_, low, AXLE, 1), bumper)[::-1], around(0.560, yf, bumper)
    holes = [on_front(ring([(-0.36, 0.268), (0.36, 0.268), (0.37, 0.372), (-0.37, 0.372)], 0.014, 0.08), bumper)]
    for k in (-1, 1):
        holes.append(on_front(ring([(k * 0.430, 0.385), (k * 0.588, 0.385), (k * 0.588, 0.450), (k * 0.430, 0.450)], 0.010, 0.06), bumper))
    rows = lambda y0, fr: [around(z, y0, bumper, fr, 9, 5) * (k, 1, 1) for z in (0.25, 0.31, 0.38, 0.45, 0.52, 0.552) for k in (-1, 1)]  # noqa: E731
    panel("Bumper_F", NOSE, whole(loop(under, side, ledge)), "PlasticFaded", sdf=bumper, holes=holes, pts=rows(yf + 0.03, True), deep=0.030, gap=0.001, hem=0.004, side="PlasticBlack")
    low = 0.238
    side = on_side(arc(-AXLE, ARCH_C, r_, 180 - ang(r_, low), 180 - ang(r_, 0.578), 8), bumper)
    under, ledge = around(low, at_arch(r_, low, -AXLE, -1), bumper, False)[::-1], around(0.578, yr, bumper, False)
    panel("Bumper_R", TAIL, whole(loop(under, side, ledge)), "PlasticFaded", sdf=bumper, pts=rows(yr - 0.03, False), deep=0.030, gap=0.001, hem=0.004, side="PlasticBlack")
    # The upper half carries a thicker pad with a rounded edge
    for nm, ch, front, y0, z0, z1 in (("BumperPad_F", NOSE, True, at_arch(r_ + 0.006, 0.515, AXLE, 1), 0.476, 0.551), ("BumperPad_R", TAIL, False, at_arch(r_ + 0.006, 0.530, -AXLE, -1), 0.486, 0.569)):
        half = np.vstack([around(z0, y0, bumper, front, 9, 5)[::-1], around(z1, y0, bumper, front, 9, 5)])
        mid = around((z0 + z1) / 2, y0, bumper, front, 9, 5)[1:]
        panel(nm, ch, whole(half), "PlasticFaded", sdf=bumper, pts=[mid, flip(mid)], deep=0.0015, lift=0.0105, gap=0, hem=0.006)
    # Shelf from each bumper back to the body
    for nm, front, zb, z0, y0 in (("Bumper_F", True, 0.560, 0.574, yf), ("Bumper_R", False, 0.578, 0.592, yr)):
        a = around(zb, y0, bumper, front)
        a = np.vstack([flip(a), a[::-1][1:]]) - (0, 0, 0.0012)
        c = a.copy()
        for _ in range(14):
            g = gradient(body, c)
            g[:, 2] = 0
            g /= np.linalg.norm(g, axis=1)[:, None]
            c -= g * (body(c) + 0.020)[:, None] * 0.9
        b = a + (c - a) * 0.16 + (0, 0, 0.0065)
        c[:, 2] = z0 + 0.002
        sh = sheet(nm + "Shelf", [[Vector(q) for q in l] for l in (a, b, c)], "PlasticFaded", (0, 0, 1), 70)
        sheet(nm + "Filler", [[Vector(q) + Vector((0, 0, h)) for q in c] for h in (-0.045, 0.026)], "PlasticBlack", (0, 1 if front else -1, 0), 60)
        join(nm, [bpy.data.objects[nm], sh])


def pod(look):
    """One door mirror, built for the right side: a shell drawn forward from the rim round the glass, so glass and pod turn together."""
    y0, z0, n = 0.612, 0.992, 20
    p = on_side([(y0, z0)])[0]
    g = T((p[0] + 0.112, y0 - 0.030, z0 + 0.016)) @ R(-look, "Z") @ R(86, "X")  # local z looks back at the driver
    rings = ((0.0745, 0.0485, -0.004, 0.0), (0.0765, 0.0505, 0.0045, 0.0), (0.0815, 0.0555, 0.0050, 0.0), (0.0845, 0.0585, -0.001, 0.0), (0.0850, 0.0590, -0.024, 0.0), (0.0780, 0.0535, -0.050, -0.002), (0.0610, 0.0420, -0.069, -0.005), (0.0330, 0.0230, -0.079, -0.008))
    v = []
    for w, h, z, dx in rings:
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            ca, sa = math.cos(a), math.sin(a)
            v.append(Vector((dx + w * math.copysign(abs(ca) ** 0.42, ca), h * math.copysign(abs(sa) ** 0.42, sa), z)))
    f = [(r * n + i, (r + 1) * n + i, (r + 1) * n + (i + 1) % n, r * n + (i + 1) % n) for r in range(len(rings) - 1) for i in range(n)]
    f.append(tuple(range(len(v) - 1, len(v) - n - 1, -1)))
    m = [obj("Mirror", v, f, "PlasticBlack", g, angle=50)]
    pane = [Vector((x * 1.02, y * 1.02, 0.0)) for x, y, _ in v[:n]]
    m.append(obj("Mirror", pane, [tuple(range(n))], "Mirror", g, solid=-1))
    m.append(block("Mirror", (0.075, 0.034, 0.044), T((p[0] + 0.026, y0 + 0.024, z0 + 0.004)), "PlasticBlack", 0.010))
    return join("Mirror", m), p, y0, z0


def mirrors():
    """Door mirrors: small round-cornered black pods on a stub, each set for the driver's eye."""
    left, p, y0, z0 = pod(14)
    mirrored(left, "Mirror_L")
    bpy.data.objects.remove(left, do_unlink=True)
    m = pod(24)[0]
    m.name = "Mirror_R"
    plate_ = on_side([(0.540, 0.946), (0.700, 0.946), (0.540, 1.052)], house)
    pl = [Vector(q) + Vector((0.0035, 0, 0)) for q in plate_]
    plate_r = obj("Door_FR.MirrorPlate", pl + [q - Vector((0.012, 0, 0)) for q in pl], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], "PlasticBlack")
    x = float(on_side([HINGE])[0][0]) - 0.012
    for ob, sx in ((plate_r, 1), (mirrored(plate_r, "Door_FL.MirrorPlate"), -1)):
        mv(ob, (sx * x, *HINGE), (0, 0, sx), open_deg=66)
    for ob, sx in ((m, 1), (bpy.data.objects["Mirror_L"], -1)):
        mv(ob, (sx * p[0], y0, z0), (0, 0, sx), "Door_F" + ("R" if sx > 0 else "L"), use="mirror")


def posts():
    """Painted post behind the door's rear edge, sill to roof."""
    zs = [0.20, 0.45, 0.70, 0.88, 0.935, 1.08, 1.21, 1.305]
    rows = []
    for dy, lift in ((-0.050, -0.076), (-0.034, -0.062), (0.036, -0.062), (0.052, -0.076)):
        q = on_side([(DOOR_B + 0.055 * max(0, z - BELT) + dy, z) for z in zs])
        up = np.array([0.030 if z > BELT else 0.0 for z in zs])[:, None]
        rows.append([Vector(a) for a in q + gradient(body, q) * (lift + up)])
    a = sheet("Post_R", rows, "PaintDark", (1, 0, 0), 40, both=True)
    mirrored(a, "Post_L")
    for s in (-1, 1):  # striker, and the rubber seal round the door opening
        spin("Striker", [(0.007, 0), (0.007, 0.030), (0.010, 0.030), (0.010, 0.036), (0, 0.036)], T((s * 0.715, DOOR_B - 0.018, 0.62)) @ R(-90, "X"), "Steel", 10)


# ------------------------------------------------------------------ rust, chips, scars
def soften(q, n=2):
    """Round a rough outline off (corner cutting), keeping it closed."""
    q = np.asarray(q, float)
    for _ in range(n - 1):
        nx = np.roll(q, -1, 0)
        q = np.stack([q * 0.72 + nx * 0.28, q * 0.28 + nx * 0.72], 1).reshape(-1, q.shape[1])
    return q


def mound(cx, w, base_, h, rnd, n=15):
    """Rot creeping up from a seam: flat along the bottom, lumpy on top."""
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    out = [(cx - w, base_), (cx, base_), (cx + w, base_)]
    for i in range(1, n):
        t = i / n
        k = 0.55 + 0.22 * math.sin(7 * t + ph[0]) + 0.16 * math.sin(15 * t + ph[1]) + 0.12 * math.sin(27 * t + ph[2])
        out.append((cx + w * (1 - 2 * t), base_ + 0.0015 + h * max(0.08, k) * math.sin(math.pi * t) ** 0.45))
    return out


def specks(cx, w, base_, h, rnd, n=5):
    """Bubbles where the paint has just begun to lift, as small rough spots."""
    out = []
    for _ in range(n):
        x, y, r = cx + rnd.uniform(-1.3, 1.3) * w, base_ + h * rnd.uniform(0.75, 1.7), rnd.uniform(0.0016, 0.0040)
        out.append([(x + r * rnd.uniform(0.6, 1.2) * math.cos(a), y + r * rnd.uniform(0.6, 1.2) * math.sin(a)) for a in (2 * math.pi * j / 5 for j in range(5))])
    return out


def dabs(polys, on, material, lift=0.0012):
    """Small patches laid straight on the skin."""
    v, f = [], []
    for q in polys:
        p = on(q)
        m = gradient(body, p)
        if np.cross(p[1] - p[0], p[2] - p[0]).dot(m[0]) < 0:
            p, m = p[::-1], m[::-1]
        f.append(tuple(range(len(v), len(v) + len(p))))
        v += [Vector(a) for a in p + m * lift]
    return obj("r", v, f, material, solid=-1)


def blob(chart_pts, name, material, lift=0.0012, sdf=body, chart=SIDE):
    return panel(name, chart, chart_pts, material, sdf=sdf, grid=(0.03, 0.03), deep=0.0006, lift=lift, gap=0, hem=0.0004, rim=False)


def ragged(cy, cz, ry, rz, rnd, n=14, rough=0.35):
    """An uneven patch outline, (y, z)."""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 - rough * rnd.random()
        out.append((cy + ry * k * math.cos(a), cz + rz * k * math.sin(a)))
    return out


def crescent(axle, a0, a1, depth, rnd, n=16, r0=ARCH_R + 0.0045):
    """Rot eating outwards from the lip of a wheel arch."""
    an = np.linspace(a0, a1, n)
    out = [(axle + r0 * math.cos(math.radians(a)), ARCH_C + r0 * math.sin(math.radians(a))) for a in an]
    for i, a in enumerate(an[::-1][1:-1]):
        t = (i + 1) / (n - 1)
        r = r0 + 0.003 + depth * math.sin(math.pi * t) ** 0.7 * (0.45 + 0.55 * rnd.random())
        out.append((axle + r * math.cos(math.radians(a)), ARCH_C + r * math.sin(math.radians(a))))
    return out


def rust():
    """Where road salt gets them: rear arches, sill ends, door bottoms, hatch corners, the edge of the bonnet."""
    rnd = random.Random(11)
    jobs = []
    for s, spec in ((1, ((100, 148, 0.030), (18, 52, 0.022))), (-1, ((108, 160 - 44, 0.012), (12, 66, 0.034), (92, 113, 0.026)))):
        for a0, a1, d in spec:
            if a1 - a0 < 6:
                continue
            a1 = min(a1, 116)
            jobs.append((s, crescent(-AXLE, a0, a1, d, rnd), crescent(-AXLE, a0 + 4, a1 - 4, d * 0.55, rnd)))
    # Sill ends, just ahead of the rear wheels and behind the front ones
    for s, y, w, h in ((1, -0.800, 0.060, 0.050), (-1, -0.770, 0.090, 0.062), (-1, 0.735, 0.045, 0.026), (1, 0.690, 0.060, 0.020)):
        q = ragged(y, 0.216, w, h * 0.55, rnd, 16)
        q = [(a, max(b, SILL_LOW + 0.012)) if y > 0 else (max(a, -AXLE + 0.012 + math.sqrt(max(0, ARCH_R**2 - (b - ARCH_C) ** 2))), max(b, SILL_LOW + 0.012)) for a, b in q]
        q = [(a, min(b, SILL - 0.005)) if a > DOOR_B + 0.05 else (a, b) for a, b in q]
        jobs.append((s, q, [(y + (a - y) * 0.55, 0.206 + (b - 0.206) * 0.5) for a, b in q]))
    for s, big, small in jobs:
        for q, m, lift in ((big, "Rust", 0.0011), (small, "RustDark", 0.0019)):
            uv = SIDE.flat(on_side(q))
            keep = dedupe(soften(uv), 0.0022)
            p = blob(SIDE.lift(keep, body), "Rust", m, lift)
            if s < 0:
                mirrored(p, "Rust")
                bpy.data.objects.remove(p, do_unlink=True)
    # Along the bottom of each door, riding with it
    x = float(on_side([HINGE])[0][0]) - 0.012
    for s, spots in ((1, ((0.58, 0.075), (-0.28, 0.050))), (-1, ((0.42, 0.055), (0.68, 0.040), (-0.36, 0.070)))):
        parts = []
        for y, w in spots:
            parts.append(blob(on_side(mound(y, w, SILL + 0.0065, 0.024, rnd)), "r", "Rust", 0.0011))
            parts.append(blob(on_side(mound(y - w * 0.15, w * 0.55, SILL + 0.0065, 0.011, rnd, 9)), "r", "RustDark", 0.0018))
            parts.append(dabs(specks(y, w, SILL + 0.007, 0.024, rnd), on_side, "Rust"))
        o = join("r", parts)
        if s < 0:
            w_ = mirrored(o, "Door_FL.Rust")
            bpy.data.objects.remove(o, do_unlink=True)
            o = w_
        else:
            o.name = "Door_FR.Rust"
        mv(o, (s * x, *HINGE), (0, 0, s), open_deg=66)
    # Lower corners of the tailgate, and a run of brown water under the number plate lamp
    parts = []
    v = gate_v(TAIL_LOW) + 0.0065
    for cx, w, h in ((0.520, 0.070, 0.030), (-0.470, 0.110, 0.040), (0.10, 0.05, 0.014)):
        parts.append(blob(on_gate(mound(cx, w, v, h, rnd)), "r", "Rust", 0.0011, chart=GATE))
        parts.append(blob(on_gate(mound(cx, w * 0.6, v, h * 0.45, rnd, 9)), "r", "RustDark", 0.0018, chart=GATE))
        parts.append(dabs(specks(cx, w, v, h, rnd), on_gate, "Rust"))
    mv(join("Tailgate.Rust", parts), GATE_PIVOT, (-1, 0, 0))
    # Stone chips over the nose: bare primer, some of them brown
    vv, ff, mm = [], [], []
    for i in range(84):
        px = rnd.uniform(-0.56, 0.56)
        pz = 0.708 + abs(rnd.gauss(0, 0.012))
        py = 1.862 - 0.19 * (px / 0.70) ** 2 - abs(rnd.gauss(0, 0.075))
        p = on_front([(px, min(pz, 0.722))]) if i % 3 == 0 else on_top([(px, py)])
        p = Vector(p[0])
        m = Vector(gradient(body, np.array([p]))[0])
        a, b = m.orthogonal().normalized(), None
        b = m.cross(a)
        r = rnd.choice((0.0016, 0.0020, 0.0026, 0.0036))
        k = len(vv)
        vv += [p + m * 0.0011 + (a * math.cos(t) + b * math.sin(t)) * r * rnd.uniform(0.6, 1.2) for t in (2 * math.pi * j / 5 for j in range(5))]
        ff.append(tuple(range(k, k + 5)))
        mm.append(rnd.random() < 0.40)
    chips = obj("Bonnet.Chips", vv, ff, "Primer", solid=-1)
    i = slot(chips, "Rust")
    for q, k in zip(chips.data.polygons, mm):
        if k:
            q.material_index = i
    edge = []  # a longer scab along the leading edge
    for cx, w in ((-0.33, 0.060), (0.22, 0.035), (0.47, 0.045)):
        edge.append(blob(on_front(mound(cx, w, NOSE_Z + 0.006, 0.009, rnd, 12)), "r", "Rust", 0.0011, chart=TOP))
    mv(join("Bonnet.Chips", [chips] + edge), BONNET_PIVOT, (1, 0, 0), open_deg=54)
    # Scuffs on the corner of the rear bumper, and a long pale scrape on the front one
    for pts, chart, face in (([(0.50, 0.40), (0.60, 0.408), (0.655, 0.402), (0.655, 0.392), (0.58, 0.394)], TAIL, on_rear), ([(-0.62, 0.330), (-0.50, 0.338), (-0.42, 0.334), (-0.50, 0.325), (-0.60, 0.321)], NOSE, on_front), ([(-0.60, 0.312), (-0.47, 0.316), (-0.52, 0.309)], NOSE, on_front)):
        blob(face(pts, bumper), "Scuff", "Scuffed", 0.0007, bumper, chart)


def build():
    s = seams()
    posts()
    parts = panels(s)
    doors(parts, glass(s))
    bumpers()
    mirrors()
    rust()
    return s
