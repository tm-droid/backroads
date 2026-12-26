"""Rust, stains and road film: what fifteen salted winters and no car wash do to a white van."""
import math
import random

from van_kit import *  # noqa: F403
from van_shape import *  # noqa: F403

LEFT_ = (-1, 0, 0)


def over(surf, pts, mat, want=LEFT_, lift=0.0007):
    """Thin flat shape lying on a surface."""
    u, v = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    n = normal_at(surf, u, v)
    n = n if n.dot(V(want)) > 0 else -n
    ring_ = [surf(*p) + n * lift for p in pts]
    k = len(pts)
    return facing(soft(ring_ + [surf(u, v) + n * lift], [(i, (i + 1) % k, k) for i in range(k)], mat, 80), lambda q: V(want))


def blot(rng, surf, u, v, r, mat, flat_=1.0, turn=0.0, want=LEFT_, n=7):
    co, si = math.cos(turn), math.sin(turn)
    pts = []
    for i in range(n):
        a, k = 2 * math.pi * i / n, r * rng.uniform(0.45, 1.25)
        x, y = math.cos(a) * k, math.sin(a) * k * flat_
        pts.append((u + x * co - y * si, v + x * si + y * co))
    return over(surf, pts, mat, want)


def eaten(rng, surf, u, v, turn, size, want=LEFT_):
    """One rusted patch: pale halo, dark middle, specks trailing along the edge."""
    o = [blot(rng, surf, u, v, size * 1.35, "RustPale", 0.42, turn, want, 8), blot(rng, surf, u, v, size, "Rust", 0.36, turn, want).moved(T(V(want) * 0.0006))]
    for _ in range(2):
        d, e = rng.uniform(-3.4, 3.4) * size, rng.uniform(-0.2, 0.9) * size
        o.append(blot(rng, surf, u + math.cos(turn) * d - math.sin(turn) * e, v + math.sin(turn) * d + math.cos(turn) * e, size * rng.uniform(0.15, 0.38), "Rust", 0.7, turn, want, 5))
    return Mesh().add(o)


def run(rng, surf, u, v, w, h, want=LEFT_):
    """Stain running down from a seam or screw."""
    k = rng.uniform(-0.2, 0.2) * w
    return over(surf, [(u - w / 2, v), (u + w / 2, v), (u + w * 0.30 + k, v - h * 0.55), (u + k, v - h), (u - w * 0.28 + k, v - h * 0.5)], "RustStain", want, 0.0005)


def low_edge(y, z0):
    """Bottom of the paint at y: the sill line, or the top of the wheel opening."""
    for c in (AXLE_F, AXLE_R):
        d = abs(y - c) / (ARCH_A * 1.13)
        if d < 1:
            return max(z0, ARCH_Z + ARCH_B * 1.13 * (1 - d**ARCH_K) ** (1 / ARCH_K))
    return z0


def film(rng, surf, y0, y1, z0, want=LEFT_, tops=(0.74,), floor=low_edge):
    """Dried road spray with an uneven top, heavier behind the wheels. Its rows sit on the body's own creases."""
    o = []
    n = max(4, int(abs(y1 - y0) / 0.13))
    for k, top_ in enumerate(tops):
        hi = []
        for i in range(n + 1):
            y = y0 + (y1 - y0) * i / n
            a = floor(y, z0)
            up = sum(0.10 * math.exp(-((y - c + 0.55) / 0.30) ** 2) for c in (AXLE_F, AXLE_R)) if want == LEFT_ else 0
            b = max(a + 0.012, top_ + up + rng.uniform(-0.010, 0.010))
            m = normal_at(surf, y, (a + b) / 2)
            m = (m if m.dot(V(want)) > 0 else -m) * 0.0012
            zs = [a] + [max(a, min(b, z)) for z in (0.648, 0.662)] + [b]
            hi.append([surf(y, z) + m for z in zs])
        o.append(sheet([list(r) for r in zip(*hi)], "Grime", want, 80))
    return Mesh().add(o)


def door_wear(tag):
    """Wear that travels with a door, in left-hand or right-rear-door space."""
    rng = random.Random({"front": 5, "slide": 8, "back": 21}[tag])
    if tag == "front":
        return Mesh().add(film(rng, side, DOOR_F - 0.006, DOOR_B + 0.006, 0.540), eaten(rng, side, 0.42, 0.556, 0, 0.020), eaten(rng, side, 1.02, 0.552, 0, 0.012), blot(rng, side, 0.262, 1.02, 0.007, "Rust", n=5), run(rng, side, 0.355, 0.985, 0.006, 0.09))
    if tag == "slide":
        return Mesh().add(film(rng, side, SLIDE_F - 0.006, SLIDE_B + 0.006, 0.540), eaten(rng, side, -0.62, 0.556, 0, 0.022), eaten(rng, side, 0.05, 0.553, 0, 0.012), run(rng, side, 0.085, 0.985, 0.006, 0.08))
    w = (0, -1, 0)
    return Mesh().add(film(rng, back, 0.012, 0.738, 0.618, w, (0.78,), lambda y, z: z), eaten(rng, back, 0.60, 0.632, 0, 0.022, w), eaten(rng, back, 0.10, 0.628, 0, 0.012, w), run(rng, back, 0.722, 0.762, 0.012, 0.11, w), run(rng, back, 0.718, 1.462, 0.010, 0.13, w), run(rng, back, 0.62, 1.285, 0.008, 0.10, w))


def wear():
    rng = random.Random(17)
    left, right = [], []
    for o in (left, right):
        o.append(film(rng, side, JOIN - 0.01, DOOR_F + 0.012, 0.462, tops=(0.72,)))
        o.append(film(rng, tail, (DOOR_B if o is left else SLIDE_B) - 0.012, U1 + 0.004, 0.480, tops=(0.74,)))
    for o, spots in ((left, ((AXLE_R, 4, 0.018), (AXLE_R, 19, 0.030), (AXLE_R, 21, 0.020), (AXLE_F, 20, 0.022), (AXLE_F, 3, 0.012))), (right, ((AXLE_R, 5, 0.014), (AXLE_R, 20, 0.034), (AXLE_R, 17, 0.014), (AXLE_F, 21, 0.024)))):
        for c, i, size in spots:
            e = arch(c, 0.50, 0.50, 1.030, 24)
            (y, z), (y2, z2) = e[i], e[i + 1]
            o.append(eaten(rng, side, y, z, math.atan2(z2 - z, y2 - y), size))
        for y, z, size in ((-2.44, 0.500, 0.026), (-1.02 if o is right else -0.35, 0.486, 0.016), (-2.52, 0.545, 0.014)):
            o.append(eaten(rng, tail, y, z, 0.0, size))
        # Gutter seams let water through: blisters and long stains below them
        for y, h in ((-0.95 if o is right else -0.25, 0.30), (-1.42, 0.16), (-2.05, 0.38), (-2.41, 0.24)):
            o += [run(rng, tail, y, 1.905, rng.uniform(0.010, 0.022), h), run(rng, tail, y - 0.030, 1.905, 0.007, h * 0.45), blot(rng, tail, y - 0.01, 1.900, 0.013, "Rust", 0.4)]
        o.append(run(rng, tail, -2.44, 0.850, 0.010, 0.10))
        for z in (0.765, 1.465):  # below the hinges on the post
            o.append(run(rng, tail, tail_u(0.776, z), z, 0.012, 0.12, (0, -1, 0)))
    left.append(run(rng, side, -0.520, 0.714, 0.030, 0.13))  # spilt fuel
    left.append(eaten(rng, lambda x, y: V((x, y, top(x, y))), 0.22, 2.262, 0.0, 0.010, (0, 0, 1)))
    # Scrape along the right quarter: a gatepost, long ago
    for k, (z, y0, y1) in enumerate(((0.742, -0.98, -1.22), (0.730, -1.04, -1.20), (0.752, -1.10, -1.21))):
        right.append(over(side, [(y0, z), ((y0 + y1) / 2, z + 0.004), (y1, z + 0.001), ((y0 + y1) / 2, z - 0.003)], "BumperGrey" if k else "Rust"))
    emit("Wear", left, Mesh().add(right).mirrored())
