"""The van's master surfaces. Every outer panel is cut from these, so lines and reflections run on across the gaps.
Metres, x right, y forward, z up. side(y, s): the left flank, s is height; body(...) helpers for nose, roof and tail."""
import math

from mathutils import Vector as V

from pickup_kit import step

AXLE_F, AXLE_R, HUB = 1.70, -1.70, 0.366  # wheelbase 3.40 m
TYRE_W, TRACK = 0.225, 0.855  # half track
ARCH_A, ARCH_B, ARCH_Z, ARCH_K = 0.447, 0.425, 0.40, 2.5
SILL = 0.455
WAIST = 1.27  # doors stand up from here; the wings stop
RAIL = 1.905  # rain gutter
DOOR_F, DOOR_B = 1.200, 0.245  # front door
SLIDE_F, SLIDE_B = 0.235, -0.830  # sliding door
BACK_X = 0.752  # edge of the rear door opening
CHANNEL = (0.926, 0.936, 0.994, 1.004)  # shallow groove along the flank; the door rail lies in it
ROWS = [0.56, 0.648, 0.655, 0.662, 0.76, 0.86, CHANNEL[0], 0.931, CHANNEL[1], CHANNEL[2], 0.999, CHANNEL[3], 1.10, 1.20]
UPPER = [1.33, 1.48, 1.63, 1.78]


def width(z):
    if z < 0.95:
        return 0.992 - 0.050 * ((0.95 - z) / 0.5) ** 2 - 0.012 * (1 - step(0.648, 0.662, z))
    return 0.992 - 0.178 * (z - 0.95) ** 1.9


def channel(y, z):
    a, b, c, d = CHANNEL
    return 0.009 * (step(a, b, z) - step(c, d, z)) * (1 - step(2.00, 2.20, y)) * step(-2.46, -2.34, y)


def taper(y):
    return 0.066 * ((y - 1.10) / 1.14) ** 2.2 if y > 1.10 else 0.010 * ((-1.4 - y) / 1.2) ** 2 if y < -1.4 else 0.0


def rho(y, z):
    c = AXLE_F if y > 0 else AXLE_R
    return ((abs(y - c) / ARCH_A) ** ARCH_K + (max(0, z - ARCH_Z) / ARCH_B) ** ARCH_K) ** (1 / ARCH_K)


def arch(c, z0, z1, grow=1.0, n=22):
    """Points over a wheel opening from the front at height z0 to the back at height z1, as (y, z)."""
    k = 2 / ARCH_K
    a0 = math.asin(min(1, max(0, (z0 - ARCH_Z) / ARCH_B / grow)) ** (1 / k))
    a1 = math.pi - math.asin(min(1, max(0, (z1 - ARCH_Z) / ARCH_B / grow)) ** (1 / k))
    out = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        co, si = math.cos(a), math.sin(a)
        out.append((c + math.copysign(abs(co) ** k, co) * ARCH_A * grow, ARCH_Z + si**k * ARCH_B * grow))
    return out


def lean(z):
    """How far the tail slopes forward towards the roof."""
    return 0.085 * max(0, (z - 1.0) / 0.93) ** 1.8 + 0.02 * max(0, (0.75 - z) / 0.3) ** 2


def flank(y, z):
    x = width(z) - channel(y, z) - taper(y)
    if z < 0.92:
        r = rho(y, z)
        x += 0.013 * (1 - step(1.075, 1.12, r)) * step(0.45, 0.62, z)
    return x


# ---------------------------------------------------------------- bonnet, wings and nose
def top(x, y):
    """Height of the bonnet line."""
    h = 1.226 - 0.140 * max(0, (y - 1.58) / 0.69) ** 1.5
    u = min(1.0, abs(x) / 0.86)
    crown = 0.046 - 0.012 * step(1.7, 2.35, y)
    # A broad shallow tray down the middle, dying out towards the nose
    tray = 0.008 * (1 - step(0.300, 0.330, abs(x))) * (1 - step(2.02, 2.20, y))
    return h + crown * (1 - u * u) - tray


SHOULDER, S0 = 0.140, 1.02


def side(y, s):
    """Left flank. Ahead of the door the top of the wing turns in to meet the bonnet."""
    if y <= DOOR_F or s <= S0:
        yb = y + lean(s) * step(-1.9, -2.5, y) if y < -1.9 else y
        return V((-flank(y, s), yb, s))
    k = step(DOOR_F, 1.62, y)
    xs = flank(y, S0)
    a = (s - S0) / (WAIST - S0) * math.pi / 2
    if s <= WAIST:
        c, si = 1 - math.cos(a), math.sin(a)
    else:
        c, si = 1 + (s - WAIST) / (WAIST - S0) * math.pi / 2, 1.0
    x1 = xs - SHOULDER * c
    z1 = S0 + (top(x1, y) - S0) * si
    x0, z0 = flank(y, s), s
    return V((-(x0 + (x1 - x0) * k), y, z0 + (z1 - z0) * k))


def bonnet_edge(y):
    return flank(y, S0) - SHOULDER - 0.012


NOSE_Y, NOSE_X0, JOIN = 2.425, 0.800, 2.24
P0 = V((flank(JOIN, S0), JOIN))
P3 = V((NOSE_X0, NOSE_Y - 0.060))
D0 = (V((flank(JOIN + 1e-3, S0), JOIN + 1e-3)) - V((flank(JOIN - 1e-3, S0), JOIN - 1e-3))).normalized()
D3 = V((1, -2 * 0.060 / NOSE_X0)).normalized()
CORNER = 0.19
PMAX = NOSE_X0 + CORNER  # the seam between wing and nose, measured along the nose


def outer(p):
    """Plan of the nose at distance p from the middle, right side."""
    if p <= NOSE_X0:
        return V((p, NOSE_Y - 0.060 * (p / NOSE_X0) ** 2))
    t = (p - NOSE_X0) / CORNER
    if t > 1:
        return P0 - D0 * (p - PMAX)
    k = 0.075
    a, b, c, d = P3, P3 + D3 * k, P0 + D0 * k, P0
    return a * (1 - t) ** 3 + b * 3 * t * (1 - t) ** 2 + c * 3 * t * t * (1 - t) + d * t**3


def inner(p):
    """Where the nose panel meets the bonnet."""
    q0 = V((P0.x - SHOULDER, JOIN))
    if p <= NOSE_X0:
        x = p / NOSE_X0 * (q0.x - 0.022)
        return V((x, NOSE_Y - 0.060 * (x / NOSE_X0) ** 2 - 0.112))
    a = V((q0.x - 0.022, NOSE_Y - 0.060 * ((q0.x - 0.022) / NOSE_X0) ** 2 - 0.112))
    t = min(1.4, (p - NOSE_X0) / CORNER)
    return a.lerp(q0, t)


def nose(p, s):
    """Painted panel over the lamps, sweeping the wing's own section round the front."""
    sx = 1 if p >= 0 else -1
    p = abs(p)
    a, b = outer(p), inner(p)
    if s <= S0:
        return V((a.x * sx, a.y, s))
    t = (s - S0) / (WAIST - S0) * math.pi / 2
    c, si = (1 - math.cos(t), math.sin(t)) if s <= WAIST else (1 + t - math.pi / 2, 1.0)
    q = a.lerp(b, c) if c <= 1 else a + (b - a) * c
    return V((q.x * sx, q.y, S0 + (top(q.x, q.y) - S0) * si))


def face(p, z, back=0.0):
    """Upright surface under it: grille, lamps, valance and bumper all follow this plan. back > 0 sinks it in."""
    sx = 1 if p >= 0 else -1
    p = abs(p)
    a = outer(p)
    d = (outer(p + 1e-3) - outer(max(0, p - 1e-3))).normalized()
    n = V((-d.y, d.x)) if d.x > 0 or p < NOSE_X0 else V((-d.y, d.x))
    q = a - n * back
    return V((q.x * sx, q.y, z))


def face_normal(p):
    sx = 1 if p >= 0 else -1
    p = abs(p)
    d = (outer(p + 1e-3) - outer(max(0, p - 1e-3))).normalized()
    return V((-d.y * sx, d.x, 0))


# ---------------------------------------------------------------- glass, roof, tail
def screen(u, t, lift=0.0):
    """Windscreen: u from -1 to 1 across, t from 0 at the base to 1 at the top."""
    w = 0.845 + (0.738 - 0.845) * t
    y = 1.600 + (0.995 - 1.600) * t - (0.135 - 0.060 * t) * abs(u) ** 2.4
    z = 1.238 + (1.930 - 1.238) * t + 0.020 * math.sin(math.pi * t) - 0.022 * t * u * u
    return V((w * u, y, z))


ROOF_B, ROOF_X, ROOF_H = -2.575, 0.822, 0.128
RIBS = (-0.52, -0.26, 0.0, 0.26, 0.52)


def roof_front(a):
    return 1.000 - 0.098 * abs(a) ** 2.4


def roof(a, y):
    """Roof over (a = x / half width, y)."""
    yf = roof_front(a)
    d1 = min(1, max(0, (yf - y) / 0.62))
    d0 = min(1, max(0, (y - ROOF_B) / 0.20))
    b = max(0, 1 - abs(a) ** 3.2) ** 0.5 * max(0, 1 - (1 - d1) ** 2.4) ** 0.5 * max(0, 1 - (1 - d0) ** 2.2) ** 0.5
    x = a * ROOF_X
    z = 1.932 - 0.020 * step(0.55, 1.0, 1 - d1) * a * a + ROOF_H * b
    for r in RIBS:
        z += 0.0055 * (1 - step(0.022, 0.040, abs(x - r))) * step(-2.40, -2.32, y) * (1 - step(0.22, 0.32, y))
    return V((x, y, z))


def tail_y(x, z):
    return -2.655 + lean(z) + 0.012 * (x / 0.8) ** 2


CR = 0.062
U1, U2, U3 = -2.655 + CR + 0.012, -2.700, -2.900  # end of the side, end of the bend, edge of the door opening


def tail(u, z):
    """Left flank from about y = -2 back, round the corner, to the edge of the rear door opening (u falls)."""
    if u >= U1:
        return side(u, z)
    w = flank(U1, z)
    yc = U1 + lean(z)
    if u >= U2:
        a = (U1 - u) / (U1 - U2) * math.pi / 2
        return V((-(w - CR + CR * math.cos(a)), yc - CR * math.sin(a), z))
    q = (U2 - u) / (U2 - U3)
    x = (w - CR) * (1 - q) + BACK_X * q
    return V((-x, yc - CR - 0.0, z))


def tail_u(x, z):
    """The u that lands on half width x on the back face."""
    w = flank(U1, z) - CR
    return U2 - (U2 - U3) * (w - x) / (w - BACK_X)


def back(x, z):
    return V((x, U1 + lean(z) - CR, z))
