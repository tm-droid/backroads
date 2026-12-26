"""The driver's own arms, seen from the driver's eyes: gripping hands and jacket sleeves.
  blender -b --factory-startup -P models/arms.py -- <folder with base.obj, default.mhskel, default_weights.mhw> <out folder>
The hands come from the MakeHuman base mesh, which is CC0 (public domain). The fingers are closed round a
steering wheel rim with that mesh's own bones and weights.
Each piece has its own origin: Hand at the middle of the rim it holds (z along the rim to the thumb side,
y the way the fingers point, x out of the palm on the left hand), Fore at the wrist and Upper at the elbow,
both running along +z towards the shoulder."""
import json
import math
import pathlib
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import kit  # noqa: E402

src, out = map(pathlib.Path, sys.argv[sys.argv.index("--") + 1 :][:2])
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
kit.mat("Flesh", (206, 160, 132), 0.55)
kit.mat("Nail", (222, 178, 156), 0.35)
kit.mat("Sleeve", (116, 88, 58), 0.95)["tile"] = 0.16
kit.mat("CuffKnit", (62, 46, 34), 0.95)
RIM = 0.0145  # metres, half the thickness of the rim

# ---- the mesh
verts, faces, group = [], [], ""
for line in (src / "base.obj").read_text().splitlines():
    t = line.split()
    if not t:
        continue
    if t[0] == "v":
        verts.append([float(v) for v in t[1:4]])
    elif t[0] == "g":
        group = t[1]
    elif t[0] == "f" and group == "body":
        faces.append([int(v.split("/")[0]) - 1 for v in t[1:]])
V = np.array(verts) * 0.1  # it is in decimetres
skel = json.loads((src / "default.mhskel").read_text())
weights = json.loads((src / "default_weights.mhw").read_text())["weights"]
joint = {k: V[v].mean(0) for k, v in skel["joints"].items()}


def head(b):
    return joint[skel["bones"][b]["head"]]


def tail(b):
    return joint[skel["bones"][b]["tail"]]


def unit(v):
    return v / np.linalg.norm(v)


def turn(axis, deg, at):
    m = Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-Vector(at))
    return np.array(m)


# Directions in the open left hand
knuckles = [head(f"finger{i}-1.L") for i in (2, 3, 4, 5)]
wrist = head("wrist.L")
mid = np.mean(knuckles, 0)
d = unit(mid - wrist)  # the way the fingers point
a = knuckles[0] - knuckles[3]
a = unit(a - d * a.dot(d))  # little finger to first finger
n = np.cross(a, d)
# The palm faces the body in this pose: towards x = 0
if n[0] > 0:
    n = -n
bend = np.cross(d, n)  # turning by plus about this closes the fingers

# ---- close the hand
CURL = {"2": (58, 78, 40), "3": (62, 80, 42), "4": (66, 80, 42), "5": (70, 76, 40)}
pose = {}
for f, angles in CURL.items():
    # first bring the fingers side by side: at rest they are spread
    line = head(f"finger{f}-3.L") - head(f"finger{f}-1.L")
    line = unit(line - n * line.dot(n))
    spread = math.degrees(math.atan2(np.cross(line, d).dot(n), line.dot(d)))
    own = np.cross(line, n)  # each finger folds in its own plane
    m = turn(n, spread * 0.94, head(f"finger{f}-1.L"))
    for i, deg in enumerate(angles, 1):
        b = f"finger{f}-{i}.L"
        m = m @ turn(own, deg, head(b))
        pose[b] = m
# The thumb comes round the rim the other way and lies over the first finger
t1, t2, t3 = (head(f"finger1-{i}.L") for i in (1, 2, 3))
along = unit(tail("finger1-3.L") - t1)
want = unit(n * 0.92 + d * 0.30 + a * 0.26)
m = turn(unit(np.cross(along, want)), math.degrees(math.acos(max(-1, min(1, along.dot(want))))) * 0.9, t1)
pose["finger1-1.L"] = m
# the joints now fold about the rim, against the way the fingers go; axes are given in the rest pose
back = np.linalg.inv(m[:3, :3])
fold = unit(back @ -bend)
m = m @ turn(fold, 30, t2)
pose["finger1-2.L"] = m
m = m @ turn(fold, 44, t3)
pose["finger1-3.L"] = m

P = np.c_[V, np.ones(len(V))]
total, moved = np.zeros(len(V)), np.zeros((len(V), 3))
main = {}
best = np.zeros(len(V))
for b, rows in weights.items():
    idx = np.array([r[0] for r in rows], int)
    w = np.array([r[1] for r in rows])
    m = pose.get(b, np.eye(4))
    moved[idx] += (P[idx] @ m.T)[:, :3] * w[:, None]
    total[idx] += w
    for i, x in zip(idx, w):
        if x > best[i]:
            best[i], main[i] = x, b
posed = np.where(total[:, None] > 0, moved / np.maximum(total, 1e-9)[:, None], V)

# ---- the hand piece: everything past a cut 4 cm up the forearm, which the cuff covers
arm = unit(wrist - head("lowerarm01.L"))
hand_bones = ("wrist.L", "metacarpal", "finger", "lowerarm02.L", "lowerarm01.L")
keep = {i for i in range(len(V)) if main.get(i, "").endswith(".L") and main[i].startswith(hand_bones) and (V[i] - wrist).dot(arm) > -0.018}
centre = mid + n * (RIM + 0.0135) + d * 0.012  # middle of the rim in the closed fist
frame = np.array([n, d, a])  # x out of the palm, y along the fingers, z to the thumb


def place(p):
    return frame @ (p - centre)


# Nails: the flat outer end of each last joint, found while the hand is still open
nails = set()
for f, face in enumerate(faces):
    b = main.get(face[0], "")
    if not (b.endswith("-3.L") and b.startswith("finger")) or b.startswith("finger1") or any(main.get(i) != b for i in face):
        continue
    p = V[face].mean(0)
    h, t = head(b), tail(b)
    way = unit(t - h)
    normal = unit(np.cross(V[face[1]] - V[face[0]], V[face[2]] - V[face[0]]))
    out_ = -n if not b.startswith("finger1") else unit(np.cross(way, np.cross(-n + a, way)))
    if (p - h).dot(way) > 0.42 * np.linalg.norm(t - h) and normal.dot(out_) > 0.86:
        nails.add(f)
used, vs, fs, inked = {}, [], [], []
for num, f in enumerate(faces):
    if all(i in keep for i in f):
        row = []
        for i in f:
            if i not in used:
                used[i] = len(vs)
                vs.append(tuple(place(posed[i])))
            row.append(used[i])
        fs.append(row)
        inked.append(num in nails)
# The frame may be left-handed: then faces must run the other way
if np.linalg.det(frame) < 0:
    fs = [r[::-1] for r in fs]
me = bpy.data.meshes.new("Hand_L")
me.from_pydata(vs, [], fs)
hand = bpy.data.objects.new("Hand_L", me)
bpy.context.scene.collection.objects.link(hand)
me.materials.append(kit.MATS["Flesh"])
me.materials.append(kit.MATS["Nail"])
for poly, nail in zip(me.polygons, inked):
    poly.material_index = int(nail)
print("NAILS", sum(inked))
s = hand.modifiers.new("s", "SUBSURF")
s.levels = 1
wrist_at = place(wrist)
print("WRIST", [round(v, 4) for v in wrist_at], "ARM", [round(v, 3) for v in frame @ arm], "hand length", round(float(np.linalg.norm(tail("finger3-3.L") - wrist)), 3), "det", round(float(np.linalg.det(frame)), 2))

# ---- sleeves: canvas with folds, along +z
rng = np.random.default_rng(7)


def sleeve(name, length, r0, r1, folds, dome=False, squash=0.9):
    rows, loops = 64, []
    ph = rng.uniform(0, 6.28, (6, 2))
    for i in range(rows + 1):
        t = i / rows
        z = t * length
        ring = []
        for k in range(56):
            th = k / 56 * 2 * math.pi
            r = r0 + (r1 - r0) * t ** 0.8
            wave = 0
            for q, (p1, p2) in enumerate(ph):
                # folds run round the arm on a slant and fade out on the far side
                run = (q + 3) * 7.5 * t + p1 + (1.1 + 0.4 * q) * math.sin(th + p2)
                ridge = 1 - abs(math.sin(run)) ** 0.7
                wave += ridge * (0.5 + 0.5 * math.sin(th * (1 + q % 2) + p2 * 1.7)) / (1 + 0.35 * q)
            near = 0.30 + 0.70 * (math.exp(-(((t - 0.16) / 0.17) ** 2)) + math.exp(-(((t - 0.90) / 0.22) ** 2)))
            near *= min(1, t / 0.05)
            r += folds * (wave - 1.0) * near
            ring.append(Vector((r * math.cos(th), r * squash * math.sin(th), z)))
        loops.append(ring)
    # a round end where the arm bends
    if dome:
        top, mid_ = loops[-1], Vector((0, 0, length))
        for k in range(1, 7):
            g = k / 7 * math.pi / 2
            loops.append([mid_ + (p - mid_) * math.cos(g) + Vector((0, 0, r1 * math.sin(g))) for p in top])
    # turn the end under, so it shows a hem and not a paper edge
    first = [Vector((p.x * 0.93, p.y * 0.93, p.z + 0.004)) for p in loops[0]]
    deep = [Vector((p.x * 0.90, p.y * 0.90, p.z + 0.03)) for p in loops[0]]
    vv, ff = [], []
    allrings = [deep, first] + loops
    for ring in allrings:
        vv += [tuple(p) for p in ring]
    m = len(loops[0])
    for i in range(len(allrings) - 1):
        for k in range(m):
            q = (k + 1) % m
            ff.append((i * m + k, i * m + q, (i + 1) * m + q, (i + 1) * m + k))
    ff.append([(len(allrings) - 1) * m + k for k in range(m)])
    e = bpy.data.meshes.new(name)
    e.from_pydata(vv, [], ff)
    e.materials.append(kit.MATS["Sleeve"])
    ob = bpy.data.objects.new(name, e)
    bpy.context.scene.collection.objects.link(ob)
    return ob


fore = sleeve("Fore_L", 0.275, 0.041, 0.056, 0.0052, True)
upper = sleeve("Upper_L", 0.31, 0.057, 0.074, 0.0060)
# a knitted cuff peeping out past the hem
cuff = sleeve("Fore_L.Cuff", 0.05, 0.034, 0.036, 0.0)
cuff.data.materials.clear()
cuff.data.materials.append(kit.MATS["CuffKnit"])
for v in cuff.data.vertices:
    v.co.z -= 0.014
    v.co.x *= 1 + 0.03 * math.cos(40 * math.atan2(v.co.y, v.co.x))

pieces = [hand, fore, upper, cuff]
for ob in pieces:
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    done = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    ob.data = done
    ob.data.shade_smooth()
# right arm: mirrored in x
for ob in list(pieces):
    e = ob.data.copy()
    e.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
    e.flip_normals()
    r = bpy.data.objects.new(ob.name.replace("_L", "_R"), e)
    bpy.context.scene.collection.objects.link(r)
    pieces.append(r)
# apart from each other, each with its own origin as pivot
SPOT = {"Hand_L": (-1, 0, 0), "Hand_R": (1, 0, 0), "Fore_L": (-1, 1, 0), "Fore_R": (1, 1, 0), "Upper_L": (-1, 2, 0), "Upper_R": (1, 2, 0)}
for ob in pieces:
    at = SPOT[ob.name.split(".")[0]]
    ob.data.transform(Matrix.Translation(at))
    ob["pivot"], ob["axis"] = at, "x"
    ob.data.calc_loop_triangles()
    print("ARMS", ob.name, len(ob.data.loop_triangles))
bpy.ops.wm.save_as_mainfile(filepath=str(out / "arms.blend"))
