"""Cab interior: flat dashboard, square instrument box, bench seat, doors, floor and levers."""
import math
import random

from pickup_body import door_skin
from pickup_front import handle, mirror, ribbed
from pickup_kit import *  # noqa: F403
from pickup_shape import *  # noqa: F403

DRV = -0.42
FLOOR = 0.575


def quad(w, h, frame, mat):
    v = [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]
    return soft(v, [(0, 1, 2, 3)], mat).moved(frame)


def to_driver(p, tilt=0.0, yaw=0.0):
    """Local z at the driver, tipped up by tilt; local x right, y up."""
    t = math.radians(tilt)
    m = Matrix(((1, 0, 0), (0, math.sin(t), -math.cos(t)), (0, math.cos(t), math.sin(t)))).to_4x4()
    return T(p) @ R(yaw, "Z") @ m


def out_of(f):
    return f.to_3x3() @ V((0, 0, 1))


def along(points):
    """Surface pulled sideways from a (y, z) polyline; returns surf(x, s) and the s of every point."""
    s = [0.0]
    p = [V((a, b)) for a, b in points]
    for a, b in zip(p, p[1:]):
        s.append(s[-1] + (b - a).length)

    def surf(x, t):
        i = 0
        while i < len(s) - 2 and t > s[i + 1]:
            i += 1
        q = p[i].lerp(p[i + 1], (t - s[i]) / (s[i + 1] - s[i]))
        return V((x, q.x, q.y))

    return surf, s


def slab(prof, x0, x1, mat, angle=60):
    """Open moulding (y, z) from x0 to x1 with end caps."""
    o = loft([[(x, a, b) for a, b in prof] for x in (x0, x1)], mat, closed=False, angle=angle)
    c = sum((V((0, a, b)) for a, b in prof), V((0, 0, 0))) / len(prof)
    mid = len(prof) // 2 - 1
    if o.n[mid][0].dot(V((0, *prof[mid])) - c) < 0:
        o = o.flipped()
    for x, d in ((x0, -1), (x1, 1)):
        o.add(facing(soft([(x, a, b) for a, b in prof], [tuple(range(len(prof)))], mat), lambda p, d=d: V((d * (x1 - x0), 0, 0))))
    return o


# ---------------------------------------------------------------- dashboard
FACE = [(0.688, 1.094), (0.668, 0.930), (0.663, 0.862), (0.668, 0.838), (0.682, 0.822), (0.705, 0.812), (0.80, 0.806)]


def on_face(x, z, lift=0.0):
    y = 0.668 + (z - 0.930) * 0.122 if z > 0.862 else 0.663
    return to_driver((x, y - lift, z), 7)


def vent(w, h, f, slats=5):
    """Louvres in a deep black box."""
    o = [quad(w, h, f @ T((0, 0, -0.030)), "Void")]
    o.append(ring(rrect(w + 0.016, h + 0.016, 0.006, 2), rrect(w - 0.004, h - 0.004, 0.003, 2), 0.006, f, "PlasticBlack", 0.0015, 0.030, inside="Void"))
    for i in range(slats):
        y = ((i + 0.5) / slats - 0.5) * (h - 0.006)
        o.append(box((w - 0.004, 0.0022, 0.018), f @ T((0, y, -0.010)) @ R(-20, "X"), "PlasticBlack", 0, "-x+x-z"))
    for i in range(2):
        o.append(box((0.0018, h - 0.004, 0.012), f @ T((((i + 1) / 3 - 0.5) * w, 0, -0.022)), "PlasticBlack", 0, "-y+y-z"))
    o.append(box((0.010, 0.008, 0.007), f, "PlasticBlack", 0.0015))
    return Mesh().add(o)


def knob(r, d, f, mat="PlasticBlack", mark=True, n=14):
    """Fluted knob."""
    loops = [[(math.cos(a) * r * k * (1 - 0.06 * (i % 2)), math.sin(a) * r * k * (1 - 0.06 * (i % 2)), z) for i, a in enumerate(math.pi * j / n for j in range(2 * n))] for z, k in ((0, 1), (d * 0.82, 0.94), (d, 0.82))]
    o = loft(loops, mat, angle=35, frame=f)
    if mark:
        o.add(quad(0.0016, r * 0.6, f @ T((0, r * 0.45, d + 0.0004)), "DialWhite"))
    return o


def dashboard():
    # Padded top, with its rolled front edge hanging over the face
    pad = [(1.03, 1.128), (0.90, 1.143), (0.76, 1.149), (0.675, 1.147), (0.652, 1.140), (0.640, 1.126), (0.640, 1.108), (0.650, 1.095), (0.690, 1.092)]
    top = slab(pad, -0.80, 0.80, "PadDark", 50)
    tray = ring(rrect(0.46, 0.115, 0.016, 3), rrect(0.44, 0.095, 0.012, 3), 0.003, T((0.38, 0.775, 1.1488)) @ R(-1, "X"), "PadDark", 0.0015, 0.0)
    demist = []
    for i in range(24):
        x = -0.63 + i * 0.0548
        demist.append(quad(0.040, 0.012, T((x, 0.935 - 0.10 * (x / 0.8) ** 2, 1.1415)) @ R(-6, "X"), "Void"))
    emit("DashPad", top, tray, demist)
    # Face, with openings for the glovebox and vents
    surf, s = along(FACE)
    up = math.cos(math.radians(7))
    hole = lambda x, z, w, h, r: [(a + x, b + (1.094 - z) / up) for a, b in rrect(w, h, r, 2)]  # noqa: E731
    holes = [hole(0.480, 0.937, 0.390, 0.150, 0.012), hole(-0.742, 1.030, 0.072, 0.082, 0.005), hole(0.224, 1.030, 0.078, 0.082, 0.005), hole(0.742, 1.030, 0.072, 0.082, 0.005)]
    face = panel(surf, [(-0.80, 0.0), (0.80, 0.0), (0.80, s[-1]), (-0.80, s[-1])], "PlasticTan", holes=holes, rows=s[1:-1], cols=[-0.4, 0.1], want=(0, -1, 0), hem=(0.001, 0.02), hole_hem=(0.003, 0.025))
    for sx in (-1, 1):  # ends, towards the doors
        q = FACE + [(0.95, 0.80), (0.95, 1.12)]
        face.add(facing(soft([(sx * 0.80, a, b) for a, b in q], [tuple(range(len(q)))], "PlasticTan"), lambda p, sx=sx: V((sx, 0, 0))))
    emit("Dash", face, box((0.60, 0.007, 0.004), on_face(0.48, 1.079, 0.001), "Chrome", 0.0012, "-z"))
    for x, w in ((-0.742, 0.066), (0.224, 0.072), (0.742, 0.066)):
        emit("Vent", vent(w, 0.076, on_face(x, 1.030, 0.002), 5))
    f = on_face(0.480, 0.937)
    lid = [plate(rrect(0.386, 0.146, 0.011, 3), 0.010, f @ T((0, 0, -0.007)), "PlasticTan", 0.003)]
    lid.append(ring(rrect(0.350, 0.112, 0.008, 2), rrect(0.344, 0.106, 0.006, 2), 0.0012, f @ T((0, 0, 0.003)), "PlasticTan", 0.0004))
    lid.append(box((0.058, 0.024, 0.006), f @ T((0, 0.046, 0.005)), "PlasticBlack", 0.002, "-z"))
    lid.append(lathe([(0.008, 0), (0.008, 0.005), (0.006, 0.006), (0, 0.006)], f @ T((0.012, 0.046, 0.007)), "Chrome", 12))
    lid.append(quad(0.0014, 0.007, f @ T((0.012, 0.046, 0.0134)), "Void"))
    emit("Glovebox", lid, pivot=f @ V((0, -0.073, 0)), axis="x", use="glovebox", open_deg=70)
    inner = [quad(0.42, 0.18, f @ T((0, 0, -0.024)), "Void")]
    inner.append(sheet([[(x, y, 0.806) for x in (-0.80, 0.80)] for y in (0.80, 0.985)], "Void", (0, 0, -1)))
    emit("DashUnder", inner)


def instrument_box():
    """Square hooded box standing out of the dash, black inside, with a bright edge."""
    f = to_driver((DRV, 0.600, 1.060))
    w, h, back = 0.515, 0.196, 0.10
    shell = ring(rrect(w, h, 0.020, 4), rrect(w - 0.036, h - 0.036, 0.010, 4), back, f @ T((0, 0, -back)), "PadDark", 0.007, 0.0, inside="PlasticBlack")
    trim = ring(rrect(w - 0.030, h - 0.030, 0.012, 3), rrect(w - 0.042, h - 0.042, 0.008, 3), 0.003, f @ T((0, 0, -0.008)), "Chrome", 0.001, 0.004)
    emit("InstrumentBox", shell, trim)
    g = to_driver((DRV, 0.655, 1.038), 9)
    o = [quad(w - 0.030, 0.170, g, "DialFace")]

    def mark(fr, r, deg, ln, wide, m):
        a = math.radians(deg)
        d = r - ln / 2
        o.append(quad(wide, ln, fr @ T((math.cos(a) * d, math.sin(a) * d, 0.0006)) @ R(deg - 90, "Z"), m))

    def ticks(fr, r, top, major, minor, num, red=None):
        for i in range(int(round(top / minor)) + 1):
            val = i * minor
            deg = 222 - 264 * val / top
            big = abs(val / major - round(val / major)) < 1e-6
            mark(fr, r, deg, 0.0085 if big else 0.0047, 0.0015 if big else 0.0008, "Needle" if red and val >= red else "DialWhite")
            if big:
                k, a = r - 0.0085 - num * 0.85, math.radians(deg)
                o.append(text(f"{val:g}", num, fr @ T((math.cos(a) * k, math.sin(a) * k, 0.0007)), "DialWhite"))

    def needle(name, fr, L, top, start, sweep, w=0.0019):
        """Modelled at zero. axis_dir points into the dial, so a positive turn climbs the scale."""
        b = [(-w, -L * 0.20, 0), (w, -L * 0.20, 0), (w * 0.35, L, 0), (-w * 0.35, L, 0), (0, -L * 0.20, 0.0012), (0, L, 0.0006)]
        n = soft(b, [(0, 4, 5, 3), (4, 1, 2, 5), (0, 1, 4)], "Needle", 20).moved(fr @ T((0, 0, 0.0040)) @ R(start - 90, "Z"))
        cap = lathe([(L * 0.13 + 0.0015, 0), (L * 0.13 + 0.0010, 0.004), (0, 0.0045)], fr @ T((0, 0, 0.0036)), "PlasticBlack", 14)
        emit(name, facing(n, lambda p: out_of(fr)), cap, pivot=fr.translation, axis="z", axis_dir=-out_of(fr), sweep=float(sweep), top=float(top))

    def bezel(fr, r):
        o.append(lathe([(r + 0.004, 0.0), (r + 0.004, 0.004), (r + 0.002, 0.0055), (r, 0.0004)], fr, "PlasticBlack", 28))

    a = g @ T((-0.078, 0, 0))
    bezel(a, 0.0625)
    ticks(a, 0.0610, 100, 10, 5, 0.0088)
    o.append(text("MPH", 0.0085, a @ T((0, 0.021, 0.0006)), "DialWhite"))
    o.append(quad(0.046, 0.0115, a @ T((0, -0.0265, 0.0005)), "Void"))
    for i, ch in enumerate("874126"):  # the last wheel counts tenths, in reverse colours
        if i == 5:
            o.append(quad(0.0072, 0.0105, a @ T((0.0193, -0.0265, 0.0007)), "DialWhite"))
        o.append(text(ch, 0.0100, a @ T((-0.0193 + i * 0.0077, -0.0268, 0.0009)), "Void" if i == 5 else "DialWhite"))
    o.append(quad(0.032, 0.0085, a @ T((0, -0.0410, 0.0005)), "Void"))
    for i, ch in enumerate("0385"):
        o.append(text(ch, 0.0074, a @ T((-0.0110 + i * 0.0074, -0.0412, 0.0007)), "DialWhite"))
    needle("SpeedoNeedle", a, 0.047, 100, 222, 264)
    b = g @ T((0.068, 0, 0))
    bezel(b, 0.0625)
    ticks(b, 0.0610, 6, 1, 0.25, 0.0100, 4.5)
    o.append(text("RPM", 0.0080, b @ T((0, 0.021, 0.0006)), "DialWhite"))
    o.append(text("x1000", 0.0060, b @ T((0, -0.024, 0.0006)), "DialWhite"))
    needle("TachoNeedle", b, 0.047, 6, 222, 264)
    small = (("FuelNeedle", 0.165, 0.037, "FUEL", ("E", "", "F"), 1), ("TempNeedle", 0.216, 0.037, "TEMP", ("C", "", "H"), 1), ("OilNeedle", 0.165, -0.030, "OIL", ("0", "30", "60"), 60), ("VoltsNeedle", 0.216, -0.030, "VOLTS", ("8", "13", "18"), 10))
    for name, x, y, label, names, top in small:
        q = g @ T((x, y - 0.008, 0))
        o.append(ring(rrect(0.047, 0.066, 0.004, 2), rrect(0.0445, 0.0635, 0.003, 2), 0.0025, q @ T((0, 0.007, 0)), "PlasticBlack", 0.0006))
        for i in range(9):
            big = i % 4 == 0
            hot = (i > 6 and label == "TEMP") or (i < 1 and label in ("OIL", "FUEL"))
            mark(q, 0.0245, 150 - 15 * i, 0.0055 if big else 0.0032, 0.0012 if big else 0.0007, "Needle" if hot else "DialWhite")
        for i, n in enumerate(names):
            if n:
                t = math.radians(176 - 86 * i)
                o.append(text(n, 0.0068, q @ T((math.cos(t) * 0.0150, math.sin(t) * 0.0150 + (0.001 if i != 1 else -0.003), 0.0006)), "DialWhite"))
        o.append(text(label, 0.0060, q @ T((0, -0.0125, 0.0006)), "DialWhite"))
        needle(name, q, 0.0215, top, 150, 120, 0.0012)
    # Warning lamps down the left, each its own part so the game can light it
    lamps = (("LampDashLeft", "LampGreen", ""), ("LampDashRight", "LampGreen", ""), ("LampDashBeam", "LampBlue", "BEAM"), ("LampDashBrake", "LampRed", "BRAKE"), ("LampDashCharge", "LampRed", "CHG"), ("LampDash4x4", "LampAmber", "4X4"))
    for i, (name, m, t) in enumerate(lamps):
        q = g @ T((-0.196 + (-0.0115, 0.0115, 0, 0, 0, 0)[i], 0.052 - max(0, i - 1) * 0.0225, 0.0006))
        if i < 2:
            k = -1 if i == 0 else 1
            v = [(-0.006 * k, 0.0025, 0), (0.0, 0.0025, 0), (0.0, 0.0065, 0), (0.0075 * k, 0, 0), (0.0, -0.0065, 0), (0.0, -0.0025, 0), (-0.006 * k, -0.0025, 0)]
            emit(name, facing(soft(v, [tuple(range(7))], m).moved(q), lambda p: V((0, -1, 0))))
        else:
            emit(name, quad(0.036, 0.0125, q, m))
            o.append(text(t, 0.0078, q @ T((0, 0, 0.0006)), "Void"))
    emit("DialFaces", o)


def switches():
    o = []
    for x, label, name, use in ((-0.655, "LIGHTS", "LightSwitch", "lights"), (-0.590, "DIM", "DimKnob", "dimmer"), (-0.250, "CARGO", "CargoSwitch", "cargo"), (-0.195, "AUX", "AuxSwitch", "aux")):
        f = on_face(x, 0.888, 0.001)
        o.append(lathe([(0.020, 0), (0.020, 0.002), (0.013, 0.004), (0.010, 0.004)], f, "Chrome", 18))
        o.append(text(label, 0.0080, on_face(x, 0.861, 0.0012), "DialWhite"))
        if name in ("LightSwitch", "DimKnob"):
            rod = tube([f @ V((0, 0, 0)), f @ V((0, 0, 0.014))], 0.0045, "Steel", 6)
            emit(name, rod, knob(0.0135 if use == "lights" else 0.010, 0.014, f @ T((0, 0, 0.012)), mark=use == "lights"), pivot=f.translation, axis="z", axis_dir=-out_of(f), use=use)
        else:
            emit(name, lathe([(0.0045, 0.002), (0.0055, 0.014), (0.0062, 0.026), (0.004, 0.030), (0, 0.031)], f @ R(24, "X"), "Chrome", 8), pivot=f.translation, axis="x", use=use)
    for x, t, use in ((-0.740, "HOOD", "bonnet"), (-0.610, "BRAKE", "handbrake")):  # pulls under the dash
        f = to_driver((x, 0.690, 0.806))
        emit("Pull" + t.title(), box((0.050, 0.022, 0.016), f @ T((0, -0.004, 0)), "PlasticBlack", 0.004), text(t, 0.0095, f @ T((0, -0.004, 0.0085)), "DialWhite"), pivot=f.translation, axis="z", axis_dir=out_of(f), move="slide", travel=0.03, use=use)
    f = on_face(0.221, 0.945, 0.0008)  # four-wheel-drive card, stuck to the dash
    o.append(quad(0.074, 0.034, f, "Sticker"))
    for i, t in enumerate(("4WD: LOCK HUBS FIRST", "2H  DRY ROAD", "4H  SNOW, FIELD", "4L  STOP TO SHIFT")):
        o.append(text(t, 0.0052 if i else 0.0050, f @ T((-0.034, 0.0115 - i * 0.0075, 0.0004)), "Void", "LEFT"))
    emit("SwitchLabels", o)


def centre_stack():
    x = 0.030
    f = on_face(x, 0.990)
    o = [plate(rrect(0.250, 0.176, 0.012, 3), 0.012, f, "PlasticBlack", 0.003)]
    h = f @ T((0, 0.046, 0.0125))  # heater slides
    o.append(plate(rrect(0.226, 0.066, 0.005, 2), 0.0012, h, "DialFace", 0.0005))
    for y, k, name in ((0.014, -0.35, "HeaterMode"), (-0.013, 0.30, "HeaterTemp")):
        o.append(quad(0.150, 0.0040, h @ T((-0.018, y, 0.0014)), "Void"))
        q = h @ T((-0.018 + k * 0.15, y, 0.008))
        emit(name, box((0.0075, 0.018, 0.018), q, "PlasticBlack", 0.002, "-z"), quad(0.0014, 0.014, q @ T((0, 0, 0.0094)), "DialWhite"), pivot=q.translation, axis="x", move="slide", travel=0.14, use="heater")
    for i, t in enumerate(("OFF", "VENT", "FLOOR", "MIX", "DEF")):
        o.append(text(t, 0.0062, h @ T((-0.088 + i * 0.035, 0.0255, 0.0014)), "DialWhite"))
    for i in range(8):
        o.append(quad(0.0145, 0.0022, h @ T((-0.069 + i * 0.0146, -0.0225, 0.0014)), "LampBlue" if i < 4 else "LampRed"))
    o.append(text("COOL", 0.0058, h @ T((-0.095, -0.0275, 0.0014)), "DialWhite"))
    o.append(text("WARM", 0.0058, h @ T((0.059, -0.0275, 0.0014)), "DialWhite"))
    q = h @ T((0.086, 0.000, 0.001)) @ R(40, "Z")
    emit("HeaterFan", knob(0.0125, 0.013, q, n=10), pivot=q.translation, axis="z", axis_dir=-out_of(q), sweep=126.0, use="heater")
    for i, t in enumerate("0123"):
        a = math.radians(130 - i * 42)
        o.append(text(t, 0.0062, h @ T((0.086 + math.cos(a) * 0.0185, math.sin(a) * 0.0185, 0.0014)), "DialWhite"))
    r = f @ T((0, -0.036, 0.0125))  # radio: two knobs, slide-rule dial, five push buttons
    p = [plate(rrect(0.206, 0.058, 0.003, 2), 0.004, r, "Chrome", 0.001), plate(rrect(0.200, 0.052, 0.002, 1), 0.0052, r, "PlasticBlack", 0.0006)]
    p.append(quad(0.112, 0.020, r @ T((0, 0.010, 0.0056)), "RadioDial"))
    for j, row in enumerate((("88", "92", "96", "100", "104", "108"), ("54", "60", "80", "100", "130", "160"))):
        for i, t in enumerate(row):
            p.append(text(t, 0.0058, r @ T((-0.045 + i * 0.0182, 0.0150 - j * 0.0105, 0.0060)), "Void"))
    p.append(quad(0.104, 0.0006, r @ T((0, 0.0098, 0.0060)), "Void"))
    p.append(quad(0.0012, 0.019, r @ T((0.018, 0.010, 0.0062)), "Needle"))
    for i in range(5):
        p.append(box((0.0195, 0.010, 0.010), r @ T((-0.0452 + i * 0.0226, -0.0135, 0.009)), "PlasticBlack", 0.0015, "-z"))
        p.append(quad(0.012, 0.0008, r @ T((-0.0452 + i * 0.0226, -0.0135, 0.0142)), "DialWhite"))
    for s_, name, use in ((-1, "RadioVolume", "radio"), (1, "RadioTuner", "tuner")):
        p.append(lathe([(0.0155, 0), (0.0155, 0.004), (0.0135, 0.005), (0.010, 0.005)], r @ T((s_ * 0.079, -0.002, 0.004)), "Chrome", 16))
        q = r @ T((s_ * 0.079, -0.002, 0.008)) @ R(s_ * 35, "Z")
        emit(name, knob(0.0115, 0.014, q, n=10), pivot=q.translation, axis="z", axis_dir=-out_of(q), sweep=270.0, use=use)
    emit("HeaterPanel", o)
    emit("Radio", p, use="radio")
    a = on_face(x, 0.868)  # ashtray drawer, lighter and 12 V socket
    emit("Ashtray", plate(rrect(0.120, 0.046, 0.006, 2), 0.010, a, "PlasticTan", 0.0025), box((0.050, 0.007, 0.006), a @ T((0, 0.012, 0.012)), "Chrome", 0.0015, "-z"))
    t = []
    for k, s_ in ((0, -1), (1, 1)):
        q = a @ T((s_ * 0.088, 0, 0))
        t.append(lathe([(0.0165, 0), (0.0165, 0.004), (0.013, 0.006), (0.0115, 0.004), (0.0115, -0.004 if k else 0.004)], q, "Chrome", 16))
        if k:
            t.append(lathe([(0.0115, -0.014), (0, -0.014)], q, "Void", 12))
            t.append(text("12V", 0.0075, q @ T((0, -0.024, 0.0008)), "DialWhite"))
        else:
            t.append(lathe([(0.0112, 0.004), (0.0112, 0.014), (0.009, 0.016), (0, 0.016)], q, "PlasticBlack", 14))
    emit("Lighter", t)


# ---------------------------------------------------------------- wheel and column
def steering():
    c = V((DRV, 0.385, 1.060))
    f = to_driver(c, 30)
    Rm, n, k = 0.193, 56, 9
    v, fc = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        out = V((math.cos(a), math.sin(a), 0))
        for j in range(k):
            b = 2 * math.pi * j / k + 0.2
            r = 0.0116 - (0.0018 if i % 2 else 0) * max(0, math.cos(b - math.pi)) ** 2  # finger ridges inside the rim
            v.append(out * (Rm + math.cos(b) * r) + V((0, 0, math.sin(b) * r * 1.08)))
    for i in range(n):
        for j in range(k):
            p, q = i * k, ((i + 1) % n) * k
            fc.append((p + j, q + j, q + (j + 1) % k, p + (j + 1) % k))
    o = [soft(v, fc, "WheelRim", 70).moved(f)]
    for ang in (4, 176, 270):  # three thin pressed spokes
        a = math.radians(ang)
        d, s = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        rows = []
        for t in (0, 0.25, 0.5, 0.75, 0.93, 1):
            r = 0.035 + (Rm - 0.042) * t
            w = 0.0185 - 0.0050 * t + 0.006 * step(0.85, 1, t)
            z = 0.014 * (1 - t) ** 1.4 - 0.001
            h = 0.0055 + 0.003 * step(0.8, 1, t)
            rows.append([d * r + s * x * w + V((0, 0, z + y * h)) for x, y in ((-1, 0), (-0.8, 0.8), (-0.35, 0.45), (0.35, 0.45), (0.8, 0.8), (1, 0), (0.7, -0.8), (-0.7, -0.8))])
        o.append(loft(rows, "WheelRim", caps=False, frame=f, angle=65))
    hw, hh = 0.078, 0.047  # padded horn bar with a plain centre
    shape = rounded([(-hw, -hh * 0.75), (-hw * 0.8, -hh), (hw * 0.8, -hh), (hw, -hh * 0.75), (hw * 0.92, hh * 0.9), (hw * 0.84, hh), (-hw * 0.84, hh), (-hw * 0.92, hh * 0.9)], 0.012, 2)
    loops = [[V((x * k2, y * k2, z)) for x, y in shape] for z, k2 in ((-0.006, 0.96), (0.012, 1.0), (0.024, 0.985), (0.032, 0.92), (0.036, 0.78), (0.0372, 0.5), (0.0375, 0.0))]
    o.append(loft(loops, "PadDark", caps=False, frame=f, angle=60))
    o.append(ring(rrect(0.050, 0.030, 0.006, 2), rrect(0.044, 0.024, 0.004, 2), 0.0015, f @ T((0, 0.002, 0.0366)), "Chrome", 0.0005))
    o.append(quad(0.046, 0.026, f @ T((0, 0.002, 0.0376)), "PlasticBlack"))
    o.append(lathe([(0.040, -0.030), (0.040, -0.004), (0.034, 0.004), (0.02, 0.006)], f, "WheelRim", 20))
    emit("SteeringWheel", o, pivot=c, axis="z", axis_dir=-out_of(f))
    rows = [[V((a * k2, b * k2 - 0.006, z)) for a, b in rrect(0.098, 0.084, 0.024, 3)] for z, k2 in ((-0.030, 0.80), (-0.036, 0.92), (-0.050, 0.98), (-0.150, 1.03), (-0.275, 1.0), (-0.283, 0.90))]
    col = [loft(rows, "PlasticTan", frame=f, angle=45), box((0.1015, 0.0015, 0.225), f @ T((0, -0.010, -0.160)), "Void", 0)]
    col.append(tube([f @ V((0, 0, -0.28)), f @ V((0, 0, -0.62))], 0.024, "PlasticBlack", 10))
    col.append(box((0.13, 0.05, 0.035), f @ T((0, 0.030, -0.30)), "PlasticBlack", 0.006))
    emit("Column", col)
    q = f @ T((0.024, 0.041, -0.080))
    emit("Hazard", box((0.014, 0.012, 0.018), q, "LampRed", 0.002), pivot=q.translation, axis="y", axis_dir=f.to_3x3() @ V((0, -1, 0)), move="slide", travel=0.004, use="hazard")
    for s, nm, use in ((-1, "StalkLights", "indicator"), (1, "StalkWipers", "wipers")):
        p = f @ V((s * 0.046, 0.004, -0.070))
        rod = tube([f @ V((s * 0.044, 0.004, -0.070)), f @ V((s * 0.095, 0.010, -0.066)), f @ V((s * 0.150, 0.020, -0.056))], [0.0050, 0.0042, 0.0046], "Chrome", 8, 6)
        grip = tube([f @ V((s * 0.146, 0.0193, -0.0567)), f @ V((s * 0.152, 0.0205, -0.0555)), f @ V((s * 0.186, 0.0275, -0.0485)), f @ V((s * 0.194, 0.029, -0.047))], [0.0055, 0.0085, 0.0098, 0.0060], "PlasticBlack", 10)
        sign = f @ T((s * 0.168, 0.0245, -0.0425)) @ R(12 * s, "Z")
        # Positive turns the indicator stalk up (right turn) and the wiper stalk down (on).
        emit(nm, rod, grip, quad(0.018 if s > 0 else 0.0014, 0.0014 if s > 0 else 0.009, sign, "DialWhite"), pivot=p, axis="z", axis_dir=-out_of(f), use=use)
    g = f @ T((0.052, -0.004, -0.170)) @ R(90, "Y")
    key = [lathe([(0.0165, -0.004), (0.0165, 0.006), (0.0125, 0.008), (0.0125, 0.011), (0, 0.011)], g, "Chrome", 16)]
    key.append(box((0.0022, 0.0085, 0.022), g @ T((0, 0, 0.020)), "Steel", 0.0003))
    key.append(box((0.0050, 0.024, 0.022), g @ T((0, 0, 0.040)), "PlasticBlack", 0.0020))
    key.append(tube([g @ V((0.0, 0.004 + 0.013 * math.sin(a), 0.058 - 0.013 * math.cos(a))) for a in (2 * math.pi * i / 10 for i in range(11))], 0.0009, "Steel", 4, smooth=False))
    key.append(box((0.003, 0.028, 0.040), T(g @ V((0.024, 0.0, 0.068))) @ R(12, "X"), "LensRed", 0.0014))
    emit("Ignition", key, pivot=g.translation, axis="x", axis_dir=-out_of(g), sweep=75.0, use="key")


# ---------------------------------------------------------------- seat
def bench():
    cush = [(-0.165, 0.665), (0.330, 0.660), (0.358, 0.676), (0.374, 0.712), (0.376, 0.755), (0.366, 0.795), (0.340, 0.822), (0.300, 0.836), (0.268, 0.840), (0.250, 0.8395), (0.18, 0.833), (0.10, 0.826), (0.03, 0.820), (-0.05, 0.818), (-0.085, 0.820), (-0.105, 0.822), (-0.140, 0.815), (-0.165, 0.790)]
    back = [(-0.120, 0.755), (-0.102, 0.790), (-0.094, 0.835), (-0.0935, 0.872), (-0.0950, 0.890), (-0.100, 0.940), (-0.108, 1.000), (-0.120, 1.060), (-0.133, 1.120), (-0.1415, 1.155), (-0.146, 1.172), (-0.158, 1.215), (-0.172, 1.262), (-0.190, 1.290), (-0.212, 1.298), (-0.244, 1.270), (-0.252, 1.0), (-0.200, 0.750)]
    pleat, half = 0.0888, 0.710
    xs = {-half, -half + 0.006, -half + 0.020, -half + 0.042, half - 0.042, half - 0.020, half - 0.006, half}
    for i in range(16):
        a = -0.666 + i * pleat
        xs |= {round(x, 5) for x in (a - 0.004, a + 0.004, a + pleat / 2) if abs(x) < half - 0.0405}
    xs = sorted(xs)

    def cushion(prof, lo, hi, out):
        """lo..hi are the profile points that carry the woven strip; out is roughly the way it faces."""
        c = sum((V(p) for p in prof), V((0, 0))) / len(prof)
        q = V(out).normalized()
        rows = []
        for x in xs:
            e = min(1, (half - abs(x)) / 0.042)
            k = 1 - 0.16 * (1 - math.sqrt(max(0, 1 - (1 - e) ** 2)))
            seam = 1 - min(abs(((x + 0.666 + pleat / 2) % pleat) - pleat / 2) / 0.012, 1)
            row = []
            for i, p in enumerate(V(p) for p in prof):
                if lo < i < hi:  # stitched channels, and a hollow where the driver sits
                    p = p - q * (0.0060 * seam + (0.0065 * math.cos((x + 0.42) / 0.30 * math.pi / 2) ** 2 if abs(x + 0.42) < 0.30 else 0))
                p = c + (p - c) * k
                row.append((x, p.x, p.y))
            rows.append(row)
        body = loft(rows, lambda a, i: "Vinyl" if not (lo <= i < hi and 3 <= a < len(xs) - 4) else "ClothStripe" if abs((((xs[a] + xs[a + 1]) / 2 + 0.666) % (2 * pleat)) - pleat * 0.75) < pleat * 0.26 else "Cloth", angle=70)
        for i in (lo, hi):
            u = (V(prof[i]) - c).normalized() * 0.0015
            body.add(tube([(x, r[i][1] + u.x, r[i][2] + u.y) for x, r in zip(xs, rows)][3:-3:4], 0.0042, "Piping", 5))
        return body, rows

    def ends(rows, lo, hi):
        """Piping down each end of the woven strip."""
        q = []
        for r in (rows[3], rows[-4]):
            q.append(tube([(r[i][0], r[i][1] + 0.001, r[i][2] + 0.001) for i in range(lo, hi + 1)], 0.0042, "Piping", 5))
        return q

    a, ra = cushion(cush, 9, 14, (0.05, 1))
    b, rb = cushion(back, 4, 10, (1, 0.2))
    a.add(ends(ra, 9, 14))
    b.add(ends(rb, 4, 10))
    a.add(tube([(x, r[5][1] + 0.002, r[5][2] + 0.001) for x, r in zip(xs, ra)][2:-2:6], 0.0042, "Piping", 5))
    tape = []  # silver tape over a split on the driver's side
    for i in (4, 5, 6, 7, 8):
        p = V(cush[i])
        p += (p - V((0.10, 0.74))).normalized() * 0.0022
        tape.append([(x, p.x, p.y) for x in (-0.625 + 0.004 * (i % 2), -0.570 - 0.003 * (i % 2))])
    a.add(sheet(tape, "Tape", (0, 0.5, 1)))
    emit("Seat", a)
    emit("SeatBack", b, pivot=(0, -0.17, 0.74), axis="x", axis_dir=(-1, 0, 0), open_deg=25)
    o = [slab([(-0.18, 0.575), (-0.18, 0.668), (0.300, 0.668), (0.315, 0.640), (0.300, 0.575)], x - 0.20, x + 0.20, "PlasticBlack", 40) for x in (-0.45, 0.45)]
    for x in (-0.60, 0.60):
        o.append(box((0.040, 0.50, 0.018), T((x, 0.06, 0.584)), "Steel", 0.003))
    o.append(tube([(-0.50, 0.33, 0.648), (-0.50, 0.395, 0.640), (-0.36, 0.395, 0.640)], 0.006, "PlasticBlack", 6, smooth=False))
    emit("SeatBase", o)
    o = []
    for x, lean in ((-0.165, 8), (-0.045, -6), (0.045, 6), (0.165, -8)):  # buckles standing in the crease
        m = T((x, -0.070, 0.835)) @ R(-22, "X") @ R(lean, "Y")
        o.append(box((0.040, 0.004, 0.07), m @ T((0, 0, -0.005)), "Belt", 0))
        o.append(box((0.048, 0.020, 0.062), m @ T((0, 0, 0.058)), "PlasticBlack", 0.005))
        o.append(box((0.026, 0.004, 0.014), m @ T((0, 0.010, 0.072)), "LampRed", 0))
    for s in (-1, 1):
        x = s * 0.775
        web = [(s * 0.705, -0.205, 1.500), (s * 0.722, -0.196, 1.40), (s * 0.762, -0.185, 1.18), (x, -0.182, 1.00), (x, -0.183, 0.72), (x, -0.185, 0.62)]
        rows = [[(p, q + w, r) for w in (-0.0235, 0.0235)] for p, q, r in web]
        o += [sheet(rows, "Belt", (-s, 0, 0)), sheet(rows, "Belt", (s, 0, 0))]
        o.append(box((0.022, 0.060, 0.050), T((s * 0.706, -0.205, 1.51)), "PlasticBlack", 0.006))
        o.append(box((0.004, 0.050, 0.060), T((x - s * 0.004, -0.183, 0.90)), "Chrome", 0.001))
        o.append(box((0.008, 0.056, 0.022), T((x - s * 0.005, -0.183, 0.925)), "PlasticBlack", 0.002))
        o.append(box((0.050, 0.085, 0.120), T((s * 0.782, -0.205, 0.64)), "PlasticBlack", 0.008))
    emit("Belts", o)


# ---------------------------------------------------------------- doors
def doors():
    skin, _ = door_skin()

    def card(y, z):
        x = 0.832
        x -= 0.010 * step(0.0, 0.012, 0.965 - z) * step(0, 0.012, z - 0.780)  # padded band
        x -= 0.030 * step(0.0, 0.02, 0.640 - z) * step(0.0, 0.03, y - 0.05) * step(0, 0.03, 0.56 - y)  # map pocket
        return V((-x, y, z))

    out = rounded([(-0.150, 0.500), (0.900, 0.500), (0.900, 1.020), (-0.150, 1.020)], 0.025, 3)
    trim = lambda y, z: "Cloth" if 0.786 < z < 0.959 else "Vinyl" if z > 0.7 else "PlasticTan"  # noqa: E731
    fr = lambda y, z, x=0.830: look((-x, y, z), (1, 0, 0))  # noqa: E731  local x along the door, z into the cab
    o = [panel(card, out, trim, rows=[0.620, 0.640, 0.700, 0.780, 0.786, 0.792, 0.953, 0.959, 0.965], cols=[0.05, 0.08, 0.53, 0.56], want=(1, 0, 0), hem=(0.003, 0.014))]
    for z in (0.783, 0.962):
        o.append(box((1.02, 0.005, 0.004), fr(0.375, z, 0.829), "Chrome", 0.001, "-z"))
    rows = []  # armrest with a finger pull behind it
    for y, k in ((-0.060, 0.70), (-0.052, 0.85), (-0.030, 1), (0.15, 1), (0.28, 1), (0.312, 0.85), (0.320, 0.66)):
        prof = [(0.0, 0.0), (0.030, 0.004), (0.052, 0.016), (0.060, 0.034), (0.056, 0.050), (0.044, 0.058), (0.0, 0.060)]
        rows.append([(-0.826 + a * k, y, 0.868 + (b - 0.03) * k) for a, b in prof])
    o.append(loft(rows, "Vinyl", angle=65))
    f = fr(0.560, 0.885, 0.8215)  # release handle in a dished cup
    o.append(ring(rrect(0.128, 0.060, 0.012, 2), rrect(0.112, 0.044, 0.008, 2), 0.004, f, "PlasticBlack", 0.0015, 0.008))
    o.append(quad(0.114, 0.046, f @ T((0, 0, -0.006)), "Void"))
    pull = tube([f @ V((-0.042, 0, 0.000)), f @ V((-0.030, 0, 0.007)), f @ V((0.044, 0.002, 0.009))], [0.008, 0.0085, 0.0070], "Chrome", 8, 5, flat=0.6)
    pull_at = f @ V((-0.042, 0, 0))
    o.append(lathe([(0.0065, 0), (0.0055, 0.010), (0.0050, 0.030), (0.0062, 0.036), (0.004, 0.040), (0, 0.040)], T((-0.812, -0.095, 1.166)), "PlasticBlack", 8))
    f = fr(0.745, 0.690)  # speaker behind a slotted grille
    o.append(lathe([(0.076, -0.002), (0.076, 0.006), (0.070, 0.009), (0.066, 0.006), (0, 0.004)], f, ["PlasticBlack"] * 3 + ["Void"], 24))
    for i in range(9):
        y = -0.052 + i * 0.013
        o.append(box((2 * math.sqrt(0.067**2 - y * y), 0.0055, 0.004), f @ T((0, y, 0.0075)), "PlasticBlack", 0, "-z-x+x"))
    for y, z in ((0.880, 0.52), (-0.130, 0.52), (0.880, 0.99), (-0.130, 0.99)):
        o.append(lathe([(0.006, 0), (0.005, 0.002), (0, 0.0025)], fr(y, z, 0.832), "Chrome", 8))
    # On the closing edge: tyre label and latch
    fixed = [skin, handle(), mirror(-1)]
    fixed.append(quad(0.030, 0.050, look((-0.880, -0.1956, 0.80), (0, -1, 0)), "Sticker"))
    fixed.append(box((0.026, 0.020, 0.080), T((-0.872, -0.186, 0.90)), "Steel", 0.003))
    # Quarter light: fixed front pane and its divider
    gx = lambda y, s, o=0.0: side(y, s) + V((0.020 + o, 0, -0.004))  # noqa: E731
    div = [(0.565, 1.225), (0.555, 1.42), (0.545, 1.606)]
    q = [(0.842, 1.236), (0.565, 1.236), (0.545, 1.602), (0.555, 1.590)]
    quarter = [facing(soft([gx(*p, d) for p in q], [(0, 1, 2, 3)], "Glass"), lambda p, w=w: V((w, 0, 0))) for d, w in ((0, -1), (0.004, 1))]
    for d, w in ((0, -1), (0.008, 1)):
        fixed.append(strip([gx(*p, d) for p in div], [V((w * 0.97, 0, -w * 0.24))] * 3, [(-0.009, -0.012), (-0.009, 0.006), (0.009, 0.006), (0.009, -0.012)], "PlasticBlack"))
    # Moving glass, a real 4 mm sheet with visible edges
    rows = [[gx(y, 1.20 + ((1.606 if y > 0.5 else 1.700) - 1.20) * t) for y in (0.561, 0.468, 0.2, -0.146)] for t in (0, 0.45, 0.8, 1)]
    thick = [[p + V((0.004, 0, 0)) for p in r] for r in rows]
    glass = Mesh().add(sheet(rows, "Glass", (-1, 0, 0), 70), sheet(thick, "Glass", (1, 0, 0), 70), sheet([rows[-1], thick[-1]], "GlassTint", (0, 0, 1)))
    cf = fr(0.445, 0.735, 0.832)  # crank
    d = V((math.cos(math.radians(215)), math.sin(math.radians(215)), 0))
    crank = Mesh().add(
        lathe([(0.026, 0), (0.026, 0.004), (0.016, 0.010), (0.012, 0.018), (0, 0.020)], cf, "Chrome", 16),
        tube([cf @ V((0, 0, 0.014)), cf @ (d * 0.05 + V((0, 0, 0.022))), cf @ (d * 0.112 + V((0, 0, 0.026)))], [0.0085, 0.0070, 0.0078], "Chrome", 8, 5, flat=0.7),
        lathe([(0.006, 0.0), (0.0105, 0.004), (0.0125, 0.016), (0.0110, 0.028), (0.006, 0.032), (0, 0.0325)], cf @ T(d * 0.112 + V((0, 0, 0.030))), "PlasticBlack", 12),
    )
    mirror(1)
    shell, card_ = Mesh().add(fixed), Mesh().add(o)
    for tag, s, no in (("FL", 1, "1"), ("FR", -1, "2")):
        turn = (lambda q: q) if s > 0 else (lambda q: q.mirrored())
        hinge = dict(pivot=(-0.905 * s, 0.962, 0.80), axis="z", axis_dir=(0, 0, -s), open_deg=65)
        emit("Door_" + tag, turn(shell), **hinge)
        emit(f"Door_{tag}.Card", turn(card_), **hinge)
        emit(f"Door_{tag}.Glass", turn(Mesh().add(quarter)), **hinge)
        emit(f"Door_{tag}.Handle", turn(pull), pivot=(pull_at.x * s, *pull_at.yz), axis="z", axis_dir=(0, 0, s), use="door" + no, parent_part="Door_" + tag)
        emit("Window_" + tag, turn(glass), pivot=(-0.82 * s, 0.2, 1.40), axis="z", axis_dir=(-0.235 * s, 0, -0.97), move="slide", travel=0.46, parent_part="Door_" + tag)
        emit("WindowCrank_" + tag, turn(crank), pivot=(cf.translation.x * s, *cf.translation.yz), axis="x", axis_dir=(s, 0, 0), use="window" + no, parent_part="Door_" + tag)


# ---------------------------------------------------------------- shell, floor, roof
def floor_z(x, y):
    base = FLOOR + 0.30 * max(0, (y - 0.64) / 0.33) ** 1.15
    hump = 0.745 + 0.10 * step(0.6, 0.97, y) if y > 0.42 else 0.632 + 0.113 * step(0.26, 0.42, y)
    w = 0.145 + 0.05 * step(0.5, 0.97, y)
    k = 1 - step(w - 0.03, w + 0.045, abs(x - 0.02))
    return base + max(0, hump - base) * k


def floor():
    xs = [-0.80, -0.70, -0.5, -0.32, -0.245, -0.215, -0.19, -0.165, -0.14, -0.115, 0.0, 0.04]
    xs = sorted({round(x, 4) for x in xs + [0.04 - x for x in xs if x > -0.76]} | {0.80})
    ys = [-0.275, 0.10, 0.26, 0.30, 0.34, 0.38, 0.42, 0.55, 0.64, 0.70, 0.76, 0.83, 0.90, 0.97]
    o = [sheet([[(x, y, floor_z(x, y)) for x in xs] for y in ys], "FloorRubber", (0, -0.2, 1), 60)]
    emit("FloorUnder", sheet([[(x, y, floor_z(x, y) - 0.012) for x in xs] for y in ys[::2] + [0.97]], "Underbody", (0, 0.2, -1), 60))
    for cx in (DRV, 0.44):  # moulded ribs under the feet
        for i in range(13):
            y = 0.36 + i * 0.026
            o.append(box((0.30, 0.009, 0.006), T((cx, y, floor_z(cx, y) + 0.001)) @ R(0 if y < 0.64 else 22, "X"), "FloorRubber", 0, "-z"))
    for s in (-1, 1):  # sill covers and kick panels with an air grille
        o.append(box((0.075, 1.16, 0.010), T((s * 0.793, 0.385, 0.580)), "Steel", 0.003, "-z"))
        k = [(s * 0.792, y, z) for y, z in ((0.70, 0.590), (0.965, 0.590), (0.965, 0.90), (0.70, 0.90))]
        o.append(facing(soft(k, [(0, 1, 2, 3)], "PlasticTan"), lambda p, s=s: V((-s, 0, 0))))
        for i in range(5):
            o.append(box((0.004, 0.085, 0.006), T((s * 0.790, 0.845, 0.715 + i * 0.014)), "PlasticBlack", 0))
    emit("Floor", o)
    inner = sheet([[(x, 0.972, z) for x in (-0.80, 0.80)] for z in (0.84, 1.13)], "Void", (0, -1, 0))
    outer = sheet([[(x, 0.985, floor_z(x, 0.97) - 0.014) for x in xs], [(x, 0.985, 1.150) for x in xs]], "Paint", (0, 1, 0))
    emit("Firewall", inner, outer)


def pedals():
    for name, x, w, h, y, z in (("PedalClutch", -0.545, 0.066, 0.054, 0.690, 0.722), ("PedalBrake", -0.420, 0.078, 0.054, 0.690, 0.722), ("PedalGas", -0.285, 0.048, 0.118, 0.745, 0.690)):
        f = to_driver((x, y, z), 30)
        o = [box((w, h, 0.012), f, "Rubber", 0.004)]
        n = 4 if h < 0.1 else 7
        for k in range(n):
            o.append(box((w * 0.82, 0.0035, 0.003), f @ T((0, (k - (n - 1) / 2) * 0.0125, 0.0068)), "Rubber", 0, "-z"))
        o.append(quad(0.014, 0.010, f @ T((w * 0.36, -h * 0.36, 0.0064)), "Steel"))  # worn through at one corner
        top = V((x, 0.810, 0.985))
        o.append(tube([f @ V((0, 0.0, -0.006)), f @ V((0, 0.012, -0.050)), (x, y + 0.085, z + 0.10), top], 0.0085, "PlasticBlack", 6, 8, flat=1.6))
        emit(name, o, pivot=top, axis="x")
    # Foot-operated parking brake, far left
    x = -0.715
    f = to_driver((x, 0.700, 0.760), 26)
    top = V((x, 0.800, 0.930))
    o = [box((0.056, 0.048, 0.011), f, "Rubber", 0.004)]
    o += [box((0.046, 0.0035, 0.003), f @ T((0, (k - 1) * 0.013, 0.0064)), "Rubber", 0.0008, "-z") for k in (0, 2)]
    o.append(text("P", 0.018, f @ T((0, 0, 0.0062)), "DialWhite"))
    o.append(tube([f @ V((0, 0, -0.005)), (x, 0.755, 0.790), top], 0.008, "Steel", 6, 5))
    emit("Handbrake", o, pivot=top, axis="x", use="handbrake")


def levers():
    def boot(c, r, h, squash=1.0):
        rows = [(r * 1.25, -0.004), (r * 1.25, 0.004), (r, 0.007), (r * 0.90, h * 0.25), (r * 0.96, h * 0.32), (r * 0.62, h * 0.52), (r * 0.68, h * 0.60), (r * 0.38, h * 0.80), (r * 0.42, h * 0.86), (r * 0.20, h)]
        return lathe(rows, T(c) @ Matrix.Diagonal((1, squash, 1, 1)), "Rubber", 14, 50)

    b = V((-0.005, 0.480, 0.746))
    o = [boot(b, 0.066, 0.085, 1.15)]
    for i in range(6):
        a = i * math.pi / 3 + 0.3
        o.append(lathe([(0.0055, 0), (0.0045, 0.0025), (0, 0.003)], T(b + V((math.cos(a) * 0.074, math.sin(a) * 0.085, 0.004))), "Chrome", 6))
    path = [b + V(p) for p in ((0, 0, 0.05), (0, -0.010, 0.095), (-0.012, -0.075, 0.185), (-0.020, -0.120, 0.250), (-0.022, -0.140, 0.287))]
    kf = look(path[-1], path[-1] - path[-2], (0, 1, 0))
    lever = [tube(path, 0.0075, "Chrome", 8, 9)]
    lever.append(lathe([(0.0105, -0.012), (0.0125, 0.0), (0.0195, 0.010), (0.0245, 0.022), (0.0255, 0.032), (0.0235, 0.042), (0.0175, 0.0485), (0.0165, 0.0480), (0, 0.0490)], kf, "WheelRim", 18, 60))
    t = kf @ T((0, 0, 0.0494))
    for w, h, x in ((0.0007, 0.012, -0.008), (0.0007, 0.012, 0), (0.0007, 0.012, 0.008), (0.0167, 0.0007, 0)):
        lever.append(quad(w, h, t @ T((x, 0, 0)), "DialWhite"))
    for i, (p, q) in enumerate(("12", "34", "5R")):
        lever.append(text(p, 0.0058, t @ T((-0.008 + 0.008 * i, 0.0092, 0)), "DialWhite"))
        lever.append(text(q, 0.0058, t @ T((-0.008 + 0.008 * i, -0.0092, 0)), "DialWhite"))
    emit("GearLever", lever, pivot=b, axis="x", use="gear")
    c = V((0.128, 0.475, 0.735))
    o.append(boot(c, 0.040, 0.060, 1.35))
    p = [c + V((0, 0, 0.04)), c + V((0.004, -0.03, 0.10)), c + V((0.008, -0.095, 0.165))]
    ball = lathe([(0.009, -0.010), (0.0125, 0.004), (0.0175, 0.018), (0.0175, 0.028), (0.012, 0.036), (0, 0.038)], look(p[-1], p[-1] - p[-2], (0, 1, 0)), "LampRed", 14, 60)
    emit("TransferLever", tube(p, 0.0065, "Chrome", 8, 7), ball, pivot=c, axis="x", use="fourwheel")
    f = T((0.128, 0.575, 0.7505)) @ R(4, "X")
    o.append(box((0.072, 0.052, 0.003), f, "PlasticBlack", 0.001))
    for i, name in enumerate(("4L", "N", "4H", "2H")):
        o.append(text(name, 0.0110, f @ T((0, 0.0175 - i * 0.0117, 0.0018)), "DialWhite"))
    emit("LeverBoots", o)


def upper_trim():
    rows = []
    for j in range(9):
        t = j / 8
        rows.append([(0.692 * u, 0.548 - 0.795 * t - (0.03 * u * u if j == 0 else 0), 1.700 + 0.046 * (1 - u**4) * (1 - (2 * t - 1) ** 6)) for u in [-1 + i / 5 for i in range(11)]])
    seam = tube([(0.69 * u, 0.15, 1.7435 - 0.046 * u**4) for u in (-0.98, -0.8, -0.5, 0, 0.5, 0.8, 0.98)], 0.003, "Headliner", 4)
    emit("Headliner", sheet(rows, "Headliner", (0, 0, -1), 60), seam)
    # Painted rails: over the doors, down the lock posts, across the screen top, round the rear window
    p = []
    for s in (-1, 1):
        p.append(sheet([[(s * x, y, z) for y in (0.55, 0.15, -0.25)] for x, z in ((0.690, 1.703), (0.700, 1.672), (0.722, 1.668))], "Paint", (-s, 0, -0.5), 60))
        p.append(sheet([[(s * x, y, z) for z in (0.60, 1.15)] for x, y in ((0.800, -0.196), (0.790, -0.282))], "Paint", (-s, 0, 0)))
        q = [[(s * (0.822 - 0.105 * t - 0.02 * t * t), -0.190, 1.15 + 0.53 * t), (s * (0.808 - 0.105 * t - 0.02 * t * t), -0.225 + 0.02 * t, 1.15 + 0.53 * t), (s * (0.660 - 0.02 * t), -0.283 + 0.050 * t, 1.15 + 0.55 * t)] for t in (0, 0.33, 0.66, 1)]
        p.append(sheet(q, "Paint", (-s, 1, 0), 60))
    us = (-1, -0.5, 0, 0.5, 1)
    p.append(sheet([[screen(u, 0.985) + V((0, -0.012, -0.004)) for u in us], [V((0.692 * u, 0.560 - 0.03 * u * u, 1.690)) for u in us], [V((0.692 * u, 0.545 - 0.03 * u * u, 1.704)) for u in us]], "Paint", (0, -0.6, -1), 60))
    hole = [(a, b + 1.413) for a, b in rrect(1.22, 0.350, 0.04, 3)]
    p.append(panel(lambda x, z: V((x, rear_y(z) + 0.024, z)), [(-0.67, 1.15), (0.67, 1.15), (0.65, 1.70), (-0.65, 1.70)], "Paint", holes=[hole], want=(0, 1, 0), hem=(0.001, 0.001), hole_hem=(0.003, 0.028)))
    p.append(sheet([[(x, -0.284, z) for x in (-0.80, 0.80)] for z in (0.58, 1.16)], "PlasticTan", (0, 1, 0)))
    emit("CabTrim", p)
    for s in (-1, 1):  # visors, with the warning card on the driver's
        f = T((s * 0.345, 0.478, 1.676)) @ R(-14, "X")
        v = [loft([[(a * k, b * k2, z) for a, b in rrect(0.400, 0.158, 0.028, 2)] for z, k, k2 in ((-0.009, 0.975, 0.94), (-0.004, 1, 1), (0.004, 1, 1), (0.009, 0.975, 0.94))], "Headliner", frame=f, angle=70)]
        v.append(tube([f @ V((-s * 0.19, 0.072, 0)), f @ V((s * 0.205, 0.072, 0)), f @ V((s * 0.235, 0.085, 0.018))], 0.0045, "Chrome", 6, smooth=False))
        v.append(box((0.030, 0.022, 0.012), f @ T((s * 0.235, 0.085, 0.018)), "Chrome", 0.003))
        v.append(box((0.018, 0.018, 0.020), f @ T((-s * 0.190, 0.076, 0.006)), "PlasticBlack", 0.004))
        if s < 0:
            g = f @ T((0.045, 0.012, -0.0096)) @ R(180, "X")
            v += [quad(0.150, 0.062, g, "Sticker"), quad(0.150, 0.014, g @ T((0, 0.024, 0.0003)), "LampRed"), text("CAUTION", 0.012, g @ T((0, 0.0238, 0.0006)), "Sticker")]
            for i, t in enumerate(("AVOID SHARP TURNS.", "ALWAYS WEAR YOUR BELT.")):
                v.append(text(t, 0.0088, g @ T((0, 0.003 - i * 0.016, 0.0004)), "Void"))
        emit("Visor_" + ("L" if s < 0 else "R"), v, pivot=f @ V((0, 0.072, 0)), axis="x", use="visor", open_deg=95)
    f = T((0, -0.105, 1.7425)) @ R(180, "X")
    emit("DomeLampBase", ring(rrect(0.134, 0.074, 0.012, 2), rrect(0.112, 0.052, 0.008, 2), 0.010, f, "Chrome", 0.003, 0.0), box((0.012, 0.007, 0.006), f @ T((0.045, 0, 0.018)), "PlasticBlack", 0.0015))
    emit("LampDome", ribbed(0.114, 0.054, f, "LampDome", 10, 0.0025, 0.014), use="dome")
    f = to_driver((0.0, 0.468, 1.560), -6, 18)  # mirror on its glued button
    m = [loft([[(a * k, b * k, z) for a, b in rrect(0.256, 0.064, 0.024, 3)] for z, k in ((0.004, 0.97), (0.000, 1.0), (-0.010, 1.0), (-0.022, 0.88), (-0.027, 0.60))], "PlasticBlack", frame=f, angle=60), plate(rrect(0.244, 0.053, 0.020, 3), 0.0008, f @ T((0, 0, 0.0042)), "Mirror", 0.0003)]
    a = screen(0, 0.80) + V((0, -0.009, -0.006))
    emit("RearMirrorStalk", tube([f @ V((0, 0, -0.024)), f @ V((0, 0.010, -0.040)), a + V((0, -0.014, -0.010)), a], [0.009, 0.006, 0.006, 0.012], "PlasticBlack", 8, 7))
    emit("RearMirror", m, pivot=f @ V((0, 0, -0.028)), axis="z", use="mirror")
    h = [tube([(s * 0.700, -0.200, 1.62), (s * 0.670, -0.195, 1.612), (s * 0.664, -0.195, 1.592), (s * 0.676, -0.195, 1.580)], 0.004, "Chrome", 6, 7) for s in (-1, 1)]
    p0, p1 = V((0.785, 0.800, 1.300)), V((0.728, 0.640, 1.500))  # passenger's grab handle on the pillar
    n = V((-0.5, -0.45, -0.1))
    h.append(tube([p0, p0 + n * 0.055 + (p1 - p0) * 0.1, p0.lerp(p1, 0.5) + n * 0.065, p1 + n * 0.055 - (p1 - p0) * 0.1, p1], [0.012, 0.0095, 0.0095, 0.0095, 0.012], "PlasticBlack", 8, 13))
    emit("CabHardware", h)


def under_dash():
    """Heater box, blower and wiring above the passenger's feet."""
    o = [box((0.40, 0.165, 0.20), T((0.40, 0.880, 0.860)), "PlasticBlack", 0.012), box((0.17, 0.13, 0.13), T((0.150, 0.880, 0.905)), "PlasticBlack", 0.02)]
    o.append(lathe([(0.075, 0), (0.075, 0.035), (0.060, 0.045), (0.020, 0.048), (0, 0.048)], look((0.46, 0.80, 0.865), (0, -1, 0)), "PlasticBlack", 18))
    for i in range(4):
        o.append(bolt((0.23 + 0.11 * i, 0.796, 0.775), (0, -1, 0), 0.006, 0.004))
    o.append(tube([(-0.20, 0.86, 0.835), (0.05, 0.80, 0.800), (0.30, 0.79, 0.815), (0.62, 0.85, 0.830), (0.78, 0.93, 0.85)], 0.009, "Rubber", 6, 12))
    o.append(tube([(-0.76, 0.93, 0.86), (-0.55, 0.88, 0.835), (-0.25, 0.90, 0.850)], 0.008, "Rubber", 6, 12))
    o.append(box((0.11, 0.025, 0.07), T((-0.66, 0.90, 0.850)), "PlasticBlack", 0.003))
    emit("UnderDash", o)


def signs_of_life():
    """A parking ticket and pen in the dash tray, a little straw on the mat."""
    f = T((0.42, 0.780, 1.1520)) @ R(11, "Z") @ R(-1, "X")
    o = [sheet([[f @ V((x, y, 0.0022 * math.sin(x * 32) + (0.006 if y > 0 and x > 0.05 else 0))) for x in (-0.075, -0.04, 0, 0.04, 0.075)] for y in (-0.037, 0, 0.037)], "Ticket", (0, 0, 1))]
    o.append(quad(0.112, 0.011, f @ T((-0.012, 0.025, 0.0062)), "PlateGreen"))
    o.append(text("NOTICE OF PARKING VIOLATION", 0.0066, f @ T((-0.012, 0.0248, 0.0068)), "Sticker"))
    for i in range(4):
        o.append(quad(0.090 - 0.018 * (i % 3), 0.0012, f @ T((-0.022, 0.010 - i * 0.010, 0.0045)), "Void"))
    g = T((0.28, 0.745, 1.1535)) @ R(100, "Z") @ R(90, "X")
    o.append(lathe([(0, 0), (0.0012, 0.002), (0.0038, 0.014), (0.0040, 0.105), (0.0044, 0.106), (0.0044, 0.140), (0, 0.142)], g, ["Steel", "Steel", "Ticket", "LampBlue", "LampBlue", "LampBlue"], 8))
    rng = random.Random(3)
    for _ in range(14):
        x, y = rng.uniform(-0.62, -0.25), rng.uniform(0.36, 0.60)
        o.append(box((0.0014, rng.uniform(0.012, 0.03), 0.0012), T((x, y, floor_z(x, y) + 0.0045)) @ R(rng.uniform(0, 180), "Z"), "Straw", 0, "-z"))
    emit("SmallThings", o)


def inside_cab():
    dashboard()
    instrument_box()
    switches()
    centre_stack()
    steering()
    bench()
    doors()
    floor()
    pedals()
    levers()
    upper_trim()
    under_dash()
    signs_of_life()
