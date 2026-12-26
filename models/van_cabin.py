"""The cab: one wide hooded pod for dials, radio and heater, a parcel shelf, two bucket seats and the engine cover."""
import math
import random

from van_body import front_door
from van_front import handle, mirror, ribbed_lens
from van_wear import door_wear
from van_kit import *  # noqa: F403
from van_shape import *  # noqa: F403

DRV = -0.47
CAB_F = 0.625  # floor
RIGHT = V((1, 0, 0))
END = 0.845  # half width of the dashboard
POD_X = (-0.735, 0.141)
FACE = [(1.098, 1.184), (1.092, 1.100), (1.082, 1.020), (1.084, 0.985), (1.100, 0.962), (1.135, 0.948), (1.240, 0.940)]


def face_at(x, z, lift=0.0):
    y = 1.092 + (z - 1.100) * 0.071 if z > 1.10 else 1.082 + (z - 1.02) * 0.125
    return to_driver((x, y - lift, z), 6)


def curved_slab(xs, prof, mat, angle=55):
    """Moulding whose section may change along x. prof(x) gives (y, z) points; the ends are closed."""
    loops = [[V((x, a, b)) for a, b in prof(x)] for x in xs]
    o = loft(loops, mat, closed=False, angle=angle)
    k, m = len(loops[0]) // 2, (len(xs) - 1) // 2
    c = sum(loops[m], V((0, 0, 0))) / len(loops[0])
    i = m * (len(loops[0]) - 1) + k
    if o.n[i][0].dot(sum((o.v[j] for j in o.f[i]), V((0, 0, 0))) / 4 - c) < 0:
        o = o.flipped()
    for l, d in ((loops[0], -1), (loops[-1], 1)):
        o.add(flat(l, mat, (d, 0, 0)))
    return o


# ---------------------------------------------------------------- dashboard
def dashboard():
    def pad(x):
        g = screen(max(-1, min(1, x / 0.845)), 0).y - 0.024
        k = step(0.13, 0.30, x) * 0.022  # lower ahead of the passenger
        d = 0.125 if POD_X[0] < x < POD_X[1] else 0.0  # stops short behind the pod
        return [(g, 1.228), (g - 0.10, 1.240 - k * 0.4), (1.24, 1.246 - k), (1.13 + d * 0.8, 1.242 - k), (1.092 + d, 1.231 - k), (1.076 + d, 1.212 - k), (1.078 + d, 1.194 - k * 0.6), (1.100 + d, 1.184 - k * 0.3)]

    e = 1e-4  # three pieces, parted under the pod, so the cut-back does not shade the rest
    top_ = [curved_slab(xs, pad, "PadDark") for xs in ((-END, POD_X[0] - e), (POD_X[0] + e, -0.4, 0.0, POD_X[1] - e), (POD_X[1] + e, 0.19, 0.24, 0.30, 0.55, END))]
    slots = []
    for i in range(22):  # demister slots along the foot of the glass
        x = -0.68 + i * 0.0648
        slots.append(quad(0.050, 0.013, T((x, screen(x / 0.845, 0).y - 0.095, 1.2425 - 0.0045 * step(0.13, 0.30, x))) @ R(-3, "X"), "Void"))
    emit("DashPad", top_, slots)
    surf, s = along(FACE)
    hole = lambda x, z, w, h, r: [(a + x, b + (1.184 - z) * 1.004) for a, b in rrect(w, h, r, 2)]  # noqa: E731
    holes = [hole(0.530, 1.128, 0.420, 0.064, 0.012), hole(0.530, 1.034, 0.420, 0.112, 0.012), hole(-0.790, 1.135, 0.068, 0.078, 0.006), hole(0.232, 1.128, 0.080, 0.070, 0.006), hole(0.795, 1.128, 0.068, 0.070, 0.006)]
    f = panel(surf, [(-END, 0.0), (POD_X[0], 0.0), (POD_X[0], 0.068), (POD_X[1], 0.068), (POD_X[1], 0.0), (END, 0.0), (END, s[-1]), (-END, s[-1])], "PlasticTan", holes=holes, rows=s[1:-1], cols=[-0.4, 0.1], want=(0, -1, 0), hem=(0.001, 0.02), hole_hem=(0.003, 0.025))
    for sx in (-1, 1):
        f.add(flat([(sx * END, a, b) for a, b in FACE + [(1.40, 0.94), (1.40, 1.19)]], "PlasticTan", (sx, 0, 0)))
    emit("Dash", f)
    # Open shelf: rubber-lined tray with a rolled lip
    x0, x1, z0, z1, yb = 0.322, 0.738, 1.0985, 1.158, 1.300
    tray = [flat([(x0, 1.10, z0), (x1, 1.10, z0), (x1, yb, z0), (x0, yb, z0)], "FloorRubber", (0, 0, 1)), flat([(x0, 1.10, z1), (x1, 1.10, z1), (x1, yb, z1), (x0, yb, z1)], "Void", (0, 0, -1)), flat([(x0, yb, z0), (x1, yb, z0), (x1, yb, z1), (x0, yb, z1)], "PlasticBlack", (0, -1, 0))]
    for x, d in ((x0, 1), (x1, -1)):
        tray.append(flat([(x, 1.10, z0), (x, yb, z0), (x, yb, z1), (x, 1.10, z1)], "PlasticBlack", (d, 0, 0)))
    tray.append(tube([(x0 + 0.004, 1.088, z0 + 0.002), (x1 - 0.004, 1.088, z0 + 0.002)], 0.0055, "PlasticTan", 6))
    emit("Shelf", tray)
    for x, z, w, h in ((-0.790, 1.135, 0.062, 0.072), (0.232, 1.128, 0.074, 0.064), (0.795, 1.128, 0.062, 0.064)):
        emit("Vent", vent(w, h, face_at(x, z, 0.002), 4))
    q = face_at(0.530, 1.034)
    lid = [plate(rrect(0.416, 0.108, 0.011, 3), 0.010, q @ T((0, 0, -0.007)), "PlasticTan", 0.003)]
    lid += [box((0.33, 0.0025, 0.003), q @ T((0, y, 0.0035)), "PlasticTan", 0.001, "-z") for y in (-0.034, -0.026, -0.018)]
    lid.append(box((0.086, 0.024, 0.010), q @ T((0, 0.030, 0.006)), "PlasticBlack", 0.003, "-z"))
    lid.append(quad(0.074, 0.011, q @ T((0, 0.0265, 0.0115)), "Void"))
    emit("Glovebox", lid, pivot=q @ V((0, -0.054, 0)), axis="x", use="glovebox", open_deg=70)
    emit("DashUnder", quad(0.45, 0.14, q @ T((0, 0, -0.024)), "Void"), flat([(-END, 1.23, 0.940), (END, 1.23, 0.940), (END, 1.42, 0.940), (-END, 1.42, 0.940)], "Void", (0, 0, -1)))


POD = to_driver((-0.297, 1.056, 1.2135), 3)


def pod():
    """Hood shared by dials and controls. Its top falls away towards the passenger."""
    pts = [(-0.448, -0.100), (0.448, -0.100), (0.452, 0.045), (0.330, 0.112), (-0.425, 0.128), (-0.452, 0.096)]
    ins = [(-0.430, -0.082), (0.432, -0.082), (0.434, 0.036), (0.322, 0.094), (-0.414, 0.109), (-0.434, 0.084)]
    r = [0.024, 0.020, 0.030, 0.060, 0.030, 0.024]
    out, inn = rounded(pts, r, 3), rounded(ins, [a * 0.8 for a in r], 3)
    shell = ring(out, inn, 0.170, POD @ T((0, 0, -0.170)), "PadDark", 0.007, 0.0, inside="PlasticBlack")
    stitch = []  # a stitched seam along the front of the hood
    top_ = [V(p) for p in out if p[1] > 0.02]
    for a, b in zip(top_, top_[1:]):
        L = (b - a).length
        for i in range(int(L / 0.016)):
            p = a + (b - a) * ((i + 0.5) * 0.016 / L)
            d = (b - a).normalized()
            n = V((-d.y, d.x))
            n = V((*(n if n.dot(p) > 0 else -n), 0))
            c = V((*p, -0.020)) + n * 0.0006
            stitch.append(flat([POD @ (c + V((*d, 0)) * i + V((0, 0, j))) for i, j in ((-0.0048, -0.0008), (0.0048, -0.0008), (0.0048, 0.0008), (-0.0048, 0.0008))], "Welt", POD.to_3x3() @ n))
    emit("Pod", shell, stitch, patch(inn, POD @ T((0, 0, -0.165)), "Void"), patch([(-x, y) for x, y in reversed(out)], POD @ T((0, 0, -0.1695)) @ R(180, "Y"), "PadDark"))  # closed at the back: it shows through the windscreen


def mark(o, fr, r, deg, ln, wide, m):
    a = math.radians(deg)
    d = r - ln / 2
    o.append(quad(wide, ln, fr @ T((math.cos(a) * d, math.sin(a) * d, 0.0006)) @ R(deg - 90, "Z"), m))


def needle(name, fr, L, top_, start, sweep, w=0.0019):
    """Modelled at zero. axis_dir points into the dial, so a positive turn climbs the scale."""
    b = [(-w, -L * 0.18, 0), (w, -L * 0.18, 0), (w * 0.45, L, 0), (-w * 0.45, L, 0), (0, -L * 0.18, 0.0012), (0, L, 0.0006)]
    n = soft(b, [(0, 4, 5, 3), (4, 1, 2, 5), (0, 1, 4)], "Needle", 20).moved(fr @ T((0, 0, 0.0040)) @ R(start - 90, "Z"))
    cap = lathe([(L * 0.15 + 0.0015, 0), (L * 0.15 + 0.0010, 0.004), (0, 0.0048)], fr @ T((0, 0, 0.0036)), "PlasticBlack", 12)
    emit(name, facing(n, lambda p: out_of(fr)), cap, pivot=fr.translation, axis="z", axis_dir=-out_of(fr), sweep=float(sweep), top=float(top_))


def dials():
    g = to_driver((-0.478, 1.118, 1.206), 12)
    o = [plate(rrect(0.505, 0.180, 0.010, 2), 0.004, g @ T((0, 0, -0.0055)), "PlasticBlack", 0.001)]
    # Three recessed windows in a grained panel, edged in thin silver
    for x, y, w, h in ((-0.040, 0.0095, 0.150, 0.146), (0.106, 0.0095, 0.124, 0.146), (-0.177, 0.0, 0.106, 0.165), (0.2105, 0.0, 0.074, 0.165)):
        q = g @ T((x, y, 0))
        o.append(quad(w, h, q, "DialFace"))
        o.append(ring(rrect(w + 0.006, h + 0.006, 0.006, 1), rrect(w, h, 0.004, 1), 0.0035, q @ T((0, 0, -0.001)), "Steel", 0.0008))

    def ticks(fr, r, top_, major, minor, num, start, sweep, red=None):
        for i in range(int(round(top_ / minor)) + 1):
            val = i * minor
            deg = start - sweep * val / top_
            big = abs(val / major - round(val / major)) < 1e-6
            mark(o, fr, r, deg, 0.0095 if big else 0.0052, 0.0017 if big else 0.0009, "Needle" if red and val >= red else "DialWhite")
            if big:
                k, a = r - 0.0095 - num * 0.80, math.radians(deg)
                o.append(text(f"{val:g}", num, fr @ T((math.cos(a) * k, math.sin(a) * k, 0.0007)), "DialWhite", res=2, bold=0.0001))

    a = g @ T((-0.040, 0.006, 0.0002))
    ticks(a, 0.0680, 100, 10, 5, 0.0096, 215, 250)
    o.append(text("MPH", 0.0085, a @ T((0, 0.022, 0.0006)), "DialWhite"))
    o.append(quad(0.052, 0.0125, a @ T((0, -0.0300, 0.0005)), "Void"))
    for i, ch in enumerate("1876394"):
        if i == 6:
            o.append(quad(0.0072, 0.0112, a @ T((0.0215, -0.0300, 0.0007)), "DialWhite"))
        o.append(text(ch, 0.0104, a @ T((-0.0215 + i * 0.00717, -0.0303, 0.0009)), "Void" if i == 6 else "DialWhite", res=2))
    needle("SpeedoNeedle", a, 0.054, 100, 215, 250)
    b = g @ T((0.106, 0.006, 0.0002))
    ticks(b, 0.0560, 6, 1, 0.5, 0.0098, 215, 250, 4.5)
    o.append(text("RPM x1000", 0.0066, b @ T((0, -0.0270, 0.0006)), "DialWhite"))
    needle("TachoNeedle", b, 0.044, 6, 215, 250)
    small = (("FuelNeedle", -0.177, 0.041, "FUEL", ("E", "F"), 1), ("TempNeedle", -0.177, -0.041, "TEMP", ("C", "H"), 1), ("OilNeedle", 0.2105, 0.041, "OIL", ("0", "60"), 60), ("VoltsNeedle", 0.2105, -0.041, "VOLTS", ("8", "18"), 10))
    for name, x, y, label_, names, top_ in small:
        w = 1.0 if x < 0 else 0.76
        q = g @ T((x, y - 0.018, 0.0002))
        for i in range(9):
            big = i % 4 == 0
            hot = (i > 6 and label_ == "TEMP") or (i < 1 and label_ in ("OIL", "FUEL"))
            mark(o, q, 0.0440 * w, 135 - 11.25 * i, 0.0075 if big else 0.0045, 0.0016 if big else 0.0008, "Needle" if hot else "DialWhite")
        for n, t in zip(names, (147, 33)):
            t = math.radians(t)
            o.append(text(n, 0.0090, q @ T((math.cos(t) * 0.0440 * w, math.sin(t) * 0.0385 * w, 0.0006)), "DialWhite", bold=0.0001))
        o.append(text(label_, 0.0072, q @ T((0, 0.0125, 0.0006)), "DialWhite"))
        needle(name, q, 0.036 * w, top_, 135, 90, 0.0015)
    # Fuel pump mark: filler on the left
    q = g @ T((-0.1385, 0.0755, 0.0004))
    o.append(flat([q @ V(p) for p in ((-0.0035, 0, 0), (0.0025, 0.0035, 0), (0.0025, -0.0035, 0))], "DialWhite", out_of(q)))
    # Warning lamps in a strip under the two big dials, each its own part so the game can light it
    lamps = (("LampDashLeft", "LampGreen", "", -0.104), ("LampDashBrake", "LampRed", "BRAKE", -0.062), ("LampDashCharge", "LampRed", "CHG", -0.018), ("LampDashBeam", "LampBlue", "BEAM", 0.026), ("LampDashOil", "LampRed", "OIL", 0.070), ("LampDashRight", "LampGreen", "", 0.146))
    for name, m, t, x in lamps:
        q = g @ T((x, -0.0765, 0.0006))
        if not t:
            k = -1 if "Left" in name else 1
            v = [(-0.007 * k, 0.0025, 0), (0.0, 0.0025, 0), (0.0, 0.0065, 0), (0.0085 * k, 0, 0), (0.0, -0.0065, 0), (0.0, -0.0025, 0), (-0.007 * k, -0.0025, 0)]
            emit(name, facing(soft(v, [tuple(range(7))], m).moved(q), lambda p: out_of(q)))  # noqa: B023
        else:
            emit(name, quad(0.036, 0.0125, q, m))
            o.append(text(t, 0.0076, q @ T((0, 0, 0.0006)), "Void"))
    emit("DialFaces", o)


def controls():
    """Radio over heater, turned towards the driver at the right end of the pod."""
    f = to_driver((-0.040, 1.112, 1.2150), 8, -13)
    o = [plate(rounded([(-0.166, -0.093), (0.166, -0.093), (0.166, 0.030), (0.062, 0.088), (-0.166, 0.088)], 0.006, 2), 0.004, f @ T((0, 0, -0.004)), "PlasticBlack", 0.001)]
    r = f @ T((-0.032, 0.032, 0.0))
    p = [plate(rrect(0.226, 0.062, 0.004, 2), 0.007, r, "PlasticBlack", 0.0015)]
    p.append(quad(0.092, 0.017, r @ T((0.030, 0.0175, 0.0074)), "Lcd"))
    p.append(text("98.3", 0.0150, r @ T((0.022, 0.0175, 0.0078)), "Void", bold=0.0003))
    p.append(text("FM 1", 0.0062, r @ T((0.060, 0.0205, 0.0078)), "Void"))
    p.append(quad(0.104, 0.0145, r @ T((0.030, -0.0035, 0.0074)), "Void"))  # cassette slot and its flap
    p.append(box((0.100, 0.0110, 0.002), r @ T((0.030, -0.0015, 0.0080)) @ R(-14, "X"), "PlasticBlack", 0.0005))
    for i in range(6):
        k = r @ T((-0.0125 + i * 0.0170, -0.0215, 0.0085))
        p.append(box((0.0150, 0.0085, 0.006), k, "PlasticGrey", 0.0012, "-z"))
        p.append(text(str(i + 1), 0.0058, k @ T((0, 0, 0.0033)), "DialWhite"))
    for s_, name, use, x in ((-1, "RadioVolume", "radio", -0.082), (1, "RadioTuner", "tuner", -0.045)):
        k = r @ T((x, 0.006, 0.007)) @ R(s_ * 35, "Z")
        emit(name, knob(0.0150 if s_ < 0 else 0.0125, 0.015, k, n=10), pivot=k.translation, axis="z", axis_dir=-out_of(k), sweep=270.0, use=use)
    p += [text("VOL", 0.0055, r @ T((-0.082, -0.0185, 0.0073)), "DialWhite"), text("TUNE", 0.0055, r @ T((-0.045, -0.0185, 0.0073)), "DialWhite"), text("CASSETTE", 0.0050, r @ T((0.030, 0.0285, 0.0073)), "DialWhite")]
    emit("Radio", p, use="radio")
    h = f @ T((-0.032, -0.041, 0.0))  # heater: two slides and a fan knob
    o.append(plate(rrect(0.226, 0.062, 0.004, 2), 0.0015, h, "DialFace", 0.0005))
    for y, k, name, use in ((0.013, -0.46, "HeaterMode", "mode"), (-0.013, -0.46, "HeaterTemp", "temp")):  # both start at the left end
        o.append(quad(0.142, 0.0042, h @ T((-0.032, y, 0.0018)), "Void"))
        q = h @ T((-0.032 + k * 0.14, y, 0.008))
        emit(name, box((0.0085, 0.017, 0.018), q, "PlasticGrey", 0.002, "-z"), quad(0.0014, 0.013, q @ T((0, 0, 0.0094)), "DialWhite"), pivot=q.translation, axis="x", axis_dir=q.to_3x3() @ RIGHT, move="slide", travel=0.13, use=use)
    for i, t in enumerate(("DEF", "MIX", "VENT", "BI-LEV", "FLOOR")):
        o.append(text(t, 0.0060, h @ T((-0.095 + i * 0.0315, 0.0245, 0.0018)), "DialWhite"))
    for i in range(8):
        o.append(quad(0.0138, 0.0024, h @ T((-0.081 + i * 0.0140, -0.0225, 0.0018)), "LampBlue" if i < 4 else "LampRed"))
    q = h @ T((0.078, -0.002, 0.0015)) @ R(40, "Z")
    emit("HeaterFan", knob(0.0140, 0.014, q, n=10), pivot=q.translation, axis="z", axis_dir=-out_of(q), sweep=126.0, use="fan")
    for i, t in enumerate(("0", "1", "2", "3", "4")):
        a = math.radians(130 - i * 31.5)
        o.append(text(t, 0.0066, h @ T((0.078 + math.cos(a) * 0.0205, -0.002 + math.sin(a) * 0.0205, 0.0018)), "DialWhite"))
    # Column of switches at the right-hand end
    for i, (t, name, use) in enumerate((("CARGO", "CargoSwitch", "dome"), ("AUX", "AuxSwitch", "aux"), ("HAZARD", "Hazard", "hazard"))):
        q = f @ T((0.127, 0.030 - i * 0.045, 0.0))
        o.append(ring(rrect(0.040, 0.032, 0.004, 1), rrect(0.034, 0.026, 0.003, 1), 0.002, q, "PlasticBlack", 0.0006))
        m = "LampRed" if use == "hazard" else "PlasticGrey"
        kw = dict(move="slide", travel=0.004) if use == "hazard" else {}
        emit(name, box((0.032, 0.024, 0.010), q @ T((0, 0, 0.003)) @ R(0 if use == "hazard" else 9, "X"), m, 0.002, "-z"), pivot=q.translation, axis="x" if use != "hazard" else "z", use=use, **({} if use != "hazard" else dict(axis_dir=-out_of(q), **kw)))
        o.append(text(t, 0.0062, q @ T((0, -0.0215, 0.0006)), "DialWhite"))
    # Unit card in the corner of the panel
    emit("HeaterPanel", o)


def switches():
    o = []
    for x, z, t, name, use in ((-0.735, 1.062, "LIGHTS", "LightSwitch", "lights"), (-0.672, 1.062, "DIM", "DimKnob", "dimmer")):
        f = face_at(x, z, 0.001)
        o.append(lathe([(0.021, 0), (0.021, 0.003), (0.014, 0.005), (0.010, 0.005)], f, "PlasticBlack", 16))
        o.append(text(t, 0.0082, face_at(x, z - 0.031, 0.0012), "DialWhite"))
        emit(name, cyl(f @ V((0, 0, 0)), f @ V((0, 0, 0.016)), 0.0045, "Steel", 6, False), knob(0.0145 if use == "lights" else 0.011, 0.015, f @ T((0, 0, 0.013)), n=10), pivot=f.translation, axis="z", axis_dir=-out_of(f), use=use)
    for x, t, use in ((-0.800, "HOOD", "bonnet"), (-0.735, "BRAKE", "handbrake")):
        f = to_driver((x, 1.108, 0.947), 0)
        emit("Pull" + t.title(), box((0.050, 0.022, 0.020), f @ T((0, -0.006, 0.004)), "PlasticBlack", 0.004), text(t, 0.0095, f @ T((0, -0.006, 0.0145)), "DialWhite"), pivot=f.translation, axis="z", axis_dir=out_of(f), move="slide", travel=0.03, use=use)
    # Ashtray, lighter and 12 V socket below the radio
    a = face_at(-0.055, 1.052)
    emit("Ashtray", plate(rrect(0.128, 0.050, 0.006, 2), 0.010, a, "PlasticTan", 0.0025), box((0.054, 0.007, 0.006), a @ T((0, 0.013, 0.012)), "PlasticBlack", 0.0015, "-z"))
    for x, k in ((0.040, 0), (0.092, 1)):
        q = face_at(x, 1.052)
        o.append(lathe([(0.0165, 0), (0.0165, 0.004), (0.013, 0.006), (0.0115, 0.004), (0.0115, -0.004 if k else 0.004)], q, "Chrome", 14))
        if k:
            o.append(lathe([(0.0115, -0.014), (0, -0.014)], q, "Void", 10))
            o.append(text("12V", 0.0080, q @ T((0, -0.025, 0.0008)), "DialWhite"))
        else:
            o.append(lathe([(0.0112, 0.004), (0.0112, 0.014), (0.009, 0.016), (0, 0.016)], q, "PlasticBlack", 12))
    # Route card and unit number, taped up where the last driver could see them
    q = face_at(-0.225, 1.055, 0.0008)
    o += [quad(0.092, 0.056, q, "Sticker"), quad(0.092, 0.013, q @ T((0, 0.0215, 0.0002)), "LampBlue"), text("VAN 14  PELL FALLS", 0.0074, q @ T((0, 0.0213, 0.0004)), "Sticker")]
    for i, t in enumerate(("HEIGHT 6 FT 10 IN", "UNLEADED ONLY")):
        o.append(text(t, 0.0068, q @ T((-0.041, 0.0075 - i * 0.0125, 0.0003)), "Void", "LEFT"))
    emit("SwitchLabels", o)


# ---------------------------------------------------------------- wheel and column
WHEEL = to_driver((DRV, 0.838, 1.232), 40)


def steering():
    f = WHEEL
    Rm, n, k = 0.203, 42, 7
    v, fc = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        out = V((math.cos(a), math.sin(a), 0))
        for j in range(k):
            b = 2 * math.pi * j / k + 0.2
            v.append(out * (Rm + math.cos(b) * 0.0135) + V((0, 0, math.sin(b) * 0.0140)))
    for i in range(n):
        for j in range(k):
            p, q = i * k, ((i + 1) % n) * k
            fc.append((p + j, q + j, q + (j + 1) % k, p + (j + 1) % k))
    o = [soft(v, fc, "WheelRim", 80).moved(f)]
    for ang in (-14, 194):  # two broad drooping spokes, each with a horn button
        a = math.radians(ang)
        d, s = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        rows = []
        for t in (0, 0.25, 0.5, 0.75, 0.92, 1):
            r = 0.055 + (Rm - 0.061) * t
            w = 0.040 - 0.016 * t + 0.008 * step(0.8, 1, t)
            z = 0.022 * (1 - t) ** 1.3 - 0.001
            rows.append([d * r + s * x * w + V((0, 0, z + y * 0.0075)) for x, y in ((-1, 0), (-0.85, 0.8), (-0.3, 1.0), (0.3, 1.0), (0.85, 0.8), (1, 0), (0.7, -0.8), (-0.7, -0.8))])
        o.append(loft(rows, "WheelRim", caps=False, frame=f, angle=65))
    shape = rounded([(-0.082, -0.066), (0.082, -0.066), (0.108, 0.034), (0.084, 0.056), (-0.084, 0.056), (-0.108, 0.034)], 0.020, 3)
    loops = [[V((x * k2, y * k2, z)) for x, y in shape] for z, k2 in ((-0.010, 0.95), (0.016, 1.0), (0.032, 0.97), (0.041, 0.87), (0.045, 0.70), (0.046, 0.0))]
    o.append(loft(loops, "PadDark", caps=False, frame=f, angle=60))
    o.append(ring(rrect(0.118, 0.030, 0.008, 2), rrect(0.112, 0.024, 0.006, 2), 0.0012, f @ T((0, -0.002, 0.0452)), "Steel", 0.0004))
    for s in (-1, 1):  # horn marks
        q = f @ T((s * 0.030, -0.002, 0.0462))
        o.append(flat([q @ V(p) for p in ((-0.007 * s, 0.002, 0), (-0.002 * s, 0.002, 0), (0.006 * s, 0.0065, 0), (0.006 * s, -0.0065, 0), (-0.002 * s, -0.002, 0), (-0.007 * s, -0.002, 0))], "DialWhite", out_of(q)))
    o.append(lathe([(0.046, -0.034), (0.046, -0.006), (0.038, 0.004), (0.02, 0.006)], f, "WheelRim", 18))
    emit("SteeringWheel", o, pivot=f.translation, axis="z", axis_dir=-out_of(f))
    rows = [[V((a * k2, b * k2 - 0.004, z)) for a, b in rrect(0.108, 0.096, 0.030, 3)] for z, k2 in ((-0.034, 0.78), (-0.040, 0.92), (-0.054, 0.98), (-0.160, 1.03), (-0.270, 1.0), (-0.278, 0.90))]
    col = [loft(rows, "PlasticTan", frame=f, angle=45), box((0.1115, 0.0015, 0.215), f @ T((0, -0.008, -0.162)), "Void", 0)]
    col.append(cyl(f @ V((0, 0, -0.27)), f @ V((0, 0, -0.66)), 0.025, "PlasticBlack", 9))
    emit("Column", col)
    # Left stalk: indicators and dipper. Right stalk, set low to clear the gear lever: wipers
    for s, nm, use, dy in ((-1, "StalkLights", "indicator", 0.006), (1, "StalkWipers", "wipers", -0.024)):
        P = lambda x, y, z: f @ V((s * x, dy + y, z))  # noqa: E731,B023
        rod = tube([P(0.048, 0, -0.070), P(0.095, 0.004 * -s, -0.066), P(0.138, 0.010 * -s, -0.058)], [0.0060, 0.0050, 0.0052], "PlasticBlack", 6, 5)
        grip = loft([[V((x, dy + y0 + a, z0 + b)) for a, b in rrect(h, 0.012, 0.005, 2)] for x, y0, z0, h in ((s * 0.132, -0.009 * s, -0.0595, 0.012), (s * 0.140, -0.010 * s, -0.0580, 0.022), (s * 0.184, -0.016 * s, -0.0500, 0.026), (s * 0.194, -0.018 * s, -0.0480, 0.018))], "PlasticBlack", frame=f, angle=50)
        q = f @ T((s * 0.163, dy - 0.013 * s, -0.0465)) @ R(-10, "Y")
        sign = [quad(0.016, 0.0016, q, "DialWhite")] if s > 0 else [flat([q @ V(p) for p in ((-0.002, d * 0.004, 0), (0.004, d * 0.004, 0), (0.001, d * 0.0095, 0))], "DialWhite", out_of(q)) for d in (-1, 1)]
        emit(nm, rod, grip, sign, pivot=P(0.046, 0, -0.070), axis="z", axis_dir=-out_of(f), use=use)
    # Column gear lever: up and out over the right spoke
    b = f @ V((0.046, 0.024, -0.112))
    o = [lathe([(0.016, -0.012), (0.018, 0.0), (0.014, 0.018), (0.009, 0.024)], look(b, f.to_3x3() @ V((1, 0.35, 0.1))), "PlasticBlack", 12)]
    path = [f @ V(p) for p in ((0.046, 0.024, -0.112), (0.095, 0.030, -0.108), (0.170, 0.034, -0.092), (0.230, 0.034, -0.056), (0.256, 0.034, -0.024))]
    o.append(tube(path, 0.0072, "Chrome", 8, 9))
    k = look(path[-1], path[-1] - path[-2])
    o.append(lathe([(0.0085, -0.014), (0.0110, -0.006), (0.0180, 0.008), (0.0205, 0.020), (0.0190, 0.032), (0.0120, 0.040), (0, 0.042)], k, "PlasticBlack", 12, 60))
    emit("GearLever", o, pivot=b, axis="x", use="gear")
    g = f @ T((0.056, -0.012, -0.200)) @ R(90, "Y")
    key = [lathe([(0.0175, -0.004), (0.0175, 0.006), (0.0130, 0.008), (0.0130, 0.011), (0, 0.011)], g, "Chrome", 14)]
    key.append(box((0.0022, 0.0085, 0.022), g @ T((0, 0, 0.020)), "Steel", 0))
    key.append(box((0.0050, 0.024, 0.022), g @ T((0, 0, 0.040)), "PlasticBlack", 0.0020))
    key.append(tube([g @ V((0.0, 0.004 + 0.013 * math.sin(a), 0.058 - 0.013 * math.cos(a))) for a in (2 * math.pi * i / 8 for i in range(9))], 0.0010, "Steel", 3, smooth=False))
    tag = T(g @ V((0.030, 0.0, 0.070))) @ R(10, "X")
    key.append(box((0.003, 0.026, 0.046), tag, "Ticket", 0.001))
    key.append(text("14", 0.016, tag @ T((-0.0020, 0, 0)) @ R(-90, "Z") @ R(90, "X"), "Void", bold=0.0004))
    emit("Ignition", key, pivot=g.translation, axis="x", axis_dir=-out_of(g), sweep=75.0, use="key")


# ---------------------------------------------------------------- seats
def fluted(a, b, n, out, high=0.0085):
    """Points from a to b with n stitched rolls standing off the line towards out."""
    a, b, w = V(a), V(b), V(out).normalized()
    pts = []
    for i in range(n):
        for t, h in ((0.0, 0.0), (0.25, 0.85), (0.75, 0.85)):
            pts.append(a + (b - a) * ((i + t) / n) + w * h * high)
    return pts + [b]


def bucket(x0):
    """High-back seat: cross rolls down the middle, plain padded bolsters, piped edges."""
    H = 0.250
    xs = [-H, -H + 0.011, -H + 0.036, -H + 0.066, -H + 0.070, 0.0, H - 0.070, H - 0.066, H - 0.036, H - 0.011, H]
    sc = [0.80, 0.95, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.95, 0.80]

    def part(head, rolls, tail_, high, wide=lambda p: 1.0):
        """Closed section head + rolls + tail; the bolsters run smooth and stand prouder than the rolls."""
        a, b = rolls[0], rolls[-1]
        prof = [V(p) for p in head] + rolls + [V(p) for p in tail_]
        i0, i1 = len(head), len(head) + len(rolls)
        c = (sum(prof, V((0, 0))) / len(prof))
        w = V(high)
        rows = []
        for x, k in zip(xs, sc):
            side_ = abs(x) > H - 0.068
            row = []
            for i, p in enumerate(prof):
                if i0 <= i < i1:
                    t = (i - i0) / (len(rolls) - 1)
                    if side_:
                        q = a + (b - a) * t
                        p = q + w * (1.0 + 0.9 * max(0, 1 - (abs(abs(x) - (H - 0.036)) / 0.034) ** 2)) * (0.3 + 0.7 * min(1, 5 * t, 5 * (1 - t)))
                    else:
                        p = p - w * 0.45 * math.cos(x / (H - 0.06) * math.pi / 2) * math.sin(math.pi * t)
                p = c + (p - c) * k
                row.append(V((x * wide(p), p.x, p.y)))
            rows.append(row)
        o = loft(rows, "Vinyl", angle=65)
        for i in (3, 7):  # piping between rolls and bolster
            o.add(tube([r + V((0, w.x, w.y)) * 0.25 for r in rows[i][i0:i1:3]], 0.0042, "Welt", 3, caps=False))
        for i in (1, 9):  # and round the outer edge
            o.add(tube(rows[i][i0:i1:3], 0.0048, "Welt", 3, caps=False))
        return o

    # Cushion: front edge first, then rolls from front to back
    cush = part([(0.330, 0.862), (0.800, 0.862), (0.842, 0.880), (0.852, 0.915), (0.846, 0.950), (0.826, 0.972)], fluted((0.800, 0.979), (0.400, 0.962), 5, (0, 1)), [(0.360, 0.960), (0.325, 0.940)], (0, 0.012))
    neck = lambda p: 1.0 - 0.36 * step(1.455, 1.525, p.y)  # noqa: E731  shoulders, then the head rest
    back_ = part([(0.255, 0.900), (0.330, 0.905), (0.368, 0.930)], fluted((0.372, 0.965), (0.272, 1.440), 6, (1, 0.21)), [(0.262, 1.485), (0.268, 1.540), (0.264, 1.610), (0.240, 1.660), (0.200, 1.662), (0.170, 1.600), (0.158, 1.300), (0.205, 0.930)], (0.012, 0.0025), neck)
    o = [cush, back_]
    m = T((x0, 0, 0))
    base = [box((0.40, 0.42, 0.018), T((0, 0.590, 0.852)), "PlasticBlack", 0.004)]
    for s in (-1, 1):
        base.append(prism([(0.40, CAB_F + 0.006), (0.80, CAB_F + 0.006), (0.765, 0.845), (0.42, 0.845)], s * 0.175 - 0.010, s * 0.175 + 0.010, "Seatbase", 0.002))
        base.append(box((0.034, 0.52, 0.014), T((s * 0.175, 0.590, CAB_F + 0.008)), "Steel", 0.003))
        for y in (0.350, 0.830):
            base.append(bolt((s * 0.175, y, CAB_F + 0.014), (0, 0, 1), 0.009, 0.006))
    base.append(flat([(-0.165, 0.79, CAB_F), (0.165, 0.79, CAB_F), (0.165, 0.76, 0.845), (-0.165, 0.76, 0.845)], "PlasticBlack", (0, 1, 0)))
    base.append(tube([(-0.12, 0.80, 0.845), (-0.12, 0.862, 0.838), (0.02, 0.862, 0.838)], 0.006, "Steel", 5, smooth=False))
    # Arm rest on the inboard side, folded down
    s = -1 if x0 > 0 else 1
    arm = [[V((s * 0.272 + a * k, y, 1.158 + b * k2)) for a, b in rrect(0.050, 0.060, 0.018, 2)] for y, k, k2 in ((0.262, 0.6, 0.6), (0.272, 0.92, 0.95), (0.33, 1, 1), (0.54, 1, 0.86), (0.592, 0.92, 0.72), (0.602, 0.6, 0.45))]
    o.append(loft(arm, "Vinyl", angle=65))
    o.append(lathe([(0.022, 0), (0.022, 0.006), (0.010, 0.009), (0, 0.009)], look((s * 0.297, 0.300, 1.158), (s, 0, 0)), "PlasticBlack", 12))
    o.append(cyl((s * 0.225, 0.300, 1.158), (s * 0.250, 0.300, 1.158), 0.016, "PlasticBlack", 8, False))
    # Recliner handle, outboard
    o.append(tube([(-s * 0.245, 0.330, 0.915), (-s * 0.268, 0.345, 0.915), (-s * 0.272, 0.450, 0.935)], [0.013, 0.011, 0.009], "PlasticBlack", 6, 5))
    if x0 < 0:  # silver tape over split vinyl where the driver slides out
        rows = []
        for y, z in ((0.850, 0.905), (0.850, 0.945), (0.831, 0.976), (0.795, 0.9925), (0.735, 0.9905), (0.70, 0.9890)):
            rows.append([V((x, y, z)) + V((0, 0.4, 1)).normalized() * 0.0035 for x in (-0.216 + 0.004 * math.sin(y * 90), -0.160 + 0.004 * math.cos(y * 70))])
        o.append(sheet(rows, "Tape", (0, 0.5, 1), 60))
    return Mesh().add(o).moved(m), Mesh().add(base).moved(m)


def seats():
    a, b = bucket(DRV)
    c, d = bucket(-DRV)
    emit("Seat", a, c)
    emit("SeatBase", b, d)
    o = []
    for s in (-1, 1):
        x = s * (0.47 - 0.246)  # buckle on a stalk by the engine cover
        k = T((x, 0.402, 0.975)) @ R(s * 4, "Y") @ R(-18, "X")
        o += [box((0.006, 0.030, 0.100), k, "PlasticBlack", 0.002), box((0.024, 0.046, 0.064), k @ T((0, 0, 0.072)), "PlasticBlack", 0.005), box((0.013, 0.024, 0.005), k @ T((0, 0, 0.1045)), "LampRed", 0)]
        # Webbing down the lock post, from its reel to the floor
        w = [(s * 0.722, 0.252, 1.640), (s * 0.780, 0.252, 1.42), (s * 0.812, 0.252, 1.18), (s * 0.822, 0.252, 0.98), (s * 0.822, 0.252, 0.72)]
        rows = [[(p, q + e, r) for e in (-0.0235, 0.0235)] for p, q, r in w]
        o += [sheet(rows, "Belt", (-s, 0, 0)), sheet(rows, "Belt", (s, 0, 0))]
        o.append(box((0.024, 0.062, 0.056), T((s * 0.722, 0.252, 1.652)), "PlasticBlack", 0.006))
        o.append(box((0.004, 0.050, 0.058), T((s * 0.815, 0.252, 0.985)), "Chrome", 0.001))
        o.append(box((0.010, 0.056, 0.024), T((s * 0.813, 0.252, 1.010)), "PlasticBlack", 0.002))
        o.append(box((0.050, 0.075, 0.110), T((s * 0.815, 0.252, 0.685)), "PlasticBlack", 0))
    emit("Belts", o)


# ---------------------------------------------------------------- engine cover
def cover_at(y):
    """Half width and top of the engine cover."""
    return 0.196 + 0.012 * step(0.5, 0.84, y) + 0.082 * step(0.84, 1.04, y) + 0.032 * step(1.10, 1.20, y), 0.905 + 0.050 * step(0.50, 1.02, y)


def doghouse():
    rows = []
    for y in (0.470, 0.476, 0.500, 0.60, 0.72, 0.84, 0.89, 0.94, 0.99, 1.04, 1.10, 1.20, 1.43):
        w, z = cover_at(y)
        e = 0.018 * (1 - step(0.468, 0.505, y))
        w, z = w - e, z - e
        half = [(w + 0.026, CAB_F + 0.002), (w + 0.010, 0.70), (w, z - 0.040), (w - 0.008, z - 0.016), (w - 0.026, z - 0.003), (w - 0.050, z)]
        rows.append([V((-a, y, b)) for a, b in half] + [V((a, y, b)) for a, b in reversed(half)])
    skin = loft(rows, "PlasticTan", closed=False, angle=50)
    if skin.n[5][0].z < 0:
        skin = skin.flipped()
    o = [skin, flat(rows[0], "PlasticTan", (0, -1, 0))]
    seam = [r + (r - V((0, r.y, 0.75))).normalized() * 0.002 for r in rows[5]]
    o.append(tube(seam, 0.0035, "Rubber", 4, caps=False, smooth=False))
    for s in (-1, 1):  # over-centre latches and rivets
        w, z = cover_at(0.62)
        for y in (0.56, 0.92):
            w, z = cover_at(y)
            q = look((s * (w + 0.009), y, 0.745), (s, 0, 0.1))
            o += [box((0.030, 0.062, 0.008), q, "Steel", 0.002), box((0.014, 0.040, 0.010), q @ T((0, 0.004, 0.006)), "Chrome", 0.002)]
    # Moulded tray on top: two cup holders, a coin slot and a paper bin
    f = T((0, 0.655, 0.9205)) @ R(4.0, "X")
    o.append(plate(rrect(0.300, 0.330, 0.020, 3), 0.018, f @ T((0, 0, -0.006)), "PlasticBlack", 0.004))
    top_ = f @ T((0, 0, 0.0122))
    for x in (-0.070, 0.070):
        c = top_ @ T((x, -0.105, 0))
        o.append(lathe([(0.0465, 0.0), (0.0455, 0.004), (0.0410, 0.004), (0.0400, 0.0), (0.0390, 0.0008), (0, 0.0008)], c, ["PlasticBlack"] * 4 + ["Void"], 14))
    pb = top_ @ T((0, 0.060, 0))
    o.append(ring(rrect(0.270, 0.180, 0.012, 2), rrect(0.258, 0.168, 0.009, 2), 0.026, pb, "PlasticBlack", 0.002))
    # Paper cup with a lid in the left holder
    c = top_ @ T((-0.070, -0.105, 0.001)) @ R(2, "Y")
    o.append(lathe([(0.0300, 0), (0.0390, 0.092), (0.0405, 0.094), (0.0405, 0.098), (0.0385, 0.101), (0.0340, 0.102), (0.0330, 0.0985), (0, 0.0985)], c, ["CupPaper"] * 1 + ["Sticker"] * 6, 13, 40))
    o.append(lathe([(0.0325, 0.026), (0.0372, 0.070)], c @ T((0, 0, 0.0004)), "CupBand", 13))
    o.append(quad(0.010, 0.004, c @ T((0, 0.026, 0.0990)), "Void"))
    # Receipts and coins in the other
    c = top_ @ T((0.070, -0.105, 0.0015))
    for a, b, r, m in ((-0.012, 0.004, 0.0105, "Steel"), (0.012, -0.010, 0.0120, "Steel"), (0.004, 0.016, 0.0095, "Zinc")):
        o.append(lathe([(r, 0), (r, 0.0017), (0, 0.0018)], c @ T((a, b, 0)), m, 9))
    emit("EngineCover", o)
    # Clipboard with the day's route sheet, lying across the bin
    q = pb @ T((0.006, 0.004, 0.0275)) @ R(8, "Z")
    b = [plate(rrect(0.232, 0.318, 0.008, 2), 0.0035, q, "Hardboard", 0.0008, back=True)]
    b.append(box((0.216, 0.280, 0.0022), q @ T((0, -0.012, 0.0046)), "Sticker", 0, "-z"))
    s = q @ T((0, 0, 0.0060))
    b += [box((0.110, 0.020, 0.010), q @ T((0, 0.143, 0.007)), "Chrome", 0.003), tube([q @ V((-0.040, 0.150, 0.012)), q @ V((-0.030, 0.170, 0.016)), q @ V((0.030, 0.170, 0.016)), q @ V((0.040, 0.150, 0.012))], 0.0022, "Chrome", 4)]
    b.append(text("CORBIN COUNTY PARCEL", 0.0125, s @ T((-0.100, 0.112, 0)), "Void", "LEFT", bold=0.0002))
    b.append(text("ROUTE 14   PELL FALLS - MILL RD", 0.0080, s @ T((-0.100, 0.097, 0)), "Void", "LEFT"))
    rng = random.Random(14)
    for i in range(13):
        y = 0.080 - i * 0.0155
        b.append(quad(0.200, 0.0006, s @ T((0, y - 0.007, 0)), "Void"))
        b.append(quad(0.007, 0.007, s @ T((-0.096, y, 0)), "Void"))
        b.append(quad(0.0054, 0.0054, s @ T((-0.096, y, 0.0002)), "Sticker"))
        if i < 5:  # ticked off
            k = s @ T((-0.095, y + 0.001, 0.0004))
            b.append(flat([k @ V(p) for p in ((-0.004, 0, 0), (-0.0015, -0.0035, 0), (0.007, 0.007, 0), (-0.0015, -0.0012, 0))], "PenBlue", out_of(k)))
        L = rng.uniform(0.05, 0.10)
        b.append(quad(L, 0.0024, s @ T((-0.084 + L / 2, y, 0)), "PenBlue" if i % 4 == 2 else "Void"))
        b.append(quad(0.024, 0.0024, s @ T((0.072, y, 0)), "Void"))
    pen = s @ T((0.064, -0.060, 0.0045)) @ R(-68, "Z") @ R(90, "X")
    b.append(lathe([(0, 0), (0.0012, 0.002), (0.0038, 0.014), (0.0040, 0.105), (0.0044, 0.106), (0.0044, 0.140), (0, 0.142)], pen, ["Steel", "Steel", "Sticker", "PenBlue", "PenBlue", "PenBlue"], 7))
    emit("Clipboard", b)


def scanner():
    """Hand-held parcel scanner in a cradle on a bent stalk, bolted to the engine cover."""
    b = V((0.215, 1.000, 0.955))
    o = [lathe([(0.032, -0.006), (0.032, 0.004), (0.026, 0.010), (0.012, 0.012)], T(b), "PlasticBlack", 14)]
    o.append(tube([b, b + V((0.004, -0.020, 0.07)), b + V((-0.006, -0.050, 0.135)), b + V((-0.014, -0.066, 0.180))], 0.0085, "PlasticBlack", 7, 9))
    f = to_driver(b + V((-0.016, -0.084, 0.205)), 34, -24)
    o.append(box((0.088, 0.120, 0.016), f @ T((0, -0.012, -0.012)), "PlasticBlack", 0.004))
    for s in (-1, 1):
        o.append(box((0.009, 0.080, 0.034), f @ T((s * 0.046, -0.030, 0.002)), "PlasticBlack", 0.003))
    o.append(box((0.088, 0.010, 0.030), f @ T((0, -0.070, 0.002)), "PlasticBlack", 0.003))
    shape = rounded([(-0.036, -0.066), (0.036, -0.066), (0.040, 0.010), (0.044, 0.082), (-0.044, 0.082), (-0.040, 0.010)], [0.014, 0.014, 0.05, 0.014, 0.014, 0.05], 2)
    o.append(plate(shape, 0.028, f @ T((0, 0, -0.004)), "PlasticGrey", 0.005))
    t = f @ T((0, 0, 0.0245))
    o.append(quad(0.062, 0.042, t @ T((0, 0.048, 0)), "Void"))
    o.append(quad(0.054, 0.034, t @ T((0, 0.048, 0.0003)), "Lcd"))
    o += [text("14 STOPS", 0.0095, t @ T((0, 0.056, 0.0006)), "Void"), text("SCAN NEXT", 0.0070, t @ T((0, 0.040, 0.0006)), "Void")]
    for i in range(4):
        for j in range(3):
            o.append(box((0.0125, 0.0085, 0.004), t @ T(((j - 1) * 0.0175, 0.012 - i * 0.0135, 0.001)), "PlasticBlack", 0, "-z"))
    o.append(box((0.026, 0.0095, 0.005), t @ T((0, -0.047, 0.001)), "LampAmber", 0.001, "-z"))
    # Curly lead down to the socket
    a, c = f @ V((0, -0.072, -0.004)), V((0.100, 1.082, 1.050))
    pts = []
    for i in range(31):
        t = i / 30
        p = a.lerp(c, t) + V((0, -0.010, -0.115)) * (4 * t * (1 - t))
        r = 0.0052 * min(1, 8 * t, 8 * (1 - t))
        pts.append(p + V((math.cos(i * 1.7) * r, 0, math.sin(i * 1.7) * r)))
    o.append(tube(pts, 0.0021, "PlasticBlack", 3))
    q = face_at(0.092, 1.052, 0.004)
    o.append(lathe([(0.0108, 0), (0.0120, 0.010), (0.0100, 0.030), (0.004, 0.036)], q, "PlasticBlack", 10))
    emit("Scanner", o)


# ---------------------------------------------------------------- doors
def doors():
    def card(y, z):
        x = 0.868
        x -= 0.012 * step(0.0, 0.014, 1.030 - z) * step(0, 0.014, z - 0.830)  # padded band
        x -= 0.034 * step(0.0, 0.020, 0.715 - z) * step(0.0, 0.03, y - 0.42) * step(0, 0.03, 0.98 - y) * step(0.0, 0.02, z - 0.590)  # map pocket
        return V((-x, y, z))

    out = rounded([(0.292, 0.578), (1.140, 0.578), (1.140, 1.080), (0.292, 1.080)], 0.030, 3)
    trim = lambda y, z: "Vinyl" if 0.832 < z < 1.028 else "PlasticTan"  # noqa: E731
    fr = lambda y, z, x=0.866: look((-x, y, z), (1, 0, 0))  # noqa: E731  local x along the door, z into the cab
    o = [panel(card, out, trim, rows=[0.590, 0.610, 0.695, 0.715, 0.830, 0.844, 1.016, 1.030], cols=[0.42, 0.45, 0.95, 0.98], want=(1, 0, 0), hem=(0.003, 0.016))]
    for i in range(7):  # upright stitched rolls in the padded band
        y = 0.36 + i * 0.115
        o.append(tube([(-0.8562, y, 0.848), (-0.8555, y, 1.012)], 0.0022, "Welt", 3, caps=False))
    rows = []  # arm rest: a long moulding with a pull cup let into it
    for y, k in ((0.330, 0.60), (0.336, 0.88), (0.36, 1), (0.52, 1), (0.66, 1.0), (0.80, 0.92), (0.855, 0.74), (0.865, 0.45)):
        rows.append([(-0.858 + a * k, y, 0.905 + (b - 0.035) * k) for a, b in ((0.0, 0.0), (0.034, 0.006), (0.060, 0.022), (0.068, 0.044), (0.062, 0.062), (0.048, 0.070), (0.0, 0.072))])
    o.append(loft(rows, "PadDark", angle=60))
    o.append(quad(0.100, 0.026, T((-0.826, 0.70, 0.9418)) @ R(90, "Z"), "Void"))
    f = fr(0.800, 0.992, 0.8548)
    o.append(ring(rrect(0.128, 0.060, 0.012, 2), rrect(0.110, 0.042, 0.008, 2), 0.005, f, "PlasticBlack", 0.0015, 0.008))
    o.append(quad(0.112, 0.044, f @ T((0, 0, -0.004)), "Void"))
    pull = tube([f @ V((-0.042, 0, 0.000)), f @ V((-0.030, 0, 0.009)), f @ V((0.044, 0.002, 0.011))], [0.008, 0.0085, 0.0070], "Chrome", 8, 5, flat=0.6)
    pull_at = f @ V((-0.042, 0, 0))
    lk = V((-0.904, 0.350, 1.240))
    o.append(lathe([(0.0065, -0.07), (0.0055, 0.006), (0.0050, 0.026), (0.0066, 0.034), (0.004, 0.040), (0, 0.040)], T(lk), "PlasticBlack", 8))
    f = fr(1.050, 0.690, 0.867)  # speaker
    o.append(plate(rrect(0.150, 0.150, 0.016, 2), 0.010, f, "PlasticBlack", 0.003))
    for i in range(9):
        y = -0.056 + i * 0.014
        o.append(quad(2 * math.sqrt(0.064**2 - y * y), 0.0066, f @ T((0, y, 0.0104)), "Void"))
    for y, z in ((1.115, 0.605), (0.318, 0.605), (1.115, 1.054), (0.318, 1.054)):
        o.append(lathe([(0.006, 0), (0.005, 0.002), (0, 0.0025)], fr(y, z, 0.868), "Steel", 7))
    # Folded map in the pocket
    m = T((-0.852, 0.72, 0.726)) @ R(3, "X")
    o.append(box((0.010, 0.170, 0.070), m, "Sticker", 0.002))
    o.append(box((0.0104, 0.172, 0.018), m @ T((0, 0, 0.020)), "PlateGreen", 0))
    fixed = [front_door(), handle(look(side(0.355, 1.100), (-1, 0, 0)))]
    fixed.append(quad(0.034, 0.058, look((-0.925, 0.2445, 0.86), (0, -1, 0)), "Sticker"))
    fixed.append(box((0.026, 0.018, 0.085), T((-0.915, 0.247, 1.000)), "Steel", 0.003))
    gx = lambda y, s, d=0.0: side(y, s) + V((0.020 + d, 0, 0))  # noqa: E731
    yd = 0.838
    div = [(yd, 1.275), (yd, 1.45), (yd, 1.62), (yd, 1.846)]
    tri = [(1.128, 1.282), (yd, 1.282), (yd, 1.838)]
    vent_ = [flat([gx(*p, d) for p in tri], "Glass", (w, 0, 0)) for d, w in ((0, -1), (0.004, 1))]
    for d, w in ((-0.004, -1), (0.010, 1)):
        fixed.append(strip([gx(*p, d) for p in div], [V((w * 0.97, 0, -w * 0.24))] * 4, [(-0.010, -0.010), (-0.010, 0.004), (0.010, 0.004), (0.010, -0.010)], "PlasticBlack"))
    k = gx(0.872, 1.330, 0.014)  # vent latch
    fixed.append(box((0.018, 0.034, 0.012), T(k), "Chrome", 0.003))
    zs = (1.235, 1.45, 1.65, 1.848)
    rows = [[gx(y, z) for y in (yd + 0.004, 0.306)] for z in zs]
    thick = [[p + V((0.004, 0, 0)) for p in r] for r in rows]
    glass = Mesh().add(sheet(rows, "Glass", (-1, 0, 0), 70), sheet(thick, "Glass", (1, 0, 0), 70), sheet([rows[-1], thick[-1]], "GlassTint", (0, 0, 1)))
    cf = fr(0.600, 0.775, 0.867)  # crank
    d = V((math.cos(math.radians(200)), math.sin(math.radians(200)), 0))
    crank = Mesh().add(
        lathe([(0.026, 0), (0.026, 0.004), (0.016, 0.010), (0.012, 0.018), (0, 0.020)], cf, "PlasticBlack", 14),
        tube([cf @ V((0, 0, 0.014)), cf @ (d * 0.05 + V((0, 0, 0.024))), cf @ (d * 0.115 + V((0, 0, 0.028)))], [0.0090, 0.0075, 0.0080], "Chrome", 7, 5, flat=0.7),
        lathe([(0.006, 0.0), (0.0105, 0.004), (0.0125, 0.016), (0.0110, 0.028), (0.006, 0.032), (0, 0.0325)], cf @ T(d * 0.115 + V((0, 0, 0.032))), "PlasticBlack", 10),
    )
    fixed += [mirror(-1), door_wear("front")]
    mirror(1)
    shell, card_ = Mesh().add(fixed), Mesh().add(o)
    for tag, s, no in (("FL", 1, "1"), ("FR", -1, "2")):
        turn = (lambda q: q) if s > 0 else (lambda q: q.mirrored())
        hinge_ = dict(pivot=(-0.945 * s, 1.212, 0.90), axis="z", axis_dir=(0, 0, -s), open_deg=65)
        emit("Door_" + tag, turn(shell), **hinge_)
        emit(f"Door_{tag}.Card", turn(card_), **hinge_)
        emit(f"Door_{tag}.Glass", turn(Mesh().add(vent_)), **hinge_)
        emit(f"Door_{tag}.Handle", turn(pull), pivot=(pull_at.x * s, *pull_at.yz), axis="z", axis_dir=(0, 0, s), use="door" + no, parent_part="Door_" + tag)
        emit("Window_" + tag, turn(glass), pivot=(-0.89 * s, 0.57, 1.55), axis="z", axis_dir=(-0.17 * s, 0, -0.985), move="slide", travel=0.52, parent_part="Door_" + tag)
        emit("WindowCrank_" + tag, turn(crank), pivot=(cf.translation.x * s, *cf.translation.yz), axis="x", axis_dir=(s, 0, 0), use="window" + no, parent_part="Door_" + tag)


# ---------------------------------------------------------------- floor and shell
TOE = [(1.225, 0.0), (1.250, 0.010), (1.330, 0.120), (1.400, 0.250), (1.420, 0.330)]


def floor():
    xs = [-0.815, -0.60, -0.45, -0.30, 0.30, 0.45, 0.60, 0.815]
    ys = [(0.105, 0.0), (0.45, 0), (0.9, 0)] + TOE
    o = [sheet([[(x, y, CAB_F + z) for x in xs] for y, z in ys], "FloorRubber", (0, -0.2, 1), 40)]
    for cx in (-0.560, 0.560):  # moulded heel mat with ribs
        o.append(box((0.42, 0.34, 0.006), T((cx, 1.030, CAB_F + 0.002)), "FloorRubber", 0.002, "-z"))
        for i in range(12):
            o.append(box((0.38, 0.010, 0.0045), T((cx, 0.885 + i * 0.0262, CAB_F + 0.0070)), "FloorRubber", 0, "-z"))
    o.append(plate(rrect(0.11, 0.075, 0.014, 2), 0.0012, T((-0.40, 0.955, CAB_F + 0.0085)), "HeelWorn", 0.0004))
    for s in (-1, 1):
        o.append(sheet([[(s * 0.816, y, z) for y in (0.24, 1.225)] for z in (0.560, CAB_F)], "Paint", (s, 0, 0)))
        o.append(box((0.040, 0.96, 0.006), T((s * 0.800, 0.735, CAB_F + 0.002)), "Steel", 0.002, "-z"))
        # Kick panel with an air grille, and the wheel housing pushing into the footwell
        o.append(sheet([[(s * 0.838, y, z) for y in (1.150, 1.44)] for z in (0.555, 0.80, 1.0)], "PlasticTan", (-s, 0, 0)))
        for i in range(6):
            o.append(box((0.004, 0.090, 0.006), T((s * 0.8365, 1.205, 0.780 + i * 0.014)), "PlasticBlack", 0))
        hump = [[V((s * x, y, z)) for x, z in ((0.845, 0.800 + k), (0.700, 0.775 + k), (0.655, 0.735 + k), (0.640, 0.62))] for y, k in ((1.255, -0.13), (1.295, -0.05), (1.36, 0.02), (1.43, 0.06))]
        o.append(sheet(hump, "FloorRubber", (-s, -0.5, 1), 50))
    emit("Floor", o)
    emit("FloorUnder", sheet([[(x, y, CAB_F + z - 0.014) for x in (-0.84, 0.84)] for y, z in ys], "Underbody", (0, 0.2, -1), 40))
    # Front wall
    emit("Firewall", flat([(-0.85, 1.421, 0.90), (0.85, 1.421, 0.90), (0.85, 1.421, 1.205), (-0.85, 1.421, 1.205)], "Void", (0, -1, 0)), sheet([[(x, 1.440, z) for x in (-0.86, 0.86)] for z in (0.60, 1.225)], "Paint", (0, 1, 0)))


def pedals():
    for name, x, w, h, y, z in (("PedalClutch", -0.605, 0.070, 0.056, 1.092, 0.795), ("PedalBrake", -0.486, 0.082, 0.056, 1.092, 0.795), ("PedalGas", -0.364, 0.050, 0.130, 1.150, 0.760)):
        f = to_driver((x, y, z), 32)
        o = [box((w, h, 0.012), f, "Rubber", 0.004)]
        n = 3 if h < 0.1 else 6
        for k in range(n):
            o.append(box((w * 0.82, 0.0045, 0.003), f @ T((0, (k - (n - 1) / 2) * 0.0170, 0.0068)), "Rubber", 0, "-z"))
        o.append(quad(0.018, 0.012, f @ T((w * 0.34, -h * 0.34, 0.0064)), "Steel"))
        top_ = V((x, 1.225, 1.060))
        o.append(tube([f @ V((0, 0.0, -0.006)), f @ V((0, 0.012, -0.050)), (x, y + 0.092, z + 0.12), top_], 0.0090, "PlasticBlack", 6, 7, flat=1.6))
        emit(name, o, pivot=top_, axis="x")
    x = -0.765
    f = to_driver((x, 1.070, 0.845), 28)
    top_ = V((x, 1.190, 1.010))
    o = [box((0.060, 0.050, 0.011), f, "Rubber", 0.004)]
    o += [box((0.050, 0.0040, 0.003), f @ T((0, k * 0.017, 0.0064)), "Rubber", 0, "-z") for k in (-1, 1)]
    o.append(text("P", 0.020, f @ T((0, 0, 0.0062)), "DialWhite"))
    o.append(tube([f @ V((0, 0, -0.005)), (x, 1.140, 0.880), top_], 0.0085, "Steel", 6, 5))
    emit("Handbrake", o, pivot=top_, axis="x", use="handbrake")


def roofs(x, y):
    return min(1.985, roof(max(-0.98, min(0.98, x / ROOF_X)), y).z - 0.030)


def upper_trim():
    us = [-1, -0.8, -0.5, 0, 0.5, 0.8, 1]
    hx = 0.712
    fy = lambda u: screen(u * 0.94, 1.0).y - 0.052  # noqa: E731
    lid = lambda u, y: V((hx * u, y, 1.898 + 0.075 * (1 - abs(u) ** 3) * min(1, max(0, (fy(u) - y + 0.02) / 0.16))))  # noqa: E731
    rows = [[lid(u, fy(u) + (0.115 - fy(u)) * t) for u in us] for t in (0, 0.10, 0.22, 0.6, 1.0)]
    o = [sheet(rows, "Headliner", (0, 0, -1), 60)]
    for y in (0.36, 0.62):
        o.append(tube([lid(u, y) - V((0, 0, 0.001)) for u in us], 0.0030, "Headliner", 4, caps=False))
    emit("Headliner", o)
    p = []
    ts = [-0.12, 0.0, 0.25, 0.5, 0.75, 0.97]
    for s in (-1, 1):
        # Cant rail over the door, header post, screen pillar
        rail = []
        for y in (0.105, 0.29, 0.55, 0.80, 0.872):
            a = side(y, 1.852) + V((0.140, 0, 0))
            rail.append([V((-s * a.x * 1.0, y, 1.852)), V((-s * (a.x + 0.004), y, 1.880)), V((s * hx * 0.995, y, 1.902))])
        rail = [[V((abs(q.x) * s, q.y, q.z)) for q in r] for r in rail]
        p.append(sheet(rail, "Paint", (-s, 0, -0.5), 60))
        post = []
        for t in ts:
            y, z = 1.205 + (0.862 - 1.205) * t, 1.27 + (1.893 - 1.27) * t
            a = side(y, z) + V((0.138, -0.034, -0.014))
            b = screen(-1, t) + V((0.020, -0.012, -0.004))
            m = (a + b) / 2 + V((0.008, -0.004, 0))
            post.append([V((-s * q.x * 1.0, q.y, q.z)) if s > 0 else q for q in (a, m, b)])
        p.append(sheet(post, "PillarTrim", (-s, -0.8, -0.2), 70))
        p.append(sheet([rail[-1][1:], [post[-1][0], post[-1][-1]]], "PillarTrim", (-s, -0.3, -0.8)))  # joins pillar and rail in the top corner
        p.append(sheet([[V((s * 0.852, 1.166, z)), V((s * 0.846, 1.30, z))] for z in (0.98, 1.29)], "PlasticTan", (-s, 0, 0)))
    head = []
    for k in ((lambda u: screen(u * 0.99, 0.965) + V((0, -0.012, -0.006))), (lambda u: screen(u * 0.97, 0.985) + V((0, -0.030, -0.010))), (lambda u: lid(u, fy(u)))):
        head.append([k(u) for u in us])
    p.append(sheet(head, "Headliner", (0, -0.6, -1), 60))
    # Closes the space over the headliner, seen from the bay
    p.append(sheet([[lid(u, 0.115) for u in us], [V((hx * u, 0.118, roof(hx * u / ROOF_X, 0.118).z - 0.008)) for u in us]], "Paint", (0, -1, 0)))
    emit("CabTrim", p)
    for s in (-1, 1):  # visors
        f = T((s * 0.370, 0.858, 1.868)) @ R(-16, "X")
        v = [loft([[(a * k, b * k2, z) for a, b in rrect(0.440, 0.170, 0.030, 2)] for z, k, k2 in ((-0.010, 0.97, 0.93), (-0.004, 1, 1), (0.004, 1, 1), (0.010, 0.97, 0.93))], "VisorVinyl", frame=f, angle=70)]
        v.append(tube([f @ V((-s * 0.21, 0.078, 0)), f @ V((s * 0.225, 0.078, 0)), f @ V((s * 0.255, 0.092, 0.020))], 0.0045, "Chrome", 5, smooth=False))
        v.append(box((0.030, 0.022, 0.012), f @ T((s * 0.255, 0.092, 0.020)), "PlasticBlack", 0.003))
        if s < 0:
            g = f @ T((0.060, 0.010, -0.0106)) @ R(180, "X")
            v += [quad(0.150, 0.062, g, "Sticker"), quad(0.150, 0.015, g @ T((0, 0.0235, 0.0003)), "LampAmber"), text("CAUTION", 0.012, g @ T((0, 0.0233, 0.0006)), "Void")]
            for i, t in enumerate(("SLOW DOWN FOR BENDS",)):
                v.append(text(t, 0.0095, g @ T((0, 0.004 - i * 0.014, 0.0004)), "Void"))
            # Elastic band holding a parking permit and a pencil
            v += [box((0.012, 0.176, 0.0225), f @ T((-0.150, 0, 0)), "Piping", 0.001), quad(0.090, 0.052, f @ T((-0.135, -0.022, -0.0118)) @ R(180, "X") @ R(4, "Z"), "Ticket")]
        emit("Visor_" + ("L" if s < 0 else "R"), v, pivot=f @ V((0, 0.078, 0)), axis="x", use="visor", open_deg=95)
    f = T((0, 0.545, 1.972)) @ R(180, "X")
    emit("DomeLampBase", ring(rrect(0.140, 0.078, 0.012, 2), rrect(0.116, 0.054, 0.008, 2), 0.012, f, "PlasticGrey", 0.003, 0.0), box((0.012, 0.007, 0.006), f @ T((0.048, 0, 0.020)), "PlasticBlack", 0.0015))
    emit("LampDome", ribbed_lens(0.118, 0.056, f, "LampDome", 8, 0.0022, 0.016), use="dome")
    f = to_driver((0.0, 0.905, 1.776), -7, -22)
    m = [loft([[(a * k, b * k, z) for a, b in rrect(0.262, 0.066, 0.024, 3)] for z, k in ((0.004, 0.97), (0.000, 1.0), (-0.010, 1.0), (-0.022, 0.88), (-0.027, 0.60))], "PlasticBlack", frame=f, angle=60), plate(rrect(0.250, 0.055, 0.020, 3), 0.0008, f @ T((0, 0, 0.0042)), "Mirror", 0.0003)]
    a = screen(0, 0.87) + V((0, -0.010, -0.007))
    emit("RearMirrorStalk", tube([f @ V((0, 0, -0.024)), f @ V((0, 0.012, -0.044)), a + V((0, -0.016, -0.008)), a], [0.009, 0.006, 0.006, 0.012], "PlasticBlack", 7, 7))
    emit("RearMirror", m, pivot=f @ V((0, 0, -0.028)), axis="z", use="mirror")
    h = []
    p0, p1 = V((0.835, 1.085, 1.42)), V((0.762, 0.925, 1.70))  # passenger's grab handle on the pillar
    n = V((-0.55, -0.45, -0.1))
    h.append(tube([p0, p0 + n * 0.055 + (p1 - p0) * 0.1, p0.lerp(p1, 0.5) + n * 0.065, p1 + n * 0.055 - (p1 - p0) * 0.1, p1], [0.013, 0.0100, 0.0100, 0.0100, 0.013], "PlasticBlack", 7, 11))
    for s in (-1, 1):  # coat hooks
        h.append(tube([(s * 0.700, 0.205, 1.80), (s * 0.670, 0.210, 1.79), (s * 0.664, 0.210, 1.770), (s * 0.676, 0.210, 1.758)], 0.004, "Chrome", 5, 6))
    emit("CabHardware", h)


def under_dash():
    o = [box((0.42, 0.170, 0.21), T((0.54, 1.310, 1.000)), "PlasticBlack", 0.012)]
    o.append(lathe([(0.075, 0), (0.075, 0.035), (0.060, 0.045), (0.020, 0.048), (0, 0.048)], look((0.60, 1.226, 0.985), (0, -1, 0)), "PlasticBlack", 16))
    o.append(tube([(-0.25, 1.26, 0.955), (0.02, 1.20, 0.930), (0.32, 1.19, 0.935), (0.66, 1.24, 0.950), (0.82, 1.30, 0.98)], 0.009, "Rubber", 5, 10))
    o.append(box((0.12, 0.025, 0.075), T((-0.70, 1.28, 0.985)), "PlasticBlack", 0.003))
    for i in range(6):
        o.append(box((0.010, 0.008, 0.016), T((-0.735 + 0.014 * i, 1.264, 0.985)), ("LampRed", "LampBlue", "LampAmber")[i % 3], 0))
    emit("UnderDash", o)


def signs_of_life():
    """A parking ticket on the shelf, a roll of tape, delivery slips, crumbs on the mat."""
    f = T((0.455, 1.165, 1.1010)) @ R(9, "Z")
    o = [sheet([[f @ V((x, y, 0.0022 * math.sin(x * 32) + 0.002 + (0.006 if y > 0 and x > 0.05 else 0))) for x in (-0.075, -0.04, 0, 0.04, 0.075)] for y in (-0.037, 0, 0.037)], "Ticket", (0, 0, 1))]
    o.append(quad(0.112, 0.011, f @ T((-0.012, 0.025, 0.0082)), "PlateGreen"))
    o.append(text("PARKING TICKET", 0.0090, f @ T((-0.012, 0.0248, 0.0088)), "Sticker"))
    for i in range(4):
        o.append(quad(0.090 - 0.018 * (i % 3), 0.0012, f @ T((-0.022, 0.010 - i * 0.010, 0.0065)), "Void"))
    c = T((0.640, 1.185, 1.0988))  # parcel tape
    o.append(lathe([(0.030, 0), (0.030, 0.044), (0.036, 0.044), (0.048, 0.044), (0.048, 0), (0.030, 0)], c, ["Hardboard", "Hardboard", "TapeBrown", "TapeBrown", "TapeBrown"], 16))
    for i, a in enumerate((4, -7, 2)):  # "sorry we missed you" slips
        o.append(box((0.070, 0.105, 0.0012), T((0.565, 1.160, 1.0995 + i * 0.0013)) @ R(a, "Z"), "Sticker", 0, "-z"))
    q = T((0.565, 1.160, 1.1032)) @ R(2, "Z")
    o += [quad(0.070, 0.016, q @ T((0, 0.044, 0)), "LampRed"), text("MISSED YOU", 0.0085, q @ T((0, 0.044, 0.0003)), "Sticker")]
    rng = random.Random(3)
    for _ in range(12):
        x, y = rng.uniform(-0.72, -0.36), rng.uniform(0.86, 1.10)
        s = rng.uniform(0.003, 0.006)
        o.append(box((s, s * 0.7, 0.002), T((x, y, CAB_F + 0.0095)) @ R(rng.uniform(0, 180), "Z"), "PlyPale", 0, "-z"))
    # Fallen receipt by the passenger's feet
    o.append(sheet([[V((0.60 + x + y * 0.3, 0.93 + y, CAB_F + 0.012 + 0.004 * math.sin(y * 60))) for x in (-0.022, 0.022)] for y in (-0.05, -0.02, 0.01, 0.04, 0.06)], "Sticker", (0, 0, 1)))
    emit("SmallThings", o)


def inside_cab():
    dashboard()
    pod()
    dials()
    controls()
    switches()
    steering()
    seats()
    doghouse()
    scanner()
    doors()
    floor()
    pedals()
    upper_trim()
    under_dash()
    signs_of_life()
