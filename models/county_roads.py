#!/usr/bin/env python3
"""Roads, junctions, driveways, yards, kerbs and guide rails as meshes, in the same JSON format as road.py.
county_roads.py <export folder> <out folder>   writes nw, ne, sw and se .json, one per quarter of the map
The export folder comes from: lune run tests/run.luau export <folder>"""
import bisect
import json
import math
import random
import sys

data = json.load(open(sys.argv[1] + "/county.json"))
CELL = 1340  # meshes are cut up on this grid, so far ones can be hidden
MOST = 15000  # triangles in one mesh; Roblox allows 20,000
WEAR, SCAR, LIFT = 0.03, 0.04, 0.055  # above the tarmac: dark wheel tracks, cracks and patches, paint
buckets = {}


def wobble(t, seed):
    return math.sin(t * 0.113 + seed) * 0.5 + math.sin(t * 0.37 + seed * 2.1) * 0.3 + math.sin(t * 0.91 + seed * 3.7) * 0.2


def bucket(mat, x, z, tris):
    key = (mat, int(x // CELL), int(z // CELL))
    line = buckets.setdefault(key, [])
    if not line or len(line[-1]["f"]) // 12 + tris > MOST:
        line.append({"v": [], "n": [], "c": [], "u": [], "f": []})
    return line[-1]


def grid(mat, rows, shade, tile, along=None, uv=None):
    """A sheet through rows of points, left to right as you face the later rows. shade(row, column) -> 0..1.
    `along` gives lengthwise texture positions; without it the texture lies flat on the map. uv(row, column) sets both."""
    count, wide = len(rows), len(rows[0])
    if count < 2:
        return
    normals = []
    for i in range(count):
        line = []
        a, b = rows[max(0, i - 1)], rows[min(count - 1, i + 1)]
        for j in range(wide):
            p, q = rows[i][max(0, j - 1)], rows[i][min(wide - 1, j + 1)]
            ux, uy, uz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
            vx, vy, vz = b[j][0] - a[j][0], b[j][1] - a[j][1], b[j][2] - a[j][2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            d = math.sqrt(nx * nx + ny * ny + nz * nz) or 1
            line.append((nx / d, ny / d, nz / d) if d > 1e-6 else (0, 1, 0))
        normals.append(line)
    i = 0
    while i < count - 1:
        # Take rows while they stay in one square of the map
        x, z = rows[i][wide // 2][0], rows[i][wide // 2][2]
        cell = (int(x // CELL), int(z // CELL))
        k = i + 1
        while k < count - 1 and (k - i) * wide * 2 < 6000 and (int(rows[k][wide // 2][0] // CELL), int(rows[k][wide // 2][2] // CELL)) == cell:
            k += 1
        m = bucket(mat, x, z, (k - i) * (wide - 1) * 2)
        base = len(m["v"]) // 3
        for r in range(i, k + 1):
            far = 0.0
            for j in range(wide):
                p, n = rows[r][j], normals[r][j]
                if j:
                    q = rows[r][j - 1]
                    far += math.dist(p, q)
                m["v"] += [round(p[0], 2), round(p[1], 3), round(p[2], 2)]
                m["n"] += [round(n[0], 3), round(n[1], 3), round(n[2], 3)]
                m["c"].append(round(max(0.25, min(1, shade(r, j))), 2))
                if uv:
                    m["u"] += [round(t, 4) for t in uv(r, j)]
                else:
                    m["u"] += [round(far / tile, 3), round(along[r] / tile, 3)] if along else [round(p[0] / tile, 3), round(p[2] / tile, 3)]
        for r in range(k - i):
            for j in range(wide - 1):
                a, b, d, e = base + r * wide + j, base + r * wide + j + 1, base + (r + 1) * wide + j, base + (r + 1) * wide + j + 1
                for t in ((a, b, e), (a, e, d)):
                    m["f"] += list(t) * 4
        i = k


CROWN = 0.02


class Road:
    def __init__(self, r):
        self.r, self.ds, self.len = r, r["ds"], r["ds"] * (r["n"] - 1)
        self.rng = random.Random(r["id"])
        self.seed = self.rng.uniform(0, 50)
        self.a, self.b = max(0, r["trimA"]), min(self.len, r["trimB"])
        for i in range(len(r["parts"])):
            r["parts"][i]["to"] = r["parts"][i + 1]["s"] if i + 1 < len(r["parts"]) else self.len
        self.stations = self.pick()
        self.rows = {}

    def get(self, key, s):
        t = max(0, min(self.r["n"] - 1.0001, s / self.ds))
        i = int(t)
        col = self.r[key]
        return col[i] + (col[i + 1] - col[i]) * (t - i)

    def part(self, s):
        return [p for p in self.r["parts"] if p["s"] <= max(s, 0)][-1]

    def pick(self):
        """Closer together where the road bends or dips."""
        must = {self.a, self.b}
        for g in self.r["gaps"]:
            must |= {g["lo"], g["hi"]}
        for span in self.r["spans"]:
            must |= {span["a"], span["b"]}
        must = sorted(m for m in must if self.a <= m <= self.b)
        out = []
        for a, b in zip(must, must[1:]):
            s = a
            while s < b - 0.5:
                out.append(s)
                k = max(abs(self.get("k", s)), abs(self.get("k", min(b, s + 10))))
                step = 5 if k > 1 / 330 else 7 if k > 1 / 700 else 10 if k > 1 / 2500 else 13
                dip = abs(self.get("y", s + 12) - 2 * self.get("y", s) + self.get("y", max(0, s - 12))) / 144
                if dip > 4e-4:
                    step = min(step, 7)
                if self.r["class"] == "ramp":
                    step = min(step, 8)
                s += step if b - s > step * 1.5 else b - s
        return out + [self.b]

    def height(self, s, o):
        bank = self.get("bank", s)
        e = abs(bank)
        inner, outer = -max(CROWN, e), e if e >= CROWN else -CROWN + 2 * e
        left, right = (outer, inner) if bank >= 0 else (inner, outer)
        return self.get("y", s) + (o * right if o >= 0 else -o * left)

    def true(self, s, o, lift=0.0):
        x, z, hx, hz = (self.get(k, s) for k in ("x", "z", "hx", "hz"))
        return (x - hz * o, self.height(s, o) + lift, z + hx * o)

    def at(self, s, o, lift=0.0):
        """The same, but on the flat pieces the mesh is made of, so paint lies exactly on the tarmac."""
        i = max(1, min(len(self.stations) - 1, bisect.bisect_left(self.stations, s)))
        a, b = self.stations[i - 1], self.stations[i]
        f = max(0, min(1, (s - a) / (b - a))) if b > a else 0
        p, q = self.true(a, o, lift), self.true(b, o, lift)
        return tuple(p[k] + (q[k] - p[k]) * f for k in range(3))

    def blocked(self, side, s0, s1, test=lambda g: True):
        mid = (s0 + s1) / 2
        return any(g["side"] == side and g["lo"] < mid < g["hi"] and test(g) for g in self.r["gaps"])

    def runs(self, keep, extra=()):
        """Stretches of stations where keep(from, to) holds."""
        line = sorted(set(self.stations) | {e for e in extra if self.a < e < self.b})
        run = []
        for a, b in zip(line, line[1:]):
            if keep(a, b):
                run = run or [a]
                run.append(b)
            elif run:
                yield run
                run = []
        if run:
            yield run


def tarmac(road, lanes):
    """Shade at a station and offset: polished wheel tracks, a dark oil line, patches of newer tar."""
    r = road.rng
    patches = [(r.uniform(0, road.len), r.uniform(9, 40), r.choice(lanes), r.uniform(0.74, 0.88)) for _ in range(int(road.len / 170))]

    def shade(s, o):
        lane = min(lanes, key=lambda c: abs(c - o))
        d = abs(o - lane)
        v = 0.90 + 0.05 * wobble(s, road.seed) - 0.13 * math.exp(-((d - 2.7) ** 2) / 0.9) - 0.10 * math.exp(-(d**2) / 0.5)
        for a, ln, c, k in patches:
            if a < s < a + ln and abs(o - c) < 4.6:
                v *= k
        return v

    return shade


def flat_run(road, run, offs, mat, shade, tile, lift=0.0):
    rows = [[road.at(s, o, lift) for o in offs(s)] for s in run]
    cols = [offs(s) for s in run]
    grid(mat, rows, lambda i, j: shade(run[i], cols[i][j]), tile, run)


def paint(road, mat, run, o, half=0.19):
    shade = (lambda s, _: 0.80 + 0.17 * wobble(s * 2, road.seed)) if mat == "LineYellow" else (lambda s, _: 0.76 + 0.20 * wobble(s * 2, road.seed + 3))
    flat_run(road, run, lambda s: [o(s) - half, o(s) + half], mat, shade, 12, LIFT)


LANE = 5.6  # half the width of the strip that carries the wheel tracks
CELLS = {"split": (0, 0), "seam": (1, 0), "patch": (0, 1), "craze": (1, 1)}  # where each lies on the picture, models/roadwear.py


def wear(road, centres, bare):
    """What years of traffic leave: dark wheel tracks and an oil line in every lane, frost cracks right across that were
    sealed with tar, seams along the lane, patches, and crazed tarmac under the wheels. bare(s): bridges and junctions."""
    r = random.Random(road.r["id"] + "wear")

    def strip(s, c, half):
        """From edge to edge of a lane's wear, never over the crown into the next lane or off the tarmac."""
        edge = min(road.get("line", s), road.get("pl", s), road.get("pr", s)) if c else min(road.get("pl", s), road.get("pr", s))
        if not c:
            return [max(-half, -edge), 0.0, min(half, edge)]
        lo, hi = max(abs(c) - half, 0.0), min(abs(c) + half, edge)
        return [lo, hi] if c > 0 else [-hi, -lo]

    for run in road.runs(lambda a, b: True):
        for k in range(len(centres(run[0]))):

            def offs(s, k=k):
                return strip(s, centres(s)[k], LANE)

            rows = [[road.at(s, o, WEAR) for o in offs(s)] for s in run]
            wide = len(rows[0]) - 1
            grid("RoadWear", rows, lambda i, j: 1, 1, uv=lambda i, j, run=run, wide=wide: (j / wide, run[i] / 24))

    def scar(kind, s, long, o0, o1):
        if s < road.a + 6 or s + long > road.b - 6 or any(bare(s + long * t) for t in (0, 0.5, 1)):
            return
        run = [s] + [t for t in road.stations if s + 0.3 < t < s + long - 0.3] + [s + long]
        offs = [o0, 0.0, o1] if o0 < -0.3 and o1 > 0.3 else [o0, o1]
        rows = [[road.at(t, o, SCAR) for o in offs] for t in run]
        cu, cv = CELLS[kind]
        fu, fv = r.random() < 0.5, r.random() < 0.5

        def uv(i, j):
            u, v = (offs[j] - o0) / (o1 - o0), (run[i] - s) / long
            u, v = 1 - u if fu else u, 1 - v if fv else v
            return ((cu + 0.01 + 0.98 * u) / 2, (cv + 0.01 + 0.98 * v) / 2)

        grid("RoadScars", rows, lambda i, j: 1, 1, uv=uv)

    age = 1.5 if road.r["class"] in ("highway", "ramp") else r.uniform(0.7, 1.15)  # new roads crack further apart
    s = road.a + r.uniform(20, 90)
    while s < road.b - 40:
        c = r.choice(centres(s))
        what = r.random()
        o0, o1 = strip(s, c, LANE)[0], strip(s, c, LANE)[-1]
        if what < 0.48:
            ends = sorted(centres(s))
            scar("split", s, r.uniform(5, 7), strip(s, ends[0], LANE)[0], strip(s, ends[-1], LANE)[-1]) if len(ends) <= 2 else scar("split", s, 6, o0, o1)
        elif what < 0.70:
            scar("seam", s, r.uniform(26, 40), o0, o1)
        elif what < 0.86:
            scar("patch", s, r.uniform(9, 20), c + (o0 - c) * r.uniform(0.55, 0.92), c + (o1 - c) * r.uniform(0.55, 0.92))
        else:
            side = r.choice((-2.7, 2.7))
            scar("craze", s, r.uniform(8, 15), max(o0, c + side - 2.6), min(o1, c + side + 2.6))
        s += r.uniform(26, 120) * age


def ruts(road, half, base, lift):
    """Pale packed wheel tracks in gravel. base: 0 for a road, 0.5 for a driveway, as the picture has them."""
    for run in road.runs(lambda a, b: True):
        rows = [[road.true(s, o, lift) if base else road.at(s, o, lift) for o in (-half(s), 0.0, half(s))] for s in run]
        grid("RoadRuts", rows, lambda i, j: 1, 1, uv=lambda i, j, run=run: (base + 0.005 + 0.49 * j / 2, run[i] / 34))


def dashes(road, mat, o, a, b, on=10.9, off=32.7):
    s = a
    while s + on < b:
        inside = [s] + [t for t in road.stations if s < t < s + on] + [s + on]
        paint(road, mat, inside, o)
        s += on + off


def passing(road):
    """Straight, open stretches where the centre line is broken."""
    r, out, start = road.r, [], None
    for i in range(0, r["n"], 4):
        s = i * road.ds
        lo, hi = max(0, i - 55), min(r["n"], i + 56)
        ok = s > 300 and s < road.len - 300 and road.part(s)["limit"] >= 45 and max(abs(k) for k in r["k"][lo:hi:5]) == 0
        ok = ok and abs(r["y"][hi - 1] - 2 * r["y"][(lo + hi) // 2] + r["y"][lo]) < 3.2
        ok = ok and not any(not g["drive"] and g["lo"] - 330 < s < g["hi"] + 330 for g in r["gaps"]) and not any(q["a"] - 200 < s < q["b"] + 200 for q in r["spans"])
        if ok and start is None:
            start = s
        if (not ok or i + 4 >= r["n"]) and start is not None:
            if s - start > 320:
                out.append((start, s))
            start = None
    return out


def build(road):
    r = road.r
    cls = r["class"]
    ramp, highway, gravel = cls == "ramp", cls == "highway", r["surface"] == "gravel"
    if r["drive"]:
        half = r["line"][0]
        rows, run = [], road.stations
        for s in run:
            rows.append([road.true(s, -half - 1.4, -1.5)] + [road.true(s, o, 0.05) for o in (-half, -half * 0.45, 0, half * 0.45, half)] + [road.true(s, half + 1.4, -1.5)])
        tracks = (0.6, 0.86, 0.98, 0.80, 0.98, 0.86, 0.6) if gravel else (0.6, 0.86, 0.82, 0.9, 0.82, 0.86, 0.6)
        grid("Gravel" if gravel else "Asphalt", rows, lambda i, j: tracks[j] + 0.06 * wobble(run[i], road.seed + j), 5.0 if gravel else 4.6, run)
        if gravel:
            ruts(road, lambda s: half, 0.5, 0.05 + WEAR)
        return
    lanes = []
    line0, med0 = r["line"][r["n"] // 2], r["med"][r["n"] // 2]
    each = 2 if highway else 1

    def kerbed(s):
        return road.part(s)["class"] in ("main", "street")

    def centres(s):
        line, med = road.get("line", s), road.get("med", s)
        w = (line - med) / each
        c = [med + w * (i + 0.5) for i in range(each)]
        return [0.0] if ramp else [-x for x in reversed(c)] + c

    lanes = [0.0] if ramp else [-x for x in reversed([med0 + (line0 - med0) / each * (i + 0.5) for i in range(each)])] + [med0 + (line0 - med0) / each * (i + 0.5) for i in range(each)]
    shade = tarmac(road, lanes)

    def ragged(s, side):
        """Tarmac crumbles a little at the edge, but not at kerbs, bridges or junctions."""
        if kerbed(s) or ramp or highway or any(q["a"] - 5 < s < q["b"] + 5 for q in r["spans"]) or any(g["side"] == side and g["lo"] - 4 < s < g["hi"] + 4 for g in r["gaps"]):
            return 0
        return 0.32 * wobble(s, road.seed + side)

    def across(s, side=0):
        """Offsets of the mesh columns."""
        pl, pr = road.get("pl", s) + ragged(s, -1), road.get("pr", s) + ragged(s, 1)
        out = []
        for c in centres(s):
            out += [c - 2.7, c - 1.35, c, c + 1.35, c + 2.7]
        line, med = road.get("line", s), road.get("med", s)
        if highway:
            w = (line - med) / 2
            inner = 0.0 if med < 6 else med - 1.6  # both halves meet until the middle is wide enough for grass
            left = [-pl, -line] + out[:5] + [-med - w] + out[5:10] + [-inner]
            right = [inner] + out[10:15] + [med + w] + out[15:20] + [line, pr]
            return left if side < 0 else right
        if ramp:
            return [-pl] + [min(o, pr) for o in out] + [max(pr, -pl)]
        return [-pl, -line] + out[:5] + [0.0] + out[5:] + [line, pr]

    full = lambda a, b: True  # noqa: E731
    for run in road.runs(full):
        if highway:
            for side in (-1, 1):
                flat_run(road, run, lambda s, side=side: across(s, side), "Asphalt", shade, 4.6)
                # A gravel strip turns down into the grass middle
                wide = [s for s in run if road.get("med", s) >= 6]
                rows = [[road.at(s, side * (road.get("med", s) - o), lift) for o, lift in ((4.6, -1.6), (3.4, -0.2), (1.4, -0.04))] for s in wide]
                grid("Gravel", rows if side > 0 else [row[::-1] for row in rows], lambda i, j: 0.84 + 0.1 * wobble(wide[i], road.seed + j), 5.0, wide)
        elif gravel:
            offs = lambda s: [-road.get("pl", s) - 0.4 * wobble(s, 1), -5.9, -4.25, -2.6, 0.0, 2.6, 4.25, 5.9, road.get("pr", s) + 0.4 * wobble(s, 2)]  # noqa: E731
            tracks = lambda s, o: 0.98 - 0.0 * s - (0.20 if abs(o) < 1 else 0.02 if abs(abs(o) - 4.25) < 0.5 else 0.12) + 0.07 * wobble(s, road.seed + o)  # noqa: E731
            flat_run(road, run, offs, "Gravel", tracks, 5.0)
        else:
            flat_run(road, run, across, "Asphalt", shade, 4.6)

    onbridge = lambda a, b: any(q["a"] - 0.1 < (a + b) / 2 < q["b"] + 0.1 for q in r["spans"])  # noqa: E731
    for side, pave, rim in ((-1, "pl", "rl"), (1, "pr", "rr")):
        # Loose gravel edge, turned down into the ground
        for run in road.runs(lambda a, b: not kerbed((a + b) / 2) and not road.blocked(side, a, b) and not onbridge(a, b) and road.get(rim, (a + b) / 2) - road.get(pave, (a + b) / 2) > 0.7):
            rows = []
            for i, s in enumerate(run):
                p, q = road.get(pave, s), road.get(rim, s)
                p += ragged(s, side) if not gravel else 0
                w = q - p
                spread = 0.5 * wobble(s, road.seed + 7 + side)
                pts = [(p - 0.5, -0.05), (p + min(w * 0.5, 2.2), -0.14), (q + spread, -0.12 - 0.05 * min(w, 6)), (q + 2.4, -2.3)]
                row = [road.at(s, side * o, lift) for o, lift in pts]
                rows.append(row if side > 0 else row[::-1])
            order = (0.86, 0.9, 0.8, 0.5) if side > 0 else (0.5, 0.8, 0.9, 0.86)
            grid("Gravel", rows, lambda i, j: order[j] + 0.12 * wobble(run[i], road.seed + 2), 5.0, run)
        # Kerb and pavement, dropping to the road at driveways
        joins = [g for g in r["gaps"] if g["side"] == side]

        def rise(s):
            h = 0.6
            for g in joins:
                if g["drive"]:
                    h = min(h, max(0, g["lo"] - s, s - g["hi"]) / 5)
            for p in r["parts"]:
                if p["class"] in ("main", "street"):
                    for end in (p["s"], p["to"]):
                        if 1 < end < road.len - 1 and not kerbed(end + (3 if end == p["to"] else -3)):
                            h = min(h, abs(s - end) / 5)
            return 0.5 * min(1, max(0, h)) + 0.03

        extra = [g[k] + d for g in joins for k, d in (("lo", -5), ("hi", 5))] + [p["s"] + 5 for p in r["parts"]] + [p["to"] - 5 for p in r["parts"]]
        for run in road.runs(lambda a, b: kerbed((a + b) / 2) and not road.blocked(side, a, b), extra):
            rows = []
            for s in run:
                p, q, h = road.get(pave, s), road.get(rim, s), rise(s)
                q = max(q, p + 2)
                row = [road.at(s, side * o, lift) for o, lift in ((p, -0.1), (p + 0.06, h), (p + 0.6, h), (p + 0.75, h - 0.015), (q, h + 0.02 * (q - p)), (q + 0.3, -1.6))]
                rows.append(row if side > 0 else row[::-1])
            tone = (0.62, 0.86, 0.9, 0.78, 0.94, 0.6)
            tone = tone if side > 0 else tone[::-1]
            joint = lambda s: 0.0 if int(s / 6) % 2 else 0.04  # noqa: E731
            grid("Concrete", rows, lambda i, j: tone[j] - joint(run[i]) + 0.05 * wobble(run[i], road.seed + 4), 6.0, run)

    if gravel:
        ruts(road, lambda s: min(8.2, road.get("pl", s), road.get("pr", s)), 0, WEAR)
        return
    wear(road, centres, lambda s: any(q["a"] - 6 < s < q["b"] + 6 for q in r["spans"]) or any(not g["drive"] and g["lo"] - 8 < s < g["hi"] + 8 for g in r["gaps"]))
    # Paint
    if ramp:
        for run in road.runs(lambda a, b: road.get("pr", a) > 5):
            paint(road, "LineWhite", run, lambda s: min(8.0, road.get("pr", s) - 0.6))
        for run in road.runs(lambda a, b: road.get("rl", a) > road.get("pl", a) + 0.5):
            paint(road, "LineYellow", run, lambda s: -8.0)
        return
    road_gap = lambda g: not g["drive"]  # noqa: E731
    for side in (-1, 1):
        edged = lambda a, b: not kerbed((a + b) / 2) and not road.blocked(side, a, b, road_gap)  # noqa: E731
        for run in road.runs(edged):
            paint(road, "LineWhite", run, lambda s: side * (road.get("line", s) - 0.5))
        if highway:
            for run in road.runs(full):
                paint(road, "LineYellow", run, lambda s: side * (road.get("med", s) + 0.7))
            dashes(road, "LineWhite", lambda s: side * (road.get("med", s) + road.get("line", s)) / 2, road.a + 20, road.b - 20)
    if highway:
        return
    open_ = passing(road)
    mouth = [g for g in r["gaps"] if not g["drive"] and not g["lane"]]
    cuts = [x for a, b in open_ for x in (a, b)] + [g[k] + d for g in mouth for k, d in (("lo", 12), ("hi", -12))]

    def centre(a, b):
        m = (a + b) / 2
        if road.part(m)["limit"] <= 25 or any(p < m < q for p, q in open_):
            return False
        return not any(g["lo"] + 12 < m < g["hi"] - 12 for g in mouth)

    for run in road.runs(centre, cuts):
        for o in (-0.42, 0.42):
            paint(road, "LineYellow", run, lambda s, o=o: o)
    for a, b in open_:
        dashes(road, "LineYellow", lambda s: 0.0, a, b)
    # Main street: parking bays and crossings
    for p in r["parts"]:
        if p["class"] != "main":
            continue
        for side in (-1, 1):
            s = p["s"] + 50
            while s < p["to"] - 50:
                if not any(g["side"] == side and g["lo"] - 26 < s < g["hi"] + 26 for g in r["gaps"]):
                    line, pave = road.get("line", s), road.get("pr" if side > 0 else "pl", s)
                    a, b = side * (line + 0.2), side * (pave - 0.4)
                    lo, hi = min(a, b), max(a, b)
                    flat_run(road, [s, s + 0.36], lambda _: [lo, hi], "LineWhite", lambda s, o: 0.8, 4.6, LIFT)
                s += 24
        for g in mouth:
            if p["s"] < g["lo"] < p["to"]:
                s, wide = g["hi"] + 3, road.get("pr", g["hi"]) - 1
                o = -wide
                while o < wide:
                    flat_run(road, [s, s + 9], lambda _: [o, min(wide, o + 1.6)], "LineWhite", lambda s, o: 0.74 + 0.1 * wobble(o, 2), 4.6, LIFT)
                    o += 4.2


def mouths(leg):
    """The tarmac or gravel in a junction mouth, its corners, and the stop line."""
    rows = [[tuple(p) for p in row] for row in leg["rows"]]
    wide = len(rows[0]) - 1
    seed = rows[0][0][0]
    # Tuck the first row just under the other road so no gap shows
    ax, az = rows[1][wide // 2][0] - rows[0][wide // 2][0], rows[1][wide // 2][2] - rows[0][wide // 2][2]
    d = math.hypot(ax, az) or 1
    tucked = [[(x - ax / d * 0.7, y - 0.05, z - az / d * 0.7) for x, y, z in rows[0]]] + rows
    rough = leg["surface"] == "gravel" and leg["drive"]
    lift = 0.05 if leg["drive"] else 0.0
    sheet = [[(x, y + lift, z) for x, y, z in row] for row in tucked[1:]]
    sheet = [tucked[0]] + sheet

    def worn(i, j):
        f = j / wide
        turn = math.exp(-((f - 0.27) ** 2) / 0.006) + math.exp(-((f - 0.73) ** 2) / 0.006)
        return 0.88 - 0.12 * turn + 0.05 * wobble(i * 3 + j, seed)

    # Seen from the other road the rows run outward with the leg's left on the left
    grid("Gravel" if rough else "Asphalt", sheet, worn, 5.0 if rough else 4.6)
    walk = leg["walk"]
    for col, sign in ((0, -1), (wide, 1)):
        arc = [row[col] for row in rows]
        lines = []
        for i, p in enumerate(arc):
            a, b = arc[max(0, i - 1)], arc[min(len(arc) - 1, i + 1)]
            if i == len(arc) - 1:
                a, b = arc[i - 1], arc[i]
            tx, tz = b[0] - a[0], b[2] - a[2]
            q = math.hypot(tx, tz) or 1
            nx, nz = -tz / q * sign, tx / q * sign  # away from the tarmac
            f = i / (len(arc) - 1)
            f = f * f * (3 - 2 * f)
            if walk[0]:
                w = walk[0] + (walk[1] - walk[0]) * f
                shape = ((0, -0.1), (0.06, 0.53), (0.6, 0.53), (0.75, 0.515), (w, 0.53 + 0.02 * w), (w + 0.3, -1.6))
            elif leg["town"]:
                shape = ((-0.2, 0.0), (3, 0.03), (7, 0.05), (10.6, 0.06))
            else:
                w = leg["gravel"][0] + (leg["gravel"][1] - leg["gravel"][0]) * f
                shape = ((-0.5, -0.05), (w * 0.5, -0.12), (w, -0.22), (w + 2.4, -2.3))
            row = [(p[0] + nx * o, p[1] + lift + dy, p[2] + nz * o) for o, dy in shape]
            lines.append(row if sign > 0 else row[::-1])
        if walk[0] or leg["town"]:
            grid("Concrete", lines, lambda i, j: 0.86 + 0.05 * wobble(i * 4 + j, seed), 6.0)
        else:
            grid("Gravel", lines, lambda i, j: 0.82 + 0.1 * wobble(i * 5 + j, seed), 5.0)
    if leg["bar"]:
        a, b, c, e = leg["bar"]
        up = lambda p: (p[0], p[1] + 0.07, p[2])  # noqa: E731
        quad = [[up(a), up(b)], [up(c), up(e)]]
        # Face up whichever way round the corners came
        x1, z1, x2, z2 = b[0] - a[0], b[2] - a[2], c[0] - a[0], c[2] - a[2]
        if z1 * x2 - x1 * z2 < 0:
            quad = [q[::-1] for q in quad]
        grid("LineWhite", quad, lambda i, j: 0.8, 4.6)


def yard(site):
    def at(u, v, y):
        return (site["x"] + site["ux"] * u + site["vx"] * v, site["y"] + y, site["z"] + site["uz"] * u + site["vz"] * v)

    left = site["ux"] * site["vz"] - site["uz"] * site["vx"] > 0  # which way round u and v run
    for p in site["pads"]:
        us = [p["u0"] - 1.6] + [p["u0"] + (p["u1"] - p["u0"]) * i / 8 for i in range(9)] + [p["u1"] + 1.6]
        vs = [p["v0"] - 1.6] + [p["v0"] + (p["v1"] - p["v0"]) * i / 6 for i in range(7)] + [p["v1"] + 1.6]
        rough = p["surface"] == "gravel"
        rows = [[at(u, v, -1.5 if u in (us[0], us[-1]) or v in (vs[0], vs[-1]) else 0.1 - 0.001 * abs(u)) for u in us] for v in vs]
        if left:
            rows = [row[::-1] for row in rows]
        grid("Gravel" if rough else "Asphalt", rows, lambda i, j: 0.88 + 0.08 * wobble(i * 5 + j * 3, site["x"]), 5.0 if rough else 4.6)
        if not rough:
            for spot in site["spots"]:
                for off in (-5.5, 5.5):
                    if p["surface"] == "asphalt":
                        rx, rz = -spot["hz"], spot["hx"]
                        cx, cz = spot["x"] + rx * off, spot["z"] + rz * off
                        rows = [[(cx + spot["hx"] * t + rx * w, site["y"] + 0.13, cz + spot["hz"] * t + rz * w) for w in (-0.18, 0.18)] for t in (-9.5, 9.5)]
                        grid("LineWhite", rows, lambda i, j: 0.8, 4.6)


def guide(rail, roads):
    """W-shaped steel rail on posts."""
    road = roads[rail["road"]]
    side = rail["side"]
    key = "pr" if side > 0 else "pl"
    run = [rail["a"]] + [s for s in road.stations if rail["a"] < s < rail["b"]] + [rail["b"]]
    shape = ((0.0, 1.5), (-0.28, 1.72), (-0.02, 1.98), (-0.28, 2.24), (0.0, 2.46), (0.1, 2.46), (0.1, 1.5))

    def spot(s, out, up):
        # The ends lean away and down into the bank
        end = max(0, 1 - min(s - rail["a"], rail["b"] - s) / 26)
        o = road.get(key, s) + 2.6 + out + 3 * end * end
        x, y, z = road.true(s, side * o)
        return (x, y - 0.25 + up * (1 - 0.75 * end * end), z)

    rows = [[spot(s, a, b) for a, b in shape + shape[:1]] for s in run]
    if side < 0:
        rows = [row[::-1] for row in rows]
    grid("Steel", rows, lambda i, j: 0.92 if j % 2 else 0.7, 6.0, run)
    s = rail["a"] + 5
    while s < rail["b"] - 4:
        box = [[spot(s + a, b, up) for a, b in ((-0.22, 0.12), (0.22, 0.12), (0.22, 0.6), (-0.22, 0.6), (-0.22, 0.12))] for up in (-2, 2.5)]
        if side > 0:
            box = [row[::-1] for row in box]
        grid("Steel", box, lambda i, j: 0.55, 6.0)
        s += 10


roads = {}
for entry in data["roads"]:
    if entry["trimB"] - entry["trimA"] > 1:
        roads[entry["id"]] = Road(entry)
for road in roads.values():
    build(road)
for leg in data["legs"]:
    mouths(leg)
for gore in data["gores"]:
    rows = [[tuple(p[:3]), tuple((a + b) / 2 for a, b in zip(p[:3], p[3:])), tuple(p[3:])] for p in gore["rows"]]
    a, b = rows[0], rows[-1]
    fx, fz = b[0][0] - a[0][0], b[0][2] - a[0][2]
    rx, rz = b[2][0] - b[0][0], b[2][2] - b[0][2]
    if fx * rz - fz * rx < 0:
        rows = [row[::-1] for row in rows]
    grid("Asphalt", [[(x, y - 0.015, z) for x, y, z in row] for row in rows], lambda i, j: 0.9, 4.6)
for site in data["sites"]:
    yard(site)
for rail in data["rails"]:
    guide(rail, roads)

quarters = {"nw": [], "ne": [], "sw": [], "se": []}
total, biggest, by = 0, 0, {}
for (mat, cx, cz), line in sorted(buckets.items()):
    for i, m in enumerate(line):
        tris = len(m["f"]) // 12
        total, biggest = total + tris, max(biggest, tris)
        by[mat] = by.get(mat, 0) + tris
        name = ("n" if cz < 0 else "s") + ("w" if cx < 0 else "e")
        quarters[name].append({"name": f"County_{cx}_{cz}_{i}", "mat": mat, **m})
for name, parts in quarters.items():
    with open(f"{sys.argv[2]}/county_{name}.json", "w") as f:
        json.dump(parts, f, separators=(",", ":"))
print("COUNTY", sum(len(p) for p in quarters.values()), "meshes,", total, "triangles, biggest", biggest)
print("  " + ", ".join(f"{k} {v}" for k, v in sorted(by.items())))
print("  " + ", ".join(f"county_{k} {len(p)} meshes" for k, p in quarters.items()))
