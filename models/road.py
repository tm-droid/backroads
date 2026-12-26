#!/usr/bin/env python3
"""The sample road as a mesh, in studs, driving towards -z. Same file format as export.py.
route() is mirrored in tools/scene.luau: change both."""
import json
import math
import random
import sys

random.seed(4)


def route(t):
    """Centre line after t studs: x, height."""
    return -6 + 48 * (1 - math.cos(t / 230)) - 14 * math.sin(t / 95) * min(1, max(0, t) / 300), 200 + 7 * (1 - math.cos(t / 165))


def frame(t):
    x, y = route(t)
    x2, y2 = route(t + 1)
    d = math.hypot(x2 - x, 1)
    bend = (route(t + 12)[0] - 2 * x + route(t - 12)[0]) / 144
    return x, y, 1000 - t, 1 / d, (x2 - x) / d, max(-0.06, min(0.06, bend * 14))


def wobble(t, seed):
    return math.sin(t * 0.113 + seed) * 0.5 + math.sin(t * 0.37 + seed * 2.1) * 0.3 + math.sin(t * 0.91 + seed * 3.7) * 0.2


def strip(name, offs, lift, shade, tile, t0=-260, t1=1500, step=5, gaps=None):
    v, n, c, u, f = [], [], [], [], []
    ts = [t0 + step * i for i in range(int((t1 - t0) / step) + 1)]
    m = len(offs(0))
    for t in ts:
        x, y, z, rx, rz, bank = frame(t)
        for o in offs(t):
            crown = -abs(o) * 0.02
            v += [round(x + rx * o, 3), round(y + crown + bank * o + lift(o), 3), round(z + rz * o, 3)]
            n += [round(-bank, 3), 1, 0]
            c.append(round(shade(t, o), 2))
            u += [round(o / tile, 3), round(t / tile, 3)]
    for i in range(len(ts) - 1):
        if gaps and gaps(ts[i]):
            continue
        for j in range(m - 1):
            a, b, d, e = i * m + j, i * m + j + 1, (i + 1) * m + j, (i + 1) * m + j + 1
            for q in ((a, b, e), (a, e, d)):
                f += list(q) * 4
    return {"name": "Road", "mat": name, "v": v, "n": n, "c": c, "u": u, "f": f}


patches = [(random.uniform(-200, 1400), random.uniform(10, 45), random.choice((-1, 1)), random.uniform(0.72, 0.86)) for _ in range(22)]


def tarmac(t, o):
    track = max(math.exp(-((abs(abs(o) - 6) - 2.7) ** 2) / 0.9), 0)  # tyres polish and darken two bands in each lane
    s = 0.90 - 0.13 * track + 0.05 * wobble(t, 1) - 0.10 * math.exp(-((abs(o) - 6) ** 2) / 0.5)  # and oil drips down the middle
    for a, ln, side, k in patches:
        if a < t < a + ln and 1 < o * side < 11:
            s *= k
    return max(0.4, min(1, s))


W = 12.0
parts = [
    strip("Asphalt", lambda t: [-W - 0.5 * wobble(t, 3) - 0.6] + [-W + i for i in range(0, 25)] + [W + 0.5 * wobble(t, 5) + 0.6], lambda o: 0.0, tarmac, 7.2),
    strip("Gravel", lambda t: [-W - 4.6 - 1.0 * wobble(t, 7), -W - 2, -W + 0.4, W - 0.4, W + 2, W + 4.6 + 1.0 * wobble(t, 9)][:3], lambda o: -0.10 - max(0, abs(o) - W) * 0.10, lambda t, o: 0.82 + 0.12 * wobble(t, 2), 6.0),
    strip("Gravel", lambda t: [W - 0.4, W + 2, W + 4.6 + 1.0 * wobble(t, 9)], lambda o: -0.10 - max(0, abs(o) - W) * 0.10, lambda t, o: 0.82 + 0.12 * wobble(t, 4), 6.0),
]
for o in (-0.42, 0.42):
    parts.append(strip("LineYellow", lambda t, o=o: [o - 0.19, o + 0.19], lambda _: 0.025, lambda t, _: 0.80 + 0.17 * wobble(t * 2, 1), 7.2))
for s in (-1, 1):
    parts.append(strip("LineWhite", lambda t, s=s: [s * 11.2 - 0.19, s * 11.2 + 0.19], lambda _: 0.025, lambda t, _: 0.76 + 0.20 * wobble(t * 2, s), 7.2))
json.dump(parts, open(sys.argv[1], "w"), separators=(",", ":"))
print("ROAD", sum(len(p["f"]) for p in parts) // 12, "triangles")
