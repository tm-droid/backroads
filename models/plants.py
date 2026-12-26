"""The county's trees and bushes: a trunk mesh and a mesh of leaf sprays each, plus flat pictures for far away.
  blender -b --factory-startup -P models/plants.py -- <out>     then models/export.py on <out>/plants.blend
Leaf sprays are drawn here, leaf by leaf, in light neutral tones; the game tints them, so one maple can be green, gold or red.
Writes <out>/skins/*.rgba for tools/send_model.py skins. Sizes in metres; every plant stands at its own x = 40 * n."""
import math
import pathlib
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

out = pathlib.Path(sys.argv[sys.argv.index("--") + 1])
(out / "skins").mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 16
scene.render.film_transparent = True
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.color_mode = "RGBA"
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
scene.collection.objects.link(cam)
scene.camera = cam


def flat_material(name, attribute):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    a, e, o = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
    a.layer_name = attribute
    nt.links.new(a.outputs[0], e.inputs[0])
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


INK = flat_material("Ink", "Ink")


def shoot(path, x, y, w, h, px, py, z=50):
    """A flat picture of what lies in front of the camera, looking down (sprays) or along y (trees)."""
    cam.data.ortho_scale = max(w, h)
    scene.render.resolution_x, scene.render.resolution_y = px, py
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def bleed(path, name, side=None):
    """Colour runs on under the clear parts, so edges have no dark rim; then raw bytes for the game."""
    im = bpy.data.images.load(str(path))
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
    solid = a[..., 3:] > 0.5
    c, k = np.where(solid, a[..., :3], 0), solid.astype(np.float32)
    for _ in range(24):
        cc, kk = c.copy(), k.copy()
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)):
            cc += np.roll(c, d, ax)
            kk += np.roll(k, d, ax)
        fresh = (k == 0) & (kk > 0)
        c = np.where(fresh, cc / np.maximum(kk, 1), c)
        k = np.where(fresh, 1, k)
    mean = a[..., :3][solid[..., 0]].mean(0)
    c = np.where(k > 0, c, mean)
    alpha = np.clip((a[..., 3:] - 0.25) * 2, 0, 1)
    data = np.concatenate([np.clip(c, 0, 1), alpha], 2)
    (out / "skins" / f"{name}_c.rgba").write_bytes((data * 255 + 0.5).astype(np.uint8).tobytes())
    rough = np.full((8, 8, 4), 255, np.uint8)
    rough[..., :3] = 214
    (out / "skins" / f"{name}_r.rgba").write_bytes(rough.tobytes())
    print("SKIN", name, w, "x", h, "covers", round(float(alpha.mean()), 2))


# ------------------------------------------------------------------ leaf sprays, 1 x 1, stem at the bottom middle
SHAPES = {
    "maple": [(0, 0), (0.05, 0.04), (0.30, -0.10), (0.26, 0.06), (0.52, 0.10), (0.42, 0.22), (0.64, 0.44), (0.44, 0.42), (0.46, 0.58), (0.20, 0.48), (0.26, 0.74), (0.12, 0.70), (0, 1)],
    "oak": [(0, 0), (0.05, 0.12), (0.20, 0.16), (0.10, 0.26), (0.30, 0.36), (0.14, 0.45), (0.33, 0.58), (0.17, 0.65), (0.25, 0.80), (0.10, 0.84), (0, 1)],
    "oval": [(0, 0), (0.17, 0.18), (0.25, 0.42), (0.17, 0.74), (0, 1)],
    "lance": [(0, 0), (0.09, 0.2), (0.12, 0.45), (0.08, 0.75), (0, 1)],
    "needle": [(0, 0), (0.035, 0.1), (0.03, 0.8), (0, 1)],
}


class Sheet:
    def __init__(self, seed):
        self.v, self.f, self.c, self.r, self.z = [], [], [], random.Random(seed), 0.0

    def poly(self, pts, colour):
        b = len(self.v)
        self.v += [(x, y, self.z) for x, y in pts]
        self.f.append(tuple(range(b, b + len(pts))))
        self.c.append(colour)

    def leaf(self, shape, x, y, angle, size, tone, squash=1.0, hue=0.0):
        """Two halves in slightly different light, as if folded along the middle rib."""
        self.z += 0.0004
        ca, sa = math.cos(angle), math.sin(angle)
        lit = 0.10 * math.cos(angle - 0.8) * self.r.uniform(0.4, 1)
        for side in (1, -1):
            pts = []
            for px, py in SHAPES[shape]:
                u, w = px * side * size * squash, py * size
                pts.append((x + u * ca + w * sa, y - u * sa + w * ca))
            t = tone * (1 + side * lit)
            self.poly(pts if side == 1 else pts[::-1], (t * (1 + hue), t, t * (1 - hue * 1.5)))

    def twig(self, a, b, w, tone=0.30):
        d = Vector((b[0] - a[0], b[1] - a[1]))
        n = Vector((-d.y, d.x)).normalized() * w
        self.z += 0.0002
        self.poly([(a[0] - n.x, a[1] - n.y), (b[0] - n.x * 0.5, b[1] - n.y * 0.5), (b[0] + n.x * 0.5, b[1] + n.y * 0.5), (a[0] + n.x, a[1] + n.y)], (tone, tone * 0.85, tone * 0.7))

    def save(self, name, px=512):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        att = me.color_attributes.new("Ink", "FLOAT_COLOR", "CORNER")
        i = 0
        for poly, c in zip(self.f, self.c):
            for _ in poly:
                att.data[i].color = (*[max(0, min(1, k)) ** 2.2 for k in c], 1)
                i += 1
        me.materials.append(INK)
        ob = bpy.data.objects.new(name, me)
        scene.collection.objects.link(ob)
        cam.location, cam.rotation_euler = (0.5, 0.5, 20), (0, 0, 0)
        path = out / f"{name}.png"
        shoot(path, 0, 0, 1, 1, px, px)
        bpy.data.objects.remove(ob)
        bleed(path, name)


def broad(name, shape, seed, leaves, size, spread=0.42, squash=1.0):
    s = Sheet(seed)
    r = s.r
    stems = [((0.5, 0.0), (0.5 + r.uniform(-0.05, 0.05), 0.80))]
    for i in range(9):
        t = 0.12 + 0.08 * i
        side = 1 if i % 2 else -1
        ang = side * r.uniform(0.75, 1.15)
        ln = spread * (1 - 0.5 * abs(t - 0.4))
        a = (0.5, t)
        stems.append((a, (a[0] + math.sin(ang) * ln, a[1] + math.cos(ang) * ln)))
    for a, b in stems:
        s.twig(a, b, 0.0045)
    spots = []
    for k in range(leaves):
        a, b = stems[r.choice([0] + list(range(1, 10)) * 2)]
        t = r.uniform(0.15, 1.02)
        spots.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, math.atan2(b[0] - a[0], b[1] - a[1])))
    for k, (x, y, way) in enumerate(spots):
        layer = k / len(spots)  # later leaves lie on top, in more light
        z = size * r.uniform(0.75, 1.2)
        ang = way + r.gauss(0, 0.8)
        x0, y0 = min(max(x, 0.10), 0.90), min(max(y, 0.02), 0.88)
        s.leaf(shape, x0, y0, ang, min(z, 0.97 - y0 if math.cos(ang) > 0 else z), 0.56 + 0.26 * layer + r.uniform(-0.08, 0.08), squash * r.uniform(0.55, 1.0), r.uniform(-0.05, 0.09))
    s.save(name)


broad("leaf_maple", "maple", 3, 170, 0.150)
broad("leaf_oak", "oak", 4, 170, 0.165)
broad("leaf_small", "oval", 5, 420, 0.085)


def fronds(name, seed, sides, needle, count, droop):
    """Flat sprays of hemlock and cedar: twigs off twigs, needles in two rows."""
    s = Sheet(seed)
    r = s.r

    def run(a, ang, ln, depth, tone):
        b = (a[0] + math.sin(ang) * ln, a[1] + math.cos(ang) * ln)
        s.twig(a, b, 0.0045 if depth == 0 else 0.0025, 0.34)
        n = max(4, int(ln * count))
        for i in range(n):
            t = i / n
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            for side in (1, -1):
                if depth < 2 and i % 3 == 1 and t < 0.92:
                    sub = ln * (0.42 if depth == 0 else 0.34) * (1 - t * 0.75) * r.uniform(0.8, 1.15)
                    run(p, ang + side * (0.95 + droop * depth), sub, depth + 1, tone * r.uniform(0.9, 1.12))
            if depth > 0:
                for side in (1, -1):
                    s.leaf("needle", p[0], p[1], ang + side * r.uniform(0.8, 1.2), needle * r.uniform(0.8, 1.1), tone * r.uniform(0.8, 1.2), 2.2, 0.0)
        s.leaf("needle", b[0], b[1], ang, needle, tone * 1.15, 2.2)

    for k in range(sides):
        run((0.5, 0.01), (k - (sides - 1) / 2) * 0.55, 0.90 if k == sides // 2 else 0.74, 0, 0.62)
    s.save(name)


fronds("leaf_hemlock", 6, 3, 0.030, 46, 0.1)


def pine():
    s = Sheet(7)
    r = s.r
    tips = []
    for i in range(12):
        t = 0.10 + 0.066 * i
        side = 1 if i % 2 else -1
        ang = side * r.uniform(0.6, 1.0)
        ln = 0.34 * (1 - 0.55 * t)
        a = (0.5, t)
        b = (a[0] + math.sin(ang) * ln, a[1] + math.cos(ang) * ln)
        s.twig(a, b, 0.004)
        tips += [(b, ang), ((a[0] * 0.45 + b[0] * 0.55, a[1] * 0.45 + b[1] * 0.55), ang)]
    s.twig((0.5, 0), (0.5, 0.86), 0.006)
    tips.append(((0.5, 0.84), 0))
    for (x, y), way in tips:  # bundles of long soft needles
        for k in range(60):
            layer = k / 60
            s.leaf("needle", x, y, way + r.gauss(0, 0.75), r.uniform(0.09, 0.15), 0.46 + 0.42 * layer + r.uniform(-0.08, 0.08), 0.9, r.uniform(-0.03, 0.05))
    s.save("leaf_pine")


def sumac():
    s = Sheet(8)
    r = s.r
    for k in range(9):  # each leaf is a long rib with pairs of blades
        ang = (k - 4) * 0.33 + r.uniform(-0.08, 0.08)
        a = (0.5, 0.05 + 0.02 * abs(k - 4))
        ln = 0.46 + 0.16 * math.cos((k - 4) * 0.35)
        prev = a
        for i in range(1, 13):
            t = i / 12
            bend = ang + 0.5 * t * t * (1 if ang > 0 else -1)
            p = (a[0] + math.sin(bend) * ln * t, a[1] + math.cos(bend) * ln * t * 0.98)
            s.twig(prev, p, 0.003, 0.5)
            prev = p
            for side in (1, -1):
                s.leaf("lance", p[0], p[1], bend + side * 1.15, 0.125 * (1 - 0.45 * abs(t - 0.45)), 0.62 + 0.25 * r.random(), 1.0, r.uniform(-0.04, 0.14))
        s.leaf("lance", prev[0], prev[1], ang * 1.4, 0.10, 0.8)
    s.save("leaf_sumac")


def goldenrod():
    """In its own colours: green stems with yellow plumes, and dry grass between."""
    s = Sheet(9)
    r = s.r
    for k in range(46):
        x, h = r.uniform(0.08, 0.92), r.uniform(0.35, 0.75)
        lean = r.uniform(-0.12, 0.12)
        s.z += 0.001
        s.poly([(x, 0), (x + lean + 0.001, h), (x + 0.007, 0)], (0.55, 0.50, 0.30))
    for k in range(17):
        x, h = r.uniform(0.12, 0.88), r.uniform(0.60, 0.80)
        lean = r.uniform(-0.09, 0.09)
        for i in range(26):
            t = i / 26
            p = (x + lean * t, h * t)
            s.leaf("lance", p[0], p[1], r.choice((1, -1)) * r.uniform(0.7, 1.2), 0.075 * (1.1 - t), 0.36 + 0.14 * r.random(), 1.0, -0.02)
        s.twig((x, 0), (x + lean, h), 0.003, 0.36)
        for side in (-1, 0, 1):
            for i in range(34):
                t = i / 34
                q = (x + lean + side * 0.055 * math.sin(t * 2) + r.gauss(0, 0.006), h + 0.13 * t * (1 if side == 0 else 0.7) + r.gauss(0, 0.006))
                g = r.uniform(0.72, 1.0)
                s.z += 0.0002
                k2 = 0.008
                s.poly([(q[0] - k2, q[1]), (q[0], q[1] - k2), (q[0] + k2, q[1]), (q[0], q[1] + k2)], (0.90 * g, 0.70 * g, 0.16 * g))
    s.save("leaf_goldenrod")


pine()
sumac()
goldenrod()


# ------------------------------------------------------------------ trees
def plain(name, rgb, rough=0.95):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[(c / 255) ** 2.2 for c in rgb], 1)
    b.inputs["Roughness"].default_value = rough
    return m


def leafy(name):
    m = plain(name, (255, 255, 255))
    nt = m.node_tree
    t, b = nt.nodes.new("ShaderNodeTexImage"), nt.nodes["Principled BSDF"]
    t.image = bpy.data.images.load(str(out / f"{name.lower().replace('leaf', 'leaf_')}.png"))
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    nt.links.new(t.outputs[1], b.inputs["Alpha"])
    return m


MATS = {n: leafy(n) for n in ("LeafMaple", "LeafOak", "LeafSmall", "LeafHemlock", "LeafPine", "LeafSumac", "LeafGoldenrod")}
MATS["BarkGrey"] = plain("BarkGrey", (112, 104, 94))
MATS["BarkBrown"] = plain("BarkBrown", (92, 74, 60))
BARK = 1.2  # metres one repeat of the bark picture covers
plants = []


class Tree:
    def __init__(self, name, leaf, bark, seed):
        self.name, self.leaf, self.bark = name, leaf, bark
        self.r = random.Random(seed)
        self.v, self.f, self.cv, self.cf, self.cuv, self.cs, self.cn = [], [], [], [], [], [], []
        self.fuv = []  # the bark's place on each wood face

    def limb(self, pts, r0, r1, sides=7):
        """A tapering tube through the points."""
        rings, run = [], [0]
        n = len(pts)
        for a, b in zip(pts, pts[1:]):
            run.append(run[-1] + (b - a).length)
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            x = d.cross(Vector((0.31, 0.95, 0.05))).normalized()
            y = d.cross(x)
            rad = r0 + (r1 - r0) * (i / (n - 1)) ** 0.8
            b = len(self.v)
            for k in range(sides):
                a = 2 * math.pi * k / sides
                q = rad * (1 + 0.10 * math.sin(3 * a + i))
                self.v.append(p + (x * math.cos(a) + y * math.sin(a)) * q)
            rings.append(b)
        self.wrap(rings, run, sides, r0)

    def wrap(self, rings, run, sides, rad):
        """Join rings into a tube. Bark repeats a whole number of times round it, so there is no seam."""
        turns = max(1, round(2 * math.pi * rad / BARK))
        for i, (a, b) in enumerate(zip(rings, rings[1:])):
            for k in range(sides):
                j = (k + 1) % sides
                self.f.append((a + k, a + j, b + j, b + k))
                u0, u1 = k / sides * turns, (k + 1) / sides * turns
                v0, v1 = run[i] / BARK, run[i + 1] / BARK
                self.fuv.append(((u0, v0), (u1, v0), (u1, v1), (u0, v1)))

    def trunk(self, path, rad, top, roots=5, sides=12):
        """One smooth stem from below the ground to the crown. Its foot spreads into roots."""
        def on(z):  # a smooth line through the points
            k = 0
            while k < len(path) - 2 and path[k + 1].z < z:
                k += 1
            a, b = path[k], path[k + 1]
            t = min(1, max(0, (z - a.z) / (b.z - a.z)))
            before, after = path[max(0, k - 1)], path[min(len(path) - 1, k + 2)]
            m0, m1 = (b - before) * 0.5, (after - a) * 0.5
            t2, t3 = t * t, t * t * t
            q = a * (2 * t3 - 3 * t2 + 1) + m0 * (t3 - 2 * t2 + t) + b * (-2 * t3 + 3 * t2) + m1 * (t3 - t2)
            return Vector((q.x, q.y, z))

        low, high = path[0].z, path[-1].z
        zs = [low, 0.02, 0.10, 0.22, 0.42, 0.75, 1.3]
        z = 2.2
        while z < high - 0.6:
            zs.append(z)
            z += 1.15
        zs.append(high)
        turn = self.r.uniform(0, 6)
        rings, run = [], []
        for z in zs:
            f = max(0, z - low) / (high - low)
            up = max(0, z)
            q = rad + (top - rad) * f ** 0.85
            spread = math.exp(-up / 0.20)
            p, b = on(z), len(self.v)
            for k in range(sides):
                a = 2 * math.pi * k / sides
                lobe = 0.5 + 0.5 * math.cos(roots * a + turn + 0.7 * math.sin(a + turn))
                w = q * (1 + 0.05 * math.sin(3 * a + turn + z * 0.4) + spread * (0.28 + 0.75 * lobe))
                self.v.append(p + Vector((math.cos(a), math.sin(a), 0)) * w)
            rings.append(b)
            run.append(z)
        self.wrap(rings, run, sides, rad)

    def card(self, at, way, size, roll, mid, shade, sag=0.18, wide=1.0):
        """One spray: stem at `at`, growing along `way`, bent a little so it is never quite flat."""
        way = way.normalized()
        side = way.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 0.05 else Vector((1, 0, 0))
        side = Matrix.Rotation(roll, 3, way) @ side
        up = side.cross(way)
        b = len(self.cv)
        for i, (t, dip) in enumerate(((0, 0), (0.5, 0.0), (1, -sag))):
            for s in (-0.5, 0.5):
                p = at + way * size * t + side * size * wide * s + up * size * (dip - 0.10 * abs(s))
                self.cv.append(p)
                self.cuv.append((s + 0.5, t))
                # light falls on a crown as if it were one round thing
                nrm = (p - mid).normalized() * 0.8 + Vector((0, 0, 0.45))
                self.cn.append(nrm.normalized())
                self.cs.append(shade)
        # Seen from behind, the game turns a face's light round. Every card must face outwards like its light, or half of
        # them are lit from the wrong side and glare white in front of a low sun
        for f in ((b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 5, b + 4)):
            p = [self.cv[i] for i in f]
            out = (p[2] - p[0]).cross(p[3] - p[1])
            light = sum((self.cn[i] for i in f), Vector())
            self.cf.append(f if out.dot(light) >= 0 else f[::-1])

    def finish(self, tall):
        x = Vector((40 * len(plants), 0, 0))
        made = []
        if self.v:
            me = bpy.data.meshes.new(self.name + ".Wood")
            me.from_pydata([p + x for p in self.v], [], self.f)
            me.materials.append(MATS[self.bark])
            uv = me.uv_layers.new(name="Card")
            for p, spots in zip(me.polygons, self.fuv):
                for li, at in zip(p.loop_indices, spots):
                    uv.data[li].uv = at
            me.shade_smooth()
            made.append(bpy.data.objects.new(self.name + ".Wood", me))
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([p + x for p in self.cv], [], self.cf)
        me.materials.append(MATS[self.leaf])
        uv = me.uv_layers.new(name="Card")
        shade = me.color_attributes.new("Shade", "FLOAT_COLOR", "POINT")
        for loop in me.loops:
            uv.data[loop.index].uv = self.cuv[loop.vertex_index]
        for i, s in enumerate(self.cs):
            shade.data[i].color = (s, s, s, 1)
        me.shade_smooth()
        me.normals_split_custom_set_from_vertices(self.cn)
        made.append(bpy.data.objects.new(self.name, me))
        for ob in made:
            scene.collection.objects.link(ob)
            ob["pivot"], ob["axis"] = tuple(x), "z"
        plants.append((self.name, x, tall, max(max(abs(p.x), abs(p.y)) for p in self.cv), made))
        print("PLANT", self.name, "wood", sum(len(f) - 2 for f in self.f), "leaves", len(self.cf) * 2, "tall", round(max(p.z for p in self.cv), 1))


def crown(name, leaf, bark, seed, tall, clear, radius, limbs, sprays, size, shape, lean=0.6):
    """A broadleaf tree. shape(t) is the crown's width from its foot (0) to its top (1)."""
    t = Tree(name, leaf, bark, seed)
    r = t.r
    mid = Vector((0, 0, clear + (tall - clear) * 0.5))
    trunk, p = [], Vector((0, 0, -0.9))
    for i in range(9):
        trunk.append(p.copy())
        p += Vector((r.gauss(0, 0.11), r.gauss(0, 0.11), (tall * 0.86 + 0.9) / 8))
    base = tall * 0.020
    # the foot of the trunk spreads into the ground
    t.trunk(trunk, base * 1.12, 0.03, roots=r.randint(4, 6))

    def on(z):
        k = min(7, max(0, (z + 0.9) / ((tall * 0.86 + 0.9) / 8)))
        a = int(k)
        return trunk[a].lerp(trunk[min(a + 1, 8)], k - a)

    tips = []
    for i in range(limbs):
        u = (i + 0.5) / limbs
        z = clear + (tall * 0.84 - clear) * u ** 0.9
        a = i * 2.39996 + r.uniform(-0.35, 0.35)
        reach = radius * shape(u) * r.uniform(0.78, 1.10)
        root = on(z)
        rise = (1 - u) * lean + 0.35
        pts = [root]
        for k in range(1, 5):
            f = k / 4
            pts.append(root + Vector((math.cos(a), math.sin(a), 0)) * reach * f * 0.86 + Vector((0, 0, reach * rise * f ** 0.8 * 0.7)) + Vector((r.gauss(0, 0.10), r.gauss(0, 0.10), r.gauss(0, 0.08))) * f)
        t.limb(pts, base * 0.46 * (1 - 0.55 * u), 0.018, 5)
        for f in (0.42, 0.62, 0.80, 1.0):
            q = pts[0].lerp(pts[-1], f) if f < 1 else pts[-1]
            tips.append((q, Vector((math.cos(a), math.sin(a), 0.35)), f))
            for side in (1, -1):
                b = a + side * r.uniform(0.5, 1.0)
                e = q + Vector((math.cos(b), math.sin(b), r.uniform(0.0, 0.5))) * reach * 0.34 * f
                tips.append((e, (e - q), f))
                if f > 0.5 and side == (1 if i % 2 else -1):
                    t.limb([q, q.lerp(e, 0.55) + Vector((0, 0, 0.06)), e], 0.030, 0.010, 4)
    tips.append((trunk[-1], Vector((0, 0, 1)), 1))
    for k in range(sprays):
        q, way, f = tips[k % len(tips)] if k < len(tips) else r.choice(tips)
        d = way.normalized() + Vector((r.gauss(0, 0.6), r.gauss(0, 0.6), r.gauss(0.12, 0.45)))
        at = q + Vector((r.gauss(0, 0.22), r.gauss(0, 0.22), r.gauss(0, 0.2))) - d.normalized() * size * 0.25
        out_ = min(1, (at - mid).length / (radius * 0.95))
        low = min(1, max(0, (at.z - clear) / (tall - clear)))
        t.card(at, d, size * r.uniform(0.8, 1.2), r.uniform(-1.2, 1.2), mid, 0.50 + 0.30 * out_ + 0.20 * low, 0.16)
    t.finish(tall)


def conifer(name, leaf, bark, seed, tall, clear, radius, rows, per, size, droop, taper, gap=0.0, tight=False, roll=0.45):
    t = Tree(name, leaf, bark, seed)
    r = t.r
    base = tall * 0.017
    t.trunk([Vector((0, 0, -0.9)), Vector((0, 0, tall * 0.2)), Vector((0.03, 0.02, tall * 0.5)), Vector((0, 0, tall * 0.97))], base * 1.35, 0.02, roots=5, sides=10)
    for i in range(rows):
        u = i / (rows - 1)
        z = clear + (tall * 0.965 - clear) * u
        wide = max(0.16, radius * (1 - u) ** taper * (1 if u > 0.10 else 0.75 + 2.5 * u))
        count = max(3, round(per * (0.45 + 0.55 * wide / radius)))
        for k in range(count):
            if gap and r.random() < gap:
                continue
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / count + r.uniform(-0.25, 0.25)
            ln = wide * r.uniform(0.80, 1.12)
            d = Vector((math.cos(a), math.sin(a), 0))
            tip = Vector((0, 0, z)) + d * ln + Vector((0, 0, droop * ln))
            root = Vector((0, 0, z))
            if ln > 0.9 and not tight:
                t.limb([root, root.lerp(tip, 0.5) + Vector((0, 0, 0.05 * ln)), tip], 0.012 + 0.012 * ln, 0.006, 4)
            n = max(1, round(ln / (size * 0.62)))
            for j in range(n):
                at = root.lerp(tip, j / n * 0.96 if n > 1 else 0.05)
                big = min(size * r.uniform(0.9, 1.15), ln * 1.25 + 0.15)
                far = (j + 1) / n
                t.card(at, d + Vector((0, 0, droop + r.uniform(-0.10, 0.14))), big, r.uniform(-roll, roll) + (math.pi / 2 if tight and k % 2 else 0), Vector((0, 0, z - wide * 0.5)), 0.42 + 0.42 * far + 0.16 * u, 0.10)
    t.card(Vector((0, 0, tall * 0.93)), Vector((0, 0, 1)), size * 0.7, 0, Vector((0, 0, tall * 0.8)), 1.0, 0, 0.6)
    t.card(Vector((0, 0, tall * 0.93)), Vector((0, 0.01, 1)), size * 0.7, 1.57, Vector((0, 0, tall * 0.8)), 1.0, 0, 0.6)
    t.finish(tall)


def bush(name, leaf, seed, tall, wide, sprays, size, lift=0.5):
    t = Tree(name, leaf, "BarkBrown", seed)
    r = t.r
    mid = Vector((0, 0, tall * 0.35))
    for k in range(sprays):
        a, u = k * 2.39996, (k + 0.5) / sprays
        d = Vector((math.cos(a) * math.sqrt(1 - u * u), math.sin(a) * math.sqrt(1 - u * u), u * lift + 0.15))
        at = Vector((d.x * wide * 0.32, d.y * wide * 0.32, max(-0.05, tall * 0.55 * u - 0.05)))
        t.card(at, d + Vector((0, 0, 0.25)), size * r.uniform(0.85, 1.15), r.uniform(-0.8, 0.8), mid, 0.55 + 0.45 * u, 0.15)
    t.finish(tall)


def stand(name, leaf, seed, tall, wide, cards):
    t = Tree(name, leaf, "BarkBrown", seed)
    r = t.r
    for k in range(cards):
        a = math.pi * k / cards + r.uniform(-0.2, 0.2)
        off = Vector((r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), -0.04))
        b = len(t.cv)
        d = Vector((math.cos(a), math.sin(a), 0)) * wide / 2
        for z in (0, 1):
            for s in (-1, 1):
                t.cv.append(off + d * s + Vector((0, 0, tall * z)))
                t.cuv.append((0.5 + s * 0.5, z))
                t.cn.append(Vector((0, 0, 1)))
                t.cs.append(0.6 + 0.4 * z)
        t.cf.append((b, b + 1, b + 3, b + 2))
    t.finish(tall)


round_top = lambda u: math.sin(math.pi * min(1, 0.22 + 0.74 * u)) ** 0.75
crown("Maple", "LeafMaple", "BarkGrey", 11, 15, 3.4, 5.0, 24, 440, 1.75, round_top)
crown("MapleTall", "LeafMaple", "BarkGrey", 12, 18, 5.6, 4.4, 24, 420, 1.80, round_top, 0.9)
crown("Oak", "LeafOak", "BarkBrown", 13, 16, 3.6, 6.6, 26, 480, 1.95, lambda u: math.sin(math.pi * min(1, 0.30 + 0.62 * u)) ** 0.6, 0.35)
conifer("Hemlock", "LeafHemlock", "BarkBrown", 14, 17, 1.2, 3.7, 28, 10, 1.70, -0.16, 0.85, roll=0.8)
conifer("Pine", "LeafPine", "BarkGrey", 15, 20, 5.0, 4.6, 17, 8, 2.1, 0.30, 0.65, 0.12, roll=1.5)
conifer("Cedar", "LeafHemlock", "BarkBrown", 16, 8, 0.25, 1.35, 20, 8, 1.05, 0.75, 0.75, 0, True)
bush("Bush", "LeafSmall", 17, 2.0, 2.2, 46, 1.05)
bush("Hedge", "LeafSmall", 18, 2.2, 2.6, 56, 1.10, 0.8)
bush("Sumac", "LeafSumac", 19, 2.6, 2.6, 20, 1.55, 0.9)
stand("Goldenrod", "LeafGoldenrod", 20, 1.25, 1.7, 5)

# ------------------------------------------------------------------ pictures of the trees for far away: 4 x 2 on one sheet
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 2.6
sun.rotation_euler = (0.75, 0.25, 0.5)
scene.collection.objects.link(sun)
w = bpy.data.worlds.new("w")
scene.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.75
CELL, FAR = 256, ["Maple", "MapleTall", "Oak", "Hemlock", "Pine", "Cedar", "Bush", "Sumac"]
sheet = np.zeros((CELL * 2, CELL * 4, 4), np.float32)
found = {p[0]: p for p in plants}
frames = {}
for i, name in enumerate(FAR):
    _, x, tall, wide, obs = found[name]
    top = max(v.co.z for ob in obs for v in ob.data.vertices)
    side = max(top, wide * 2) * 1.04
    cam.location = (x.x, -60, side / 2 - 0.05)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    path = out / f"far_{name}.png"
    shoot(path, 0, 0, side, side, CELL, CELL)
    im = bpy.data.images.load(str(path))
    sheet[(i // 4) * CELL : (i // 4 + 1) * CELL, (i % 4) * CELL : (i % 4 + 1) * CELL] = np.array(im.pixels[:], np.float32).reshape(CELL, CELL, 4)[::-1]
    frames[name] = side
# the game wants square pictures: the lower half stays empty
full = np.zeros((CELL * 4, CELL * 4, 4), np.float32)
full[: CELL * 2] = sheet
im = bpy.data.images.new("far", CELL * 4, CELL * 4, alpha=True)
im.pixels = full[::-1].ravel()
im.filepath_raw, im.file_format = str(out / "leaf_far.png"), "PNG"
im.save()
bleed(out / "leaf_far.png", "leaf_far")
bpy.data.objects.remove(sun)
MATS["LeafFar"] = plain("LeafFar", (255, 255, 255))
for i, name in enumerate(FAR):
    side, x = frames[name], found[name][1]
    v, f, uv = [], [], []
    for a in (0.3, 0.3 + math.pi / 2):
        b = len(v)
        d = Vector((math.cos(a), math.sin(a), 0)) * side / 2
        for z in (0, 1):
            for s in (-1, 1):
                v.append(x + d * s + Vector((0, 0, side * z - 0.05)))
                uv.append(((i % 4 + 0.5 + s * 0.49) / 4, 1 - ((i // 4) + 1 - (0.01 + 0.98 * z)) / 4))
        f.append((b, b + 1, b + 3, b + 2))
    me = bpy.data.meshes.new(name + "Far")
    me.from_pydata(v, [], f)
    me.materials.append(MATS["LeafFar"])
    layer = me.uv_layers.new(name="Card")
    shade = me.color_attributes.new("Shade", "FLOAT_COLOR", "POINT")
    for loop in me.loops:
        layer.data[loop.index].uv = uv[loop.vertex_index]
    for q in shade.data:
        q.color = (1, 1, 1, 1)
    me.normals_split_custom_set_from_vertices([Vector((0, 0, 1))] * len(v))
    ob = bpy.data.objects.new(name + "Far", me)
    ob["pivot"], ob["axis"] = tuple(x), "z"
    scene.collection.objects.link(ob)
    ob.hide_render = True
bpy.data.objects.remove(cam)
bpy.ops.wm.save_as_mainfile(filepath=str(out / "plants.blend"))
