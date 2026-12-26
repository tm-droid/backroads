"""The pickup's master surfaces. Every outer panel is cut from these, so lines and reflections run on across the gaps."""
import math

from mathutils import Vector as V

from pickup_kit import step

AXLE_F, AXLE_R, HUB = 1.675, -1.675, 0.362  # wheelbase 3.35 m, tyre radius 0.362 m
TYRE_W, TRACK = 0.235, 0.815  # half track
FENDER_IN = 0.823  # half width of the bonnet at the back
NOSE = 2.26  # the bonnet starts to roll down here
BOW = 0.012  # and its corners sit this much further back than its middle
ARCH_A, ARCH_B, ARCH_Z = 0.468, 0.425, 0.40
SWAGE = 1.000  # upper pressed line, also the paint break
CREASES = [0.613, 0.619, 0.625, 1.000, 1.012]
BELT = [1.07, 1.10, 1.13, 1.16, 1.19, 1.21]


def width(z):
    """Half width of the body side at height z."""
    x = 0.966 - 0.22 * (z - 0.82) ** 2
    x += 0.009 * step(0.84, 1.0, z) if z <= SWAGE else 0.009 * (1 - step(1.0, 1.012, z))
    return x - 0.010 * (1 - step(0.613, 0.625, z))


def section(s):
    """Half width and height at distance s up the body: side, rounded shoulder, ledge, then the glasshouse."""
    if s <= 1.07:
        return width(s), s
    if s <= 1.19:
        a = (s - 1.07) / 0.12 * math.pi / 2
        z = 1.07 + 0.095 * math.sin(a)
        return width(z) - 0.0525 * (1 - math.cos(a)), z
    if s <= 1.21:
        return 0.8877 - (s - 1.19), 1.165
    h = 0.97 * (s - 1.21)
    return 0.8677 - 0.21 * h - 0.075 * h * h, 1.165 + h


def ledge(s):
    """As section(), but the top stays flat past the shoulder: wings and bed rails."""
    return section(s) if s <= 1.19 else (0.8877 - (s - 1.19), 1.165)


def taper(y):
    t = 0.055 * max(0, (y - 0.9) / 1.45) ** 2.2 if y > 0.9 else 0
    return t + (0.012 * ((-1.6 - y) / 1.2) ** 2 if y < -1.6 else 0)


def drop(y):
    """How far the bonnet line has fallen from the windscreen to y."""
    return 0.075 * max(0, (y - 1.0) / 1.35) ** 1.6


def rho(y, z):
    """1 on the edge of the nearest wheel opening, more outside it."""
    c = AXLE_F if y > 0 else AXLE_R
    k = 2.3
    return ((abs(y - c) / ARCH_A) ** k + (max(0, z - ARCH_Z) / ARCH_B) ** k) ** (1 / k)


def arch(c, z0, z1, grow=1.0, n=22):
    """Points over a wheel opening from the front at height z0 to the back at height z1, as (y, z)."""
    k = 2 / 2.3
    a0 = math.asin(max(0, (z0 - ARCH_Z) / ARCH_B / grow) ** (1 / k))
    a1 = math.pi - math.asin(max(0, (z1 - ARCH_Z) / ARCH_B / grow) ** (1 / k))
    out = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        co, si = math.cos(a), math.sin(a)
        out.append((c + math.copysign(abs(co) ** k, co) * ARCH_A * grow, ARCH_Z + si**k * ARCH_B * grow))
    return out


def lower(y, s, sec=section):
    x, z = sec(s)
    if s < 0.95:
        x += 0.012 * (1 - step(1.07, 1.11, rho(y, z)))  # flat pressed band round the wheel
    # Towards the nose the whole shoulder is squeezed evenly down to the swage line, so it never folds.
    even = max(0, min(1, (z - 1.0) / 0.165))
    k = step(1.9, NOSE - BOW, y)
    slope = drop(y) * (step(1.03, 1.15, z) * (1 - k) + even * k)
    if y > NOSE - BOW:
        t = min(1, (y - NOSE + BOW) / 0.085)
        r = 1 - math.sqrt(max(0, 1 - t * t))
        z -= 0.075 * r * even
        x -= 0.030 * r * step(0.80, 0.90, x)  # the outer corner is rounded in plan, the inner edge stays put
    z -= slope
    return V((-(x - taper(y)), y, z))


def side(y, s):
    return lower(y, s)


def wing(y, s):
    return lower(y, s, ledge)


def bonnet_edge(y):
    return FENDER_IN - 0.011 - taper(y)


def bonnet(x, v):
    """Bonnet top. v is y until the nose, then distance round the roll."""
    a = 0.0
    y = v
    if v > NOSE:
        a = min(math.pi / 2, (v - NOSE) / 0.115 * math.pi / 2)
        y = NOSE + 0.085 * math.sin(a)
    u = x / 0.82
    z = 1.165 - drop(y) + 0.030 * (1 - u * u) * (1 - 0.25 * step(1.2, 2.3, y))
    edge = 0.50 - 0.13 * (y - 1.1) / 1.2  # raised centre with crisp sides, narrowing forward
    z += 0.009 * (1 - step(edge - 0.014, edge + 0.014, abs(x)))
    z -= 0.075 * (1 - math.cos(a))
    y -= BOW * u * u * step(1.7, NOSE, v)
    return V((x, y, z))


def rear_y(z):
    return -0.31 + 0.055 * max(0, (z - 1.165) / 0.54)


CORNER = 0.07


def cab(u, s):
    """Cab from the door opening back round the corner to the middle of the rear wall (u falls from -0.19 to -1.2)."""
    w, z = section(s)
    k = 0.0 if u > -0.24 else step(-0.24, -0.35, u) if u > -0.35 else 1.0
    flat = s if s < 1.0 else 1.0 + 0.841 * (s - 1.0) if s < 1.3 else 1.165 + 0.97 * (s - 1.21)
    z = z * (1 - k) + flat * k
    w = w * (1 - k) + (width(min(z, 0.95)) - 0.105 * step(0.98, 1.30, z) - 0.21 * max(0, z - 1.25) - 0.02 * max(0, z - 1.25)) * k if k else w
    r = rear_y(z)
    if u > -0.24:
        # Ease the wall so the corner starts where it is.
        return V((-w, r + CORNER + (u + 0.24), z))
    if u > -0.35:
        a = (-0.24 - u) / 0.11 * math.pi / 2
        return V((-(w - CORNER + CORNER * math.cos(a)), r + CORNER - CORNER * math.sin(a), z))
    t = (-0.35 - u) / 0.85
    return V((-(w - CORNER) * (1 - t), r, z))


ROOF_X, ROOF_F, ROOF_B = 0.742, 0.600, -0.268


def roof(a, b):
    """a is x / half width, b runs from -1 at the back to 1 at the windscreen."""
    bulge = max(0, 1 - abs(a) ** 2.8) ** 0.5 * max(0, 1 - abs(b) ** 4) ** 0.5
    front = ROOF_F - 0.045 * a * a
    y = ROOF_B + (front - ROOF_B) * (b + 1) / 2
    x = a * ROOF_X * (1 - 0.02 * max(0, b))
    return V((x, y, 1.694 + 0.106 * bulge - 0.012 * max(0, a * a - 0.8)))


def screen(u, t, lift=0.0):
    """Windscreen: u from -1 to 1 across, t from 0 at the base to 1 at the top."""
    w = 0.815 + (0.678 - 0.815) * t
    y = 1.075 + (0.592 - 1.075) * t - (0.095 - 0.05 * t) * u * u
    z = 1.176 + (1.694 - 1.176) * t + 0.016 * math.sin(math.pi * t) - 0.006 * u * u
    return V((w * u, y, z))
