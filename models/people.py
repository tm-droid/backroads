"""Townspeople, from MakeHuman's public-domain (CC0) bodies and clothes, dressed for October.
BLENDER_USER_RESOURCES=<profile with the MPFB add-on and its CC0 packs> blender -b -P models/people.py -- <out folder> [Name]
Writes for each: <name>_walk.blend (one part to each limb, hinged), <name>_sit.blend, <name>_c.rgba, <name>_n.rgba and a
preview. Every person has one picture: face, hands, clothes, hair and shoes each have a place on it."""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

args = sys.argv[sys.argv.index("--") + 1 :]
OUT, ONLY = args[0], args[1] if len(args) > 1 else None
D = os.path.join(os.environ["BLENDER_USER_RESOURCES"], "extensions/.user/user_default/mpfb/data")
SIDE = 1024
W, A, B = {"caucasian": 1, "asian": 0, "african": 0}, {"caucasian": 0, "asian": 1, "african": 0}, {"caucasian": 0, "asian": 0, "african": 1}
SUIT = "clothes/male_casualsuit01/"
VARIANT = SUIT + "toigo_male_casual_suit_01_"


def grey(p, tone, keep=0.0):
    """Take the colour out and put another in, keeping the light and dark of the weave."""
    l = p[..., :3] @ np.array([0.3, 0.59, 0.11])
    mean = max(1e-3, float(l[p[..., 3] > 0.5].mean()))
    new = np.clip((l / mean)[..., None] * np.array(tone), 0, 1)
    p[..., :3] = p[..., :3] * keep + new * (1 - keep)
    return p


WHO = {
    "Joe": dict(g=1, age=0.97, mus=0.35, w=0.62, h=0.48, r=W, skin="onlytheghosts_old_eurasian_male", hair="short04", dye=(0.62, 0.61, 0.58),
        wear=[("male_casualsuit01", VARIANT + "khaki/male_casualsuit01_Khaki.png", None), ("shoes04", None, (0.16, 0.11, 0.08)), ("jujube_newsboy_cap", None, (0.24, 0.22, 0.19))]),
    "Ruth": dict(g=0, age=0.93, mus=0.40, w=0.60, h=0.45, r=W, skin="old_caucasian_female", hair="bob02", dye=None,
        wear=[("toigo_fisherman_sweater", None, (0.52, 0.50, 0.44)), ("toigo_wool_pants", None, None), ("shoes01", None, (0.22, 0.15, 0.10))]),
    "Dale": dict(g=1, age=0.72, mus=0.60, w=0.72, h=0.55, r=W, skin="middleage_caucasian_male", hair="short02", dye=None,
        wear=[("male_casualsuit01", VARIANT + "red_shirt_with_black_jeans/male_casualsuit01_RedShirt-BlackJeans.png", None), ("shoes01", None, (0.26, 0.17, 0.10))]),
    "Nia": dict(g=0, age=0.52, mus=0.50, w=0.50, h=0.50, r=B, skin="young_african_female", hair="afro01", dye=None,
        wear=[("toigo_fisherman_sweater", None, (0.50, 0.33, 0.10)), ("cortu_cargo_pants", None, None), ("shoes02", None, (0.20, 0.20, 0.21))]),
    "Ken": dict(g=1, age=0.55, mus=0.50, w=0.52, h=0.48, r=A, skin="middleage_asian_male", hair="short01", dye=None,
        wear=[("male_casualsuit01", None, None), ("shoes03", None, None)]),
    "Okafor": dict(g=1, age=0.88, mus=0.50, w=0.62, h=0.56, r=B, skin="old_african_male", hair="short04", dye=(0.20, 0.20, 0.20),
        wear=[("male_casualsuit01", VARIANT + "khaki/male_casualsuit01_Khaki.png", None), ("shoes04", None, (0.10, 0.08, 0.07)), ("fedora01", None, (0.20, 0.17, 0.14))]),
    "Priya": dict(g=0, age=0.58, mus=0.45, w=0.50, h=0.46, r={"caucasian": 0.6, "asian": 0.3, "african": 0.1}, skin="young_asian_female", hair="long01", dye=(0.07, 0.055, 0.05), tan=(0.74, 0.62, 0.53),
        wear=[("toigo_fisherman_sweater", None, (0.36, 0.10, 0.13)), ("toigo_wool_pants", None, None), ("shoes01", None, (0.13, 0.10, 0.09))]),
    "Tess": dict(g=0, age=0.45, mus=0.50, w=0.46, h=0.52, r=W, skin="young_caucasian_female", hair="ponytail01", dye=None,
        wear=[("toigo_fisherman_sweater", None, (0.22, 0.30, 0.36)), ("cortu_cargo_pants", None, None), ("shoes02", None, (0.42, 0.40, 0.37))]),
}
# Places on the picture: x, y from the top left, width, height
SLOT = {"face": (0, 0, 512, 512), "top": (512, 0, 512, 512), "low": (0, 512, 512, 512), "hair": (512, 512, 256, 256), "hand_l": (768, 512, 128, 256),
    "hand_r": (896, 512, 128, 256), "shoes": (512, 768, 128, 128), "hat": (640, 768, 128, 128), "eyes": (768, 768, 128, 128), "mouth": (512, 896, 128, 128), "sock_l": (640, 896, 64, 128), "sock_r": (704, 896, 64, 128), "neck": (768, 896, 256, 128), "brows": (896, 768, 128, 64), "lashes": (896, 832, 128, 64)}
BONES = {"pelvis": "Hips", "Root": "Hips", "spine": "Waist", "clavicle": "Waist", "neck": "Waist", "head": "Neck", "thigh": "Hip", "calf": "Knee",
    "foot": "Knee", "ball": "Knee", "upperarm": "Shoulder", "lowerarm": "Elbow"}
HINGE = {"Waist": ("spine_01", "Hips"), "Neck": ("head", "Waist"), "LeftHip": ("thigh_l", "Hips"), "RightHip": ("thigh_r", "Hips"), "LeftKnee": ("calf_l", "LeftHip"), "RightKnee": ("calf_r", "RightHip"),
    "LeftShoulder": ("upperarm_l", "Waist"), "RightShoulder": ("upperarm_r", "Waist"), "LeftElbow": ("lowerarm_l", "LeftShoulder"), "RightElbow": ("lowerarm_r", "RightShoulder")}


def hatted(item):
    return "cap" in item or "fedora" in item


def limb(bone):
    side = "Left" if bone.endswith("_l") else "Right" if bone.endswith("_r") else ""
    for start, name in BONES.items():
        if bone.startswith(start):
            return name if name in ("Hips", "Waist", "Neck") else side + name
    return side + "Elbow"  # hands and fingers go with the forearm


def first(folder, ext):
    f = os.path.join(D, folder)
    return os.path.join(f, sorted(x for x in os.listdir(f) if x.endswith(ext))[0])


def picture(path):
    i = bpy.data.images.load(path, check_existing=True)
    w, h = i.size
    p = np.empty(w * h * 4, np.float32)
    i.pixels.foreach_get(p)
    return p.reshape(h, w, 4)[::-1].copy()  # rows from the top


def shrink(p, w, h):
    """Area average, so small pictures stay clean."""
    ys, xs = np.linspace(0, p.shape[0], h + 1), np.linspace(0, p.shape[1], w + 1)
    s = np.zeros((p.shape[0] + 1, p.shape[1] + 1, 4), np.float64)
    q = p.astype(np.float64)
    q[..., :3] *= q[..., 3:]
    s[1:, 1:] = q.cumsum(0).cumsum(1)

    def at(v, n):
        i = np.minimum(v.astype(int), n)
        return i, np.minimum(i + 1, n), v - i

    y0, y1, fy = at(ys, p.shape[0])
    x0, x1, fx = at(xs, p.shape[1])
    fy, fx = fy[:, None, None], fx[None, :, None]
    t = (s[y0][:, x0] * (1 - fx) + s[y0][:, x1] * fx) * (1 - fy) + (s[y1][:, x0] * (1 - fx) + s[y1][:, x1] * fx) * fy
    out = t[1:, 1:] - t[:-1, 1:] - t[1:, :-1] + t[:-1, :-1]
    a = out[..., 3:]
    out[..., :3] /= np.maximum(a, 1e-9)
    out[..., 3:] = a / ((ys[1] - ys[0]) * (xs[1] - xs[0]))
    return out.astype(np.float32)


def image_of(o, normal=False):
    for m in o.data.materials:
        for n in m.node_tree.nodes if m and m.node_tree else []:
            if n.type == "TEX_IMAGE" and n.image and n.image.filepath and ("norm" in n.image.filepath.lower()) == normal and "_ao" not in n.image.filepath.lower():
                return bpy.path.abspath(n.image.filepath)
    return None


def make(name):
    k = WHO[name]
    m = TargetService.get_default_macro_info_dict()
    m.update(gender=k["g"], age=k["age"], muscle=k["mus"], weight=k["w"], height=k["h"], proportions=0.6)
    m["race"] = dict(k["r"])
    body = HumanService.create_human(macro_detail_dict=m)
    body.name = "body"
    HumanService.set_character_skin(first("skins/" + k["skin"], ".mhmat"), body, skin_type="GAMEENGINE")
    rig = HumanService.add_builtin_rig(body, "game_engine")
    got = {"face": body}
    items = [("Eyes", "eyes/low-poly", "eyes"), ("Eyebrows", "eyebrows/eyebrow001", "brows"), ("Eyelashes", "eyelashes/eyelashes01", "lashes"), ("Hair", "hair/" + k["hair"], "hair")]
    for i, (item, _, _) in enumerate(k["wear"]):
        items.append(("Clothes", "clothes/" + item, "shoes" if "shoes" in item else "hat" if hatted(item) else "top" if i == 0 else "low"))
    for kind, item, slot in items:
        before = set(bpy.data.objects)
        HumanService.add_mhclo_asset(first(item, ".mhclo"), body, asset_type=kind, subdiv_levels=0, material_type="GAMEENGINE")
        got[slot] = next(o for o in bpy.data.objects if o not in before and o.type == "MESH")
    return body, rig, got


def baked(o):
    """The mesh in its shape, before the rig bends it, with weights by vertex."""
    for m in o.modifiers:
        if m.type in ("ARMATURE", "MASK", "SUBSURF"):
            m.show_viewport = False
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.transform(o.matrix_world)
    names = [g.name for g in o.vertex_groups]
    return me, names


def mend(faces, co):
    """Close small holes in cloth."""
    seen, place = {}, {}
    for vs, us in faces:
        for i, v in enumerate(vs):
            e = (v, vs[(i + 1) % len(vs)])
            seen[tuple(sorted(e))] = None if tuple(sorted(e)) in seen else e
            place[v] = us[i]
    after = {}
    for e in seen.values():
        if e:
            after[e[1]] = e[0]
    while after:
        start = v = next(iter(after))
        ring = []
        while v in after:
            ring.append(v)
            v = after.pop(v)
        size = max((max(co[ring][:, i]) - min(co[ring][:, i]) for i in range(3)))
        if v == start and 2 < len(ring) and size < 0.09:
            print("MENDED", len(ring), "edges", round(float(size), 3), co[ring].mean(0).round(2))
            faces.append((ring, [place[r] for r in ring]))


def person(name):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    k = WHO[name]
    body, rig, got = make(name)
    bones = {b.name: rig.matrix_world @ b.head_local for b in rig.data.bones}
    known = set(bones)
    colour = np.zeros((SIDE, SIDE, 4), np.float32)
    colour[..., :3] = 0.3
    bump = np.zeros((SIDE, SIDE, 4), np.float32)
    bump[:] = (0.5, 0.5, 1, 1)
    neck, wrist = bones["neck_01"], bones["hand_l"]
    hem = None
    pieces = []  # verts, weights, faces, uvs, soft (needs alpha)
    order = ["top", "low", "shoes", "hat", "hair", "eyes", "brows", "lashes", "face"]
    for slot in order:
        o = got.get(slot)
        if not o:
            continue
        me, names = baked(o)
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        if slot == "top" and "low" in got:  # a sweater hangs outside the trousers
            no = np.array([v.normal[:] for v in me.vertices])
            co += no * 0.007
            hem = co[:, 2].min()
        ws = []
        for v in me.vertices:
            w = {}
            for g in v.groups:
                n = names[g.group]
                if n in known and g.weight > 0.01:
                    w[n] = w.get(n, 0) + g.weight
            t = sum(w.values()) or 1
            ws.append({n: x / t for n, x in w.items()} or {"head": 1.0})
        helper = set()
        if slot == "face":
            gi = names.index("body")
            helper = {v.index for v in me.vertices if not any(g.group == gi and g.weight > 0.5 for g in v.groups)}
        uv = me.uv_layers.active.data
        parts = {}
        for p in me.polygons:
            c = co[list(p.vertices)].mean(0)
            to = slot
            if slot == "face":
                if any(i in helper for i in p.vertices):
                    continue
                main = max(ws[p.vertices[0]], key=ws[p.vertices[0]].get)
                if main.startswith(("hand", "thumb", "index", "middle", "ring", "pinky")) or (main.startswith("lowerarm") and abs(c[0]) > abs(wrist[0]) - 0.07):
                    to = "hand_l" if c[0] > 0 else "hand_r"
                elif not (c[2] > neck[2] - 0.13 and abs(c[0]) < 0.115 and (c[2] > neck[2] - 0.02 or c[1] < neck[1])):
                    continue
            if slot == "low" and hem is not None and c[2] > hem + 0.035:
                continue
            if slot == "shoes" and c[2] > 0.105:  # the ankle is inside the trouser leg
                continue
            parts.setdefault(to, []).append((list(p.vertices), [tuple(uv[i].uv) for i in p.loop_indices]))
        if slot == "top":  # the trousers come with a hole in one shin
            mend(parts["top"], co)
        src = image_of(o)
        tone = k["dye"] if slot == "hair" else None
        for item, path, t in k["wear"]:
            if ("shoes" in item) == (slot == "shoes") and hatted(item) == (slot == "hat") and slot in ("top", "low", "shoes", "hat") and (slot in ("shoes", "hat") or [x[0] for x in k["wear"]].index(item) == ("top", "low").index(slot)):
                src, tone = os.path.join(D, path) if path else src, t
        print("PIECE", name, slot, len(me.polygons), src and os.path.basename(src))
        if not src:  # some assets keep their picture out of Blender's reach: any picture beside them that is not a normal map
            item = next(i for i, _, _ in k["wear"] if hatted(i) == (slot == "hat") and ("shoes" in i) == (slot == "shoes"))
            f = os.path.join(D, "clothes", item)
            src = os.path.join(f, sorted(x for x in os.listdir(f) if x.endswith(".png") and "norm" not in x.lower() and "_ao" not in x.lower())[0])
        whole = picture(src)
        if slot in ("top", "low"):
            bare = whole[..., 3] < 0.9
            print("BARE", slot, round(float(bare.mean()), 4), whole.shape)
        nsrc = image_of(o, True)
        rough = picture(nsrc) if nsrc and slot in ("top", "low", "shoes") else None
        if slot == "face":
            up = {}

            def root(q):
                while up.setdefault(q, q) != q:
                    q = up[q]
                return q

            fs = [[(round(u, 4), round(v, 4)) for u, v in us] for _, us in parts["face"]]
            for us in fs:
                for q in us[1:]:
                    up[root(q)] = root(us[0])
            isl = {}
            for us, (vs, _) in zip(fs, parts["face"]):
                isl.setdefault(root(us[0]), []).append((us, co[vs].mean(0)))
            sub = {}
            for us, f in zip(fs, parts["face"]):
                l = isl[root(us[0])]
                q = np.array([z for u, _ in l[:40] for z in u]).mean(0)
                to = "mouth" if q[0] > 0.7 and q[1] < 0.14 else "neck" if 0.2 < q[0] < 0.55 else "sock_l" if q[0] < 0.08 else "sock_r" if q[0] < 0.2 else "face"
                sub.setdefault(to, []).append(f)
            parts = {**sub, **{t: f for t, f in parts.items() if t != "face"}}
        joined = {}
        for to, faces in parts.items():
            pts = np.array([q for _, u in faces for q in u])
            lo, hi = pts.min(0), pts.max(0)
            if to.startswith("hand"):  # the hand itself, not the bit of arm that lies elsewhere on the picture
                mid = np.median(pts, 0)
                near = pts[np.abs(pts - mid).max(1) < 0.16]
                lo, hi = near.min(0), near.max(0)
            if to in ("top", "low", "shoes", "hat", "hair", "brows", "lashes"):
                lo, hi = np.minimum(lo, 0) * 0 + np.maximum(lo, 0), np.minimum(hi, 1)
            pad = (hi - lo) * 0.012
            lo, hi = np.maximum(lo - pad, 0), np.minimum(hi + pad, 1)
            x, y, w, h = SLOT[to]
            for pic, sheet in ((whole, colour), (rough, bump)):
                if pic is None:
                    continue
                H, L = pic.shape[:2]
                cut = pic[int((1 - hi[1]) * H) : max(int((1 - lo[1]) * H), int((1 - hi[1]) * H) + 2), int(lo[0] * L) : max(int(hi[0] * L), int(lo[0] * L) + 2)].copy()
                if sheet is colour and k.get("tan") and slot == "face" and to != "mouth":
                    cut[..., :3] *= np.array(k["tan"])
                if sheet is colour and tone:
                    cut = grey(cut, tone)
                small = shrink(cut, w, h)
                if to not in ("hair", "brows", "lashes") or sheet is bump:
                    small[..., 3] = 1
                sheet[y : y + h, x : x + w] = small
            print("SLOT", to, len(faces), "uv", lo.round(3), hi.round(3))

            def place(q):
                f = np.clip((np.array(q) - lo) / (hi - lo), 0, 1)
                return ((x + 1 + f[0] * (w - 2)) / SIDE, 1 - (y + 1 + (1 - f[1]) * (h - 2)) / SIDE)

            whole_piece = "face" if to in ("face", "mouth", "neck", "sock_l", "sock_r") else to
            joined.setdefault(whole_piece, []).extend((f, [place(q) for q in u]) for f, u in faces)
        for to, faces in joined.items():
            pieces.append((to, co, ws, faces))
    # The game bakes the body's picture once for everybody, which leaves no room for a relief map: the folds and the
    # knit are painted in, as light from above and in front would show them
    light = (bump[..., 1] * 2 - 1) * 0.45 + (bump[..., 2] * 2 - 1) * 0.9
    shown = colour.copy()
    shown[..., :3] *= np.clip(light / 0.9, 0.55, 1.25)[..., None] ** 1.4
    shown[..., 3] = 1
    half = SIDE // 2
    for sheet, tag in ((shown, "_t"), (colour[half:, half:], "hair_c")):  # hair, brows and lashes share a quarter
        (np.clip(sheet, 0, 1) * 255 + 0.5).astype(np.uint8).tofile(os.path.join(OUT, f"{name.lower()}{tag}.rgba"))
    colour[..., :3] = np.where(np.isin(np.arange(SIDE), np.arange(half, SIDE))[None, :, None] & (np.arange(SIDE) >= half)[:, None, None], colour[..., :3], shown[..., :3])
    return rig, bones, pieces, colour


BUDGET = {"face": 2600, "hand_l": 420, "hand_r": 420, "top": 2600, "low": 1300, "hair": 900, "shoes": 700, "hat": 350, "eyes": 90, "brows": 60, "lashes": 60}


def solid(name, piece, mats):
    """One lightened mesh of a piece, with weights and its place on the picture."""
    to, co, ws, faces = piece
    used = sorted({i for f, _ in faces for i in f})
    at = {v: i for i, v in enumerate(used)}
    me = bpy.data.meshes.new(to)
    me.from_pydata([co[i] for i in used], [], [[at[i] for i in f] for f, _ in faces])
    layer = me.uv_layers.new(name="Card")
    i = 0
    for _, u in faces:
        for q in u:
            layer.data[i].uv = ((q[0] - 0.5) * 2, q[1] * 2) if to in ("hair", "brows", "lashes") else q
            i += 1
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mats[to in ("hair", "brows", "lashes")])
    o = bpy.data.objects.new(to, me)
    bpy.context.scene.collection.objects.link(o)
    groups = {}
    for v in used:
        for b, x in ws[v].items():
            if b not in groups:
                groups[b] = o.vertex_groups.new(name=b)
            groups[b].add([at[v]], x, "REPLACE")
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    if n > BUDGET[to]:
        d = o.modifiers.new("d", "DECIMATE")
        d.ratio = BUDGET[to] / n
        bpy.context.view_layer.update()
        new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        o.modifiers.clear()
        o.data = new
    return o


def swing(rig, bone, axis, degrees):
    """Turn a bone about an axis of the room, where it is."""
    bpy.context.view_layer.update()
    p = rig.pose.bones[bone]
    h = p.matrix.translation.copy()
    p.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(degrees), 4, axis) @ Matrix.Translation(-h) @ p.matrix


def posed(rig, objects, steps):
    for p in rig.pose.bones:
        p.matrix_basis.identity()
    for bone, axis, degrees in steps:
        swing(rig, bone, axis, degrees)
    bpy.context.view_layer.update()
    move = {p.name: rig.matrix_world @ p.matrix @ p.bone.matrix_local.inverted() @ rig.matrix_world.inverted() for p in rig.pose.bones}
    out = []
    for o in objects:
        me = o.data.copy()
        names = [g.name for g in o.vertex_groups]
        ws = []
        for v in me.vertices:
            w = {names[g.group]: g.weight for g in v.groups if g.weight > 0.01 and names[g.group] in move}
            t = sum(w.values()) or 1
            c = Vector()
            for b, x in w.items():
                c += (move[b] @ v.co) * (x / t)
            if w:
                v.co = c
            ws.append(w)
        me.update()
        out.append((o.name, me, ws))
    return out, {b: move[b] @ (rig.matrix_world @ rig.data.bones[b].head_local) for b in move}


def split(pieces, limb, joints):
    """A mesh to each limb. Triangles near a joint go with both, so that no gap opens as it bends."""
    out = []
    for _, me, ws in pieces:
        share = []
        for w in ws:
            s = {}
            for b, x in w.items():
                s[limb(b)] = s.get(limb(b), 0) + x
            share.append(s)
        sets = {}
        for p in me.polygons:
            tot = {}
            for i in p.vertices:
                for l, x in share[i].items():
                    tot[l] = tot.get(l, 0) + x / len(p.vertices)
            top = max(tot, key=tot.get)
            for l, x in tot.items():
                if l == top or x > 0.2:
                    sets.setdefault(l, set()).add(p.index)
        for l, mine in sets.items():
            new = me.copy()
            bm = bmesh.new()
            bm.from_mesh(new)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in mine], context="FACES")
            bm.to_mesh(new)
            bm.free()
            info = {}
            if l in HINGE:
                b, up = HINGE[l]
                info = {"pivot": tuple(TURN @ joints[b]), "axis": "x", "parent_part": up}
            out.append((l, new, info))
    return out


TURN = Matrix.Rotation(math.pi, 4, "Z")  # MakeHuman people face backwards for us


def save(path, parts, name, colour, view):
    keep = []
    for part, me, info in parts:
        me.transform(TURN)
        o = bpy.data.objects.new(part, me)
        bpy.context.scene.collection.objects.link(o)
        for key, v in info.items():
            o[key] = v
        keep.append(o)
    for o in list(bpy.data.objects):
        if o not in keep:
            bpy.data.objects.remove(o)
    bpy.ops.wm.save_as_mainfile(filepath=path, check_existing=False)


def shoot(name, places, colour):
    """A picture of the finished meshes, as the game gets them."""
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    w = sc.world = sc.world or bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.65, 0.8, 1)
    sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
    sun.data.energy, sun.rotation_euler = 3, (0.8, 0.2, 0.6)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    for o in (sun, cam):
        sc.collection.objects.link(o)
    sc.camera, cam.data.lens = cam, 60
    cam.location, cam.rotation_euler = (0.35, -6.2, 1.0), (math.pi / 2, 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = 1100, 640
    sc.render.filepath = os.path.join(OUT, name.lower() + ".png")
    bpy.ops.render.render(write_still=True)


ARMS = [("clavicle_l", "Y", 4), ("clavicle_r", "Y", -4), ("upperarm_l", "Y", 29), ("upperarm_r", "Y", -29)]
SIT = [("spine_01", "X", -13), ("neck_01", "X", 11), ("thigh_l", "X", -78), ("thigh_r", "X", -78), ("thigh_l", "Z", 5), ("thigh_r", "Z", -5), ("calf_l", "X", 62), ("calf_r", "X", 62)] + ARMS + [
    # Hands flat on the thighs
    ("upperarm_l", "X", -4), ("upperarm_r", "X", -4), ("lowerarm_l", "X", 9), ("lowerarm_r", "X", 9), ("lowerarm_l", "Z", -22), ("lowerarm_r", "Z", 22),
    ("hand_l", "X", -30), ("hand_r", "X", -30), ("hand_l", "Y", -65), ("hand_r", "Y", 65)]
for name in [ONLY] if ONLY else WHO:
    rig, bones, pieces, colour = person(name)
    img = bpy.data.images.new(name, SIDE, SIDE, alpha=True)
    img.pixels.foreach_set(colour[::-1].ravel())
    img.pack()
    mats = []
    for tag in ("Body", "Hair"):
        m = bpy.data.materials.new(name + tag)
        m.use_nodes = True
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = img
        if tag == "Hair":  # its own quarter, blown up
            t.image = bpy.data.images.new(name + "Hair", SIDE // 2, SIDE // 2, alpha=True)
            t.image.pixels.foreach_set(colour[SIDE // 2 :, SIDE // 2 :][::-1].ravel())
            t.image.pack()
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = 0.85
        m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
        if tag == "Hair":
            m.node_tree.links.new(t.outputs[1], b.inputs["Alpha"])
        mats.append(m)
    objects = [solid(name, p, mats) for p in pieces]
    stand, joints = posed(rig, objects, ARMS)
    sit, seat = posed(rig, objects, SIT)
    walk = split(stand, limb, joints)
    seated = split(sit, lambda b: "Neck" if limb(b) == "Neck" else "Hips", seat)
    low = min(v.co.z for _, me, _ in stand for v in me.vertices)
    hips = Vector(seat["pelvis"])
    for me in [m for _, m, _ in sit] + [m for _, m, _ in seated]:
        me.transform(Matrix.Translation(-hips))
    for _, _, info in seated:
        if info:
            info.update(pivot=tuple(Vector(info["pivot"]) - TURN @ hips), parent_part="Hips")
    n = [sum(len(p.vertices) - 2 for p in me.polygons) for _, me, _ in sit]
    print("DONE", name, "triangles", sum(n), "low", round(low, 3), "tall", round(max(v.co.z for _, me, _ in stand for v in me.vertices), 3))
    # Picture first, from copies: sitting in profile, standing from the front
    show = []
    for (_, me, _), at, turn in [(x, (-0.75, 0, 0.55), 1.0) for x in sit] + [(x, (0.35, 0, 0), 0) for x in stand] + [(x, (1.4, 0, 0), 2.6) for x in stand]:
        c = me.copy()
        c.transform(Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z"))
        o = bpy.data.objects.new("show", c)
        bpy.context.scene.collection.objects.link(o)
        show.append(o)
    for o in objects:
        o.hide_render = True
    for o in bpy.data.objects:
        if o.type == "MESH" and o not in show:
            o.hide_render = True
    shoot(name, None, colour)
    for _, m, _ in walk + seated:
        m.use_fake_user = True
    save(os.path.join(OUT, name.lower() + "_sit.blend"), seated, name, colour, None)
    save(os.path.join(OUT, name.lower() + "_walk.blend"), walk, name, colour, None)
