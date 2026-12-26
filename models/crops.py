"""Corn in October: dry rows standing in half the corn fields, stubble in the rest.
  pictures: blender -b --factory-startup -P models/crops.py -- pictures <out>     writes <out>/skins/*.rgba
  fields:   python3 models/crops.py fields <export folder> <out>                  writes <out>/crops.json (studs, for send_model.py)
The export folder comes from: lune run tests/run.luau export <folder>"""
import json
import math
import pathlib
import sys

WIDE, TALL = 8.0, 8.8  # one picture of a row, in studs: 2.2 m of row, 2.5 m high
ROW = 2.7  # studs between rows: 30 inches
TURN = math.radians(8)  # the fields lean with the lots in Land.luau
CO, SI = math.cos(TURN), math.sin(TURN)


def pictures(out):
    import random
    sys.argv = [sys.argv[0], "--", out]  # plants.py reads its folder from here
    src = (pathlib.Path(__file__).parent / "plants.py").read_text().split("\npine()\nsumac()")[0]
    space = {"__name__": "plants"}
    exec(compile(src, "plants.py", "exec"), space)  # its drawing tools, without making the trees
    Sheet = space["Sheet"]

    def blade(s, x, y, side, length, droop, wide, tone):
        """A dry leaf: out from the stalk, over, and hanging with a twist."""
        r, pts = s.r, []
        r1, r2 = r.uniform(3, 7), r.uniform(0, 6)  # where it twists, and how it wanders
        for i in range(9):
            t = i / 8
            px = x + side * length * (t - 0.42 * t * t * droop) + 0.010 * math.sin(r2 + t * 6) * t
            py = y + length * (0.80 * t - 1.75 * droop * t * t)
            pts.append((px, max(py, 0.004), wide * (0.55 + 1.5 * t) * (1 - t) ** 0.6 * (1 - 0.6 * abs(math.sin(t * r1 + x * 40)))))
        s.z += 0.0006
        for i in range(8):
            a, b = pts[i], pts[i + 1]
            k = tone * (1 - 0.22 * i / 8) * r.uniform(0.90, 1.06)
            up, down = (0.86 * k, 0.72 * k, 0.47 * k), (0.66 * k, 0.53 * k, 0.33 * k)
            for lo, hi, c in ((0, 1, up), (-1, 0, down)):
                s.poly([(a[0], a[1] + lo * a[2]), (b[0], b[1] + lo * b[2]), (b[0], b[1] + hi * b[2] + 1e-5), (a[0], a[1] + hi * a[2] + 1e-5)], c)

    def stalk(s, x, h, tone):
        r = s.r
        lean = r.uniform(-0.07, 0.07)
        for i in range(10):
            a, b = i / 10, (i + 1) / 10
            s.z += 0.0002
            w = 0.0075 * (1 - 0.55 * a)
            k = tone * (0.85 if i % 2 else 1.0)
            s.poly([(x + lean * a - w, h * a), (x + lean * b - w * 0.9, h * b), (x + lean * b + w * 0.9, h * b), (x + lean * a + w, h * a)], (0.74 * k, 0.62 * k, 0.36 * k))
        return lean

    s = Sheet(11)
    r = s.r
    plants = [(i + r.uniform(0.2, 0.8)) / 13 for i in range(13)]
    for layer, tone in ((0, 0.42), (1, 0.66), (2, 0.92)):
        s.z = layer * 0.5
        for i, x0 in enumerate(plants):
            x1 = (x0 + layer * 0.37 / 13 * 5) % 1
            h, state = r.uniform(0.68, 0.87), r.getrandbits(32)
            for shift in (-1, 0, 1):  # drawn three times over, so the picture repeats without a seam
                r.seed(state)
                x, t = x1 + shift, tone * r.uniform(0.86, 1.08)
                lean = stalk(s, x, h, t)
                side = r.choice((-1, 1))
                for k in range(12):
                    y = h * (0.10 + 0.076 * k + r.uniform(-0.02, 0.02))
                    blade(s, x + lean * y / h, y, side, r.uniform(0.13, 0.25) * (1.1 - 0.04 * k), r.uniform(0.7, 1.7), r.uniform(0.011, 0.019), t * r.uniform(0.70, 1.12))
                    side = -side
                if r.random() < 0.75:  # an ear hanging in its husk
                    y, e = h * r.uniform(0.42, 0.52), r.choice((-1, 1))
                    s.z += 0.001
                    p, q = (x + e * 0.008, y), (x + e * 0.045, y - 0.095)
                    s.poly([p, (p[0] + e * 0.026, p[1] - 0.012), (q[0] + e * 0.014, q[1] + 0.02), q, (q[0] - e * 0.016, q[1] + 0.028)], (0.93 * t, 0.83 * t, 0.60 * t))
                for k in range(9):  # tassel
                    a = r.uniform(-0.7, 0.7)
                    ln = r.uniform(0.06, 0.125)
                    q = (x + lean + math.sin(a) * ln * 0.7, h + math.cos(a) * ln)
                    s.z += 0.0002
                    s.poly([(x + lean - 0.002, h - 0.005), (x + lean + 0.002, h - 0.005), (q[0] + 0.004, q[1]), (q[0] - 0.002, q[1] + 0.006)], (0.80 * t, 0.66 * t, 0.42 * t))
            r.seed(state + i)
    s.save("leaf_corn", 512)

    s = Sheet(12)  # looking down on the tops
    r = s.r
    s.poly([(-1, -1), (2, -1), (2, 2), (-1, 2)], (0.30, 0.24, 0.14))
    for i in range(1500):
        x, y, a, ln, t = r.random(), r.random(), r.uniform(0, 6.283), r.uniform(0.07, 0.15), 0.45 + 0.5 * i / 1500 * r.uniform(0.75, 1.1)
        for sx in (-1, 0, 1):
            for sy in (-1, 0, 1):
                if -0.2 < x + sx < 1.2 and -0.2 < y + sy < 1.2:
                    dx, dy = math.cos(a) * ln, math.sin(a) * ln
                    nx, ny = -math.sin(a) * 0.006, math.cos(a) * 0.006
                    p = (x + sx, y + sy)
                    s.poly([p, (p[0] + dx * 0.5 + nx, p[1] + dy * 0.5 + ny), (p[0] + dx, p[1] + dy), (p[0] + dx * 0.5 - nx, p[1] + dy * 0.5 - ny)], (0.86 * t, 0.71 * t, 0.45 * t))
        s.z += 0.0004
    s.save("corn_top", 256)

    s = Sheet(13)  # stubs and trash left by the chopper; the picture is 4 studs wide and 1 high
    r = s.r
    for i in range(16):
        x, h, w, t, lean = r.random(), r.uniform(0.35, 0.92), r.uniform(0.011, 0.016), r.uniform(0.6, 1), r.uniform(-0.03, 0.03)
        for shift in (-1, 0, 1):
            s.z += 0.0001
            s.poly([(x + shift - w, 0), (x + shift + lean - w, h), (x + shift + lean + w, h - 0.06), (x + shift + w, 0)], (0.84 * t, 0.72 * t, 0.46 * t))
    for i in range(80):
        x, y, a, t = r.random(), r.uniform(0, 0.22), r.uniform(-0.5, 0.5), r.uniform(0.5, 1)
        for shift in (-1, 0, 1):
            s.twig((x + shift, y), (x + shift + 0.10, max(0, y + a * 0.2)), 0.012, 0.8 * t)
    s.save("leaf_stubble", 128)


def fields(src, out):
    import array
    data = json.load(open(src + "/county.json"))
    n, step, half = data["grid"], data["step"], data["half"]
    height = array.array("f")
    height.frombytes(open(src + "/heights.bin", "rb").read())
    crop = open(src + "/crops.bin", "rb").read()

    def at(x, z):
        i, j = int((x + half) // step), int((z + half) // step)
        return crop[j * n + i] if 0 <= i < n and 0 <= j < n else 0

    def level(x, z):
        u, v = (x + half) / step - 0.5, (z + half) / step - 0.5
        i, j = max(0, min(n - 2, int(u))), max(0, min(n - 2, int(v)))
        a, b = u - i, v - j
        k = j * n + i
        return (height[k] * (1 - a) + height[k + 1] * a) * (1 - b) + (height[k + n] * (1 - a) + height[k + n + 1] * a) * b

    def world(u, v):
        return u * CO - v * SI, u * SI + v * CO

    # How far each spot is from a road, on a coarse grid
    near = {}
    for road in data["roads"]:
        if road["drive"]:
            continue
        for x, z in list(zip(road["x"], road["z"]))[::max(1, int(16 / road["ds"]))]:
            i, j = int(x // 32), int(z // 32)
            for a in range(-7, 8):
                for b in range(-7, 8):
                    d = math.hypot(a, b) * 32
                    if d < near.get((i + a, j + b), 1e9):
                        near[i + a, j + b] = d

    buckets, CELL, MOST = {}, 900, 15000

    def sheet(mat, pts, uv, normal, shade):
        x, z = pts[0][0], pts[0][2]
        line = buckets.setdefault((mat, int(x // CELL), int(z // CELL)), [])
        if not line or len(line[-1]["f"]) // 12 + 2 > MOST:
            line.append({"v": [], "n": [], "c": [], "u": [], "f": []})
        m = line[-1]
        base = len(m["v"]) // 3
        for p, t, s in zip(pts, uv, shade):
            m["v"] += [round(p[0], 2), round(p[1], 2), round(p[2], 2)]
            m["n"] += normal
            m["c"].append(s)
            m["u"] += [round(t[0], 3), round(t[1], 3)]
        for t in ((0, 1, 2), (0, 2, 3)):
            for i in t:
                pass
            m["f"] += [base + i for i in t] * 4

    def card(mat, a, b, tall, u0, u1, normal, dark):
        """An upright strip between two spots on the ground."""
        ya, yb = level(*a) - 0.25, level(*b) - 0.25
        sheet(mat, [(a[0], ya, a[1]), (b[0], yb, b[1]), (b[0], yb + tall, b[1]), (a[0], ya + tall, a[1])],
              [(u0, 1), (u1, 1), (u1, 0), (u0, 0)], normal, (dark, dark, 1, 1))

    M = 16.0
    lim = int(half * 1.15 // M)
    kind = {}
    for i in range(-lim, lim):
        for j in range(-lim, lim):
            got = {at(*world((i + a) * M, (j + b) * M)) for a in (0.1, 0.9) for b in (0.1, 0.9)}
            if len(got) == 1:
                kind[i, j] = got.pop()
    stand = {k for k, v in kind.items() if v == 1}
    up = [0.0, 0.94, 0.34]
    import random
    r = random.Random(4)
    for i, j in sorted(stand):
        rim = [d for d in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (i + d[0], j + d[1]) not in stand]
        u, v = i * M, j * M
        lines = [v + ROW * (k + 0.5) + 0.1 for k in range(6)]
        if not rim:
            ring2 = any((i + a, j + b) not in stand for a in (-2, 0, 2) for b in (-2, 0, 2))
            lines = lines[::3] if ring2 else lines[3:4]
        for w in lines:
            p = r.random()
            card("Corn", world(u, w), world(u + M, w), TALL * r.uniform(0.93, 1.05), p, p + M / WIDE, up, 0.45)
        for d in rim:  # the ends of rows: a few cards set across them
            if d[0]:
                for back in (0.6, 2.6, 5.4):
                    e = u + (M - back if d[0] > 0 else back)
                    p = r.random()
                    card("Corn", world(e, v), world(e, v + M), TALL * r.uniform(0.92, 1.03), p, p + M / WIDE, up, 0.45)
        if not rim:
            c = [world(u, v), world(u, v + M), world(u + M, v + M), world(u + M, v)]
            sheet("CornTop", [(x, level(x, z) + TALL * 0.74, z) for x, z in c], [(x / 9, z / 9) for x, z in c], [0.0, 1.0, 0.0], (0.8,) * 4)
    for (i, j), v in sorted(kind.items()):
        if v != 2:
            continue
        x, z = world((i + 0.5) * M, (j + 0.5) * M)
        far = near.get((int(x // 32), int(z // 32)), 1e9)
        if far > 200:
            continue
        for k in range(0, 6, 1 if far < 90 else 2):
            w, p = j * M + ROW * (k + 0.5), r.random()
            card("Stubble", world(i * M, w), world((i + 1) * M, w), 1.15, p, p + M / 4, [0.0, 1.0, 0.0], 0.75)
    parts, by = [], {}
    for (mat, cx, cz), line in sorted(buckets.items()):
        for i, m in enumerate(line):
            by[mat] = by.get(mat, 0) + len(m["f"]) // 12
            parts.append({"name": f"{mat}_{cx}_{cz}_{i}", "mat": mat, **m})
    json.dump(parts, open(out + "/crops.json", "w"), separators=(",", ":"))
    print("CROPS", len(parts), "meshes", by, "cells standing", len(stand))


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
if args[0] == "pictures":
    pictures(args[1])
else:
    fields(args[1], args[2])
