"""Mesh builder and materials for the buildings. Metres, x right, y to the back, z up; the front of a building faces -y.

Everything is drawn in the frame of the wall it belongs to: x along the wall as you face it, y INTO the wall (so y < 0
stands proud of it), z up. `with b.at(x, y, z, turn)` moves the frame; turn 90 is the right side, 180 the back, 270 the left."""
import math
import os
import random

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

V = Vector
SKINS = os.environ.get("BUILDING_SKINS", "")

# name: (skin or None, metres per repeat, tint or colour, roughness, metal)
# Names without a skin cost nothing: the exporter merges them all into one mesh with their colours in it. A building should come
# to 12 meshes or fewer, so use a skin only where a wall or roof is big enough to need it.
LIB = {
    # walls and roofs; each skin serves several names in different paint
    "Wall": ("clapboard", 1.76, (232, 230, 221), 0.6, 0),
    "Soffit": ("clapboard", 4.8, (246, 244, 236), 0.5, 0),  # 30 cm ceiling pans
    "Barnboard": ("barnboard", 2.0, (255, 255, 255), 0.9, 0),
    "Deck": ("planks", 0.9, (176, 171, 163), 0.85, 0),
    "Planks": ("planks", 1.8, (142, 124, 106), 0.85, 0),  # boarded walls, stained or painted
    "Brick": ("brick", 2.7, (255, 255, 255), 0.9, 0),
    "BrickDark": ("brick", 2.7, (212, 200, 200), 0.85, 0),
    "BrickPaint": ("block", 0.62, (216, 206, 180), 0.7, 0),  # block drawn small enough is brick under paint
    "Block": ("block", 1.6, (214, 200, 168), 0.75, 0),
    "Fieldstone": ("fieldstone", 2.2, (255, 255, 255), 0.9, 0),
    "Stonework": ("concrete_old", 3.0, (255, 248, 232), 0.85, 0),
    "Stave": ("block", 2.25, (196, 192, 184), 0.85, 0),  # laid on its side: the tall slabs of a silo
    "Shingles": ("shingle", 1.83, (250, 249, 240), 0.8, 0),  # painted wood shingles on a wall
    "Roof": ("shingle", 1.83, (132, 128, 126), 0.95, 0),
    "Tin": ("tin", 2.4, (168, 170, 168), 0.45, 0.4),
    "Stainless": ("tin", 1.6, (236, 240, 242), 0.22, 0.7),
    "TinRust": ("tin_rust", 2.4, (255, 255, 255), 0.75, 0),
    "Yard": ("gravel", 2.6, (158, 146, 128), 0.98, 0),  # the game's own road gravel
    # the picture of small things; "Bits:logs" picks a cell, see CELLS
    "Bits": ("bits", 1, (255, 255, 255), 0.9, 0),
    "CurtainLit": ("bits", 1, (246, 232, 206), 0.95, 0),  # the same with a lamp behind it, glows softer than WindowLit at night
    "SignPaint": ("signs_a", 1, (255, 255, 255), 0.5, 0),
    "SignPaintB": ("signs_b", 1, (255, 255, 255), 0.5, 0),
    "SignLit": ("signs_lit", 1, (255, 255, 255), 0.5, 0),
    # special in the game
    "WindowGlass": (None, 0, (96, 112, 112), 0.03, 0),
    "WindowLit": (None, 0, (74, 64, 50), 0.9, 0),
    "LampWarm": (None, 0, (232, 226, 208), 0.3, 0),  # lamps, and cut letters lit from inside
    # plain paint, metal and dark
    "Trim": (None, 0, (228, 226, 218), 0.5, 0),
    "Door": (None, 0, (46, 66, 52), 0.45, 0),
    "Dark": (None, 0, (30, 30, 31), 0.9, 0),
    "Stone": (None, 0, (172, 166, 154), 0.85, 0),
    "Zinc": (None, 0, (150, 152, 152), 0.45, 0.3),
    "Ironwork": (None, 0, (38, 38, 40), 0.55, 0.3),
    "Tar": (None, 0, (74, 72, 70), 0.95, 0),
    "Room": (None, 0, (168, 156, 134), 0.95, 0),
    "Accent": (None, 0, (150, 34, 30), 0.4, 0),
    "Letters": (None, 0, (236, 230, 208), 0.45, 0),
    "Fascia": (None, 0, (40, 60, 48), 0.5, 0),
    "Paper": (None, 0, (150, 122, 84), 0.95, 0),
    "PoleBlue": (None, 0, (30, 62, 128), 0.4, 0),
    "SafetyYellow": (None, 0, (206, 164, 44), 0.6, 0),
    "Lino": (None, 0, (150, 144, 130), 0.4, 0),
    "White": (None, 0, (224, 223, 216), 0.4, 0),
    "Enamel": (None, 0, (150, 34, 30), 0.4, 0),
    "Bark": (None, 0, (104, 86, 68), 0.95, 0),
    "ShutterGreen": (None, 0, (56, 78, 62), 0.7, 0),
    "ShutterRed": (None, 0, (112, 40, 36), 0.7, 0),
    "Rust": (None, 0, (94, 62, 46), 0.9, 0),
    "Skirt": (None, 0, (188, 182, 166), 0.7, 0),
    "Pumpkin": (None, 0, (196, 104, 36), 0.6, 0),
    "CarBlue": (None, 0, (94, 108, 120), 0.6, 0),
    "CarRed": (None, 0, (108, 58, 48), 0.6, 0),
    "CarGreen": (None, 0, (100, 108, 90), 0.6, 0),
    "CarTan": (None, 0, (158, 142, 112), 0.6, 0),
    "CarRust": (None, 0, (116, 76, 54), 0.8, 0),
    "Timber": (None, 0, (124, 104, 82), 0.9, 0),
}

# Cells of the picture `bits`: left, top, width, height in pixels; the metres that covers; and whether to stretch it to fit.
CELLS = {
    "curtain": (0, 0, 128, 128, 0.6, 9.0, 0),
    "stock": (128, 0, 384, 256, 1.5, 1.0, 0),
    "logs": (0, 128, 128, 128, 0.6, 0.6, 0),
    "hay": (0, 256, 128, 128, 0.8, 0.8, 0),
    "louvre_green": (128, 256, 64, 128, 0.4, 0.8, 1),
    "louvre_black": (192, 256, 64, 128, 0.4, 0.8, 1),
    "louvre_red": (256, 256, 64, 128, 0.4, 0.8, 1),
    "louvre_white": (320, 256, 64, 128, 0.4, 0.8, 1),
    "stained": (384, 256, 64, 128, 0.5, 1.0, 1),
    "grille": (448, 256, 64, 128, 0.5, 1.0, 1),
    "blind": (0, 384, 128, 128, 0.64, 0.64, 0),
    "bottles": (128, 384, 256, 128, 0.6667, 0.3333, 0),
    "lattice": (384, 384, 128, 128, 0.6364, 0.6364, 0),
}
# Old names, and names that only say what a thing is
SAME = {
    "Galvanised": "Zinc", "Aluminium": "Zinc", "Void": "Dark", "WindowDark": "Dark", "Rubber": "Ironwork", "Concrete": "Stonework", "LettersLit": "LampWarm", "Farmyard": "Yard",
    "Curtain": "Bits:curtain", "CurtainLit": "CurtainLit:curtain", "Stock": "Bits:stock", "Bottles": "Bits:bottles", "Logs": "Bits:logs", "Hay": "Bits:hay", "Shutter": "Bits:louvre_green", "Lattice": "Bits:lattice", "Blind": "Bits:blind", "Grille": "Bits:grille",
}
# What takes corner shading in full. Trim, bars and rails touch something at every corner and would go dark all over.
BROAD = {n for n, spec in LIB.items() if spec[0] and n not in ("Bits", "CurtainLit") and not n.startswith("Sign")} | {"Tar"}
GRIMY = {"Wall", "Shingles", "Stave", "Barnboard", "Planks", "Brick", "BrickDark", "BrickPaint", "Block", "Fieldstone"}  # rain splash and dirt low down
SPLASH = 0.55  # metres


def material(name, spec):
    skin, tile, colour, rough, metal = spec
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = bool(skin) or name.startswith(("Window", "Lamp"))  # as in the game: only the merged plain mesh shows both sides
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    col = tuple((c / 255) ** 2.2 for c in colour) + (1,)
    p.inputs["Base Color"].default_value = col
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    m["colour"] = colour
    if name == "WindowGlass":
        p.inputs["Alpha"].default_value = 0.30
        m.surface_render_method = "BLENDED"
    if skin:
        m["skin"], m["tile"] = skin, tile
        uv = nt.nodes.new("ShaderNodeUVMap")
        uv.uv_map = "Card"

        def image(kind, colour_space):
            path = os.path.join(SKINS, f"{skin}_{kind}.png")
            if not os.path.exists(path):
                return None
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(path, check_existing=True)
            t.image.colorspace_settings.name = colour_space
            nt.links.new(uv.outputs[0], t.inputs[0])
            return t

        c = image("c", "sRGB")
        if c:
            mul = nt.nodes.new("ShaderNodeMix")
            mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
            mul.inputs[0].default_value = 1
            nt.links.new(c.outputs[0], mul.inputs[6])
            mul.inputs[7].default_value = col
            nt.links.new(mul.outputs[2], p.inputs["Base Color"])
            nt.links.new(image("r", "Non-Color").outputs[0], p.inputs["Roughness"])
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nt.links.new(image("n", "Non-Color").outputs[0], nm.inputs["Color"])
            nt.links.new(nm.outputs[0], p.inputs["Normal"])
    return m


def inside(poly, x, z):
    hit = False
    for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]):
        if (z0 > z) != (z1 > z) and x < (x1 - x0) * (z - z0) / (z1 - z0) + x0:
            hit = not hit
    return hit


def rect(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def grow(poly, d):
    """Push every corner of a convex outline out by about d."""
    n, out = len(poly), []
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))
    s = d if area > 0 else -d
    for i in range(n):
        a, b, c = V(poly[i - 1]), V(poly[i]), V(poly[(i + 1) % n])
        e, f = (b - a).normalized(), (c - b).normalized()
        n1, n2 = V((e.y, -e.x)), V((f.y, -f.x))
        k = n1 + n2
        out.append(tuple(b + k * (s / max(0.35, 1 + n1.dot(n2)))))
    return out


class Builder:
    def __init__(self, kind, seed=1):
        self.kind, self.m, self.parts, self.now = kind, Matrix(), {}, "Body"
        self.solids, self.lights, self.colours = [], [], {}
        self.rng, self.pick = random.Random(seed), random.Random(seed + 5)
        self.warp = None
        self.ground = 0.0  # where dirt starts
        self.spin = False  # True lays a texture on its side
        self.always = set()  # plain materials deep inside something open, which _seen cannot judge from its few rays
        self.same = {}  # this building's own additions to SAME
        self.fine = False  # True while drawing thin pieces out of a broad material, "flat" for joinery that wants hardly any shading

    # ------------------------------------------------ frames and parts
    def at(self, x=0, y=0, z=0, turn=0, tilt=0, m=None):
        m = m or Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "X")
        return _Frame(self, m)

    def part(self, name):
        self.now = name
        return self

    def colour(self, name, rgb):
        """Give this building its own colour for a material."""
        self.colours[name] = rgb

    # ------------------------------------------------ faces
    def face(self, mat, pts, out=None, smooth=False, uv=None):
        """One polygon, corners in order as seen from outside; out turns it round if it faces the wrong way."""
        mat = self.same.get(mat, mat)
        mat = SAME.get(mat, mat)
        mat, _, cell = mat.partition(":")
        pts = [V(p) for p in pts]
        keep = [i for i, p in enumerate(pts) if (p - pts[i - 1]).length > 1e-5]
        pts, uv = [pts[i] for i in keep], uv and [uv[i] for i in keep]
        if len(pts) < 3:
            return
        n = V((0, 0, 0))
        for a, c in zip(pts, pts[1:] + pts[:1]):
            n += a.cross(c)
        if out is not None and n.dot(V(out)) < 0:
            pts.reverse()
            n = -n
            if uv:
                uv.reverse()
        if cell and not uv:
            for quad, card in self._cells(cell, pts, n.normalized()):
                self._keep(mat, quad, smooth, card)
        else:
            self._keep(mat, pts, smooth, uv)

    def _keep(self, mat, pts, smooth, uv):
        self.parts.setdefault(self.now, []).append(([self.m @ p for p in pts], mat, smooth, self.fine, uv, self.spin))

    def _cells(self, cell, pts, n):
        """Cut a face into pieces no bigger than one cell of `bits` and give each its place on the picture."""
        x, y, w, h, mw, mh, stretch = CELLS[cell]
        t, up = _axes(n)
        at = [(p.dot(t), p.dot(up)) for p in pts]
        u0, u1, v0, v1 = min(a for a, _ in at), max(a for a, _ in at), min(c for _, c in at), max(c for _, c in at)
        W, H = u1 - u0, v1 - v0
        square = len(pts) == 4 and all(min(a - u0, u1 - a) < 1e-4 and min(c - v0, v1 - c) < 1e-4 for a, c in at)
        nu, nv = (1, 1) if stretch or not square else (max(1, math.ceil(W / mw - 0.05)), max(1, math.ceil(H / mh - 0.05)))
        if nu * nv > 1:
            o = pts[0] + t * (u0 - at[0][0]) + up * (v0 - at[0][1])
            for i in range(nu):
                for j in range(nv):
                    a, c, d, e = i * W / nu, (i + 1) * W / nu, j * H / nv, (j + 1) * H / nv
                    if H > mh:  # rows stay level with the foot
                        d, e = j * mh, min(H, (j + 1) * mh)
                    yield from self._cells(cell, [o + t * a + up * d, o + t * c + up * d, o + t * c + up * e, o + t * a + up * e], n)
            return
        ku, kv = (1 / W, 1 / H) if stretch else (1 / max(W, mw), 1 / max(H, mh))
        slip = 0 if stretch or W > mw * 0.98 else self.pick.randrange(17) / 16 * (1 - W * ku)
        if not stretch and self.pick.random() < 0.5:  # turned over, so rows of goods do not repeat
            at = [(u0 + u1 - a, c) for a, c in at]
        card = [((x + 0.7 + (slip + (a - u0) * ku) * (w - 1.4)) / 512, 1 - (y + h - 0.7 - (c - v0) * kv * (h - 1.4)) / 512) for a, c in at]
        yield pts, card

    def box(self, mat, x0, x1, y0, y1, z0, z1, skip=""):
        """Block with some sides left out, e.g. skip="+y-z" for the back and the underside."""
        a, b, c, d, e, f = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)
        q = {
            "-y": [(a, c, e), (b, c, e), (b, c, f), (a, c, f)],
            "+y": [(b, d, e), (a, d, e), (a, d, f), (b, d, f)],
            "+x": [(b, c, e), (b, d, e), (b, d, f), (b, c, f)],
            "-x": [(a, d, e), (a, c, e), (a, c, f), (a, d, f)],
            "+z": [(a, c, f), (b, c, f), (b, d, f), (a, d, f)],
            "-z": [(a, d, e), (b, d, e), (b, c, e), (a, c, e)],
        }
        for k, p in q.items():
            if k not in [skip[i : i + 2] for i in range(0, len(skip), 2)]:
                self.face(mat, p)

    def extrude(self, mat, profile, x0, x1, caps="-x+x", closed=True, smooth=False):
        """Run a (y, z) outline along x. Outline goes anticlockwise as seen from the right (+x)."""
        n = len(profile)
        for i in range(n if closed else n - 1):
            (y0, z0), (y1, z1) = profile[i], profile[(i + 1) % n]
            self.face(mat, [(x1, y0, z0), (x0, y0, z0), (x0, y1, z1), (x1, y1, z1)], smooth=smooth)
        if "+x" in caps:
            self.face(mat, [(x1, y, z) for y, z in profile])
        if "-x" in caps:
            self.face(mat, [(x0, y, z) for y, z in reversed(profile)])

    def sheet(self, mat, outline, holes=(), y=0.0, margin=0.0, bands=(), out=-1, edge=0.30):
        """Flat wall in the x-z plane with openings. margin adds a strip along the outline, so that the shade under the eaves and in
        corners stays there, and a line above the splash of dirt. bands = [(material, up to this height), ...] from the ground up."""
        pts, edges = [], []

        def loop(p):
            b = len(pts)
            pts.extend(V(q) for q in p)
            edges.extend((b + i, b + (i + 1) % len(p)) for i in range(len(p)))

        loop(outline)
        holes = [list(h) for h in holes]
        for h in holes:
            loop(h)
        low, high = min(p[1] for p in outline), max(p[1] for p in outline)
        if margin and high - low > 1.2:
            loop(grow(outline, -edge))
            if mat in GRIMY and low < self.ground < high:
                bands = [*bands, *((mat, self.ground + k) for k in (0, SPLASH))]
        xs = [p[0] for p in outline]
        for _, top in bands:
            b = len(pts)
            pts.extend((V((min(xs), top)), V((max(xs), top))))
            edges.append((b, b + 1))
        v, _, f, *_ = delaunay_2d_cdt(pts, edges, [], 0, 1e-4, False)
        for t in f:
            c = sum((v[i] for i in t), V((0, 0))) / len(t)
            if not inside(outline, *c) or any(inside(h, *c) for h in holes):
                continue
            m = next((name for name, top in bands if c.y < top), mat)
            self.face(m, [(v[i].x, y, v[i].y) for i in t], out=(0, out, 0))

    def panels(self, mat, x0, x1, z0, z1, y, holes, sunk=0.018, slope=0.018, field=None):
        """Joinery face with sunk panels; holes are (x0, x1, z0, z1). field is another material for the panels."""
        self.sheet(mat, rect(x0, x1, z0, z1), [rect(*h) for h in holes], y)
        for a, b, c, d in holes:
            o, i = rect(a, b, c, d), rect(a + slope, b - slope, c + slope, d - slope)
            for k in range(4):
                j = (k + 1) % 4
                self.face(mat, [(*_xz(o[k], y),), (*_xz(o[j], y),), (*_xz(i[j], y + sunk),), (*_xz(i[k], y + sunk),)], out=(0, -1, 0))
            if field != "":
                self.face(field or mat, [(p[0], y + sunk, p[1]) for p in i], out=(0, -1, 0))

    def tube(self, mat, pts, r, sides=6, caps=True, smooth=True):
        """Bar or pipe through points, mitred at the corners."""
        pts = [V(p) for p in pts]
        rings, side = [], None
        for i, p in enumerate(pts):
            d1 = (p - pts[i - 1]).normalized() if i else None
            d2 = (pts[i + 1] - p).normalized() if i < len(pts) - 1 else None
            d = ((d1 or d2) + (d2 or d1)).normalized()
            side = (side - d * side.dot(d)).normalized() if side else (V((0, 0, 1)) if abs(d.z) < 0.9 else V((0, 1, 0))).cross(d).normalized()
            up = d.cross(side)
            rr = r[i] if isinstance(r, (list, tuple)) else r
            rings.append([p + side * math.cos(a) * rr + up * math.sin(a) * rr for a in ((s + 0.5) * 2 * math.pi / sides for s in range(sides))])
        for a, c in zip(rings, rings[1:]):
            for s in range(sides):
                t = (s + 1) % sides
                self.face(mat, [a[s], a[t], c[t], c[s]], smooth=smooth)
        if caps:
            self.face(mat, rings[0][::-1])
            self.face(mat, rings[-1])

    def lathe(self, mat, profile, x=0, y=0, sides=10, smooth=True, turn=0.5, caps=True):
        """Turned shape: profile is (radius, z) going up."""
        rings = [[(x + r * math.cos(a), y + r * math.sin(a), z) for a in ((s + turn) * 2 * math.pi / sides for s in range(sides))] for r, z in profile]
        for a, c in zip(rings, rings[1:]):
            for s in range(sides):
                t = (s + 1) % sides
                self.face(mat, [a[s], a[t], c[t], c[s]], smooth=smooth)
        if caps and profile[0][0] > 1e-4:
            self.face(mat, rings[0][::-1])
        if caps and profile[-1][0] > 1e-4:
            self.face(mat, rings[-1])

    def text(self, mat, body, x, z, size, y=-0.004, font=None, thick=0.0, squeeze=1.0, res=1):
        """Letters lying on the wall, cap height = size, centred on x and z. thick raises them as cut letters."""
        c = bpy.data.curves.new("t", "FONT")
        c.body, c.align_x, c.align_y, c.resolution_u = body, "CENTER", "CENTER", res
        c.size = size / 0.70
        path = f"/System/Library/Fonts/Supplemental/{font}"
        if font and os.path.exists(path):
            c.font = bpy.data.fonts.load(path, check_existing=True)
        ob = bpy.data.objects.new("t", c)
        bpy.context.collection.objects.link(ob)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        co = [v.co.copy() for v in me.vertices]
        if co:
            zs = [p.y for p in co]
            mid, k = (max(zs) + min(zs)) / 2, squeeze
            pt = lambda i, yy: (x + co[i].x * k, yy, z + co[i].y - mid)
            for p in me.polygons:
                self.face(mat, [pt(i, y - thick) for i in p.vertices], out=(0, -1, 0))
            if thick:
                count = {}
                for p in me.polygons:
                    vs = list(p.vertices)
                    if p.normal.z < 0:
                        vs.reverse()
                    for a, d in zip(vs, vs[1:] + vs[:1]):
                        count[(a, d)] = 1
                for a, d in count:
                    if (d, a) not in count:
                        self.face(mat, [pt(d, y - thick), pt(a, y - thick), pt(a, y), pt(d, y)])
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(me)
        bpy.data.curves.remove(c)

    # ------------------------------------------------ things that are not drawn
    def solid(self, x0, x1, y0, y1, z0, z1):
        self.solids.append((self.m.copy(), (x0, x1, y0, y1, z0, z1)))

    def light(self, x, y, z, reach=6.0, colour=(255, 214, 160)):
        """A hint for the game: a lamp here lights its surroundings at night."""
        self.lights.append((self.m @ V((x, y, z)), reach, colour))

    # ------------------------------------------------ into Blender
    def _trees(self, faces):
        """What stops light and sight: everything but glass; and only the big things, which are what shades a wall."""
        v, every, big = [], [], []
        for pts, mat, *_ in faces:
            if mat == "WindowGlass":
                continue
            k = len(v)
            v += pts
            f = tuple(range(k, k + len(pts)))
            every.append(f)
            n = V((0, 0, 0))
            for a, c in zip(pts, pts[1:] + pts[:1]):
                n += (a - pts[0]).cross(c - pts[0])
            across = max((a - c).length for a in pts for c in pts)
            if n.length / 2 > 0.25 and n.length / 2 / across > 0.12:
                big.append(f)
        return BVHTree.FromPolygons(v, every), BVHTree.FromPolygons(v, big or every[:1])

    def _seen(self, faces, tree):
        """Drop every face nobody outside can see: backs against walls, undersides near the ground, insides of closed boxes."""
        kept = []
        for f in faces:
            pts, mat = f[0], f[1]
            n = normal_calc(pts)
            if mat in self.always or mat in BROAD and (n.z > -0.9 or max(p.z for p in pts) > 1.2):
                kept.append(f)  # walls and roofs are drawn only where they show, and a mistake here would leave a hole
                continue
            c = sum(pts, V((0, 0, 0))) / len(pts)
            spots = [c] + [p.lerp(c, 0.12) for p in pts] + ([(p + q) / 2 * 0.9 + c * 0.1 for p, q in zip(pts, pts[1:] + pts[:1])] if len(pts) < 6 else [])
            for a, d in zip(pts[1:], pts[2:]):  # a wide face may show only between other things
                k = min(24, math.ceil(max((a - pts[0]).length, (d - pts[0]).length, (a - d).length) / 0.25))
                spots += [pts[0] + (a - pts[0]) * ((i + 0.4) / k) + (d - pts[0]) * ((j + 0.4) / k) for i in range(k) for j in range(k - i - 1)] if k > 2 else []
            sides = (1, -1) if not LIB.get(mat, (1,))[0] and not mat.startswith(("Window", "Lamp")) else (1,)
            if any(self._open(p, n * s, tree) for p in spots for s in sides):
                kept.append(f)
        return kept

    @staticmethod
    def _open(p, n, tree):
        t = n.orthogonal().normalized()
        b = n.cross(t)
        o = p + n * 0.002
        for x, y, z in SIGHT:
            d = t * x + b * y + n * z
            if p.z + d.z * (0.6 if d.z < 0 else 30) < 0.8:  # only from below the eye of someone standing there
                continue
            if tree.ray_cast(o, d, 60)[0] is None:
                return True
        return False

    def _shade(self, p, n, mat, fine, trees):
        """1 in the open, darker in corners and under things, as the exporter would work it out, but kinder to thin parts."""
        broad = mat in BROAD and not fine
        tree, reach = (trees[1], 0.55) if broad else (trees[0], 0.30)
        t = n.orthogonal().normalized()
        off = 0.10 if broad and abs(n.z) < 0.5 else 0.0015  # clear of sills and lintels, or each one smears a dark patch over the wall
        b, o, lost = n.cross(t), p + n * off, 0.0
        for x, y, z in RAYS:
            hit = tree.ray_cast(o, t * x + b * y + n * z, reach)
            if hit[0] is not None:
                lost += 1 - (hit[3] / reach) ** 0.7
        k = max(0.30 if broad else 0.16, 1 - 1.05 * lost / len(RAYS))
        k = 1 - (1 - k) * (1.0 if broad else 0.08 if fine == "flat" else 0.35)
        if mat in GRIMY:
            k *= 0.60 + 0.40 * min(1.0, max(0.0, (p.z - self.ground) / SPLASH))
        return k

    def build(self):
        faces, twins = [], {}
        for some in self.parts.values():
            for pts, mat, smooth, fine, uv, spin in some:
                pts = [self.warp(p) for p in pts] if self.warp else pts
                if not LIB[mat][0]:  # the plain mesh shows both sides, so one of a back-to-back pair will do
                    k = (mat, *sorted((round(p.x, 3), round(p.y, 3), round(p.z, 3)) for p in pts))
                    if k in twins:
                        continue
                    twins[k] = 1
                faces.append((pts, mat, smooth, fine, uv, spin))
        self.drawn = len(faces)
        faces = self._seen(faces, self._trees(faces)[0])
        self.hidden = self.drawn - len(faces)
        trees = self._trees(faces)
        mats = {}
        for name in sorted({f[1] for f in faces}):
            spec = list(LIB[name])
            if name in self.colours:
                spec[2] = self.colours[name]
            mats[name] = material(name, tuple(spec))
        lamps = [f for f in faces if f[1] == "LampWarm"]  # the exporter takes a Lamp material for a lamp only on a part named so
        for part, some in (("Body", [f for f in faces if f[1] != "LampWarm"]), ("Lamps", lamps)):
            if not some:
                continue
            v, idx, fs, slots, smooths, cards, tone = [], {}, [], [], [], [], []
            names = sorted({f[1] for f in some})
            for pts, mat, smooth, fine, uv, spin in some:
                n = normal_calc(pts)
                key = "s" if smooth else (round(n.x, 2), round(n.y, 2), round(n.z, 2))
                size = LIB[mat][1] or 1
                if uv is None:
                    t, up = _axes(n)
                    uv = [(p.dot(t) / size, p.dot(up) / size) for p in pts]
                    if spin:
                        uv = [(c, a) for a, c in uv]
                q, card = [], []
                for p, c in zip(pts, uv):
                    k = (round(p.x, 4), round(p.y, 4), round(p.z, 4), key, mat, fine)
                    if k not in idx:
                        idx[k] = len(v)
                        v.append(p)
                        tone.append((n, mat, fine))
                    if idx[k] not in q:
                        q.append(idx[k])
                        card.append(c)
                if len(q) > 2:
                    fs.append(q)
                    slots.append(names.index(mat))
                    smooths.append(smooth)
                    cards += card
            me = bpy.data.meshes.new(part)
            me.from_pydata(v, [], fs)
            for n in names:
                me.materials.append(mats[n])
            me.polygons.foreach_set("material_index", slots)
            me.set_sharp_from_angle(angle=math.radians(50))
            me.polygons.foreach_set("use_smooth", smooths)  # after the line above, which marks every face smooth
            me.update()
            me.uv_layers.new(name="Card").data.foreach_set("uv", [c for pair in cards for c in pair])  # the exporter takes these as they are
            shade = me.color_attributes.new("Shade", "FLOAT_COLOR", "POINT")
            for i, (n, mat, fine) in enumerate(tone):
                k = self._shade(v[i], n, mat, fine, trees)
                shade.data[i].color = (k, k, k, 1)
            bpy.context.collection.objects.link(bpy.data.objects.new(part, me))
        for i, (m, (x0, x1, y0, y1, z0, z1)) in enumerate(self.solids):
            me = bpy.data.meshes.new(f"Solid{i}")
            c = [m @ V((x, y, z)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
            me.from_pydata(c, [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)])
            ob = bpy.data.objects.new(f"Solid{i}", me)
            ob["solid"] = True
            ob.hide_render = True
            ob.display_type = "WIRE"
            bpy.context.collection.objects.link(ob)
        for i, (p, reach, colour) in enumerate(self.lights):
            ob = bpy.data.objects.new(f"Light{i}", None)
            ob.location, ob["reach"], ob["colour"] = p, reach, colour
            bpy.context.collection.objects.link(ob)


def _xz(p, y):
    return (p[0], y, p[1])


def normal_calc(pts):
    n = V((0, 0, 0))
    for a, c in zip(pts, pts[1:] + pts[:1]):
        n += (a - pts[0]).cross(c - pts[0])
    return n.normalized() if n.length > 1e-12 else V((0, 0, 1))


def _axes(n):
    """Level and upward directions in a face: courses follow the wall or roof whichever way it is turned."""
    t = V((-n.y, n.x, 0))
    if t.length < 0.05:
        return V((1, 0, 0)), V((0, 1, 0))
    t.normalize()
    return t, n.cross(t)


def _dome(n, power):
    out = []
    for i in range(n):
        z = ((i + 0.5) / n) ** power
        a, r = i * 2.399963, math.sqrt(1 - z * z)
        out.append((r * math.cos(a), r * math.sin(a), z))
    return out


RAYS, SIGHT = _dome(28, 0.5), _dome(72, 0.8)


class _Frame:
    def __init__(self, b, m):
        self.b, self.new = b, m

    def __enter__(self):
        self.old, self.b.m = self.b.m, self.b.m @ self.new
        return self.b

    def __exit__(self, *_):
        self.b.m = self.old
