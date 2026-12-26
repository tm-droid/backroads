"""The first car's cabin: an ordinary early-90s sedan of our own design. Driver on the left (x < 0).
Alone: blender -b --factory-startup -P cabin.py -- outdir. sedan.py imports build() and adds the body."""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403
from sedan_kit import *  # noqa: E402,F403

DRIVER = -0.365
CX = 0.015  # centre line of the console and stack

# Glass lines the body is built over: (y, z) on the centre line, and half widths.
SCREEN = {"foot": (1.080, 0.905), "head": (0.425, 1.360), "w0": 0.690, "w1": 0.560, "bow": 0.075}
REAR = {"foot": (-1.800, 0.975), "head": (-1.330, 1.365), "w0": 0.660, "w1": 0.550, "bow": 0.050}


def materials():
    mat("PadDark", (50, 49, 49), 0.62, grain=0.5, scale=1100)
    mat("PadWorn", (56, 54, 53), 0.34)
    mat("PlasticGrey", (98, 95, 91), 0.58, grain=0.35, scale=1300)
    mat("PlasticBlack", (24, 24, 26), 0.45)
    mat("Rubber", (20, 20, 21), 0.8)
    mat("Gloss", (10, 10, 11), 0.12)
    mat("Void", (4, 4, 4), 0.95)
    mat("Cloth", (92, 98, 114), 0.95, grain=1.0, scale=1700)
    mat("ClothWorn", (82, 84, 92), 0.9, grain=0.6, scale=1700)
    mat("ClothSide", (66, 68, 76), 0.95, grain=0.8, scale=1500)
    mat("Stitch", (150, 152, 158), 0.9)
    mat("Carpet", (58, 56, 55), 1.0, grain=1.0, scale=700)
    mat("CarpetWorn", (74, 71, 68), 1.0, grain=0.4, scale=700)
    mat("Headliner", (172, 170, 164), 1.0, grain=0.4, scale=1200)
    mat("PillarTrim", (150, 148, 143), 0.75, grain=0.3)
    mat("Chrome", (205, 206, 210), 0.18, metal=1)
    mat("Steel", (140, 141, 145), 0.35, metal=1)
    mat("DialWhite", (235, 238, 235), 0.6, emit=0.35)
    mat("DialFace", (12, 12, 13), 0.7)
    mat("Needle", (240, 74, 24), 0.5, emit=0.6)
    mat("LampGreen", (40, 190, 80), 0.4, emit=0.3)
    mat("LampRed", (200, 30, 24), 0.4, emit=0.25)
    mat("LampAmber", (220, 130, 30), 0.4, emit=0.25)
    mat("LampBlue", (50, 90, 220), 0.4, emit=0.25)
    mat("Lcd", (120, 190, 110), 0.4, emit=0.5)
    mat("Paper", (222, 219, 206), 0.9)
    mat("PaperOrange", (226, 132, 52), 0.9)
    mat("Glass", (190, 205, 205), 0.03, alpha=0.08)
    mat("Mirror", (225, 228, 230), 0.03, metal=1)
    mat("Paint", (92, 22, 26), 0.28, metal=0.35, coat=1)


# ---------------------------------------------------------------- dashboard
def dash_section(x):
    h = bump(x, DRIVER, 0.205, 0.035)  # the hood over the dials
    back = 0.45 * max(0, abs(x) - 0.56) ** 1.3
    pts = [
        (1.00, 0.885),
        (0.87, 0.912 + 0.012 * h),
        (0.74, 0.918 + 0.040 * h),
        (0.662 - 0.090 * h, 0.906 + 0.052 * h),
        (0.640 - 0.107 * h, 0.880 + 0.056 * h),
        (0.648 - 0.040 * h, 0.848 + 0.060 * h),
        (0.660, 0.800),
        (0.664, 0.745),
        (0.655, 0.712),
        (0.632, 0.694),
        (0.630, 0.655),
        (0.655, 0.575),
        (0.720, 0.500),
        (0.800, 0.485),
    ]
    # Closer samples round the front lip and the shelf, where the outline bends.
    q = spline([(a, b, 0) for a, b in pts], 13 * 4 + 1)
    pick = [0, 4, 8, 10, 12, 14, 16, 18, 20, 24, 28, 32, 34, 36, 38, 40, 44, 48, 52]
    return [Vector((x, q[i].x + back, q[i].y)) for i in pick]


def dashboard():
    d = DRIVER
    xs = [-0.735, -0.70, -0.65, -0.61, d - 0.24, d - 0.226, d - 0.215, d - 0.205, d - 0.195, d - 0.184, d - 0.17, d - 0.06, d + 0.06]
    xs += [d + 0.17, d + 0.184, d + 0.195, d + 0.205, d + 0.215, d + 0.226, d + 0.24, 0.0, 0.14, 0.28, 0.42, 0.55, 0.61, 0.66, 0.70, 0.735]
    loops = [dash_section(x) + [Vector((x, 1.0, 0.485))] for x in xs]
    f = face_frame((DRIVER, 0.640, 0.828), 14)
    cuts = [
        box("c", (0.355, 0.150, 0.20), f, "Void", 0.018, 3),  # dials
        box("c", (0.105, 0.070, 0.07), face_frame((-0.655, 0.690, 0.800), 6), "Void", 0.0),  # driver vent
        box("c", (0.105, 0.070, 0.07), face_frame((0.655, 0.690, 0.800), 6), "Void", 0.0),  # passenger vent
        box("c", (0.395, 0.100, 0.26), face_frame((0.405, 0.700, 0.620), -8), "Void", 0.0),  # glovebox well
    ]
    top = loft("Dash", loops, "PadDark", cuts=cuts, angle=48)
    # Lower half is a lighter plastic: split along the shelf line.
    paint_faces(top, "PlasticGrey", lambda c: c.z < 0.704 and c.y < 0.95)
    # Seam where the two mouldings meet, and stitching along the hood edge
    cord("DashSeam", [dash_section(x)[13] + Vector((0, -0.0005, 0.003)) for x in (-0.72, -0.6, -0.4, -0.13)], 0.0016, "Void", 12, 4)
    cord("DashSeam", [dash_section(x)[13] + Vector((0, -0.0005, 0.003)) for x in (0.16, 0.4, 0.6, 0.72)], 0.0016, "Void", 12, 4)
    return top


def vent(name, w, h, frame, slats=5, uprights=3, turn=-22):
    parts = [box(name, (w, h, 0.004), frame @ T((0, 0, -0.030)), "Void", 0)]
    # frame around the opening
    parts.append(box(name, (w + 0.012, h + 0.012, 0.010), frame, "PlasticBlack", 0.0022, 1, cuts=[box("c", (w - 0.004, h - 0.004, 0.05), frame, "Void", 0)]))
    for i in range(slats):
        y = (i + 0.5) / slats * (h - 0.008) - (h - 0.008) / 2
        parts.append(box(name, (w - 0.004, 0.0024, 0.017), frame @ T((0, y, -0.008)) @ R(turn, "X"), "PlasticBlack", 0))
    for i in range(uprights):
        x = (i + 1) / (uprights + 1) * w - w / 2
        parts.append(box(name, (0.0016, h - 0.004, 0.012), frame @ T((x, 0, -0.022)) @ R(12, "Y"), "PlasticBlack", 0))
    parts.append(block(name, (0.012, 0.007, 0.010), frame @ T((0, 0, 0.002)), "PlasticGrey", 0.0015))
    # thumbwheel that shuts the vent
    parts.append(spin(name, [(0.008, -0.002), (0.0085, 0), (0.008, 0.002)], frame @ T((w / 2 + 0.0005, 0, -0.001)) @ R(90, "X"), "PlasticGrey", 14))
    return join(name, parts)


def knob(name, r, depth, frame, mark=True):
    n = 26
    loops = []
    for z, k in ((0.001, 1.0), (depth * 0.86, 0.94), (depth, 0.84)):
        loops.append([Vector((math.cos(a) * r * k * (1 - 0.05 * (i % 2)), math.sin(a) * r * k * (1 - 0.05 * (i % 2)), z)) for i, a in enumerate(2 * math.pi * s / n for s in range(n))])
    parts = [loft(name, loops, "PlasticBlack", frame=frame, angle=50)]
    parts.append(spin(name, [(r * 1.25, 0), (r * 1.22, 0.003), (r * 0.95, 0.003)], frame, "PlasticGrey", 18))
    if mark:
        parts.append(box(name, (0.0018, r * 0.7, 0.001), frame @ T((0, r * 0.42, depth)), "DialWhite", 0))
    return join(name, parts)


def tick(name, w, h, frame, material):
    """Flat printed mark."""
    return obj(name, [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], material, frame, solid=-1)


def turns(ob, frame, use):
    """A knob: a positive turn is clockwise as the driver sees it."""
    return moving(ob, frame.translation, "z", -frame.col[2].xyz, use=use)


def centre_stack():
    prof = [(0.80, 0.895), (0.640, 0.895), (0.618, 0.880), (0.604, 0.700), (0.612, 0.590), (0.640, 0.500), (0.690, 0.445), (0.80, 0.445)]
    tilt = 4.4
    at = lambda x, z: face_frame((x, 0.604 + (z - 0.70) * 0.078, z), tilt)  # noqa: E731  (a point on the sloping face)
    X = CX
    cuts = [box("c", (0.112, 0.064, 0.08), at(X + s * 0.0605, 0.835), "Void", 0) for s in (-1, 1)]
    cuts.append(box("c", (0.186, 0.056, 0.02), at(X, 0.752), "Void", 0))
    cuts.append(box("c", (0.150, 0.040, 0.10), at(X, 0.545), "Void", 0.004, 1))  # open tray under the climate knobs
    prism("Stack", prof, X - 0.137, X + 0.137, "PlasticGrey", 0.008, 1, cuts=cuts)
    for s in (-1, 1):
        vent("VentCentre", 0.108, 0.060, at(X + s * 0.0605, 0.835), 5, 3, -22 if s < 0 else -12)
    # Cassette radio
    f = at(X, 0.752)
    z = 0.011
    r = [block("Radio", (0.182, 0.052, 0.022), f, "PlasticBlack", 0.002)]
    r.append(block("Radio", (0.104, 0.011, 0.002), f @ T((0.004, -0.003, z)), "Gloss", 0.0008))  # cassette door
    r.append(block("Radio", (0.062, 0.012, 0.002), f @ T((0.012, 0.0135, z)), "Gloss", 0.0008))
    r.append(grid_text("Radio", "FM 98.3", 0.0095, f @ T((0.012, 0.0130, z + 0.0013)), "Lcd"))
    for i in range(6):
        r.append(block("Radio", (0.0155, 0.007, 0.004), f @ T((-0.0385 + i * 0.0172, -0.0175, z)), "PlasticGrey", 0.001))
        r.append(grid_text("Radio", str(i + 1), 0.0045, f @ T((-0.0385 + i * 0.0172, -0.0177, z + 0.0022)), "DialWhite"))
    for x, y, w in ((-0.074, 0.0195, "VOL"), (0.074, 0.0195, "TUNE"), (-0.036, 0.0135, "AM/FM"), (-0.036, 0.0035, "")):
        if w:
            r.append(grid_text("Radio", w, 0.0042, f @ T((x, y, z + 0.0004)), "DialWhite"))
    usable(join("Radio", r), "radio")
    for s in (-1, 1):
        turns(knob("RadioKnob", 0.0115, 0.013, f @ T((s * 0.074, 0.001, z))), f @ T((s * 0.074, 0.001, z)), "volume" if s < 0 else "tune")
    # Hazard switch and rear defrost sit between radio and climate
    g = at(X - 0.021, 0.704)
    tri_ = obj("Switch", [(0.006 * math.sin(a) * k, 0.006 * math.cos(a) * k - 0.001, 0.0044) for k in (1, 0.62) for a in (0, 2.0944, 4.18879)], [(0, 3, 5, 2), (2, 5, 4, 1), (1, 4, 3, 0)], "DialWhite", g, solid=-1)
    usable(join("HazardSwitch", [block("Switch", (0.034, 0.017, 0.008), g, "LampRed", 0.002), tri_]), "hazard")
    g = at(X + 0.021, 0.704)
    usable(join("DefrostSwitch", [block("Switch", (0.034, 0.017, 0.008), g, "PlasticBlack", 0.002), grid_text("Switch", "REAR", 0.0055, g @ T((0, 0, 0.0044)), "DialWhite")]), "defrost")
    # Climate
    marks = []
    for i in range(3):
        g = at(X + (i - 1) * 0.078, 0.643)
        turns(knob("ClimateKnob", 0.0215, 0.017, g @ T((0, 0, 0.001)) @ R((-60, 20, 0)[i], "Z")), g, ("temp", "fan", "mode")[i])
        for k in range(9):
            a = math.radians(225 - k * 33.75)
            col = "LampRed" if i == 0 and k > 4 else "DialWhite"
            marks.append(tick("ClimateMarks", 0.0014, 0.0045, g @ T((math.cos(a) * 0.0305, math.sin(a) * 0.0305, 0.0011)) @ R(math.degrees(a) - 90, "Z"), col))
        marks.append(grid_text("ClimateMarks", ("TEMP", "FAN", "MODE")[i], 0.0062, g @ T((0, -0.0315, 0.0009)), "DialWhite"))
    join("ClimateMarks", marks)
    # 12 V socket and lighter in the tray's lower lip, with a pen and some change in the tray
    g = at(X + 0.100, 0.548) @ T((0, 0, 0.000))
    join("Socket", [spin("Socket", [(0.0155, 0), (0.0150, 0.004), (0.0115, 0.004), (0.0110, -0.010), (0, -0.010)], g, "PlasticBlack", 24), grid_text("Socket", "12V", 0.0055, g @ T((0, 0.021, 0.0006)), "DialWhite")])
    y0, z0 = 0.625, 0.5262
    cord("Pen", [(X - 0.060, y0 - 0.002, z0 + 0.0042), (X + 0.052, y0 + 0.012, z0 + 0.0042)], [0.0040, 0.0036], "LampRed", 5, 8)
    coins = [spin("Coins", [(0, 0.0018), (0.0095, 0.0018), (0.0095, 0)], T((X + x, y0 + y, z0 + k * 0.0018)), m, 14) for x, y, k, m in ((0.030, -0.002, 0, "Steel"), (0.036, 0.004, 1, "Steel"), (-0.010, 0.014, 0, "PaperOrange"))]
    join("Coins", coins)


# ---------------------------------------------------------------- dials
def dial(name, frame, r, top, step, minor, label, value, start=222, sweep=264, red=None):
    big_dial = r > 0.04
    n = 32 if big_dial else 20
    parts = [spin(name + "Face", [(0, 0.002), (r, 0.002)], frame, "DialFace", n)]
    parts.append(spin(name + "Face", [(r - 0.0005, 0.002), (r, 0.0066), (r + 0.0018, 0.0072), (r + 0.0035, 0.0055), (r + 0.0035, 0)], frame, "PlasticBlack", n))
    v, f, vr, fr = [], [], [], []
    for i in range(int(round(top / minor)) + 1):
        val = i * minor
        a = math.radians(start - sweep * val / top)
        big = abs(val / step - round(val / step)) < 1e-6
        ln = 0.0075 if big else 0.0042
        vv, ff = (vr, fr) if red is not None and val >= red else (v, f)
        c, s, w = math.cos(a), math.sin(a), 0.0007 if big else 0.00035
        b = len(vv)
        for rr, q in ((r - 0.0035, -w), (r - 0.0035, w), (r - 0.0035 - ln, w), (r - 0.0035 - ln, -w)):
            vv.append((c * rr - s * q, s * rr + c * q, 0.0024))
        ff.append((b, b + 1, b + 2, b + 3))
        if big:
            k = r - 0.0185
            parts.append(grid_text(name + "Face", f"{val:g}", 0.0098, frame @ T((c * k, s * k, 0.0024)), "DialWhite"))
    parts.append(obj(name + "Face", v, f, "DialWhite", frame, solid=-1))
    if vr:
        parts.append(obj(name + "Face", vr, fr, "Needle", frame, solid=-1))
    parts.append(grid_text(name + "Face", label, 0.0066, frame @ T((0, -r * 0.40, 0.0024)), "DialWhite"))
    join(name + "Face", parts)
    a = start - sweep * value / top
    g = frame @ T((0, 0, 0.0065)) @ R(a - 90, "Z")
    L = r - 0.008
    v = [(-0.0019, -0.012, 0), (0.0019, -0.012, 0), (0.0006, L, 0), (-0.0006, L, 0)]
    needle = obj(name + "Needle", v + [(p[0], p[1], 0.0012) for p in v], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "Needle", g)
    cap = spin(name + "Needle", [(0, 0.005), (0.006, 0.005), (0.0072, 0.0035), (0.0072, 0)], frame @ T((0, 0, 0.0065)), "PlasticBlack", 18)
    hand = join(name + "Needle", [needle, cap])
    hand["top"] = float(top) if big_dial else 1.0  # what the end of the scale stands for; fuel and heat are shares
    moving(hand, g.translation, "z", -frame.col[2].xyz, sweep=sweep)


def cluster():
    f = face_frame((DRIVER, 0.690, 0.832), 14)
    # Bezel round the opening, set into the hood
    b = face_frame((DRIVER, 0.6405, 0.829), 14)
    box("ClusterBezel", (0.362, 0.152, 0.050), b @ T((0, 0, -0.030)), "PlasticBlack", 0, cuts=[box("c", (0.346, 0.138, 0.12), b @ T((0, 0, -0.03)), "Void", 0.014, 3)])
    box("ClusterBack", (0.350, 0.142, 0.006), f @ T((0, 0, -0.004)), "DialFace", 0)
    dial("Speedo", f @ T((-0.066, 0.002, 0)), 0.056, 120, 20, 5, "MPH", 0)
    dial("Tacho", f @ T((0.066, 0.002, 0)), 0.056, 8, 1, 0.25, "x1000 RPM", 0, red=6.5)
    dial("Fuel", f @ T((0.146, 0.026, 0)), 0.024, 4, 4, 1, "FUEL", 0, 150, 120)
    dial("Temp", f @ T((0.146, -0.030, 0)), 0.024, 4, 4, 1, "TEMP", 0, 150, 120)
    for i, (n, m, w) in enumerate((("Brake", "LampRed", "BRAKE"), ("Oil", "LampRed", "OIL"), ("Charge", "LampAmber", "CHECK"), ("Beam", "LampBlue", "HI-BEAM"))):
        g = f @ T((-0.150, 0.036 - i * 0.021, 0.0008))
        name = "LampDash" + n  # each has its own mesh, so that each can light by itself
        join(name, [tick(name, 0.024, 0.0095, g @ T((0, 0, 0.0005)), m), grid_text(name, w, 0.0046, g @ T((0, 0, 0.0008)), "Void")])
    for s in (-1, 1):  # indicator arrows between the big dials
        obj("LampDashLeft" if s < 0 else "LampDashRight", [(s * 0.012, 0.046, 0.0014), (s * 0.004, 0.052, 0.0014), (s * 0.004, 0.040, 0.0014)][:: s], [(0, 1, 2)], "LampGreen", f, solid=-1)
    odo = [box("Odometer", (0.040, 0.011, 0.001), f @ T((-0.066, -0.030, 0.0026)), "Void", 0)]
    odo.append(grid_text("Odometer", "104 386", 0.0085, f @ T((-0.066, -0.0302, 0.0034)), "DialWhite"))
    odo.append(cord("Odometer", [f @ Vector((0, -0.040, 0)), f @ Vector((0, -0.040, 0.016))], 0.0024, "PlasticBlack", 3, 8))  # trip reset
    join("Odometer", odo)


# ---------------------------------------------------------------- steering wheel, column, stalks
def steering():
    f = face_frame((DRIVER, 0.400, 0.795), 23)
    hub = f.translation.copy()
    Rm, parts, N, K = 0.184, [], 44, 10
    v = []
    for s in range(N):
        a = 2 * math.pi * s / N
        d = math.degrees(a) % 360
        grip = max(bump(d, 28, 13, 7), bump(d, 152, 13, 7))  # thumb rests at ten and two
        r1, r2 = 0.0150 + 0.0020 * grip, 0.0170 + 0.0022 * grip
        out = Vector((math.cos(a), math.sin(a), 0))
        for k in range(K):
            b = 2 * math.pi * k / K
            v.append(out * (Rm + math.cos(b) * r1) + Vector((0, 0, math.sin(b) * r2)))
    fc = [(a * K + i, ((a + 1) % N) * K + i, ((a + 1) % N) * K + (i + 1) % K, a * K + (i + 1) % K) for a in range(N) for i in range(K)]
    rim = obj("Wheel", v, fc, "PadDark", f, angle=80)
    inv = f.inverted()

    def polished(c):  # hands have worn the grain off the top left
        p = inv @ c
        return p.length > 0.15 and 100 < math.degrees(math.atan2(p.y, p.x)) < 165 and p.z > -0.004

    parts.append(paint_faces(rim, "PadWorn", polished))
    # seam running round the inside of the rim
    seam = [f @ Vector((math.cos(a) * (Rm - 0.0152), math.sin(a) * (Rm - 0.0152), 0.002)) for a in (2 * math.pi * k / 40 for k in range(41))]
    parts.append(cord("Wheel", seam, 0.0009, "Void", 41, 3))
    for ang, w0, w1 in ((4, 0.052, 0.040), (176, 0.052, 0.040), (-58, 0.040, 0.032), (-122, 0.040, 0.032)):
        a = math.radians(ang)
        d, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        ls = []
        for t in (0, 0.25, 0.7, 0.86, 1):
            r = 0.045 + (Rm - 0.045) * t
            w = (w0 + (w1 - w0) * t) * (1 + 0.45 * smooth01(0.78, 1, t) + 0.25 * smooth01(0.35, 0, t)) / 2
            th = 0.0085 + 0.003 * smooth01(0.8, 1, t)
            c = d * r + Vector((0, 0, 0.012 * (1 - t) ** 1.5 - 0.002))
            ls.append([c + side * (abs(math.cos(b)) ** 0.7 * math.copysign(1, math.cos(b))) * w + Vector((0, 0, math.sin(b) * th)) for b in (2 * math.pi * k / 8 for k in range(8))])
        parts.append(loft("Wheel", ls, "PadDark", frame=f, angle=80))
    hw, hh = 0.088, 0.058

    def pillow(x, y):
        u, w = x / hw, y / hh
        return x * math.sqrt(max(0.05, 1 - 0.20 * w * w)) * (1 + 0.10 * w), y * math.sqrt(max(0.05, 1 - 0.24 * u * u))

    # Padded centre with a pressed line round a raised middle
    dome = lambda u, w: 0.017 * (1 - min(1, u * u)) * (1 - min(1, w * w)) - 0.0022 * bump(max(abs(u) * 1.25, abs(w)), 0.62, 0.02, 0.05)  # noqa: E731
    parts.append(pad("Wheel", hw * 2, hh * 2, 0.044, 0.021, "PadDark", f @ T((0, -0.002, 0.010)), dome, 5, 5, (-0.55, -0.50, -0.45, 0.45, 0.5, 0.55), (-0.68, -0.62, -0.56, 0.56, 0.62, 0.68), pillow))
    for s in (-1, 1):  # horn buttons
        g = f @ T((s * 0.106, 0.006, 0.0135)) @ R(s * 8, "Y")
        parts.append(block("Wheel", (0.030, 0.015, 0.006), g, "PlasticBlack", 0.002))
        parts.append(obj("Wheel", [(-0.005, -0.0018, 0.0034), (-0.005, 0.0018, 0.0034), (0.001, 0.0018, 0.0034), (0.006, 0.0045, 0.0034), (0.006, -0.0045, 0.0034), (0.001, -0.0018, 0.0034)], [(5, 4, 3, 2), (0, 5, 2, 1)], "DialWhite", g, solid=-1))
    moving(join("SteeringWheel", parts), hub, "z", -f.col[2].xyz, use="horn")
    # Column shroud and stalks
    ls = []
    for z, w, h in ((-0.024, 0.042, 0.038), (-0.030, 0.050, 0.046), (-0.060, 0.056, 0.054), (-0.150, 0.066, 0.064), (-0.270, 0.070, 0.070)):
        ls.append([Vector((math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a)) * w, math.copysign(abs(math.sin(a)) ** 0.6, math.sin(a)) * h - 0.012, z)) for a in (2 * math.pi * k / 24 for k in range(24))])
    loft("Column", ls, "PlasticGrey", frame=f, angle=50)
    cord("ColumnSeam", [f @ Vector((s * 0.0665, -0.012, z)) for s in (1,) for z in (-0.06, -0.15, -0.26)], 0.0014, "Void", 4, 4)
    for s, nm, lab in ((-1, "StalkLights", "LIGHTS"), (1, "StalkWipers", "WIPER")):
        a = cord(nm, [(s * 0.045, 0.006, -0.062), (s * 0.10, 0.012, -0.060), (s * 0.152, 0.022, -0.054)], [0.0068, 0.0058, 0.0072], "PlasticBlack", 5, 8, frame=f)
        b = cord(nm, [(s * 0.146, 0.0210, -0.0545), (s * 0.150, 0.0216, -0.0542), (s * 0.162, 0.0240, -0.0530), (s * 0.175, 0.0268, -0.0516), (s * 0.178, 0.0275, -0.0512)], [0.007, 0.0090, 0.0096, 0.0088, 0.004], "PlasticBlack", 7, 10, frame=f)
        c = grid_text(nm, lab, 0.0055, f @ T((s * 0.112, 0.0140, -0.0525)) @ R(s * 9, "Z"), "DialWhite")
        moving(join(nm, [a, b, c]), f @ Vector((s * 0.045, 0.006, -0.062)), "z", -f.col[2].xyz, use="indicator" if s < 0 else "wipers")
    g = f @ T((0.066, -0.030, -0.115)) @ R(90, "Y")
    key = [spin("Ignition", [(0.017, 0), (0.0165, 0.010), (0.012, 0.010), (0.0118, 0.013), (0, 0.013)], g, "Steel", 16)]
    key.append(box("Ignition", (0.0025, 0.010, 0.030), g @ T((0, 0, 0.026)), "Steel", 0))
    key.append(block("Ignition", (0.007, 0.026, 0.028), g @ T((0, 0, 0.050)), "Rubber", 0.003))
    # key ring with one more key hanging from it
    key.append(hoop("Ignition", g @ Vector((0, -0.017, 0.056)), g.col[1].xyz, g.col[2].xyz, 0.010, 0.0009, "Steel", 12, 3))
    key.append(box("Ignition", (0.0018, 0.040, 0.009), g @ T((0.0025, -0.045, 0.056)), "Steel", 0))
    moving(join("Ignition", key), g.translation, "z", -g.col[2].xyz, use="key")


# ---------------------------------------------------------------- console
def console():
    prof = [(0.74, 0.17), (0.74, 0.475), (0.640, 0.470), (0.560, 0.418), (0.440, 0.392), (0.060, 0.378), (-0.060, 0.392), (-0.300, 0.392), (-0.330, 0.365), (-0.340, 0.17)]
    X = CX
    cuts = [disc("c", 0.037, 0.12, T((X + s * 0.041, 0.105, 0.325)), "Void", 18, 0) for s in (-1, 1)]
    cuts.append(box("c", (0.050, 0.235, 0.06), T((X + 0.030, -0.135, 0.395)), "Void", 0.008, 1))
    cuts.append(box("c", (0.062, 0.200, 0.05), T((X - 0.046, -0.150, 0.393)), "Void", 0.008, 1))  # coin and tape tray
    prism("Console", prof, X - 0.098, X + 0.098, "PlasticGrey", 0.008, 1, cuts=cuts)
    # Gear lever: pleated gaiter in a raised frame, chrome shaft, moulded knob
    gy, gz = 0.290, 0.387
    block("GearFrame", (0.118, 0.150, 0.010), T((X, gy, gz + 0.003)) @ R(2, "X"), "PlasticBlack", 0.004)
    ls = []
    lean = Vector((0, 0.10, 1)).normalized()
    for i in range(15):
        t = i / 14
        w, d = 0.052 * (1 - t) ** 0.85 + 0.0105, 0.066 * (1 - t) ** 0.85 + 0.0105
        fold = 1 + 0.085 * math.cos(math.pi * i) * (1 - t * 0.5) * (0 < i)
        c = Vector((X, gy, gz + 0.006)) + lean * (0.100 * t)
        sq = 0.62 + 0.38 * t
        ls.append([c + Vector((math.copysign(abs(math.cos(a)) ** sq, math.cos(a)) * w * fold, math.copysign(abs(math.sin(a)) ** sq, math.sin(a)) * d * fold, 0.0035 * math.cos(4 * a) * (1 - t))) for a in (2 * math.pi * k / 16 for k in range(16))])
    loft("Gaiter", ls, "Rubber", angle=50, caps=False)
    base = Vector((X, gy, gz + 0.006))
    shaft = cord("GearLever", [base + lean * 0.09, base + lean * 0.165], 0.0062, "Chrome", 3, 10)
    kn = cord("GearLever", [base + lean * s for s in (0.158, 0.170, 0.185, 0.203, 0.216, 0.221)], [0.0105, 0.0125, 0.0165, 0.0228, 0.0205, 0.004], "PadWorn", 9, 14, flat=1.1)
    up = T(base + lean * 0.2222) @ R(-5.7, "X")
    pat = [tick("GearLever", s[0], s[1], up @ T(p) @ T((0, 0, 0.0003)), "DialWhite") for s, p in (((0.0008, 0.013, 0.0005), (-0.007, 0, 0)), ((0.0008, 0.013, 0.0005), (0, 0, 0)), ((0.0008, 0.0065, 0.0005), (0.007, 0.0033, 0)), ((0.0148, 0.0008, 0.0005), (0, 0, 0)))]
    moving(join("GearLever", [shaft, kn] + pat), (X, gy, gz - 0.02), "x", (-1, 0, 0), use="gear")
    # Handbrake
    a = cord("Handbrake", [(X + 0.030, -0.235, 0.385), (X + 0.030, -0.12, 0.408), (X + 0.030, -0.040, 0.424)], [0.012, 0.0115, 0.0125], "PlasticBlack", 4, 10, flat=1.15)
    b = cord("Handbrake", [(X + 0.030, -0.142, 0.4035), (X + 0.030, -0.138, 0.4045), (X + 0.030, -0.085, 0.4155), (X + 0.030, -0.036, 0.4252), (X + 0.030, -0.033, 0.4257)], [0.0120, 0.0150, 0.0162, 0.0142, 0.0110], "PadDark", 8, 12, flat=1.15)
    c = spin("Handbrake", [(0.0058, 0), (0.0058, 0.010), (0.0045, 0.012), (0, 0.012)], T((X + 0.030, -0.034, 0.4255)) @ R(-78, "X"), "Chrome", 14)
    moving(join("Handbrake", [a, b, c]), (X + 0.030, -0.235, 0.385), "x", use="handbrake")
    for s in (-1, 1):
        spin("CupRing", [(0.0355, 0.001), (0.0360, 0.0042), (0.0400, 0.0042), (0.0410, 0)], T((X + s * 0.041, 0.105, 0.3785)) @ R(-2, "X"), "PlasticBlack", 20)
    # window lock and a spare fuse blank ahead of the lever
    block("ConsoleSwitch", (0.070, 0.022, 0.006), T((X, 0.400, 0.3945)) @ R(12, "X"), "PlasticBlack", 0.002)
    # a cassette in the tray
    g = T((X - 0.046, -0.120, 0.3745)) @ R(6, "Z")
    tape = [block("Cassette", (0.050, 0.100, 0.011), g @ R(0, "Z"), "PlasticBlack", 0.0015), box("Cassette", (0.034, 0.080, 0.0006), g @ T((0, 0, 0.0058)), "Paper", 0)]
    tape.append(grid_text("Cassette", "ROAD MIX  SIDE A", 0.0085, g @ T((0.004, 0, 0.0063)) @ R(90, "Z"), "Void"))
    join("Cassette", tape)


# ---------------------------------------------------------------- doors
ARM, POCKET = (0.02, 0.33, 0.07), (0.05, 0.40, 0.05)


def card_points(arm, pocket):
    """Door card outline (inset from the door, height). Cloth runs from the 5th to the 7th point."""
    return [
        (0.004, 0.965), (0.034, 0.958), (0.052, 0.935), (0.050, 0.898), (0.037, 0.862), (0.030, 0.800), (0.033, 0.738),
        (0.036 + 0.062 * arm, 0.703), (0.036 + 0.066 * arm, 0.672), (0.034 + 0.036 * arm, 0.640),
        (0.030, 0.590), (0.028 + 0.010 * pocket, 0.470), (0.030 + 0.022 * pocket, 0.440), (0.030 + 0.022 * pocket, 0.330), (0.020, 0.270), (0.0, 0.255),
    ]


def card(name, side, ys, base, arm, pocket, bow=lambda y: 0.0, low=lambda y: 0.0, cloth=(0, 0), cuts=()):
    def section(y):
        q = spline([(a, max(b, low(y)), 0) for a, b in card_points(arm(y), pocket(y))], 15 * 2 + 1)
        keep = [i for i in range(31) if i not in (11, 21, 23, 25)]
        z1 = q[-1].y
        return [Vector((side * (base - bow(y) - q[i].x), y, q[i].y)) for i in keep] + [Vector((side * (base + 0.02), y, z1)), Vector((side * (base + 0.02), y, 0.965))]

    d = loft(name, [section(y) for y in ys], "PadDark", cuts=cuts, angle=48)
    paint_faces(d, "PlasticGrey", lambda c: c.z < 0.632)
    paint_faces(d, "Cloth", lambda c: 0.739 < c.z < 0.861 and cloth[0] < c.y < cloth[1] and abs(c.x) < base - 0.012)
    # piping round the cloth
    x = lambda y, z: side * (base - bow(y) - (0.0378 if z > 0.8 else 0.0338))  # noqa: E731
    a, b = cloth
    m = (a + b) / 2
    for z in (0.862, 0.738):
        cord("CardPiping", [(x(y, z), y, z) for y in (a, (a + m) / 2, m, (b + m) / 2, b)], 0.0024, "PadDark", 5, 4)
    for y in (a, b):
        cord("CardPiping", [(side * (base - bow(y) - 0.0372), y, 0.862), (side * (base - bow(y) - 0.0305), y, 0.80), (side * (base - bow(y) - 0.0335), y, 0.738)], 0.0024, "PadDark", 5, 4)
    return d


def door_fittings(side, base, hy, sy, driver, n):
    """Inside handle, window switches, lock pull."""
    f = T((side * (base - 0.030), hy, 0.800)) @ R(-90 * side, "Z") @ R(90, "X")
    # local x runs along the door, y up, z into the cabin
    h = [box("DoorHandle", (0.112, 0.048, 0.010), f, "PlasticBlack", 0.0025, 1, cuts=[box("c", (0.092, 0.032, 0.03), f @ T((0, 0, 0.008)), "Void", 0)])]
    h.append(block("DoorHandle", (0.072, 0.021, 0.008), f @ T((0.006, 0, 0.004)), "Chrome", 0.0032))
    usable(join("DoorHandle", h), f"door{n}")
    g = T((side * (base - 0.062), sy, 0.7065)) @ R(3, "X")
    block("WindowSwitchPlate", (0.044, 0.105, 0.006), g, "PlasticBlack", 0.002)
    for i in range(4 if driver else 1):  # driver: front pair ahead, rear pair behind, each on its own side
        k = g @ T(((-1) ** (i + 1) * 0.0100 if driver else 0, 0.020 - (i // 2) * 0.040 if driver else 0, 0.004)) @ R(6, "X")
        sw = [block("WindowSwitch", (0.016, 0.026, 0.008), k, "PlasticGrey", 0.002), tick("WindowSwitch", 0.008, 0.0012, k @ T((0, 0, 0.0044)), "DialWhite")]
        moving(join("WindowSwitch", sw), k.translation, "x", use=f"window{i + 1 if driver else n}")


def door(side):
    base = 0.752
    ys = [0.86, 0.78, 0.70, 0.62, 0.54, 0.50, 0.475, 0.45, 0.425, 0.40, 0.37, 0.35, 0.33, 0.28, 0.16, 0.0, -0.15, -0.24, -0.28, -0.32]
    cup = box("c", (0.07, 0.105, 0.030), T((side * 0.675, 0.115, 0.706)), "Void", 0.010, 2)
    card("Door", side, ys, base, lambda y: bump(y, *ARM), lambda y: bump(y, *POCKET), lambda y: 0.018 * smooth01(0.35, 0.95, y), cloth=(-0.28, 0.50), cuts=[cup])
    door_fittings(side, base, 0.385, 0.275, side < 0, 1 if side < 0 else 2)
    sp = T((side * 0.712, 0.565, 0.480)) @ R(-90 * side, "Z") @ R(90, "X")
    s = [spin("Speaker", [(0.078, 0), (0.077, 0.006), (0.073, 0.009), (0.066, 0.010), (0, 0.0085)], sp, "PlasticBlack", 22)]
    s.append(flat_dots("Speaker", sp @ T((0, 0, 0.0104)), [(math.cos(2 * math.pi * k / (q * 6)) * q * 0.0112, math.sin(2 * math.pi * k / (q * 6)) * q * 0.0112) for q in range(1, 6) for k in range(q * 6)], 0.0032, "Void", 4))
    join("Speaker", s)
    cord("LockPull", [(side * 0.722, -0.235, 0.958), (side * 0.722, -0.235, 0.978), (side * 0.722, -0.235, 0.990)], [0.0045, 0.0045, 0.0062], "PlasticBlack", 3, 6)
    # folded county map left in the door pocket
    if side < 0:
        for i, m in enumerate(("Paper", "LampGreen")):
            box("Map", (0.003, 0.150, 0.150), T((side * (0.688 - 0.004 * i), 0.10 - 0.02 * i, 0.450 + 0.012 * i)) @ R(4 - 5 * i, "X"), m, 0)


# ---------------------------------------------------------------- seats
def two_tone(ob, frame, half, edge, worn=False):
    """Darker side cloth outside the seams, and a faded patch where the driver slides in."""
    i = slot(ob, "ClothSide")
    w = slot(ob, "ClothWorn") if worn else i
    inv = frame.inverted()
    for q in ob.data.polygons:
        p = inv @ q.center
        if abs(p.x / half) > edge or p.z < 0.012:
            q.material_index = i
            if worn and worn[0] * p.x / half > edge + 0.12 and abs(p.y) < worn[1] and p.z > 0.05:
                q.material_index = w
    return ob


def seam_lines(ks, w):
    return [s * k + o for k in ks for s in ((-1, 1) if k else (1,)) for o in (-w, 0, w)]


def seat(x):
    driver = x < 0
    E = 0.62
    CROSS_S, CROSS_B = (-0.35, 0.10, 0.55), (-0.45, -0.05, 0.35)

    def groove(u, v, cross):
        g = 0.010 * bump(abs(u), E, 0.012, 0.030)
        return g + (0.0075 * max(bump(v, s, 0.008, 0.028) for s in cross) if abs(u) < E else 0)

    def puff(v, cross):  # cloth swells between the cross seams
        k = sorted((-1.0, *cross, 1.0))
        for a, b in zip(k, k[1:]):
            if a <= v <= b:
                return 0.006 * math.sin(math.pi * (v - a) / (b - a))
        return 0

    def base(u, v):
        side = smooth01(0.60, 0.80, abs(u))
        return 0.034 * side + 0.012 * (1 - u * u) * (1 - abs(v)) + puff(v, CROSS_S) * (1 - side) - groove(u, v, CROSS_S) + 0.018 * smooth01(0.3, 1.0, v)

    def back(u, v):
        side = smooth01(0.58, 0.80, abs(u)) * (1 - 0.65 * smooth01(0.35, 0.95, v))
        return 0.044 * side + 0.016 * math.exp(-((v + 0.35) ** 2) * 5) * (1 - u * u) + puff(v, CROSS_B) * (1 - side) - groove(u, v, CROSS_B)

    us = seam_lines((E,), 0.04) + [-0.80, 0.80, -0.70, 0.70]
    f = T((x, -0.205, 0.385)) @ R(7, "X")
    worn = (-1, 0.16) if driver else False
    two_tone(pad("Seat", 0.515, 0.520, 0.150, 0.055, "Cloth", f, base, 5, 4, us, [s + o for s in CROSS_S for o in (-0.035, 0, 0.035)]), f, 0.2575, E, worn)
    t = math.radians(21)
    g = T((x, -0.505, 0.735)) @ Matrix(((-1, 0, 0), (0, -math.sin(t), math.cos(t)), (0, math.cos(t), math.sin(t)))).to_4x4()
    us = seam_lines((E - 0.02,), 0.04) + [-0.80, 0.80, -0.70, 0.70]
    two_tone(pad("SeatBack", 0.490, 0.640, 0.135, 0.055, "Cloth", g, back, 5, 4, us, [s + o for s in CROSS_B for o in (-0.03, 0, 0.03)]), g, 0.245, E - 0.02)
    # piping along the seams, so they read from the driver's eye
    for s in (-1, 1):
        for fr, hx, hy, hz, fn, e in ((f, 0.2575, 0.26, 0.075, base, E), (g, 0.245, 0.32, 0.0675, back, E - 0.02)):
            cord("Piping", [fr @ Vector((s * e * hx, v * hy, hz + fn(e, v) + 0.0030)) for v in (-0.86, -0.6, -0.35, -0.1, 0.1, 0.35, 0.6, 0.86)], 0.0030, "ClothSide", 8, 4)
    # stitches beside the seams, on the front half where they can be seen
    st = [g @ Vector((s * 0.555 * 0.245, 0.32 * v, 0.0675 + back(0.555, v) + 0.0004)) for s in (-1, 1) for v in [-0.8 + i * 0.05 for i in range(33)]]
    st2 = [f @ Vector((s * 0.575 * 0.2575, 0.26 * v, 0.075 + base(0.575, v) + 0.0004)) for s in (-1, 1) for v in [-0.8 + i * 0.06 for i in range(27)]]
    vv, ff = [], []
    for fr, pts in ((g, st), (f, st2)):
        a, b = fr.col[0].xyz * 0.0007, fr.col[1].xyz * 0.0034
        for p in pts:
            n = len(vv)
            vv += [p - a - b, p + a - b, p + a + b, p - a + b]
            ff.append((n, n + 1, n + 2, n + 3) if (a.cross(b)).dot(fr.col[2].xyz) > 0 else (n + 3, n + 2, n + 1, n))
    obj("Stitches", vv, ff, "Stitch", solid=-1)
    # back panel with a map pocket
    c = [(0.190, 0.265, 45), (-0.190, 0.265, 135), (-0.190, -0.265, 225), (0.190, -0.265, 315)]
    ring = [(x + 0.055 * math.cos(math.radians(m + d)), y + 0.055 * math.sin(math.radians(m + d)), -0.0675) for x, y, m in c for d in (-45, -22.5, 0, 22.5, 45)]
    obj("SeatRear", ring, [tuple(range(19, -1, -1))], "ClothSide", g, solid=-1)
    b = g @ T((0, -0.02, -0.0675)) @ R(180, "Y")
    block("SeatShell", (0.400, 0.520, 0.010), b, "PlasticGrey", 0.005)
    pad("SeatPocket", 0.340, 0.220, 0.016, 0.007, "ClothSide", b @ T((0, -0.120, 0.006)), lambda u, v: 0.006 * (1 - u * u) * max(0, v), 1, 1)
    pad("Headrest", 0.270, 0.165, 0.095, 0.042, "ClothSide", g @ T((0, 0.440, 0.010)), lambda u, v: 0.006 * (1 - u * u) * (1 - v * v), 2, 1, bottom=True)
    for s in (-1, 1):
        cord("HeadrestPost", [g @ Vector((s * 0.055, 0.30, 0.0)), g @ Vector((s * 0.055, 0.38, 0.0))], 0.006, "Chrome", 2, 8)
        spin("HeadrestGuide", [(0.0115, 0), (0.0105, 0.006), (0.006, 0.0065)], g @ T((s * 0.055, 0.318, 0)) @ R(-90, "X"), "PlasticBlack", 12)
    # rails bolted to the floor, seat frame, side trim, recline lever, slide bar
    p = []
    for s in (-1, 1):
        p.append(box("SeatRail", (0.034, 0.600, 0.022), T((x + s * 0.185, -0.190, 0.202)), "Steel", 0))
        p.append(box("SeatRail", (0.046, 0.440, 0.020), T((x + s * 0.185, -0.200, 0.222)), "PlasticBlack", 0))
        for y in (0.090, -0.470):
            p.append(bolt("SeatRail", T((x + s * 0.185, y, 0.212)), 0.009, 0.007))
    p.append(cord("SeatRail", [(x - 0.16, 0.045, 0.245), (x - 0.15, 0.095, 0.243), (x + 0.15, 0.095, 0.243), (x + 0.16, 0.045, 0.245)], 0.006, "PlasticBlack", 7, 6))
    join("SeatRail", p)
    box("SeatFrame", (0.420, 0.440, 0.085), T((x, -0.205, 0.275)), "Void", 0)
    out = -1 if driver else 1
    for s in (-1, 1):
        block("SeatSkirt", (0.100, 0.430, 0.022), T((x + s * 0.248, -0.225, 0.290)) @ R(90 * s, "Z") @ R(90, "X") @ R(90, "Z"), "PlasticGrey", 0.008)
    cord("SeatLever", [(x + out * 0.262, -0.390, 0.330), (x + out * 0.270, -0.360, 0.337), (x + out * 0.270, -0.285, 0.350)], [0.007, 0.0085, 0.0065], "PlasticBlack", 7, 8)
    # buckle on its stalk, inboard
    q = x - out * 0.285
    j = [cord("Buckle", [(q, -0.330, 0.235), (q, -0.320, 0.330), (q - out * 0.002, -0.300, 0.400)], 0.008, "PlasticBlack", 5, 6, flat=0.6)]
    m = T((q - out * 0.003, -0.290, 0.425)) @ R(-18, "X")
    j.append(block("Buckle", (0.022, 0.042, 0.062), m, "PlasticBlack", 0.005))
    j.append(block("Buckle", (0.016, 0.022, 0.004), m @ T((0, 0, 0.031)), "LampRed", 0.001))
    join("Buckle", j)


# ---------------------------------------------------------------- shell seen from inside
def strip(name, a, b, w, d, material, n=8, grow=0.35, rise=0.018):
    """Padded pillar trim from a to b."""
    a, b = Vector(a), Vector(b)
    ax = (b - a).normalized()
    out = Vector((math.copysign(1, a.x), 0.55, 0)).normalized()
    out = (out - ax * out.dot(ax)).normalized()
    s = ax.cross(out)
    ls = []
    for i in range(n):
        t = i / (n - 1)
        c = a.lerp(b, t) + Vector((0, 0, rise * math.sin(math.pi * t)))
        k = 1 + grow * (1 - t) ** 2
        ls.append([c + s * math.copysign(abs(math.cos(q)) ** 0.6, math.cos(q)) * w * k + out * math.sin(q) * d for q in (2 * math.pi * j / 12 for j in range(12))])
    return loft(name, ls, material, angle=70)


def roof_z(x, y):
    """Underside of the headliner."""
    return 1.352 + 0.030 * (1 - (x / 0.60) ** 2) + 0.012 * (1 - ((y + 0.3) / 0.7) ** 2) - 0.050 * smooth01(-0.95, -1.40, y) * 0.5


def screen_point(u, t, S=None, wide=0.0):
    """Point on the windscreen (or rear glass): u -1..1 across, t 0..1 up."""
    S = S or SCREEN
    (y0, z0), (y1, z1) = S["foot"], S["head"]
    s = 1 if y0 > y1 else -1
    x = (S["w0"] + wide + (S["w1"] - S["w0"]) * t) * u
    return Vector((x, y0 + (y1 - y0) * t - s * S["bow"] * (x / 0.70) ** 2, z0 + (z1 - z0) * t + 0.018 * math.sin(math.pi * t)))


def foot_t(u):
    """How far up the screen's slope the glass starts: low in the middle, behind the bonnet, higher at the corners."""
    return 0.012 + 0.063 * smooth01(0.70, 0.965, abs(u))


def shell(alone):
    for s in (-1, 1):
        strip("PillarA", (s * 0.705, 0.985, 0.90), (s * 0.565, 0.330, 1.345), 0.062, 0.013, "PillarTrim", 7)
        strip("PillarB", (s * 0.712, -0.345, 0.90), (s * 0.570, -0.330, 1.345), 0.070, 0.014, "PillarTrim")
        strip("RoofRail", (s * 0.572, 0.350, 1.340), (s * 0.588, -1.300, 1.335), 0.030, 0.018, "PillarTrim", 5, 0, 0.010)
        door(s)
        # Grab handle, passenger side
        if s > 0:
            cord("GrabHandle", [(s * 0.560, 0.10, 1.322), (s * 0.545, 0.075, 1.300), (s * 0.543, -0.01, 1.292), (s * 0.545, -0.095, 1.300), (s * 0.560, -0.12, 1.322)], 0.0085, "PillarTrim", 13, 8)
        # Sun visor on its rod, with a label or a sleeve
        f = T((s * 0.300, 0.300, 1.336)) @ R(-14, "X")
        vis = [pad("Visor", 0.400, 0.150, 0.016, 0.0075, "Headliner", f, None, 0, 0, bottom=True)]
        vis.append(cord("Visor", [f @ Vector((-0.17, 0.070, 0.0)), f @ Vector((0.21, 0.070, 0.0)), f @ Vector((0.235 * 1, 0.074, 0.012))] if s > 0 else [f @ Vector((0.17, 0.070, 0.0)), f @ Vector((-0.21, 0.070, 0.0)), f @ Vector((-0.235, 0.074, 0.012))], 0.0042, "PlasticBlack", 6, 6))
        if s < 0:
            vis.append(box("Visor", (0.088, 0.050, 0.0008), f @ T((-0.05, -0.035, -0.0084)), "Paper", 0))
            for i in range(4):
                vis.append(tick("Visor", 0.070 - 0.012 * (i == 3), 0.0025, f @ T((-0.05, -0.022 - i * 0.009, -0.0092)) @ R(180, "Y"), "Void"))
        moving(join("Visor_L" if s < 0 else "Visor_R", vis), f @ Vector((0, 0.070, 0)), "x", use="visor1" if s < 0 else "visor2")
        if alone:
            v = [(s * 0.735, 0.90, 0.955), (s * 0.735, -0.31, 0.955), (s * 0.592, -0.31, 1.345), (s * 0.575, 0.36, 1.345)]
            obj("SideGlass", v, [(0, 1, 2, 3)], "Glass", solid=-1)
    head = [Vector((x, screen_point(x / 0.56, 0.955).y - 0.012, 1.3445 - 0.030 * (x / 0.6) ** 2 * 0.4)) for x in (-0.56, -0.5, -0.36, -0.2, 0, 0.2, 0.36, 0.5, 0.56)]
    ys = [0.345, 0.25, 0.05, -0.25, -0.55, -0.85, -1.05, -1.20, -1.325]
    sheet("Headliner", [head] + [[Vector((x, y, roof_z(x, y))) for x in (-0.60, -0.5, -0.36, -0.2, 0, 0.2, 0.36, 0.5, 0.60)] for y in ys], "Headliner", (0, 0, -1), 80)
    # Courtesy lamp between the visors, and coat hooks
    f = T((0, 0.150, roof_z(0, 0.150) - 0.006)) @ R(180, "X")
    usable(join("DomeLamp", [block("DomeLamp", (0.120, 0.070, 0.014), f, "PillarTrim", 0.004), block("DomeLamp", (0.070, 0.050, 0.012), f @ T((-0.012, 0, 0.004)), "Paper", 0.004), block("DomeLamp", (0.010, 0.016, 0.006), f @ T((0.040, 0, 0.008)), "PlasticBlack", 0.001)]), "dome")
    if alone:
        sheet("Windscreen", [[screen_point(-1 + i / 10, j / 8) for i in range(21)] for j in range(9)], "Glass", (0, 1, 1))
        sheet("RearGlass", [[screen_point(-1 + i / 8, j / 6, REAR) for i in range(17)] for j in range(7)], "Glass", (0, -1, 1))
    # Mirror
    f = face_frame((0.0, 0.330, 1.262), -8, 14)
    m = [pad("Mirror", 0.245, 0.066, 0.030, 0.0145, "PlasticBlack", f, None, 0, 0, bottom=True), block("Mirror", (0.222, 0.050, 0.002), f @ T((0, 0, 0.0150)), "Mirror", 0.0008)]
    m.append(spin("Mirror", [(0.010, 0), (0.009, 0.012), (0, 0.014)], f @ T((0, -0.031, -0.004)) @ R(90, "X"), "PlasticBlack", 10))  # dipping tab
    moving(join("RearMirror", m), (0.0, 0.345, 1.268), "z", use="mirror")
    cord("MirrorStem", [(0.0, 0.345, 1.268), (0.0, 0.385, 1.300), (0.0, 0.412, 1.338), (0, 0.415, 1.350)], [0.009, 0.008, 0.011, 0.018], "PlasticBlack", 6, 8)
    # Floor, footwell, pedals
    prism("Floor", [(0.98, 0.52), (0.93, 0.30), (0.72, 0.185), (-0.94, 0.175), (-0.94, 0.15), (1.02, 0.15), (1.02, 0.52)], -0.70, 0.70, "Carpet", 0)
    obj("Heel", [(DRIVER - 0.06 + 0.055 * math.cos(a) * 1.5 + 0.10, 0.66 + 0.055 * math.sin(a), 0.1862) for a in (2 * math.pi * k / 16 for k in range(16))], [tuple(range(16))], "CarpetWorn", solid=-1)
    for s in (-1, 1):
        mx, my, wx, wy = s * 0.365, 0.415, 0.210, 0.265
        pad("FloorMat", wx * 2, wy * 2, 0.014, 0.006, "Rubber", T((mx, my, 0.192)), lambda u, v: -0.005 * (max(abs(u), abs(v)) < 0.86), 1, 1, (-0.88, -0.85, 0.85, 0.88), (-0.88, -0.85, 0.85, 0.88))
        rows = [[Vector((mx + side * wx * 0.84, my + wy * (-0.83 + 1.66 * i / 48), 0.1942 + (0.0042 if i % 2 else 0))) for i in range(49)] for side in (-1, 1)]
        sheet("MatRibs", rows, "Rubber", (0, 0, 1), 20)
    names = ("PedalClutch", "PedalBrake", "PedalGas")
    for i, x in enumerate((-0.475, -0.375, -0.270)):
        w, h = ((0.058, 0.052), (0.058, 0.052), (0.044, 0.120))[i]
        f = face_frame((x, 0.775 + (0.01 if i == 2 else 0), 0.330 if i < 2 else 0.300), 28)
        q = [block("Pedal", (w, h, 0.012), f, "Rubber", 0.004)]
        q += [box("Pedal", (w * 0.8, 0.0035, 0.003), f @ T((0, h * (k / 5 - 0.5) * 0.8 + h * 0.08, 0.0065)), "Rubber", 0) for k in range(5)]
        if i < 2:  # rubber worn through to the steel at one corner
            q.append(obj("Pedal", [(w * 0.30, -h * 0.47, 0.0064), (w * 0.46, -h * 0.40, 0.0062), (w * 0.46, -h * 0.05, 0.0062), (w * 0.38, -h * 0.20, 0.0066)], [(0, 1, 2, 3)], "Steel", f, solid=-1))
        q.append(cord("Pedal", [f @ Vector((0, 0, -0.006)), f @ Vector((0, 0.08, -0.04)), f @ Vector((0, 0.22, -0.05))], 0.007, "Steel", 5, 6))
        moving(join(names[i], q), f @ Vector((0, 0.22, -0.05)), "x")
    block("FootRest", (0.070, 0.180, 0.024), face_frame((-0.590, 0.800, 0.290), 40), "Rubber", 0.006)


def rear(alone):
    def bench(u, v):
        d = min(abs(abs(u) - k) for k in (0.05, 0.66))
        dish = bump(abs(u), 0.34, 0.16, 0.14)
        return 0.020 * (1 - v * v) - 0.010 * bump(d, 0, 0.006, 0.016) - 0.012 * dish - 0.007 * bump(v, -0.05, 0.006, 0.026) * (0.07 < abs(u) < 0.64)

    us = seam_lines((0.05, 0.66), 0.018) + [-0.34, 0.34, -0.5, 0.5, -0.18, 0.18]
    a = T((0, -1.060, 0.375)) @ R(6, "X")
    two_tone(pad("RearSeat", 1.220, 0.500, 0.170, 0.060, "Cloth", a, bench, 2, 2, us, (-0.09, -0.05, -0.01)), a, 0.61, 0.66)
    t = math.radians(24)
    g = T((0, -1.345, 0.720)) @ Matrix(((-1, 0, 0), (0, -math.sin(t), math.cos(t)), (0, math.cos(t), math.sin(t)))).to_4x4()
    two_tone(pad("RearBack", 1.220, 0.620, 0.150, 0.060, "Cloth", g, bench, 2, 2, us, (-0.09, -0.05, -0.01)), g, 0.61, 0.66)
    for fr, hy, hz in ((a, 0.25, 0.085), (g, 0.31, 0.075)):
        for u in (-0.66, 0.66):
            cord("Piping", [fr @ Vector((u * 0.61, v * hy, hz + bench(0.66, v) + 0.003)) for v in (-0.8, -0.4, 0, 0.4, 0.8)], 0.0030, "ClothSide", 8, 4)
    # parcel shelf with two speakers
    prism("ParcelShelf", [(-1.44, 0.955), (-1.44, 0.93), (-1.830, 0.935), (-1.830, 0.960)], -0.66, 0.66, "Carpet", 0)
    for s in (-1, 1):
        sp = T((s * 0.400, -1.630, 0.9575)) @ R(0.7, "X")
        q = [pad("ShelfSpeaker", 0.230, 0.150, 0.016, 0.007, "PlasticBlack", sp, None, 1, 1)]
        q.append(flat_dots("ShelfSpeaker", sp @ T((0, 0, 0.0084)), [(-0.09 + 0.015 * i, -0.0525 + 0.015 * j) for i in range(13) for j in range(8) if ((i - 6) / 6.6) ** 2 + ((j - 3.5) / 4) ** 2 < 1], 0.0044, "Void", 4))
        join("ShelfSpeaker", q)
    prism("RearFloor", [(-0.94, 0.33), (-0.94, 0.16), (-1.00, 0.312), (-1.16, 0.374), (-1.545, 0.404), (-1.56, 0.93), (-1.50, 0.93), (-1.36, 0.425), (-1.10, 0.400)], -0.605, 0.605, "Carpet", 0)
    for s in (-1, 1):
        # Trim over the wheel housing, between the bench and the door
        pad("RearSideTrim", 0.150, 0.430, 0.130, 0.035, "ClothSide", T((s * 0.668, -1.400, 0.800)) @ R(-66, "X"), None, 0, 0)
        q = []
        S = REAR
        for k in (0, 0.25, 0.5, 0.75, 1):
            p0 = screen_point(s, k * 1.0, S, -0.012)
            z = p0.z
            x1 = s * (0.735 - 0.150 * (z - 0.955) / 0.39)
            y1 = -1.36 + (-1.13 + 1.36) * k
            row = []
            for j in range(6):
                w = j / 5
                row.append(Vector((p0.x + (x1 - p0.x) * smooth01(0, 1, w) + s * 0.004 * math.sin(math.pi * w), p0.y + (y1 - p0.y) * w, z - 0.012)))
            q.append(row)
        sheet("PillarC", q, "PillarTrim", (-s, 0.4, 0), 80)
        # rear door card: the lower edge climbs over the wheel arch
        def low(y):
            d = 0.405**2 - (y + 1.335) ** 2
            return 0.325 + math.sqrt(d) if d > 0 else 0.0
        ys = [-0.385, -0.42, -0.45, -0.48, -0.60, -0.75, -0.80, -0.84, -0.88, -0.928, -0.95, -0.98, -1.02, -1.07, -1.13, -1.20, -1.28, -1.36]
        card("RearDoor", s, ys, 0.752, lambda y: bump(y, -0.64, 0.19, 0.05), lambda y: 0.0, low=low, cloth=(-1.13, -0.45))
        door_fittings(s, 0.752, -0.540, -0.600, False, 3 if s < 0 else 4)
        cord("LockPull", [(s * 0.722, -1.18, 0.958), (s * 0.722, -1.18, 0.978), (s * 0.722, -1.18, 0.990)], [0.0045, 0.0045, 0.0062], "PlasticBlack", 3, 6)
        block("AshTray", (0.070, 0.018, 0.040), T((s * 0.712, -0.70, 0.672)), "PlasticBlack", 0.003)
        if alone:
            obj("RearSideGlass", [(s * 0.735, -0.37, 0.955), (s * 0.735, -1.42, 0.955), (s * 0.592, -1.12, 1.345), (s * 0.592, -0.35, 1.345)], [(0, 1, 2, 3)], "Glass", solid=-1)
        # sill trim with a tread plate, and the lower B-pillar the belts mount on
        x0, x1 = (0.690, 0.765) if s > 0 else (-0.765, -0.690)
        prism("Sill", [(0.93, 0.15), (0.93, 0.285), (-0.93, 0.285), (-0.93, 0.15)], x0, x1, "PlasticGrey", 0.008, 1)
        for a0, a1 in ((0.80, -0.26), (-0.44, -0.90)):
            obj("Tread", [(x0 + 0.012, a0, 0.2856), (x1 - 0.012, a0, 0.2856), (x1 - 0.012, a1, 0.2856), (x0 + 0.012, a1, 0.2856)], [(0, 3, 2, 1)], "PlasticBlack", solid=-1)
        block("PillarBLow", (0.05, 0.066, 0.70), T((s * 0.735, -0.350, 0.60)), "PlasticGrey", 0.014)
        # seat belt: webbing from the pillar to the floor, tongue and top anchor
        x = s * 0.665
        web = [[Vector((x + s * o, y + w, z)) for w in (-0.0235, 0.0235)] for o, y, z in ((-0.061, -0.325, 1.150), (-0.010, -0.330, 0.95), (0.006, -0.335, 0.70), (0.004, -0.335, 0.32))]
        sheet("Belt", web, "Rubber", (-s, 0, 0), both=True)
        block("BeltAnchor", (0.022, 0.075, 0.050), T((s * 0.618, -0.325, 1.165)), "PillarTrim", 0.008)
        block("BeltTongue", (0.004, 0.052, 0.034), T((x, -0.334, 0.80)), "Chrome", 0.0012)
        block("BeltAnchor", (0.030, 0.090, 0.110), T((s * 0.700, -0.335, 0.325)), "PlasticGrey", 0.008)
        # rear lap belts tucked behind the bench
        block("RearBuckle", (0.020, 0.050, 0.030), T((s * 0.12, -1.205, 0.505)) @ R(25, "X"), "PlasticBlack", 0.004)
        block("CoatHook", (0.030, 0.012, 0.024), T((s * 0.566, -0.72, 1.318)), "PillarTrim", 0.004)


def trims(alone):
    # Glovebox: a separate lid with a real gap around it
    f = face_frame((0.405, 0.6365, 0.618), -13)
    lid = [pad("Glovebox", 0.430, 0.128, 0.024, 0.009, "PlasticGrey", f, lambda u, v: 0.002 * (1 - u * u), 5, 1)]
    lid += [block("Glovebox", (0.070, 0.026, 0.006), f @ T((0, 0.034, 0.013)), "PlasticBlack", 0.003), block("Glovebox", (0.050, 0.012, 0.005), f @ T((0, 0.033, 0.0165)), "PlasticGrey", 0.002)]
    moving(join("Glovebox", lid), f @ Vector((0, -0.064, 0)), "x", use="glovebox")
    for s in (-1, 1):
        vent("VentSide", 0.098, 0.063, face_frame((s * 0.655, 0.690 - 0.0085, 0.800), 6, 0), 5, 3)
    # Headlight switch and dimmer left of the wheel, with their labels
    g = face_frame((-0.612, 0.6585, 0.735), 0)
    turns(knob("LightSwitch", 0.0150, 0.016, g), g, "lights")
    lab = [grid_text("LightLabels", w, 0.0052, g @ T((x, y, 0.0012)), "DialWhite") for w, x, y in (("OFF", -0.026, 0.000), ("PARK", -0.018, 0.0195), ("HEAD", 0.020, 0.0175))]
    join("LightLabels", lab)
    # Bonnet release and fuse cover under the dash
    usable(block("BonnetRelease", (0.050, 0.030, 0.018), face_frame((-0.600, 0.668, 0.565), -25), "PlasticBlack", 0.004), "bonnet")
    # The dash carries on down to the foot of the glass
    us = [-1 + i / 7 for i in range(15)]
    sheet("DashBack", [[Vector((u * 0.735, 0.992, 0.886)) for u in us], [screen_point(u, foot_t(u) - 0.016) + Vector((0, -0.006, 0.0)) for u in us]], "PadDark", (0, 0, 1))
    # Bulkhead and kick panels closing the footwells
    for s in (-1, 1):
        sheet("KickPanel", [[Vector((s * x, y, z)) for x, y in ((0.742, 0.80), (0.738, 0.942), (0.598, 0.945), (0.592, 1.026), (0, 1.026))] for z in (0.15, 0.90)], "Carpet", (-s, -1, 0), 30, both=True)
    # Defrost slot along the windscreen
    box("DefrostSlot", (1.05, 0.020, 0.004), T((0, 0.905, 0.9085)) @ R(-12, "X"), "PlasticBlack", 0)
    v, q = [], []
    for i in range(35):
        x, b = -0.51 + i * 0.03, len(v)
        v += [(x - 0.010, -0.006, 0), (x + 0.010, -0.006, 0), (x + 0.010, 0.006, 0), (x - 0.010, 0.006, 0)]
        q.append((b, b + 1, b + 2, b + 3))
    obj("DefrostSlot", v, q, "Void", T((0, 0.905, 0.9112)) @ R(-12, "X"), solid=-1)
    # Small signs of use: a parking ticket on the dash, an inspection sticker, a chassis plate
    g = T((0.300, 0.800, 0.9205)) @ R(1.5, "X") @ R(-24, "Z")
    tk = [box("Ticket", (0.075, 0.160, 0.0006), g, "Paper", 0), box("Ticket", (0.075, 0.026, 0.0004), g @ T((0, 0.066, 0.0006)), "PaperOrange", 0)]
    tk.append(grid_text("Ticket", "PARKING", 0.013, g @ T((0, 0.066, 0.0010)), "Void"))
    tk += [tick("Ticket", w, 0.003, g @ T(((w - 0.06) / 2, 0.036 - i * 0.012, 0.0008)), "PlasticGrey") for i, w in enumerate((0.056, 0.044, 0.060, 0.030, 0.052, 0.040, 0.022))]
    join("Ticket", tk)
    p = screen_point(-0.905, 0.10)
    n = (screen_point(-0.905, 0.2) - screen_point(-0.905, 0.0)).normalized()
    x = (screen_point(-0.85, 0.1) - screen_point(-0.95, 0.1)).normalized()
    z = x.cross(n)
    fr = Matrix((x, n, z)).transposed().to_4x4()
    fr.translation = p - z * 0.006
    st = [box("Sticker", (0.052, 0.062, 0.0005), fr, "LampGreen", 0), box("Sticker", (0.044, 0.026, 0.0004), fr @ T((0, -0.012, -0.0006)), "Paper", 0)]
    st.append(grid_text("Sticker", "6", 0.026, fr @ T((0, -0.012, -0.0011)) @ R(180, "Y"), "Void"))
    st.append(grid_text("Sticker", "INSPECTED", 0.0085, fr @ T((0, 0.016, -0.0006)) @ R(180, "Y"), "Void"))
    join("Sticker", st)
    # Paper cup in the holder
    cup = T((CX - 0.041, 0.105, 0.327))
    join("Cup", [spin("Cup", [(0, 0), (0.026, 0), (0.0335, 0.092), (0.0355, 0.093), (0.0355, 0.097), (0.034, 0.104), (0.028, 0.1055), (0, 0.104)], cup, "Paper", 18), spin("Cup", [(0.0292, 0.030), (0.0326, 0.072)], cup @ Matrix.Scale(1.012, 4), "PaperOrange", 18)])
    if alone:
        ls = []
        for j in range(12):
            t = j / 11
            y = 1.15 + 1.03 * t
            w = 0.735 - 0.055 * t**2
            ls.append([Vector((w * u, y + 0.03 * (1 - u * u), 0.940 - 0.085 * t - 0.110 * t**2 - 0.030 * u**4)) for u in [-1 + i / 8 for i in range(17)]])
        sheet("Bonnet", ls, "Paint", (0, 0, 1))
        prism("Scuttle", [(1.00, 0.86), (1.00, 0.888), (1.17, 0.918), (1.17, 0.86)], -0.70, 0.70, "PlasticBlack", 0)


def build(alone=True):
    dashboard()
    centre_stack()
    cluster()
    steering()
    console()
    for sx in (DRIVER, 0.365):
        seat(sx)
    shell(alone)
    rear(alone)
    trims(alone)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    build()
    obs = sorted(bpy.data.objects, key=lambda o: -tris(o))
    print("CABIN objects", len(obs), "triangles", sum(tris(o) for o in obs))
    print("HEAVIEST", [(o.name, tris(o)) for o in obs[:12]])
    bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index("--") + 1] + "/cabin.blend")
