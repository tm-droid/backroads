"""Close the holes in finished buildings: a one-sided face that can be seen from behind, from anywhere a player may stand or
drive, gets a back of its own. blender -b -P models/backs.py -- <out folder> <building.json>...
Says for each building how much of the view was a hole before and after. Untouched files are not written."""
import json
import math
import pathlib
import random
import re
import sys

from mathutils import Vector
from mathutils.bvhtree import BVHTree

here = pathlib.Path(__file__).resolve().parent
two, clear = set(), set()
for piece in re.split(r"\n(?=\t\w+ = \{)", (here.parent / "src/shared/Look.luau").read_text()):
    m = re.match(r"\t(\w+) = \{", piece)
    if m and "twoSided = true" in piece:
        two.add(m.group(1))
    if m and "clear = " in piece:
        clear.add(m.group(1))


def look(parts, seed, rays):
    """Faces seen from behind, as (part, face), and the share of the view they fill."""
    v, tri, home = [], [], []
    for k, d in enumerate(parts):
        if d["mat"] in clear:
            continue
        b = len(v)
        v += [Vector(d["v"][i : i + 3]) for i in range(0, len(d["v"]), 3)]
        for i in range(0, len(d["f"]), 12):
            f = d["f"][i : i + 3]
            tri.append((b + f[0], b + f[1], b + f[2]))
            home.append((k, i // 12))
    tree = BVHTree.FromPolygons(v, tri)
    lo = Vector([min(p[k] for p in v) for k in range(3)])
    hi = Vector([max(p[k] for p in v) for k in range(3)])
    mid, half = (lo + hi) / 2, (hi - lo) / 2
    dice, seen, hits, bad = random.Random(seed), set(), 0, 0
    for turn in range(48):
        w = turn / 48 * 2 * math.pi
        for up in (5.5, 10):
            for far in (6, 20, 60):
                # On a rectangle round the building: an oval would cut through its corners
                x, z = math.cos(w), math.sin(w)
                big = max(abs(x), abs(z))
                eye = Vector((mid.x + x / big * (half.x + far), up, mid.z + z / big * (half.z + far)))
                for _ in range(rays):
                    to = Vector((dice.uniform(lo.x, hi.x), dice.uniform(max(lo.y, 0), hi.y), dice.uniform(lo.z, hi.z)))
                    way = (to - eye).normalized()
                    _, normal, i, _ = tree.ray_cast(eye, way)
                    if i is None:
                        continue
                    hits += 1
                    k, face = home[i]
                    mat = parts[k]["mat"]
                    if normal.dot(way) > 0.02 and face not in parts[k].get("backed", ()) and mat not in two and not mat.startswith(("Plain", "Paint")):
                        seen.add((k, face))
                        bad += 1
    return seen, bad / max(hits, 1)


def back(d, faces):
    """Add the other side of these faces, and of those lying flat against them, to a part."""
    f, v = d["f"], d["v"]

    def corner(i):
        return tuple(round(x, 3) for x in v[i * 3 : i * 3 + 3])

    def way(k):
        a, b, c = (Vector(corner(i)) for i in f[k * 12 : k * 12 + 3])
        return (b - a).cross(c - a).normalized()

    at = {}
    for k in range(len(f) // 12):
        for i in f[k * 12 : k * 12 + 3]:
            at.setdefault(corner(i), []).append(k)
    todo, done = list(faces), set(faces)
    while todo:
        k = todo.pop()
        n = way(k)
        for i in f[k * 12 : k * 12 + 3]:
            for other in at[corner(i)]:
                if other not in done and way(other).dot(n) > 0.995:
                    done.add(other)
                    todo.append(other)
    d["backed"] = d.get("backed", set()) | done | set(range(len(f) // 12, len(f) // 12 + len(done)))
    turned = {}
    for k in sorted(done):
        g = f[k * 12 : k * 12 + 12]
        for i in g[3:6]:
            if i not in turned:
                turned[i] = len(d["n"]) // 3
                d["n"] += [-x for x in d["n"][i * 3 : i * 3 + 3]]
        n = [turned[i] for i in g[3:6]]
        d["f"] += [g[0], g[2], g[1], n[0], n[2], n[1], g[6], g[8], g[7], g[9], g[11], g[10]]
    return len(done)


args = sys.argv[sys.argv.index("--") + 1 :]
out = pathlib.Path(args[0])
for path in args[1:]:
    parts = json.loads(pathlib.Path(path).read_text())
    first, added = None, 0
    for turn in range(4):
        seen, share = look(parts, turn, 220)
        first = share if first is None else first
        if share < 0.0002:
            break
        for k in {k for k, _ in seen}:
            added += back(parts[k], [f for p, f in seen if p == k])
    _, last = look(parts, 99, 220)
    print(f"BACKS {pathlib.Path(path).stem} {first:.2%} -> {last:.2%}, {added} faces added", flush=True)
    for d in parts:
        d.pop("backed", None)
    if added:
        (out / pathlib.Path(path).name).write_text(json.dumps(parts, separators=(",", ":")))
