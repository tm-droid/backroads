"""The hatchback's cabin: a plain two-tier dash with a square binnacle, a long open shelf, wind-up windows, loud 1990 cloth."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from cabin import foot_t, knob, tick, turns, vent
from hatchback_body import HINGE, mv, windows
from hatchback_surf import AXLE, SIDE, house, mirrored, on_side, on_top, panel, screen_point, snap
from hatchback_under import HR, XI
from kit import box, bump, disc, face_frame, join, loft, obj, prism, slot, smooth01
from sedan_body import loop, turn_over
from sedan_kit import R, T, aim, block, bolt, cord, grid_text, hoop, moving, pad, paint_faces, sheet, spin, usable

DRIVER = -0.335
WHEEL = (DRIVER, 0.312, 0.800)
TILT, RIM = 24, 0.188
FACE = 0.545  # where the dash faces the seats


def flat(name, pts, material, frame=None):
    """One flat printed shape."""
    return obj(name, [(*p, 0) if len(p) == 2 else p for p in pts], [tuple(range(len(pts)))], material, frame, solid=-1)


# ---------------------------------------------------------------- dashboard
def dash_section(x):
    back = 0.55 * max(0, abs(x) - 0.54) ** 1.25
    pts = [(0.905, 0.848), (0.780, 0.866), (0.640, 0.876), (0.572, 0.873), (0.550, 0.862), (0.545, 0.846), (0.5485, 0.806), (0.549, 0.800), (0.5490, 0.724), (0.5475, 0.718), (0.5380, 0.708), (0.5380, 0.694), (0.556, 0.668), (0.590, 0.580), (0.650, 0.515), (0.740, 0.490)]
    return [Vector((x, y + back, z)) for y, z in pts]


def dashboard():
    d = DRIVER
    xs = [-0.690, -0.665, -0.62, -0.56, d - 0.185, d, d + 0.185, -0.10, 0.10, 0.30, 0.45, 0.56, 0.62, 0.665, 0.690]
    loops = [dash_section(x) + [Vector((x, 0.905, 0.490))] for x in xs]
    cuts = [box("c", (0.475, 0.32, 0.066), T((0.385, 0.560, 0.7635)), "PlasticGrey", 0.012, 2)]  # the long open shelf
    cuts += [box("c", (0.088, 0.066, 0.07), face_frame((s * 0.620, 0.565, 0.8275), 3, 0), "Void", 0) for s in (-1,)]
    cuts.append(box("c", (0.340, 0.20, 0.110), T((d, 0.570, 0.818)), "Void", 0.0))
    o = loft("Dash", loops, "PadDark", cuts=cuts, angle=40)
    paint_faces(o, "PlasticGrey", lambda c: c.z < 0.7065 and c.y < 0.88)
    # rubber mat in the shelf, with a lip; its corner curls
    pad("ShelfMat", 0.440, 0.120, 0.006, 0.002, "Rubber", T((0.385, 0.628, 0.7335)), None, 0, 0)
    # square binnacle on top, with a sharp-edged hood
    w = 0.190
    prof = lambda k, dz: [Vector((0, y, z)) for y, z in ((0.720, 0.872), (0.690, 0.896 + dz), (0.560, 0.912 + dz), (0.500, 0.912 + dz), (0.492, 0.904 + dz), (0.498, 0.896 + dz), (0.525, 0.880), (0.530, 0.758), (0.535, 0.748), (0.600, 0.744), (0.720, 0.744))]  # noqa: E731
    ls = [[p + Vector((x, 0, 0)) for p in prof(1, dz)] for x, dz in ((d - w, -0.008), (d - w + 0.007, -0.001), (d - w + 0.02, 0), (d + w - 0.02, 0), (d + w - 0.007, -0.001), (d + w, -0.008))]
    loft("Binnacle", ls, "PadDark", cuts=[box("c", (0.338, 0.150, 0.150), face_frame((d, 0.560, 0.820), 8), "PlasticBlack", 0.006, 1)], angle=35)


def dial(name, frame, r, top_, step, minor, label, value, start, sweep, red=None, inner=None, size=0.0086):
    """Printed gauge: ticks hang from a thin arc, orange hand."""
    parts = []
    at = lambda val: math.radians(start - sweep * val / top_)  # noqa: E731
    v, f, vr, fr = [], [], [], []

    def dash(vv, ff, a, r0, r1, w):
        c, s, b = math.cos(a), math.sin(a), len(vv)
        for rr, q in ((r1, -w), (r1, w), (r0, w), (r0, -w)):
            vv.append((c * rr - s * q, s * rr + c * q, 0.0016))
        ff.append((b, b + 1, b + 2, b + 3))

    for i in range(int(round(top_ / minor)) + 1):
        val = i * minor
        big = abs(val / step - round(val / step)) < 1e-6
        dash(*((vr, fr) if red is not None and val >= red else (v, f)), at(val), r - (0.0085 if big else 0.0050), r, 0.00085 if big else 0.0004)
        if big and label:
            k = r - 0.0165
            parts.append(grid_text(name + "Face", f"{val:g}", size, frame @ T((math.cos(at(val)) * k, math.sin(at(val)) * k, 0.0016)), "DialWhite"))
    n = 18
    for i in range(n):  # the arc the ticks hang from
        a, b, q = at(top_ * i / n), at(top_ * (i + 1) / n), len(v)
        v += [(math.cos(t) * rr, math.sin(t) * rr, 0.0015) for t, rr in ((a, r), (a, r + 0.0008), (b, r + 0.0008), (b, r))]
        f.append((q + 3, q + 2, q + 1, q))
    parts.append(obj(name + "Face", v, f, "DialWhite", frame, solid=-1))
    if vr:
        parts.append(obj(name + "Face", vr, fr, "Needle", frame, solid=-1))
    for val, txt in inner or ():
        k = r - 0.0265
        parts.append(grid_text(name + "Face", txt, 0.0052, frame @ T((math.cos(at(val)) * k, math.sin(at(val)) * k, 0.0016)), "Needle"))
    if label:
        parts.append(grid_text(name + "Face", label, 0.0056, frame @ T((0, -r * 0.42, 0.0016)), "DialWhite"))
    if len(parts) > 1:
        join(name + "Face", parts)
    a = start - sweep * value / top_
    g = frame @ T((0, 0, 0.0052)) @ R(a - 90, "Z")
    L = r - 0.0035
    q = [(-0.0016, -0.010, 0), (0.0016, -0.010, 0), (0.0007, L, 0), (-0.0007, L, 0)]
    hand = [obj(name + "Needle", q + [(p[0], p[1], 0.0010) for p in q], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "Needle", g)]
    hand.append(spin(name + "Needle", [(0.0066 * min(1, r / 0.04), 0), (0.0062 * min(1, r / 0.04), 0.0035), (0, 0.0042)], frame @ T((0, 0, 0.0050)), "PlasticBlack", 14))
    hand = join(name + "Needle", hand)
    hand["top"] = float(top_) if label else 1.0
    moving(hand, g.translation, "z", -frame.col[2].xyz, sweep=sweep)


def cluster():
    f = face_frame((DRIVER, 0.598, 0.8175), 10)
    box("ClusterBack", (0.336, 0.128, 0.006), f @ T((0, 0, -0.003)), "DialFace", 0)
    # one flat black mask, square windows
    m = f @ T((0, 0, 0.010))
    wins = [(-0.104, 0.007, 0.100, 0.092), (0.010, 0.007, 0.114, 0.104), (0.116, 0.034, 0.080, 0.044), (0.116, -0.016, 0.080, 0.044)]
    box("ClusterMask", (0.336, 0.126, 0.003), m, "PlasticBlack", 0, cuts=[box("c", (w, h, 0.02), m @ T((x, y, 0)), "Void", 0.006 if w > 0.09 else 0.004, 2) for x, y, w, h in wins] + [box("c", (0.196, 0.0100, 0.02), m @ T((-0.045, -0.0545, 0)), "Void", 0)])
    dial("Tacho", f @ T((-0.104, 0.004, 0)), 0.042, 7, 1, 0.5, "x1000", 0, 225, 270, red=6.0)
    dial("Speedo", f @ T((0.010, 0.004, 0)), 0.050, 100, 10, 5, "MPH", 0, 225, 270, inner=((24.85, "40"), (49.7, "80"), (74.6, "120"), (99.4, "160")), size=0.0074)
    for nm, y, lo, hi in (("Fuel", 0.0215, "E", "F"), ("Temp", -0.0285, "C", "H")):
        g = f @ T((0.116, y, 0))
        dial(nm, g, 0.026, 4, 2, 1, "", 0, 145, 110, red=3.5 if nm == "Temp" else None)
        parts = [grid_text(nm + "Face", t, 0.0062, g @ T((sx * 0.031, 0.013, 0.0016)), "DialWhite") for t, sx in ((lo, -1), (hi, 1))]
        parts.append(grid_text(nm + "Face", nm.upper(), 0.0044, g @ T((0, 0.0105, 0.0016)), "DialWhite"))
        join(nm + "Face", [bpy.data.objects[nm + "Face"]] + parts)
    # telltales in a row along the bottom, each its own object
    lamps = (("Left", "LampGreen", "<"), ("Beam", "LampBlue", "BEAM"), ("Oil", "LampRed", "OIL"), ("Charge", "LampAmber", "CHECK"), ("Brake", "LampRed", "BRAKE"), ("Belt", "LampRed", "BELT"), ("Right", "LampGreen", ">"))
    for i, (n, mt, w) in enumerate(lamps):
        g = f @ T((-0.045 + (i - 3) * 0.0275, -0.0540, 0.0012))
        nm = "LampDash" + n
        if w in "<>":
            s = -1 if w == "<" else 1
            obj(nm, [(s * 0.0075, 0, 0), (s * 0.001, 0.0045, 0), (s * 0.001, 0.0019, 0), (-s * 0.006, 0.0019, 0), (-s * 0.006, -0.0019, 0), (s * 0.001, -0.0019, 0), (s * 0.001, -0.0045, 0)][:: s], [(0, 1, 6), (2, 3, 4, 5)] if s > 0 else [(6, 5, 0), (4, 3, 2, 1)], mt, g, solid=-1)
        else:
            join(nm, [tick(nm, 0.0225, 0.0082, g, mt), grid_text(nm, w, 0.0043, g @ T((0, 0, 0.0004)), "Void")])
    odo = [box("Odometer", (0.034, 0.0090, 0.001), f @ T((0.010, -0.0245, 0.0018)), "Void", 0), grid_text("Odometer", "187 442", 0.0072, f @ T((0.010, -0.0247, 0.0025)), "DialWhite")]
    odo += [box("Odometer", (0.0004, 0.0088, 0.0004), f @ T((0.010 + x, -0.0245, 0.0024)), "PlasticGrey", 0) for x in (-0.0105, -0.0062, 0.0062, 0.0105)]
    odo.append(cord("Odometer", [f @ Vector((0.071, -0.052, 0.010)), f @ Vector((0.071, -0.052, 0.022))], 0.0022, "PlasticBlack", 3, 7))
    join("Odometer", odo)
    # clear cover, faintly scratched
    obj("ClusterGlass", [(-0.167, -0.062, 0), (0.167, -0.062, 0), (0.167, 0.064, 0), (-0.167, 0.064, 0)], [(0, 1, 2, 3)], "Glass", f @ T((0, 0, 0.0145)) @ R(-3, "X"), solid=-1)


def rocker(name, frame, icon=None, use=None, material="PlasticBlack"):
    """A square rocker; without an icon it is a blank for something this car was never given."""
    p = [block(name, (0.030, 0.021, 0.008), frame, material, 0.0015 if icon else 0.0008)]
    if icon == "tri":
        p.append(obj(name, [(0.0062 * math.sin(a) * k, 0.0062 * math.cos(a) * k - 0.001, 0.0043) for k in (1, 0.60) for a in (0, 2.0944, 4.18879)], [(0, 3, 5, 2), (2, 5, 4, 1), (1, 4, 3, 0)], "DialWhite", frame, solid=-1))
    elif icon:
        p.append(grid_text(name, icon, 0.0050, frame @ T((0, 0.002, 0.0043)), "LampDash"))
        p.append(tick(name, 0.010, 0.0012, frame @ T((0, -0.006, 0.0043)), "DialWhite"))
    o = join(name, p) if len(p) > 1 else p[0]
    return usable(o, use) if use else o


def switches():
    d = DRIVER
    # to the right of the binnacle: what it has, and two blanks for what it has not
    for i, (nm, ic, use, m) in enumerate((("Hazard", "tri", "hazard", "LampRed"), ("DefrostSwitch", "REAR", "defrost", "PlasticBlack"))):
        g = face_frame((d + 0.170 + 0.0, 0.5245, 0.862), 2)
        del g
        f = face_frame((-0.128, 0.5435, 0.832 - i * 0.026), 4)
        o = rocker(nm, f, ic, use, m)
        mv(o, f.translation, f.col[2].xyz * -1, use=use, travel=0.004)
    for i in range(2):
        rocker("SwitchBlank", face_frame((-0.128, 0.5462, 0.780 - i * 0.026), 2))
    g = face_frame((-0.560, 0.5325, 0.748), 0)
    turns(knob("LightSwitch", 0.0135, 0.015, g), g, "lights")
    join("LightLabels", [grid_text("l", w, 0.0048, g @ T((x, y, 0.0006)), "LampDash") for w, x, y in (("OFF", -0.0245, 0.002), ("PARK", -0.010, 0.0195), ("HEAD", 0.0165, 0.0165))])
    for x in (-0.625,):  # blanks where dearer cars have fog lamps and a mirror switch
        rocker("SwitchBlank", face_frame((x, 0.560, 0.752), 0))
    vent("VentSide", 0.082, 0.058, face_frame((-0.620, 0.5555, 0.8275), 3, 0), 4, 2)
    vent("VentSide", 0.082, 0.042, face_frame((0.620, 0.5600, 0.835), 3, 0), 3, 2)


def centre_stack():
    prof = [(0.70, 0.858), (0.548, 0.862), (0.531, 0.856), (0.526, 0.720), (0.531, 0.560), (0.560, 0.470), (0.70, 0.470)]
    at = lambda x, z: face_frame((x, 0.526 + 0.034 * ((z - 0.72) / 0.16) ** 2 * 0.12, z), 0)  # noqa: E731
    cuts = [box("c", (0.092, 0.050, 0.08), at(s * 0.0505, 0.836), "Void", 0) for s in (-1, 1)]
    cuts.append(box("c", (0.186, 0.056, 0.02), at(0, 0.700), "Void", 0))
    cuts.append(box("c", (0.180, 0.058, 0.17), at(0, 0.625), "Void", 0.006, 1))
    prism("Stack", prof, -0.106, 0.106, "PlasticGrey", 0.006, 1, cuts=cuts)
    for s in (-1, 1):
        vent("VentCentre", 0.088, 0.046, at(s * 0.0505, 0.836), 4, 2, -20 if s < 0 else 6)
    # heater: two sliding levers and a fan knob on a printed plate
    f = at(0, 0.768) @ T((0, 0, 0.001))
    p = [block("Heater", (0.196, 0.066, 0.004), f, "PlasticBlack", 0.0015)]
    p += [box("Heater", (0.112, 0.0040, 0.0006), f @ T((-0.030, y, 0.0022)), "Void", 0) for y in (0.0125, -0.0135)]
    for i in range(8):  # cold to hot
        x = -0.082 + i * 0.0148
        k = 0.0010 + 0.0030 * abs(i - 3.5) / 3.5
        p.append(flat("Heater", [(x - 0.0052, -0.0225 - k), (x + 0.0052, -0.0225 - k), (x + 0.0052, -0.0225 + k), (x - 0.0052, -0.0225 + k)], "PaperBlue" if i < 4 else "LampRed", f @ T((0, 0, 0.0023))))
    p += [grid_text("Heater", w, 0.0050, f @ T((x, 0.0225, 0.0023)), "LampDash") for w, x in (("SCREEN", -0.072), ("FACE", -0.034), ("FEET", 0.004))]
    p += [grid_text("Heater", str(i), 0.0052, f @ T((0.068 + 0.0215 * math.sin(math.radians(a)), 0.0215 * math.cos(math.radians(a)), 0.0023)), "LampDash") for i, a in enumerate((-100, -50, 0, 50, 100))]
    join("Heater", p)
    for nm, y, x, use in (("HeatMode", 0.0125, -0.066, "mode"), ("HeatTemp", -0.0135, 0.004, "temp")):
        g = f @ T((x, y, 0.004))
        o = join(nm, [block(nm, (0.0045, 0.0032, 0.016), g @ T((0, 0, 0.002)), "PlasticBlack", 0), block(nm, (0.014, 0.0105, 0.009), g @ T((0, 0, 0.013)), "PlasticBlack", 0.002), box(nm, (0.0012, 0.009, 0.0004), g @ T((0, 0, 0.0177)), "DialWhite", 0)])
        mv(o, g.translation, (1, 0, 0), use=use, travel=0.070)
    g = f @ T((0.068, 0, 0.002))
    turns(knob("FanKnob", 0.0145, 0.016, g @ R(50, "Z")), g, "fan")
    # cheap aftermarket cassette deck, a size too shiny for this dash, tape half out
    f = at(0, 0.700) @ T((0, 0, -0.002))
    z = 0.0112
    r = [block("Radio", (0.182, 0.052, 0.022), f, "Gloss", 0.0015), box("Radio", (0.120, 0.0125, 0.0012), f @ T((0, 0.0145, z)), "Void", 0)]
    tape = f @ T((0, 0.0145, z + 0.010)) @ R(1.5, "Z")
    r += [block("Radio", (0.100, 0.0095, 0.024), tape, "PaperOrange", 0.001), box("Radio", (0.070, 0.0004, 0.018), tape @ T((0, 0.0050, 0)), "Paper", 0)]
    r.append(block("Radio", (0.056, 0.0145, 0.0014), f @ T((-0.016, -0.0065, z)), "Void", 0.0004))
    r.append(grid_text("Radio", "98.3", 0.0125, f @ T((-0.021, -0.0067, z + 0.0010)), "Lcd"))
    r.append(grid_text("Radio", "FM ST", 0.0036, f @ T((0.003, -0.0040, z + 0.0010)), "Lcd"))
    for i in range(5):
        x = -0.044 + i * 0.0145
        r.append(block("Radio", (0.0125, 0.0055, 0.0040), f @ T((x, -0.0200, z)), "PlasticGrey", 0.0008))
        r.append(grid_text("Radio", str(i + 1), 0.0040, f @ T((x, -0.0200, z + 0.0021)), "Void"))
    for x, y, w, m in ((0.036, -0.0040, "EJECT", "PlasticGrey"), (0.036, -0.0125, "SEEK", "PlasticGrey"), (0.036, -0.0205, "BASS", "LampRed")):
        r += [block("Radio", (0.0170, 0.0060, 0.0036), f @ T((x, y, z)), m, 0.0008), grid_text("Radio", w, 0.0034, f @ T((x, y, z + 0.0020)), "DialWhite")]
    r += [grid_text("Radio", w, 0.0036, f @ T((s * 0.0745, -0.0205, z + 0.0004)), "DialWhite") for s, w in ((-1, "VOL"), (1, "TUNE"))]
    r.append(grid_text("Radio", "AUTOTONE  40W", 0.0036, f @ T((0.0745, 0.0212, z + 0.0004)), "DialWhite"))
    usable(join("Radio", r), "radio")
    for s, nm in ((-1, "RadioVolume"), (1, "RadioTuner")):
        g = f @ T((s * 0.0745, 0.000, z))
        turns(knob(nm, 0.0100, 0.013, g), g, "volume" if s < 0 else "tune")
    # cubby: coins, a pen, a tyre gauge; ashtray and lighter below
    y0, z0 = 0.556, 0.597
    cord("Pen", [(-0.066, y0 + 0.006, z0 + 0.0040), (0.058, y0 + 0.030, z0 + 0.0040)], [0.0038, 0.0034], "PaperBlue", 5, 7)
    join("Coins", [spin("Coins", [(0, 0.0017), (0.0095, 0.0017), (0.0095, 0)], T((x, y0 + y, z0 + k * 0.0017)), m, 12) for x, y, k, m in ((0.050, 0.004, 0, "Steel"), (0.057, 0.010, 1, "Steel"), (0.022, 0.044, 0, "RustDark"), (-0.02, -0.004, 0, "Steel"))])
    g = at(-0.034, 0.545) @ T((0, 0, 0.001))
    join("AshTray", [block("AshTray", (0.104, 0.050, 0.012), g, "PlasticBlack", 0.003), block("AshTray", (0.050, 0.008, 0.008), g @ T((0, 0.013, 0.006)), "PlasticGrey", 0.002)])
    g = at(0.056, 0.545)
    join("Socket", [spin("Socket", [(0.0170, 0), (0.0165, 0.004), (0.0120, 0.004), (0.0115, 0.0005), (0, 0.0005)], g, "PlasticBlack", 20), spin("Socket", [(0.0100, 0.0005), (0.0098, 0.0105), (0.0080, 0.0120), (0, 0.0120)], g, "Steel", 16), grid_text("Socket", "12V", 0.0050, g @ T((0, 0.021, 0.0006)), "DialWhite")])


# ---------------------------------------------------------------- steering wheel, column, stalks
def steering():
    f = face_frame(WHEEL, TILT)
    hub, inv = f.translation.copy(), f.inverted()
    N, K, parts, v = 44, 9, [], []
    for s in range(N):
        a = 2 * math.pi * s / N
        out = Vector((math.cos(a), math.sin(a), 0))
        for k in range(K):  # thin hard rim with finger dimples behind
            b = 2 * math.pi * k / K
            dent = 0.0012 * (0.5 + 0.5 * math.cos(a * N / 2)) * max(0, -math.sin(b))
            v.append(out * (RIM + math.cos(b) * 0.0122) + Vector((0, 0, math.sin(b) * (0.0142 - dent))))
    fc = [(a * K + i, ((a + 1) % N) * K + i, ((a + 1) % N) * K + (i + 1) % K, a * K + (i + 1) % K) for a in range(N) for i in range(K)]
    rim = obj("Wheel", v, fc, "PadDark", f, angle=80)

    def polished(c):
        p = inv @ c
        d = math.degrees(math.atan2(p.y, p.x)) % 360
        return p.z > -0.003 and (102 < d < 168 or 32 < d < 58)

    parts.append(paint_faces(rim, "PadWorn", polished))
    # two broad spokes drooping from a wide, flat pad
    for s in (-1, 1):
        ls = []
        for t in (0, 0.3, 0.65, 0.88, 1):
            a = math.radians(-6 - 8 * t)
            x, y = (0.070 + (RIM - 0.072) * t) * math.cos(a), -0.004 + (0.070 + (RIM - 0.072) * t) * math.sin(a)
            w, th = 0.034 - 0.010 * t + 0.008 * smooth01(0.8, 1, t), 0.0085
            ls.append([Vector((s * (x + 0.10 * (w * math.sin(b)) * t), y + w * math.sin(b), 0.016 * (1 - t) ** 1.4 - 0.001 + th * math.cos(b) * (1.0 if math.cos(b) > 0 else 0.8))) for b in (2 * math.pi * k / 10 for k in range(10))])
        parts.append(loft("Wheel", ls, "PadDark", frame=f, angle=70))
    hw, hh = 0.092, 0.050

    def shape(x, y):  # wider at the bottom, square shoulders
        return x * (0.93 - 0.10 * y / hh), y

    parts.append(pad("Wheel", hw * 2, hh * 2, 0.036, 0.011, "PadDark", f @ T((0, -0.018, 0.014)), lambda u, w: 0.004 * (1 - u * u) - 0.0016 * bump(w, 0.55, 0.02, 0.05) - 0.0016 * bump(w, -0.55, 0.02, 0.05), 3, 3, (-0.6, 0.6), (-0.62, -0.55, -0.48, 0.48, 0.55, 0.62), shape))
    g = f @ T((0, -0.016, 0.0362))  # pressed horn mark
    parts.append(hoop("Wheel", g.translation, g.col[0].xyz, g.col[1].xyz, 0.0115, 0.0008, "PadWorn", 16, 3))
    parts.append(box("Wheel", (0.0016, 0.012, 0.0006), g @ T((-0.004, 0, 0.0004)), "PadWorn", 0))
    parts.append(flat("Wheel", [(-0.003, -0.002), (0.005, -0.006), (0.005, 0.006), (-0.003, 0.002)], "PadWorn", g @ T((0, 0, 0.0007))))
    moving(join("SteeringWheel", parts), hub, "z", -f.col[2].xyz, use="horn")
    ls = []
    for z, w, h in ((-0.018, 0.034, 0.032), (-0.024, 0.044, 0.042), (-0.050, 0.050, 0.050), (-0.130, 0.056, 0.058), (-0.245, 0.058, 0.060)):
        ls.append([Vector((math.copysign(abs(math.cos(a)) ** 0.45, math.cos(a)) * w, math.copysign(abs(math.sin(a)) ** 0.45, math.sin(a)) * h - 0.014, z)) for a in (2 * math.pi * k / 20 for k in range(20))])
    col = [loft("Column", ls, "PlasticGrey", frame=f, angle=40)]
    for s in (-1, 1):
        col.append(cord("Column", [f @ Vector((s * w, -0.014, z)) for z, w in ((-0.052, 0.0502), (-0.130, 0.0562), (-0.243, 0.0582))], 0.0013, "Void", 4, 4))
    join("Column", col)
    for s, nm, lab in ((-1, "StalkLights", "TURN - BEAM"), (1, "StalkWipers", "WIPE - WASH")):
        a = cord(nm, [(s * 0.040, 0.000, -0.052), (s * 0.095, 0.004, -0.050), (s * 0.140, 0.010, -0.047)], [0.0055, 0.0052, 0.0060], "PlasticBlack", 5, 7, frame=f)
        b = box(nm, (0.036, 0.0165, 0.0090), f @ T((s * 0.156, 0.0125, -0.0455)) @ R(s * 9, "Z"), "PlasticBlack", 0.003, 2)
        c = grid_text(nm, lab, 0.0040, f @ T((s * 0.156, 0.0125, -0.0408)) @ R(s * 9, "Z"), "DialWhite")
        moving(join(nm, [a, b, c]), f @ Vector((s * 0.040, 0.0, -0.052)), "z", -f.col[2].xyz, use="indicator" if s < 0 else "wipers")
    g = f @ T((0.055, -0.026, -0.095)) @ R(90, "Y")
    key = [spin("Ignition", [(0.0165, 0), (0.0160, 0.009), (0.0115, 0.009), (0.0112, 0.012), (0, 0.012)], g, "PlasticBlack", 16), box("Ignition", (0.0022, 0.0085, 0.028), g @ T((0, 0, 0.025)), "Steel", 0)]
    key.append(spin("Ignition", [(0, 0.0012), (0.0125, 0.0012), (0.0125, -0.0012), (0, -0.0012)], g @ T((0, 0, 0.048)) @ R(90, "Y"), "Steel", 14, 40))
    key.append(hoop("Ignition", g @ Vector((0, -0.014, 0.054)), g.col[1].xyz, g.col[2].xyz, 0.0100, 0.0009, "Steel", 12, 3))
    # split fob: a house key and a bottle opener
    key.append(box("Ignition", (0.0016, 0.044, 0.008), g @ T((0.0022, -0.044, 0.055)) @ R(6, "X"), "Steel", 0))
    key.append(block("Ignition", (0.0040, 0.030, 0.018), g @ T((-0.0030, -0.040, 0.057)) @ R(-9, "X"), "FleckPink", 0.002))
    ob = moving(join("Ignition", key), g.translation, "z", -g.col[2].xyz, use="key")
    ob = bpy.data.objects["Ignition"]
    ob["sweep"] = 75.0


# ---------------------------------------------------------------- console, levers, pedals
def console():
    prof = [(0.60, 0.17), (0.60, 0.330), (0.540, 0.330), (0.500, 0.300), (0.350, 0.288), (0.060, 0.276), (0.030, 0.262), (-0.020, 0.262), (-0.045, 0.250), (-0.050, 0.17)]
    cuts = [box("c", (0.110, 0.085, 0.05), T((0, 0.455, 0.312)), "Void", 0.008, 1), disc("c", 0.036, 0.05, T((0.0, 0.106, 0.272)), "Void", 18, 0)]
    prism("Console", prof, -0.078, 0.078, "PlasticGrey", 0.006, 1, cuts=cuts)
    # long bent gear lever out of a creased rubber boot
    gy, gz = 0.240, 0.284
    ls = []
    lean = Vector((0, -0.10, 1)).normalized()
    for i in range(9):
        t = i / 8
        w = 0.048 * (1 - t) ** 1.25 + 0.0085
        k = 1.10 if i % 2 else 1.0
        c = Vector((0, gy, gz + 0.001)) + lean * (0.075 * t)
        ls.append([c + Vector((math.cos(a) * w * k, math.sin(a) * w * 1.15 * k, 0)) for a in (2 * math.pi * j / 16 for j in range(16))])
    loft("Gaiter", ls, "Rubber", angle=30, caps=False)
    b = Vector((0, gy, gz))
    path = [b + lean * 0.06, b + lean * 0.13 + Vector((0, -0.004, 0)), b + lean * 0.22 + Vector((0, -0.026, 0)), b + lean * 0.272 + Vector((0, -0.040, 0))]
    p = [cord("GearLever", path, 0.0060, "PlasticBlack", 9, 8)]
    d = (path[-1] - path[-2]).normalized()
    e = path[-1]
    p.append(cord("GearLever", [e + d * s for s in (-0.004, 0.004, 0.016, 0.034, 0.048, 0.056, 0.059)], [0.010, 0.0135, 0.0165, 0.0205, 0.0205, 0.0150, 0.003], "PadWorn", 9, 12, flat=1.0))
    up = T(e + d * 0.0587) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    w = 0.0009
    p += [tick("GearLever", a_, c_, up @ T((x, y, 0.0003)), "DialWhite") for a_, c_, x, y in ((w, 0.0105, -0.0058, 0), (w, 0.0105, 0, 0), (w, 0.0055, 0.0058, 0.0026), (0.0124, w, 0, 0))]
    moving(join("GearLever", p), (0, gy, gz - 0.02), "x", (-1, 0, 0), use="gear")
    # handbrake between the seats, on the carpet
    X = 0.0
    q = [box("Handbrake", (0.012, 0.150, 0.026), T((X, -0.215, 0.285)) @ R(10, "X"), "Steel", 0.003, 1)]
    q.append(cord("Handbrake", [(X, -0.165, 0.296), (X, -0.160, 0.297), (X, -0.060, 0.317), (X, -0.030, 0.324), (X, -0.026, 0.3245)], [0.0105, 0.0135, 0.0145, 0.0140, 0.0105], "PlasticBlack", 8, 10, flat=1.15))
    q.append(spin("Handbrake", [(0.0052, 0), (0.0052, 0.010), (0.004, 0.012), (0, 0.012)], T((X, -0.027, 0.3245)) @ R(-78, "X"), "LampRed", 12))
    moving(join("Handbrake", q), (X, -0.285, 0.272), "x", use="handbrake")
    pad("HandbrakeBoot", 0.070, 0.180, 0.020, 0.008, "Rubber", T((X, -0.235, 0.254)), None, 0, 0)
    # paper cup in the moulded holder, receipt and gum wrapper in the tray
    cup = T((0, 0.106, 0.250))
    join("Cup", [spin("Cup", [(0, 0), (0.0255, 0), (0.0330, 0.088), (0.0350, 0.089), (0.0350, 0.093), (0.0330, 0.100), (0.027, 0.1015), (0, 0.1005)], cup, "Paper", 18), spin("Cup", [(0.0290, 0.034), (0.0321, 0.070)], cup @ Matrix.Scale(1.010, 4), "PlateGreen", 18)])
    g = T((0.012, 0.452, 0.2895)) @ R(-18, "Z")
    join("Receipt", [flat("r", [(-0.018, -0.030, 0), (0.018, -0.030, 0.001), (0.018, 0.030, 0.009), (-0.018, 0.030, 0.006)], "Paper", g)] + [flat("r", [(-0.013, y - 0.001, h + 0.0009), (0.005 + 0.006 * (i % 2), y - 0.001, h + 0.0009), (0.005 + 0.006 * (i % 2), y + 0.001, h + 0.0010), (-0.013, y + 0.001, h + 0.0010)], "Void", g) for i, (y, h) in enumerate(((-0.018, 0.0013), (-0.010, 0.0024), (-0.002, 0.0035)))])


def pedals():
    names = ("PedalClutch", "PedalBrake", "PedalGas")
    for i, x in enumerate((-0.445, -0.350, -0.255)):
        w, h = ((0.052, 0.046), (0.056, 0.046), (0.040, 0.110))[i]
        f = face_frame((x, 0.700 + (0.012 if i == 2 else 0), 0.315 if i < 2 else 0.285), 26)
        q = [block("Pedal", (w, h, 0.010), f, "Rubber" if i != 2 else "PlasticBlack", 0.003)]
        q += [box("Pedal", (0.0035, h * 0.78, 0.0028), f @ T((w * (k / 5 - 0.5) * 0.8 + w * 0.08, 0, 0.0055)), "Rubber", 0) for k in range(5)]
        if i < 2:  # worn to the steel where the shoe lands
            s = -1 if i == 0 else 1
            q.append(flat("Pedal", [(s * w * 0.12, -h * 0.47, 0.0071), (s * w * 0.46, -h * 0.42, 0.0071), (s * w * 0.46, h * 0.02, 0.0071), (s * w * 0.30, h * 0.12, 0.0071), (s * w * 0.16, -h * 0.16, 0.0071)][:: s], "Steel", f))
        q.append(cord("Pedal", [f @ Vector((0, 0, -0.005)), f @ Vector((0, 0.07, -0.035)), f @ Vector((0, 0.20, -0.045))], 0.0065, "RustDark", 5, 6))
        moving(join(names[i], q), f @ Vector((0, 0.20, -0.045)), "x")


# ---------------------------------------------------------------- cloth
def flecks(name, ob, frame, w, d, count, rnd, test=lambda u, v: True, lift=0.0014, size=1.0):
    """The pattern of the seat cloth: small dashes, ticks and triangles in three colours, laid on the cushion's own surface."""
    bvh = BVHTree.FromPolygons([v.co for v in ob.data.vertices], [p.vertices for p in ob.data.polygons])
    mw = ob.matrix_world.inverted()
    out = {m: ([], []) for m in ("FleckTeal", "FleckPink", "FleckYellow")}
    n = frame.col[2].xyz.normalized()
    placed, tries = [], 0
    while len(placed) < count and tries < count * 30:
        tries += 1
        u, v = rnd.uniform(-1, 1), rnd.uniform(-1, 1)
        x, y = u * w / 2, v * d / 2
        if not test(u, v) or any((x - a) ** 2 + (y - b) ** 2 < (0.0165 * size) ** 2 for a, b in placed):
            continue
        a = rnd.choice((0.6, 0.75, -0.7, 2.2, 1.45))
        L, W = rnd.uniform(0.0065, 0.0105) * size, rnd.uniform(0.0016, 0.0024) * size
        kind = rnd.random()
        q = [(-L, -W), (L, -W), (L, W), (-L, W)] if kind < 0.72 else [(-0.0055 * size, -0.004 * size), (0.0055 * size, -0.004 * size), (0.0, 0.0055 * size)]
        pts = []
        for px, py in q:
            c = frame @ Vector((x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a), 0.5))
            hit = bvh.ray_cast(mw @ c, (mw.to_3x3() @ -n).normalized())
            if hit[0] is None or hit[1].dot(mw.to_3x3() @ n) < 0.45:
                break
            pts.append(ob.matrix_world @ hit[0] + n * lift)
        if len(pts) != len(q):
            continue
        placed.append((x, y))
        vv, ff = out["FleckTeal" if kind > 0.45 and kind < 0.86 else "FleckPink" if kind < 0.28 or kind > 0.95 else "FleckYellow"]
        b = len(vv)
        vv += pts
        ff.append(tuple(range(b, b + len(pts))))
    return join(name, [obj(name, v, f, m, solid=-1) for m, (v, f) in out.items() if f])


def lines(ks, w):
    return [s * k + o for k in ks for s in ((-1, 1) if k else (1,)) for o in (-w, 0, w)]


def tone(ob, frame, half, edge):
    """Plain side cloth outside the seams."""
    i, inv = slot(ob, "ClothSide"), frame.inverted()
    for q in ob.data.polygons:
        p = inv @ q.center
        if abs(p.x / half) > edge or p.z < 0.010:
            q.material_index = i
    return ob


def seat(x, rnd):
    """Tall one-piece bucket: the headrest is part of the back. The whole back tips forward to let people in behind."""
    driver, side = x < 0, "L" if x < 0 else "R"
    E = 0.60

    def base(u, v):
        s = smooth01(0.58, 0.82, abs(u))
        return 0.024 * s + 0.010 * (1 - u * u) + 0.016 * smooth01(0.2, 1.0, v) - 0.008 * bump(abs(u), E, 0.012, 0.03) - (0.010 * bump(u, 0.1, 0.4, 0.5) * bump(v, -0.3, 0.3, 0.5) if driver else 0) - 0.006 * bump(v, 0.60, 0.008, 0.03) * (1 - s)

    W, H = 0.480, 0.800

    def back(u, v):
        s = smooth01(0.56, 0.82, abs(u)) * (1 - smooth01(0.05, 0.40, v))
        head = smooth01(0.42, 0.60, v)
        return 0.034 * s + 0.014 * math.exp(-((v + 0.55) ** 2) * 9) * (1 - u * u) - 0.007 * bump(abs(u), E, 0.012, 0.03) * (1 - head) - 0.010 * bump(v, 0.43, 0.012, 0.05) + 0.012 * head

    def warp(px, py):  # shoulders narrow into the headrest
        v = py / (H / 2)
        return px * (1 - 0.46 * smooth01(0.18, 0.56, v) - 0.05 * smooth01(0.75, 1, v)), py

    f = T((x, -0.255, 0.375)) @ R(8, "X")
    s = tone(pad("Seat", 0.490, 0.500, 0.145, 0.045, "Cloth", f, base, 4, 4, lines((E,), 0.04) + [-0.8, 0.8], (0.55, 0.60, 0.65), None), f, 0.245, E)
    ts = math.radians(20)
    g = T((x, -0.605, 0.790)) @ Matrix(((-1, 0, 0), (0, -math.sin(ts), math.cos(ts)), (0, math.cos(ts), math.sin(ts)))).to_4x4()
    b = tone(pad("Back", W, H, 0.110, 0.042, "Cloth", g, back, 4, 5, lines((E - 0.02,), 0.04) + [-0.8, 0.8], (0.10, 0.22, 0.30, 0.38, 0.43, 0.48, 0.56, 0.64), warp), g, W / 2, E - 0.02)
    inv, i = g.inverted(), slot(b, "ClothSide")
    for q in b.data.polygons:
        p = inv @ q.center
        if p.y > 0.43 * H / 2 or abs(p.x) > (E - 0.02) * W / 2 * (1 - 0.46 * smooth01(0.18, 0.56, p.y / (H / 2))):
            q.material_index = i
    fl = [flecks("Seat", s, f, 0.490, 0.500, 175, rnd, lambda u, v: abs(u) < 0.55 and v > -0.95)]
    fb = [flecks("Back", b, g, W, H, 200, rnd, lambda u, v: v < 0.38 and v > -0.92 and abs(u) < 0.53 * (1 - 0.30 * smooth01(0.18, 0.45, v)))]
    for sg in (-1, 1):  # piping
        fl.append(cord("Seat", [f @ Vector((sg * E * 0.245, v * 0.25, 0.0725 + base(E, v) + 0.0030)) for v in (-0.86, -0.5, 0, 0.5, 0.86)], 0.0028, "FleckTeal", 7, 4))
        fb.append(cord("Back", [g @ Vector((*warp(sg * (E - 0.02) * W / 2, v * H / 2), 0.055 + back(E - 0.02, v) + 0.0030)) for v in (-0.88, -0.6, -0.3, 0, 0.18, 0.28, 0.36)], 0.0028, "FleckTeal", 9, 4))
    if driver:  # split side bolster, foam showing, taped once already
        def on(px, py, dz):
            t = BVHTree.FromPolygons([v.co for v in s.data.vertices], [p.vertices for p in s.data.polygons])
            h = t.ray_cast(f @ Vector((px, py, 0.5)), -f.col[2].xyz)
            return h[0] + h[1] * dz

        # the bolster everyone slides over, rubbed pale
        wide = ((-0.150, 0.006), (-0.115, 0.016), (-0.070, 0.024), (-0.020, 0.027), (0.030, 0.026), (0.075, 0.020), (0.110, 0.012), (0.140, 0.005))
        fl.append(sheet("Seat", [[on(-0.194 + k * w_, py, 0.0009) for k in (-0.9, -0.45, 0, 0.5, 1)] for py, w_ in wide], "ClothWorn", f.col[2].xyz, 80))
        rip = [(-0.196, -0.060), (-0.184, -0.050), (-0.180, -0.020), (-0.184, 0.012), (-0.194, 0.034), (-0.203, 0.018), (-0.206, -0.018), (-0.205, -0.045)]
        fl.append(obj("Seat", [on(*p, 0.0016) for p in rip], [tuple(range(8))], "Foam", solid=-1))
        fl += [cord("Seat", [on(px, py, 0.0022), on(px + 0.012, py + 0.004, 0.0034)], 0.0007, "Stitch", 2, 3) for px, py in ((-0.2, -0.03), (-0.197, 0.0), (-0.195, 0.02))]
        rows = [[on(px, py, 0.0022) for py in (0.040, 0.064, 0.088)] for px in (-0.236, -0.218, -0.200, -0.182, -0.164)]
        fl.append(sheet("Seat", rows, "Steel", f.col[2].xyz, 80))
    join("Seat_" + side, [s] + fl)
    # back of the seat: moulded shell, elastic net pocket, lever
    r = g @ T((0, -0.080, -0.055)) @ R(180, "Y")
    fb.append(block("Back", (0.400, 0.420, 0.012), r @ T((0, -0.070, 0)), "PlasticGrey", 0.006))
    rows, cr = [], 0.042  # cloth across the back, filled out a little above the shell
    for v in (-1, -0.895, 0.10, 0.22, 0.30, 0.38, 0.48, 0.56, 0.64, 0.895, 0.9352, 0.9692, 0.992, 1):
        y, into = v * H / 2, max(0, abs(v) * H / 2 - (H / 2 - cr))
        hw = W / 2 - cr + math.sqrt(max(0, cr * cr - into * into))
        puff = 0.014 * smooth01(0.20, 0.45, v) * (1 - smooth01(0.85, 1.0, v))
        rows.append([g @ Vector((*warp(k * hw, y), -0.0545 - puff * (1 - k * k))) for k in (-1, -0.6, 0, 0.6, 1)])
    fb.append(sheet("Back", rows, "ClothSide", -g.col[2].xyz, 60))
    fb.append(cord("Back", [r @ Vector((x_, 0.030 + 0.012 * (1 - (x_ / 0.17) ** 2) * -1, 0.010)) for x_ in (-0.17, -0.08, 0, 0.08, 0.17)], 0.0035, "Rubber", 7, 5))
    net = [cord("Back", [r @ Vector((x0, 0.022, 0.0085)), r @ Vector((x1, -0.180, 0.0085))], 0.0009, "Rubber", 2, 3) for x0, x1 in [(-0.17 + i * 0.0485, -0.17 + (i + 1) * 0.0485 if j else -0.17 + (i - 1) * 0.0485) for i in range(8) for j in (0, 1)] if abs(x1) < 0.18]
    fb += net
    o = 1 if not driver else -1
    fb.append(block("Back", (0.012, 0.030, 0.050), g @ T((-o * 0.232, 0.02, -0.030)), "PlasticBlack", 0.003))
    k = join("SeatBack_" + side, [b] + fb)
    mv(k, (x, -0.500, 0.385), (-1, 0, 0), open_deg=48)
    p = []
    for sg in (-1, 1):
        p.append(box("SeatRail", (0.030, 0.560, 0.020), T((x + sg * 0.170, -0.240, 0.190)), "Steel", 0))
        p.append(box("SeatRail", (0.040, 0.420, 0.018), T((x + sg * 0.170, -0.250, 0.209)), "PlasticBlack", 0))
        p += [bolt("SeatRail", T((x + sg * 0.170, y, 0.200)), 0.008, 0.007) for y in (0.020, -0.500)]
        p.append(block("SeatRail", (0.014, 0.070, 0.130), T((x + sg * 0.226, -0.490, 0.375)) @ R(-14, "X"), "PlasticGrey", 0.005))
        p.append(block("SeatRail", (0.012, 0.400, 0.070), T((x + sg * 0.226, -0.270, 0.268)), "PlasticGrey", 0.005))
    p.append(cord("SeatRail", [(x - 0.15, -0.120, 0.240), (x - 0.145, 0.020, 0.228), (x - 0.13, 0.035, 0.226), (x + 0.13, 0.035, 0.226), (x + 0.145, 0.020, 0.228), (x + 0.15, -0.120, 0.240)], 0.0055, "Steel", 9, 6))
    p.append(box("SeatRail", (0.400, 0.420, 0.070), T((x, -0.255, 0.268)), "Void", 0))
    p.append(cord("SeatRail", [(x + o * 0.238, -0.470, 0.330), (x + o * 0.248, -0.440, 0.335), (x + o * 0.248, -0.370, 0.343)], [0.007, 0.0085, 0.006], "PlasticBlack", 6, 7))
    join("SeatRail_" + side, p)
    q = x - o * 0.262
    j = [cord("Buckle", [(q, -0.420, 0.230), (q, -0.405, 0.320), (q, -0.385, 0.375)], 0.0065, "Steel", 5, 6, flat=0.6)]
    m = T((q, -0.375, 0.400)) @ R(-18, "X")
    j += [block("Buckle", (0.022, 0.040, 0.060), m, "PlasticBlack", 0.004), block("Buckle", (0.016, 0.022, 0.004), m @ T((0, 0, 0.030)), "LampRed", 0.001), grid_text("Buckle", "PRESS", 0.0050, m @ T((0, 0, 0.0324)), "DialWhite")]
    join("Buckle", j)


def rear_bench(rnd):
    def shape(u, v):
        d = min(abs(abs(u) - k) for k in (0.0, 0.62))
        return 0.016 * (1 - v * v) - 0.008 * bump(d, 0, 0.006, 0.016) - 0.010 * bump(abs(u), 0.31, 0.12, 0.14)

    us = lines((0.0, 0.62), 0.018) + [-0.31, 0.31, -0.47, 0.47, -0.8, 0.8]
    a = T((0, -0.990, 0.385)) @ R(9, "X")
    s = tone(pad("RearSeat", 1.055, 0.470, 0.150, 0.045, "Cloth", a, shape, 0, 3, us), a, 0.5275, 0.62)
    lp = [flecks("RearSeat", s, a, 1.055, 0.470, 175, rnd, lambda u, v: 0.03 < abs(u) < 0.60 and v > -0.8)]
    lp += [cord("RearSeat", [a @ Vector((u * 0.5275, v * 0.235, 0.075 + shape(0.62, v) + 0.003)) for v in (-0.8, -0.3, 0.3, 0.85)], 0.0028, "FleckTeal", 6, 4) for u in (-0.62, 0.62)]
    for sg in (-1, 1):  # lap belts lying on the cushion, buckles crossed in the middle
        lp.append(sheet("RearSeat", [[a @ Vector((sg * x_ + w_ * 0.3, y + w_, 0.075 + shape(sg * x_ / 0.5275, y / 0.235) + 0.004)) for w_ in (-0.022, 0.022)] for x_, y in ((0.10, -0.19), (0.16, -0.11), (0.25, -0.10), (0.33, -0.13))], "Rubber", (0, 0, 1), both=True))
        lp.append(block("RearSeat", (0.055, 0.030, 0.012), a @ T((sg * 0.105, -0.165, 0.092)) @ R(sg * -40, "Z"), "PlasticBlack", 0.003))
    join("RearSeat", [s] + lp)
    t = math.radians(20)
    g = T((0, -1.255, 0.665)) @ Matrix(((-1, 0, 0), (0, -math.sin(t), math.cos(t)), (0, math.cos(t), math.sin(t)))).to_4x4()
    b = tone(pad("RearBack", 1.045, 0.520, 0.105, 0.040, "Cloth", g, shape, 0, 3, us), g, 0.5225, 0.62)
    q = [flecks("RearBack", b, g, 1.045, 0.520, 200, rnd, lambda u, v: 0.03 < abs(u) < 0.60 and v > -0.8)]
    q += [cord("RearBack", [g @ Vector((u * 0.5225, v * 0.26, 0.0525 + shape(0.62, v) + 0.003)) for v in (-0.8, -0.3, 0.3, 0.85)], 0.0028, "FleckTeal", 6, 4) for u in (-0.62, 0.62)]
    r = g @ T((0, 0, -0.0525)) @ R(180, "Y")
    q.append(block("RearBack", (1.030, 0.505, 0.010), r, "Carpet", 0.004))
    for sg in (-1, 1):  # pull loops that let it fold
        q.append(block("RearBack", (0.016, 0.030, 0.014), g @ T((sg * 0.470, 0.262, -0.020)), "LampRed", 0.003))
    mv(join("RearBack", [b] + q), (0, -1.165, 0.470), (-1, 0, 0), open_deg=62)


# ---------------------------------------------------------------- doors
def door_card(rnd):
    """Flat card with a cloth panel, moulded pull, wind-up window, speaker, bin. Built on the right, mirrored to the left."""
    B = 0.714
    z_ = lambda y: 0.0  # noqa: E731,F841
    prof = [(0.004, 0.938), (0.024, 0.936), (0.036, 0.926), (0.040, 0.906), (0.037, 0.884), (0.026, 0.872), (0.020, 0.868), (0.0195, 0.866), (0.0195, 0.664), (0.020, 0.662), (0.029, 0.654), (0.030, 0.628), (0.022, 0.615), (0.0185, 0.45), (0.0185, 0.300), (0.010, 0.278)]
    ys = [0.752, 0.744, 0.60, 0.43, 0.20, 0.0, -0.20, -0.40, -0.464, -0.472]
    ls = [[Vector((B - d * (0.4 if i in (0, len(ys) - 1) else 1), y, z)) for d, z in prof] + [Vector((B + 0.022, y, 0.278)), Vector((B + 0.016, y, 0.938))] for i, y in enumerate(ys)]
    c = loft("Card", ls, "PadDark", angle=40)
    paint_faces(c, "Cloth", lambda p: 0.664 < p.z < 0.866 and p.x < B - 0.010 and -0.47 < p.y < 0.745)
    paint_faces(c, "ClothSide", lambda p: p.z < 0.616 and p.x < B - 0.005)
    f = T((B - 0.0195, 0.12, 0.765)) @ R(-90, "Z") @ R(90, "X")  # x along the car, y up, z into the cabin
    p = [c, flecks("Card", c, f, 1.12, 0.20, 180, rnd, lambda u, v: abs(v) < 0.88 and abs(u + 0.02) < 0.96)]
    # moulded armrest with a finger well, and its two cross-head screws
    m = T((B - 0.050, -0.090, 0.640))
    p.append(box("Card", (0.062, 0.300, 0.048), m, "PlasticGrey", 0.012, 2, cuts=[box("c", (0.030, 0.150, 0.060), m @ T((0.004, 0.030, 0.020)), "Void", 0.008, 1)]))
    p += [spin("Card", [(0.0045, 0), (0.0040, 0.0015), (0, 0.0015)], T((B - 0.081, y, 0.636)) @ R(-90, "Y"), "Steel", 8) for y in (-0.215, 0.045)]
    # bin along the bottom
    m = T((B - 0.040, 0.02, 0.365))
    p.append(box("Card", (0.048, 0.640, 0.130), m, "PlasticGrey", 0.010, 1, cuts=[box("c", (0.034, 0.616, 0.16), m @ T((0.004, 0, 0.040)), "PadDark", 0.006, 1)]))
    # square speaker grille
    m = T((B - 0.0185, 0.560, 0.470)) @ R(-90, "Z") @ R(90, "X")
    p.append(block("Card", (0.150, 0.150, 0.012), m @ T((0, 0, 0.004)), "PlasticBlack", 0.004))
    p += [box("Card", (0.124, 0.0050, 0.0008), m @ T((0, -0.054 + 0.0120 * i, 0.0102)), "Void", 0) for i in range(10)]
    # tweeter blank and mirror lever in the front corner
    p.append(sheet("Card", [[Vector((B - 0.010, 0.735, 0.932)), Vector((B - 0.018, 0.560, 0.932))], [Vector((B - 0.026, 0.700, 0.962)), Vector((B - 0.030, 0.560, 0.965))], [Vector((B - 0.050, 0.590, 1.030)), Vector((B - 0.052, 0.560, 1.032))]], "PlasticBlack", (-1, 0, 0), 40, both=True))
    p.append(spin("Card", [(0.012, 0), (0.010, 0.006), (0.0045, 0.008), (0.0045, 0.022), (0.007, 0.024), (0.006, 0.032), (0, 0.033)], T((B - 0.026, 0.600, 0.975)) @ R(-80, "Y"), "PlasticBlack", 12))
    cd = join("Door_FR.Card", p)
    lk = cord("Door_FR.LockPull", [(B - 0.012, -0.400, 0.930), (B - 0.012, -0.400, 0.952), (B - 0.012, -0.400, 0.966)], [0.0040, 0.0040, 0.0060], "PlasticBlack", 3, 6)
    f = T((B - 0.0195, 0.330, 0.800)) @ R(-90, "Z") @ R(90, "X")
    h = [box("h", (0.106, 0.046, 0.012), f, "PlasticBlack", 0.003, 1, cuts=[box("c", (0.088, 0.032, 0.03), f @ T((0, 0, 0.010)), "Void", 0)]), block("h", (0.068, 0.018, 0.007), f @ T((0.004, 0, 0.005)), "PlasticGrey", 0.003)]
    hd = join("Door_FR.Inner", h)
    x = float(on_side([HINGE])[0][0]) - 0.012
    for ob in (cd, lk, hd):
        nm = ob.name.split(".")[1]
        for o, s in ((ob, 1), (mirrored(ob, "Door_FL." + nm), -1)):
            mv(o, (s * x, *HINGE), (0, 0, s), use=f"door{2 if s > 0 else 1}" if nm == "Inner" else None, open_deg=66)
    # window winder: driver's knob has lost its cap
    for s in (1, -1):
        q = T((s * (B - 0.022), 0.300, 0.572)) @ R(-90 * s, "Y")
        a = math.radians(205 if s > 0 else 160)
        d = Vector((math.cos(a), math.sin(a), 0)) if s > 0 else Vector((math.cos(a), math.sin(a), 0))
        w = [spin("w", [(0.026, 0), (0.025, 0.007), (0.015, 0.012), (0.012, 0.024), (0, 0.025)], q, "PlasticBlack", 16)]
        w.append(cord("w", [q @ (d * 0.004 + Vector((0, 0, 0.022))), q @ (d * 0.060 + Vector((0, 0, 0.030))), q @ (d * 0.104 + Vector((0, 0, 0.030)))], [0.0085, 0.0065, 0.0075], "PlasticBlack", 5, 8, flat=0.7))
        w.append(spin("w", [(0.0085, 0.030), (0.0120, 0.036), (0.0130, 0.052), (0.0105, 0.058), (0, 0.059)] if s > 0 else [(0.0085, 0.030), (0.0120, 0.036), (0.0130, 0.052), (0.0100, 0.055), (0.0040, 0.053), (0, 0.053)], q @ T(d * 0.104), "PlasticBlack" if s > 0 else "PadWorn", 12))
        o = join("WindowCrank_F" + ("R" if s > 0 else "L"), w)
        mv(o, q.translation, q.col[2].xyz, "Door_F" + ("R" if s > 0 else "L"), use=f"window{2 if s > 0 else 1}")


# ---------------------------------------------------------------- shell
def roof_in(x, y):
    """Height of the headliner."""
    return float(on_top([(x, min(y, 0.30))])[0][2]) - 0.030


def shell(s):
    # One moulding from the screen pillar over the door to the tail, following the skin 34 mm in
    win = windows()
    gs = s["gate_side"][s["gate_side"][:, 2] > 0.915]
    db = s["door_back"][s["door_back"][:, 2] > 0.925]
    belt = np.vstack([db[-1:], on_side([(y, 0.912) for y in np.linspace(-0.58, -1.62, 9)]), gs[:1]])
    o = loop(s["ws_side"], s["ditch"], gs, belt, db, s["top"], s["pillar"], s["foot"])
    q = panel("PillarTrims", SIDE, o, "PillarTrim", holes=[on_side(win["QO"])], grid=(0.11, 0.09), deep=-0.026, lift=-0.032, gap=-0.004, hem=0.004, rim=True)
    turn_over(q)
    mirrored(q, "PillarTrims")
    def head(k, back, down):  # a line just inside the top of the windscreen
        return [Vector((x, screen_point(x / 0.52, k)[1] - back, float(snap(np.array([screen_point(x / 0.52, k)]), house)[0][2]) - down)) for x in np.linspace(-0.505, 0.505, 9)]

    rows = [head(0.940, 0.004, 0.012), head(0.966, 0.010, 0.026)] + [[Vector((x, y, roof_in(x, y) - 0.012 * smooth01(0.24, 0.36, y))) for x in np.linspace(-0.525, 0.525, 9)] for y in (0.36, 0.25, 0.05, -0.25, -0.55, -0.85, -1.10, -1.30, -1.385)]
    sheet("Headliner", rows, "Headliner", (0, 0, -1), 80)
    # a stain and a sag line where the glue has let go
    vv = [(0.16 + 0.055 * math.cos(a) * (1 + 0.2 * math.sin(3 * a)), -0.40 + 0.040 * math.sin(a), 0) for a in (2 * math.pi * k / 14 for k in range(14))]
    obj("HeadlinerStain", [(x, y, roof_in(x, y) - 0.0014) for x, y, _ in vv], [tuple(range(13, -1, -1))], "PillarTrim", solid=-1)
    for sg in (-1, 1):
        # sun visors: driver's has a rubber band and a gas receipt
        f = T((sg * 0.275, 0.262, roof_in(sg * 0.275, 0.262) - 0.020)) @ R(-13, "X")
        vis = [pad("Visor", 0.360, 0.140, 0.015, 0.007, "Headliner", f, None, 0, 0, bottom=True)]
        vis.append(cord("Visor", [f @ Vector((-sg * 0.15, 0.066, 0)), f @ Vector((sg * 0.19, 0.066, 0)), f @ Vector((sg * 0.212, 0.070, 0.014))], 0.0040, "PlasticBlack", 6, 6))
        vis.append(spin("Visor", [(0.014, 0.004), (0.013, 0.012), (0, 0.013)], f @ T((sg * 0.212, 0.070, 0.008)) @ R(180, "X"), "PlasticBlack", 10))
        if sg < 0:
            vis += [box("Visor", (0.0016, 0.143, 0.017), f @ T((0.06, 0, 0)), "LampRed", 0), box("Visor", (0.058, 0.090, 0.0008), f @ T((0.045, -0.006, -0.0084)) @ R(4, "Z"), "Paper", 0)]
            vis += [tick("Visor", 0.040 - 0.010 * (i % 3), 0.0020, f @ T((0.045, 0.020 - i * 0.010, -0.0091)) @ R(180, "Y"), "Void") for i in range(6)]
        mv(join("Visor_L" if sg < 0 else "Visor_R", vis), f @ Vector((0, 0.066, 0)), (1, 0, 0), use="visor1" if sg < 0 else "visor2", open_deg=95)
        if sg > 0:
            z = [roof_in(0.49, y) for y in (0.05, -0.08)]
            cord("GrabHandle", [(0.500, 0.06, z[0] - 0.004), (0.480, 0.035, z[0] - 0.030), (0.478, -0.02, z[0] - 0.036), (0.480, -0.085, z[1] - 0.030), (0.500, -0.11, z[1] - 0.004)], 0.0080, "PillarTrim", 13, 7)
        block("CoatHook", (0.028, 0.012, 0.024), T((sg * 0.545, -0.62, roof_in(sg * 0.525, -0.62) - 0.030)), "PillarTrim", 0.004)
    # courtesy lamp above the mirror
    f = T((0, 0.215, roof_in(0, 0.215) - 0.007)) @ R(180, "X")
    usable(join("LampDome", [block("LampDome", (0.096, 0.052, 0.014), f, "PillarTrim", 0.003), block("LampDome", (0.058, 0.040, 0.012), f @ T((-0.012, 0, 0.004)), "LampDome", 0.004), block("LampDome", (0.009, 0.014, 0.006), f @ T((0.032, 0, 0.008)), "PlasticBlack", 0.001)]), "dome")
    # mirror
    c = Vector((0, 0.285, 1.222))
    f = face_frame(tuple(c), -6, -17)  # turned towards the driver
    m = [pad("Mirror", 0.215, 0.058, 0.026, 0.010, "PlasticBlack", f, None, 0, 0, bottom=True), block("Mirror", (0.200, 0.046, 0.002), f @ T((0, 0, 0.0130)), "Mirror", 0.0008)]
    m.append(box("Mirror", (0.018, 0.012, 0.006), f @ T((0, -0.030, -0.002)), "PlasticBlack", 0.001, 1))
    moving(join("RearMirror", m), (0, 0.300, 1.226), "z", use="mirror")
    cord("MirrorStem", [(0, 0.300, 1.226), (0, 0.330, 1.252), (0, 0.352, 1.292), (0, 0.356, 1.312)], [0.008, 0.007, 0.009, 0.016], "PlasticBlack", 6, 7)


def floor():
    prism("Floor", [(0.90, 0.47), (0.86, 0.28), (0.68, 0.182), (-0.80, 0.172), (-0.80, 0.15), (0.92, 0.15), (0.92, 0.47)], -0.690, 0.690, "Carpet", 0)
    # tunnel under the levers
    ls = [[Vector((x * k, y, z)) for x, z in ((-0.150, 0.170), (-0.118, 0.205), (-0.085, 0.242), (-0.04, 0.250), (0.04, 0.250), (0.085, 0.242), (0.118, 0.205), (0.150, 0.170))] for y, k in ((0.82, 1.1), (0.4, 1), (-0.45, 1), (-0.79, 1.05))]
    sheet("Tunnel", ls, "Carpet", (0, 0, 1), 60)
    flat("Heel", [(DRIVER + 0.045 + 0.105 * math.cos(a), 0.585 + 0.05 * math.sin(a), 0.1845) for a in (2 * math.pi * k / 16 for k in range(16))], "CarpetWorn")
    rnd = random.Random(5)
    for s in (-1, 1):
        mx, my, wx, wy = s * 0.365, 0.355, 0.185, 0.245
        pad("FloorMat", wx * 2, wy * 2, 0.012, 0.005, "Rubber", T((mx, my, 0.186)) @ R(2.5 if s < 0 else -1, "Z"), lambda u, v: -0.004 * (max(abs(u), abs(v)) < 0.86), 0, 0, (-0.88, -0.85, 0.85, 0.88), (-0.88, -0.85, 0.85, 0.88))
        v, f = [], []
        for i in range(9):  # raised chevrons
            y = my - 0.17 + i * 0.042
            for sg in (-1, 1):
                b = len(v)
                v += [(mx + sg * 0.012, y, 0.1893), (mx + sg * 0.135, y + 0.040, 0.1893), (mx + sg * 0.135, y + 0.052, 0.1893), (mx + sg * 0.012, y + 0.012, 0.1893)]
                f.append((b, b + 1, b + 2, b + 3) if sg > 0 else (b + 3, b + 2, b + 1, b))
        obj("MatRibs", v, f, "PadDark", solid=-1)
    v, f, mt = [], [], []
    for i in range(46):  # grit, crumbs, a chip of road salt
        x, y = (rnd.uniform(-0.50, -0.20), rnd.uniform(0.16, 0.62)) if i < 24 else (rnd.uniform(0.18, 0.54), rnd.uniform(0.14, 0.62))
        r, b = rnd.uniform(0.0012, 0.0032), len(v)
        z = 0.1905 if my - wy < y < my + wy else 0.1855
        v += [(x - r, y, z), (x + r * 0.4, y - r, z), (x + r, y + r * 0.7, z), (x, y, z + r)]
        f += [(b, b + 1, b + 3), (b + 1, b + 2, b + 3), (b + 2, b, b + 3)]
    obj("Crumbs", v, f, "Foam", solid=-1)
    block("FootRest", (0.062, 0.160, 0.020), face_frame((-0.545, 0.715, 0.275), 40), "Rubber", 0.005)
    for s in (-1, 1):
        # bulkhead and kick panels
        sheet("KickPanel", [[Vector((s * x, y, z)) for x, y in ((0.722, 0.735), (0.716, 0.828), (0.540, 0.832), (0.535, 0.912), (0, 0.912))] for z in (0.15, 0.86)], "Carpet", (-s, -1, 0), 30, both=True)
        x0, x1 = (0.668, 0.742) if s > 0 else (-0.742, -0.668)
        prism("Sill", [(0.83, 0.176), (0.83, 0.268), (-0.52, 0.268), (-0.52, 0.176)], x0, x1, "PlasticGrey", 0.007, 1)
        obj("Tread", [(x0 + 0.014, 0.66, 0.2688), (x1 - 0.014, 0.66, 0.2688), (x1 - 0.014, -0.40, 0.2688), (x0 + 0.014, -0.40, 0.2688)], [(0, 3, 2, 1)], "Scuffed", solid=-1)


def quarter(s_):
    """What the back passengers sit beside: a moulded panel with an armrest and ashtray, stepping in over the wheel housing."""
    for s in (-1, 1):
        B = 0.690
        up = [[Vector((s * x, y, z)) for y in (-0.515, -0.70, -0.90, -1.15, -1.40, -1.585)] for x, z in ((0.700, 0.940), (0.672, 0.938), (0.662, 0.920), (0.664, 0.885), (B - 0.010, 0.870), (B - 0.008, 0.670))]
        for r in up:  # follow the car's waist in towards the tail
            for v in r:
                v.x -= s * 0.045 * smooth01(-1.05, -1.60, v.y)
        a = sheet("QuarterTrim", up, "PlasticGrey", (-s, 0, 0), 45)
        lo = sheet("QuarterTrim", [[Vector((s * x, y, z)) for y in (-0.515, -0.70, -0.865)] for x, z in ((B - 0.008, 0.670), (B - 0.012, 0.40), (B, 0.262))], "ClothSide", (-s, 0, 0), 45)
        gap = np.linspace(-0.862, -AXLE - 0.05, 6)  # the wedge between waist, seat side and wheel arch
        rim = 0.292 + np.sqrt((HR + 0.012) ** 2 - (gap + AXLE) ** 2)
        wedge = sheet("QuarterTrim", [[Vector((s * (B - 0.010), y, 0.674)) for y in gap], [Vector((s * (B - 0.012), y, min(z, 0.673))) for y, z in zip(gap, rim)]], "ClothSide", (-s, 0, 0))
        an = np.radians(np.linspace(6, 175, 12))
        arch = sheet("QuarterTrim", [[Vector((s * x, -AXLE + r * math.cos(t), 0.302 + r * math.sin(t))) for t in an] for x, r in ((0.700, HR + 0.012), (XI + 0.035, HR + 0.012), (XI - 0.006, HR - 0.012), (XI - 0.006, 0.06))], "Carpet", (0, 0, 1), 50)
        aim(arch, (s * 0.2, -0.7, 1.1))
        arm = block("QuarterTrim", (0.060, 0.330, 0.050), T((s * 0.652, -0.755, 0.640)), "PlasticGrey", 0.014)
        ash = [block("QuarterTrim", (0.030, 0.075, 0.012), T((s * 0.645, -0.62, 0.668)), "PlasticBlack", 0.003)]
        bl = [block("QuarterTrim", (0.012, 0.036, 0.036), T((s * 0.676, -0.80, 0.780)), "PlasticBlack", 0.003)]  # blank for a rear speaker nobody bought
        back = sheet("QuarterTrim", [[Vector((s * x, y, z)) for x, y in ((0.668, -1.24), (0.652, -1.45), (0.638, -1.590))] for z in (0.350, 0.680)], "PlasticGrey", (-s, 0, 0))
        join("QuarterTrim", [a, lo, wedge, arch, arm, back] + ash + bl)
        # shut pillar inside the door gap, and the belt
        sheet("PillarB", [[Vector((s * x, y, z)) for x, y in ((0.740 - 0.030 * (z > 0.9), -0.480), (0.694, -0.484), (0.676, -0.500), (0.670, -0.530), (0.676, -0.565))] for z in (0.262, 0.60, 0.940)], "PlasticGrey", (-s, 0.4, 0), 50)
        q = on_side([(-0.560, 1.225)])[0]
        x1 = q[0] - 0.040
        web = [[Vector((s * x, y + w, z)) for w in (-0.022, 0.022)] for x, y, z in ((x1 - 0.004, -0.545, 1.205), (0.640, -0.520, 0.96), (0.650, -0.520, 0.70), (0.652, -0.525, 0.300))]
        sheet("Belt", web, "Rubber", (-s, 0, 0), both=True)
        block("BeltAnchor", (0.020, 0.062, 0.050), T((s * (x1 - 0.002), -0.545, 1.222)) @ R(-s * 14, "Y"), "PillarTrim", 0.006)
        block("BeltTongue", (0.004, 0.050, 0.034), T((s * 0.645, -0.520, 0.80)), "Chrome", 0.0012)
        block("BeltAnchor", (0.030, 0.080, 0.100), T((s * 0.668, -0.525, 0.318)), "PlasticGrey", 0.006)


def trims(s):
    # glovebox under the shelf, a bin with a lid; label for the choke-less age
    f = face_frame((0.385, 0.5385, 0.640), -18)
    lid = [pad("Glovebox", 0.420, 0.104, 0.020, 0.006, "PlasticGrey", f, None, 0, 0), box("Glovebox", (0.066, 0.022, 0.005), f @ T((0, 0.030, 0.010)), "PlasticBlack", 0.002, 1), block("Glovebox", (0.048, 0.010, 0.004), f @ T((0, 0.029, 0.0125)), "PlasticGrey", 0.0015)]
    mv(join("Glovebox", lid), f @ Vector((0, -0.052, 0)), (-1, 0, 0), use="glovebox", open_deg=70)
    box("GloveTub", (0.400, 0.120, 0.090), T((0.385, 0.625, 0.632)), "Void", 0)
    usable(block("BonnetRelease", (0.046, 0.028, 0.016), face_frame((-0.560, 0.590, 0.560), -25), "PlasticBlack", 0.004), "bonnet")
    # screen base: pad between dash and glass, demister slots
    us = np.linspace(-1, 1, 15)
    fr = [Vector(snap(np.array([screen_point(u, foot_t(u) - 0.014)]), house)[0]) + Vector((0, -0.006, -0.004)) for u in us * 0.985]
    sheet("DashBack", [[Vector((u * 0.690, 0.830, 0.8520)) for u in us], [Vector((u * 0.690, 0.890, 0.8460)) for u in us], fr], "PadDark", (0, 0, 1), 60)
    v, q = [], []
    for i in range(30):
        x, b = -0.44 + i * 0.0303, len(v)
        v += [(x - 0.010, 0.846, 0.8600), (x + 0.010, 0.846, 0.8600), (x + 0.010, 0.856, 0.8588), (x - 0.010, 0.856, 0.8588)]
        q.append((b, b + 1, b + 2, b + 3))
    obj("DefrostSlot", v, q, "Void", solid=-1)
    # sun crack in the pad, from the screen towards the binnacle
    pts = [(0.150, 0.800), (0.142, 0.762), (0.158, 0.728), (0.151, 0.690), (0.163, 0.655)]
    zz = lambda y: float(np.interp(y, (0.572, 0.640, 0.780, 0.905), (0.873, 0.876, 0.866, 0.848))) + 0.0010  # noqa: E731
    sheet("DashCrack", [[Vector((x + w * (0.0016 - 0.0002 * i), y, zz(y))) for i, (x, y) in enumerate(pts)] for w in (-1, 1)], "Void", (0, 0, 1))
    # on the shelf: owner's manual, sunglasses case, folded map. On the dash: a parking ticket
    g = T((0.300, 0.610, 0.7445)) @ R(7, "Z")
    join("Manual", [block("m", (0.140, 0.100, 0.014), g, "PaperBlue", 0.002), box("m", (0.136, 0.097, 0.010), g @ T((0.004, -0.0025, 0)), "Paper", 0), grid_text("m", "OWNER'S MANUAL", 0.010, g @ T((0, 0.012, 0.0073)), "DialWhite")])
    g = T((0.520, 0.615, 0.7425)) @ R(-14, "Z")
    join("Map", [box("m", (0.115, 0.080, 0.0035), g @ T((0, 0, 0.0035 * i)) @ R(1.5 * i, "Z"), m, 0) for i, m in enumerate(("Paper", "PlateGreen", "Paper"))] + [grid_text("m", "CORBIN CO. ROADS", 0.0085, g @ T((0, 0.01, 0.0092)) @ R(3, "Z"), "PlateGreen")])
    g = T((0.330, 0.735, zz(0.735) + 0.0010)) @ R(-4.6, "X") @ R(-21, "Z")
    tk = [box("Ticket", (0.075, 0.150, 0.0006), g, "Paper", 0), box("Ticket", (0.075, 0.024, 0.0004), g @ T((0, 0.062, 0.0006)), "PaperOrange", 0), grid_text("Ticket", "PARKING", 0.012, g @ T((0, 0.062, 0.0010)), "Void")]
    tk += [tick("Ticket", w, 0.003, g @ T(((w - 0.06) / 2, 0.034 - i * 0.012, 0.0008)), "PlasticGrey") for i, w in enumerate((0.056, 0.044, 0.060, 0.030, 0.052, 0.022))]
    join("Ticket", tk)
    # inspection sticker in the corner of the screen
    p, a = [snap(np.array([screen_point(u, t)]), house)[0] for u, t in ((-0.885, 0.12), (-0.83, 0.12))]
    n = snap(np.array([screen_point(-0.885, 0.2)]), house)[0]
    y, x = Vector(n - p).normalized(), Vector(a - p).normalized()
    z = x.cross(y).normalized()
    fr_ = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    fr_.translation = Vector(p) + z * 0.011  # z looks into the car
    st = [box("Sticker", (0.050, 0.060, 0.0005), fr_, "PaperOrange", 0), box("Sticker", (0.042, 0.025, 0.0004), fr_ @ T((0, -0.012, 0.0006)), "Paper", 0), grid_text("Sticker", "9", 0.025, fr_ @ T((0, -0.012, 0.0011)), "Void"), grid_text("Sticker", "INSPECTED", 0.0080, fr_ @ T((0, 0.016, 0.0006)), "Void")]
    join("Sticker", st)


def build(s):
    rnd = random.Random(1990)
    dashboard()
    cluster()
    switches()
    centre_stack()
    steering()
    console()
    pedals()
    for x in (DRIVER, -DRIVER):
        seat(x, rnd)
    rear_bench(rnd)
    door_card(rnd)
    shell(s)
    floor()
    quarter(s)
    trims(s)
