"""Turn a .blend into a light mesh file Studio can read: blender -b cabin.blend -P export.py -- out.json [budget]
Fixed parts are merged by material. Parts that move keep their own mesh and a pivot. Output is in studs, Roblox axes."""
import json
import math
import pathlib
import re
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

out = sys.argv[sys.argv.index("--") + 1]
budget = int(sys.argv[sys.argv.index("--") + 2]) if len(sys.argv) > sys.argv.index("--") + 2 else 80000
S = 1 / 0.28
FLAT = ("Face", "Lamps", "Marks", "Radio", "Switch", "Needle", "Vent", "Slot", "Latch", "Knob", "Seat", "Head", "Door", "Rear", "Gear", "Gaiter", "Wheel", "Pillar", "Roof")  # tiny crisp parts: leave alone


def count(me):
    me.calc_loop_triangles()
    return len(me.loop_triangles)


obs = [o for o in bpy.data.objects if o.type == "MESH"]
soft = [o for o in obs if not any(k in o.name for k in FLAT)]
fixed = sum(count(o.data) for o in obs if o not in soft)
ratio = max(0.45, (budget - fixed) / max(1, sum(count(o.data) for o in soft)))
ratio = min(1, ratio)
if fixed > budget * 0.8:
    print("WARNING: detail parts alone are", fixed, "triangles; make them lighter in the model")
groups, hinges, uses, solids, inks = {}, {}, [], [], {}
mirrors = []


def glass(o, move):
    """Where the mirrors are, how big, and which part carries them: the game draws the picture in them."""
    me = o.data
    for side in (-1, 0, 1):
        pts, area, n = [], 0, Vector()
        for p in me.polygons:
            if not me.materials[p.material_index] or me.materials[p.material_index].name != "Mirror" or p.normal.y > -0.6:
                continue
            c = p.center.x
            if (0 if abs(c) < 0.45 else 1 if c > 0 else -1) != side:
                continue
            pts += [me.vertices[i].co.copy() for i in p.vertices]
            n += p.normal * p.area
            area += p.area
        if area < 0.002:
            continue
        n.normalize()
        right = Vector((0, 0, 1)).cross(n).normalized()  # as the driver sees it
        up = n.cross(right)
        mid = sum(pts, Vector()) / len(pts)
        a, b = [(q - mid).dot(right) for q in pts], [(q - mid).dot(up) for q in pts]
        c = mid + right * (min(a) + max(a)) / 2 + up * (min(b) + max(b)) / 2
        c += n * (max((q - c).dot(n) for q in pts) + 0.0012)
        mirrors.append({"side": side, "part": move, "at": spot(c), "n": [round(n.x, 4), round(n.z, 4), round(-n.y, 4)], "w": round((max(a) - min(a)) * S, 3), "h": round((max(b) - min(b)) * S, 3)})


def screen(o):
    """Points over the outside of the windscreen, for the raindrops: columns from left to right, rows from the bottom up."""
    pts = [v.co for v in o.data.vertices]
    lo, hi = [min(p[i] for p in pts) for i in (0, 2)], [max(p[i] for p in pts) for i in (0, 2)]
    cols, rows, out = 25, 13, []
    for r in range(rows):
        for c in range(cols):
            x, z = lo[0] + (hi[0] - lo[0]) * c / (cols - 1), lo[1] + (hi[1] - lo[1]) * r / (rows - 1)
            hit, at, n, _ = o.ray_cast(Vector((x, 9, z)), Vector((0, -1, 0)))
            if not hit:
                out.append(0)
                continue
            if n.y < 0:
                n = -n
            at = at + n * 0.0015
            out.append([*spot(at), round(n.x, 3), round(n.z, 3), round(-n.y, 3)])
    return {"cols": cols, "rows": rows, "at": out}


# How far things go when the model does not say, in degrees. A part the game moves must have one or the other.
USUAL = {"Door_": 62, "Bonnet": 52, "Boot": 72, "Tailgate": 88, "Ignition": 75, "Wiper_": 95}
MUST = (*USUAL, "Window_")


def look(m):
    """The colour and finish chosen in Blender, so each vehicle keeps its own trim colours."""
    if m.name not in inks:
        b = m.node_tree.nodes.get("Principled BSDF") if m.node_tree else None
        rec = {}
        if b:
            get = lambda k: b.inputs[k].default_value
            rec = {"rgb": [round(255 * c ** (1 / 2.2)) for c in list(get("Base Color"))[:3]], "rough": round(get("Roughness"), 2), "metal": round(get("Metallic"), 2), "alpha": round(get("Alpha"), 2)}
        inks[m.name] = rec
    return inks[m.name]


# Everything solid, for working out how much sky each corner of the cabin can see.
sv, sf = [], []
for o in obs:
    if o.get("solid") or (o.data.materials and o.data.materials[0] and look(o.data.materials[0]).get("alpha", 1) < 1):
        continue
    b = len(sv)
    sv += [v.co.copy() for v in o.data.vertices]
    sf += [tuple(b + i for i in t.vertices) for t in (o.data.calc_loop_triangles() or o.data.loop_triangles)]
tree = BVHTree.FromPolygons(sv, sf)
RAYS = []
for i in range(28):
    z = math.sqrt((i + 0.5) / 28)
    a = i * 2.399963
    r = math.sqrt(1 - z * z)
    RAYS.append((r * math.cos(a), r * math.sin(a), z))


def shade(p, n):
    """1 in the open, darker in corners and under things."""
    t = n.orthogonal().normalized()
    b = n.cross(t)
    lost = 0.0
    for x, y, z in RAYS:
        hit = tree.ray_cast(p + n * 0.0015, t * x + b * y + n * z, 0.30)
        if hit[0] is not None:
            lost += 1 - (hit[3] / 0.30) ** 0.7
    return round(max(0.16, 1 - 1.05 * lost / len(RAYS)), 2)


# Metres of surface covered by one repeat of the texture
TILE = {"Cloth": 0.32, "ClothSide": 0.32, "PadDark": 0.085, "Headliner": 0.30, "Carpet": 0.10, "Vinyl": 0.085, "FloorRubber": 0.085, "ClothStripe": 0.32}
# Materials the game treats specially keep their own mesh. All other plain ones are merged, with their colour in the mesh.
listed = (pathlib.Path(__file__).parent.parent / "src/shared/Look.luau").read_text()
OWN = {n for n, body in re.findall(r"^\t(\w+) = \{(.*?)\},?$", listed, re.S | re.M) if re.search(r"skin|glow|clear|shine|own", body)}


def merged(m, ob):
    ink = look(m)
    bulb = m.name.startswith("Lamp") and not ob.startswith("Lamp")  # a red button is not a lamp
    if not bulb and m.name in OWN or not ink or ink["alpha"] < 1 or m.get("tile") or m.name.startswith(("Paint", "Window", "Sign")) or (m.name.startswith("Lamp") and not bulb):
        return m.name, None
    return "PlainMetal" if ink["metal"] >= 0.5 else "Plain", ink["rgb"]


def spot(p):
    return [round(p[0] * S, 4), round(p[2] * S, 4), round(-p[1] * S, 4)]


for o in obs:
    if o.get("solid"):
        lo = [min(v.co[i] for v in o.data.vertices) for i in range(3)]
        hi = [max(v.co[i] for v in o.data.vertices) for i in range(3)]
        solids.append({"at": spot([(a + b) / 2 for a, b in zip(lo, hi)]), "size": [round(abs(c), 3) for c in spot([b - a for a, b in zip(lo, hi)])]})
        continue
    if o in soft and count(o.data) > 300 and ratio < 1:
        m = o.modifiers.new("d", "DECIMATE")
        m.ratio = ratio
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    else:
        me = o.data
    me.calc_loop_triangles()
    base = re.sub(r"\.\d+$", "", o.name)
    if not o.get("parent_part"):
        base = base.split(".")[0]  # Door_FL.Card turns with Door_FL
    if base.startswith("Axle") and "pivot" not in o:  # a solid axle rides up and down with its wheels
        ys, zs = [v.co.y for v in o.data.vertices], [v.co.z for v in o.data.vertices]
        o["pivot"], o["axis"] = (0, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2), "y"
    move = "Fixed"
    if "pivot" in o:
        move = base
        a = o.get("axis_dir") or {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[o.get("axis", "x")]
        info = {"pivot": spot(o["pivot"]), "axis": [a[0], a[2], -a[1]]}
        for key, name, scale in (("sweep", "sweep", 1), ("top", "top", 1), ("open_deg", "open", 1), ("travel", "travel", S)):
            if key in o:
                info[name] = round(o[key] * scale, 4)
        if "slide" in o:
            info["travel"] = round(o["slide"] * S, 4)
        if not {"sweep", "open", "travel"} & set(info):
            for start, degrees in USUAL.items():
                if move.startswith(start) and "." not in move:
                    info["open"] = degrees
        if o.get("parent_part"):
            info["parent"] = o["parent_part"]
        hinges.setdefault(move, info)
    if "use" in o:
        c = sum((v.co for v in o.data.vertices), Vector()) / max(1, len(o.data.vertices))
        uses.append({"use": o["use"], "at": spot(c), "part": move})
    if any(m and m.name == "Mirror" for m in o.data.materials):
        glass(o, move)
    for t in me.loop_triangles:
        own = me.materials[t.material_index].name
        mat, tint = merged(me.materials[t.material_index], o.name)
        if mat == "LampInd":  # one side blinks at a time
            mat += "L" if sum(me.vertices[i].co.x for i in t.vertices) < 0 else "R"
            inks[mat] = inks["LampInd"]
        g = groups.setdefault((move, mat, base if base.startswith("LampDash") else ""), {"vi": {}, "ni": {}, "ci": {}, "ui": {}, "ao": {}, "f": []})
        row = []
        for vi in t.vertices:
            p = me.vertices[vi].co
            k = (round(p.x * S, 4), round(p.z * S, 4), round(-p.y * S, 4))
            row.append(g["vi"].setdefault(k, len(g["vi"])))
        if len(set(row)) < 3:
            continue
        for li in t.loops:
            n = me.corner_normals[li].vector
            k = (round(n.x, 2), round(n.z, 2), round(-n.y, 2))
            row.append(g["ni"].setdefault(k, len(g["ni"])))
        for li, vi in zip(t.loops, t.vertices):
            n = me.corner_normals[li].vector
            p = me.vertices[vi].co
            k = (vi, round(n.x, 1), round(n.y, 1), round(n.z, 1), o.name, own)
            tone = me.color_attributes.get("Shade")
            if tone:
                g["ao"][k] = round(tone.data[vi].color[0], 2)
            if k not in g["ao"]:
                g["ao"][k] = 1.0 if own in ("Glass", "Needle", "Lcd", "DialWhite") or look(me.materials[t.material_index]).get("alpha", 1) < 1 else shade(p, n)
            ao = g["ao"][k]
            if own.startswith("Paint"):  # big smooth panels: soft shade only, or it shows as smudges
                ao = round(0.55 + 0.45 * ao, 2)
            c = tuple(round(ao * v / 255, 2) for v in tint) if tint else (ao,)
            row.append(g["ci"].setdefault(c, len(g["ci"])))
        # Flat-project the texture along whichever axis the triangle faces most.
        card = me.uv_layers.get("Card")  # leaves bring their own place on the picture
        if card:
            for li in t.loops:
                u_, v_ = card.data[li].uv
                row.append(g["ui"].setdefault((round(u_, 4), round(1 - v_, 4)), len(g["ui"])))
            g["f"].append(row)
            continue
        ax = max(range(3), key=lambda i: abs(t.normal[i]))
        u, w = ((1, 2), (0, 2), (0, 1))[ax]
        size = me.materials[t.material_index].get("tile") or TILE.get(own, 0.35)
        for vi in t.vertices:
            p = me.vertices[vi].co
            row.append(g["ui"].setdefault((round(p[u] / size, 3), round(-p[w] / size, 3)), len(g["ui"])))
        g["f"].append(row)
data, total = [], 0
for (move, mat, lamp), g in sorted(groups.items()):
    f = g["f"]
    total += len(f)
    for part in range(0, len(f), 18000):  # Roblox allows 20,000 triangles in one mesh
        chunk = f[part : part + 18000]
        rec = {"name": move, "mat": mat, "f": []}
        rec.update(hinges.get(move, {}))
        if lamp:
            rec["lamp"] = lamp
        rec.update(inks.get(mat, {"rgb": [255, 255, 255], "tinted": True}))
        maps = [{}, {}, {}, {}]
        for r in chunk:
            for i in range(12):
                m = maps[i // 3]
                rec["f"].append(m.setdefault(r[i], len(m)))
        for key, src, m in zip("vncu", ("vi", "ni", "ci", "ui"), maps):
            full = list(g[src])
            rec[key] = [c for i in m for c in full[i]]
        data.append(rec)
        print("PART", move, mat, len(chunk))
print("TOTAL", total, "triangles in", len(data), "meshes")
if uses:
    data[0]["uses"] = uses
if mirrors:
    data[0]["mirrors"] = mirrors
    print("MIRRORS", mirrors)
front = bpy.data.objects.get("Windscreen")
if front:
    data[0]["screen"] = screen(front)
    # How far each wiper reaches, and which way it lies at rest
    data[0]["wipers"] = []
    for w in ("Wiper_L", "Wiper_R"):
        o = bpy.data.objects.get(w)
        if o and "pivot" in o:
            c = Vector(o["pivot"])
            tip = max((v.co for v in o.data.vertices), key=lambda p: (p - c).length)
            data[0]["wipers"].append({"part": w, "tip": spot(tip)})
    print("SCREEN", sum(1 for p in data[0]["screen"]["at"] if p), "points", data[0]["wipers"])
if solids:
    data[0]["solids"] = solids
stuck = [m for m, h in hinges.items() if m.startswith(MUST) and "." not in m and not {"sweep", "open", "travel"} & set(h)]
if stuck:
    sys.exit("these parts would never move in the game: " + ", ".join(stuck))
print("HINGES", len(hinges), "USES", len(uses), "SOLIDS", len(solids))
json.dump(data, open(out, "w"), separators=(",", ":"))
