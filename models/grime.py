"""Road dirt on the lower body of every car: a thin see-through skin over the outside, with one picture for all of them.
blender -b -P models/grime.py -- <picture folder> <car.json>...
Writes grime_c.rgba (512 px) and adds the mesh "Grime" to each file; run again it replaces the old one. The picture spans
from axle to axle and repeats, a wheel at u 0.5, so the fans behind the wheels fall right on any car."""
import json
import pathlib
import re
import sys

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

here = pathlib.Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1 :]
STUD = 0.28
HIGH = 0.85  # metres above the lowest edge of the body where it ends
SPAN = 2.7  # metres of car the picture shows, from one axle to the next
OFF = 0.014  # studs above the paint
BODY = ("Paint", "PaintLower", "PaintDark", "Plain")
wheelbase = {"Bus": 6.5, "BoxTruck": 4.2}
specs = (here.parent / "src/shared/Drive/Specs.luau").read_text()
for kind, base in re.findall(r"\n\t(\w+) = \{.*?wheelbase = ([\d.]+)", specs, re.S):
    wheelbase[kind] = float(base)

rng = np.random.default_rng(5)
N = 512


def noise(across, up):
    """Smooth noise that repeats along the car, -1..1."""
    g = rng.random((up + 1, across))
    y, x = np.mgrid[0:N, 0:N] / N
    x, y = x * across, y * up
    i, j = x.astype(int), y.astype(int)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    a = g[j, i] * (1 - u) + g[j, (i + 1) % across] * u
    b = g[j + 1, i] * (1 - u) + g[j + 1, (i + 1) % across] * u
    return (a * (1 - v) + b * v) * 2 - 1


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def picture():
    row, col = np.mgrid[0:N, 0:N]
    h = (1 - (row + 0.5) / N) * HIGH  # metres above the lowest edge
    u = (col + 0.5) / N
    soft = noise(5, 2) * 0.6 + noise(13, 5) * 0.4
    film = 0.60 * smooth(0.50, 0.04, h + 0.09 * soft)
    back = (0.5 - u) * SPAN - 0.30  # behind the tyre's rear edge
    top = 0.30 + 0.30 * smooth(0.0, 0.5, back) - 0.10 * smooth(0.6, 1.5, back)
    here_ = smooth(-0.10, 0.06, back) * smooth(1.05, 0.40, back)
    fan = here_ * smooth(top + 0.12, top - 0.24, h + 0.08 * soft)
    fine, grit = noise(250, 110), noise(120, 50)
    # Flung drops, thick behind the wheel and few above the fan
    drops = np.zeros((N, N))
    for _ in range(5200):
        t, y = rng.gamma(2.0, 0.24), abs(rng.normal(0, 0.27))
        if rng.random() < 0.25:
            t, y = rng.uniform(-1.6, 1.05), abs(rng.normal(0, 0.10))
        if y > 0.78 or t > 1.2:
            continue
        r = 0.0016 + 0.0032 * rng.random() ** 3  # metres
        cx, cy = (0.5 - (t + 0.30) / SPAN) * N, (1 - y / HIGH) * N
        wide, tall = r / SPAN * N * rng.uniform(1.0, 1.9), r / HIGH * N
        reach = int(max(wide, tall) * 2 + 2)
        ys, xs = np.mgrid[int(cy) - reach : int(cy) + reach + 1, int(cx) - reach : int(cx) + reach + 1]
        dot = np.clip(1.25 - np.hypot((xs - cx) / (wide + 0.35), (ys - cy) / (tall + 0.35)), 0, 1) * min(1, wide + 0.45)
        ok = (ys >= 0) & (ys < N)
        at = (ys[ok], xs[ok] % N)
        drops[at] = np.maximum(drops[at], dot[ok])
    runs = noise(110, 2) * smooth(0.6, 0.2, h)
    a = 1 - (1 - film * (1 + 0.18 * runs)) * (1 - 0.70 * fan * (1 + 0.16 * grit)) * (1 - 0.85 * drops)
    a *= smooth(HIGH, HIGH - 0.12, h) * (0.92 + 0.08 * fine)
    tone = 0.88 + 0.05 * grit + 0.05 * soft - 0.16 * fan - 0.16 * drops
    px = np.empty((N, N, 4))
    px[..., :3] = np.clip(tone, 0, 1)[..., None]
    px[..., 3] = np.clip(a, 0, 0.94)
    folder = pathlib.Path(args[0])
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "grime_c.rgba").write_bytes((px * 255 + 0.5).astype(np.uint8).tobytes())


def cut(poly, high):
    """What of a polygon of (place, normal) lies below a height."""
    out = []
    for i, (p, n) in enumerate(poly):
        q, m = poly[i - 1]
        if (p.y <= high) != (q.y <= high):
            t = (high - q.y) / (p.y - q.y)
            out.append((q.lerp(p, t), m.lerp(n, t)))
        if p.y <= high:
            out.append((p, n))
    return out


def dirty(file):
    parts = [d for d in json.loads(file.read_text()) if d["mat"] != "Grime"]
    kind = next(k for k in wheelbase if file.stem.lower().startswith(k.lower()))
    base = wheelbase[kind] / STUD
    v, tri = [], []
    for d in parts:
        if d["name"].startswith("Wheel") or d["mat"] in ("Mud",):
            continue
        b = len(v)
        v += [Vector(d["v"][i : i + 3]) for i in range(0, len(d["v"]), 3)]
        tri += [tuple(b + k for k in d["f"][i : i + 3]) for i in range(0, len(d["f"]), 12)]
    tree = BVHTree.FromPolygons(v, tri)
    wheels = [d["v"][2::3] for d in parts if d["name"].startswith("Wheel_R")]
    rear = (min(map(min, wheels)) + max(map(max, wheels))) / 2 if wheels else base / 2
    # A body starts at its sills, whatever hangs lower
    edge = min(min(d["v"][1::3]) for d in parts if d["mat"] in ("Paint", "PaintLower"))
    high, total = edge + HIGH / STUD, 0
    made = {}
    least = 0.0015 if len(parts) > 60 else 0.005  # square studs: bevels too fine to see dirt on
    for d in parts:
        if d["mat"] not in BODY or d["name"].startswith("Wheel"):
            continue
        P = [Vector(d["v"][i : i + 3]) for i in range(0, len(d["v"]), 3)]
        Q = [Vector(d["n"][i : i + 3]) for i in range(0, len(d["n"]), 3)]
        for i in range(0, len(d["f"]), 12):
            f = d["f"][i : i + 12]
            p = [P[k] for k in f[:3]]
            if min(q.y for q in p) >= high - 0.05:
                continue
            flat = (p[1] - p[0]).cross(p[2] - p[0])
            if flat.length / 2 < least:
                continue
            flat.normalize()
            mid = (p[0] + p[1] + p[2]) / 3
            # Faces that look sideways, back or forward and are the first thing you meet from out there
            way = Vector((1 if flat.x > 0 else -1, 0, 0)) if abs(flat.x) > abs(flat.z) else Vector((0, 0, 1 if flat.z > 0 else -1))
            if flat.dot(way) < 0.35 or mid.dot(way) < 0:
                continue
            hit = tree.ray_cast(mid + way * 30, -way)[0]
            if hit is None or (hit - mid).length > 0.06:
                continue
            poly = cut([(P[a], Q[b]) for a, b in zip(f[:3], f[3:6])], high)
            if len(poly) < 3:
                continue
            m = made.setdefault(d["name"], {"from": d, "v": [], "n": [], "u": [], "f": []})
            k = len(m["v"]) // 3
            for q, n in poly:
                n = n.normalized() if n.length > 0.1 else flat
                q = q + n * OFF
                m["v"] += [round(x, 4) for x in q]
                m["n"] += [round(x, 3) for x in n]
                along = 0.5 + (rear - q.z) / base
                if way.z:
                    along = (0.24 if way.z > 0 else 0.86) + q.x / base  # tail and nose, seen across
                m["u"] += [round(along, 4), round(min(max((high - q.y) / (high - edge), 0.003), 0.997), 4)]
            for j in range(1, len(poly) - 1):
                t = [k, k + j, k + j + 1]
                m["f"] += t + t + [0, 0, 0] + t
                total += 1
    for name, m in made.items():
        d = {k: x for k, x in m["from"].items() if k not in ("v", "n", "c", "u", "f", "rgb", "rough", "metal", "alpha", "uses", "mirrors", "screen", "wipers", "solids")}
        d.update(mat="Grime", v=m["v"], n=m["n"], c=[1], u=m["u"], f=m["f"])
        parts.append(d)
    file.write_text(json.dumps(parts, separators=(",", ":")))
    print("GRIME", file.name, total, "triangles in", len(made), "parts")


picture()
for name in args[1:]:
    dirty(pathlib.Path(name))
