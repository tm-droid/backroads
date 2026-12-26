#!/usr/bin/env python3
"""The 14 pictures all buildings share, made from photographed CC0 surfaces (ambientcg.com, 1K JPG sets).
  uv run --with numpy --with pillow models/building_skins.py <folder of sets> <out> [skin ...]
<skin>_c, _n, _r as .png for Blender in <out>, and .rgba for the game in <out>_final (colour 512, normal 256, roughness 128).
Ten of them tile and are near white where paint goes, so one colour tints them truly. `bits` holds curtains, shelf goods, firewood,
hay, shutters and other small things side by side (cells listed in buildings_kit.CELLS); signs_a, signs_b and signs_lit hold
every sign (see buildings_signs)."""
import ast
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import buildings_signs

src, out = map(pathlib.Path, sys.argv[1:3])
only = sys.argv[3:]
out.mkdir(parents=True, exist_ok=True)
final = out.with_name(out.name + "_final")
final.mkdir(exist_ok=True)
SIZES = {"c": 512, "n": 256, "r": 128}
N = 512
yy, xx = np.mgrid[0:N, 0:N].astype(float)


# ---------------------------------------------------------------- tools
def photo(base, kind="Color", px=N):
    im = Image.open(src / base / f"{base}_1K-JPG_{kind}.jpg").convert("RGB")
    w, h = im.size
    if w == 2 * h:  # a 2:1 set: two copies, one above the other, make it square
        sq = Image.new("RGB", (w, w))
        sq.paste(im, (0, 0))
        sq.paste(im, (0, h))
        im = sq
    return np.asarray(im.resize((px, px), Image.LANCZOS), float)


def grey(a):
    return a.mean(2) if a.ndim == 3 else a


def soft(a, r):
    """Blur that wraps round the edges."""
    f = np.fft.fft2(a, axes=(0, 1))
    k = np.exp(-2 * (np.pi * r) ** 2 * (np.fft.fftfreq(a.shape[0])[:, None] ** 2 + np.fft.fftfreq(a.shape[1])[None] ** 2))
    return np.real(np.fft.ifft2(f * (k[..., None] if a.ndim == 3 else k), axes=(0, 1)))


def flat(a, r=N / 7, keep=0.2):
    """Take out broad light and dark patches, which would show up as a repeating pattern."""
    return a - (1 - keep) * (soft(a, r) - a.mean((0, 1)))


def unit(a):
    a = a - a.min()
    return a / max(a.max(), 1e-9)


def noise(seed, sx, sy=None):
    """Smooth wrapping noise, 0 to 1, with blobs sx wide and sy tall."""
    sy = sy or sx
    a = np.random.default_rng(seed).normal(size=(N, N))
    k = np.exp(-2 * np.pi**2 * ((sy * np.fft.fftfreq(N)[:, None]) ** 2 + (sx * np.fft.fftfreq(N)[None]) ** 2))
    a = np.real(np.fft.ifft2(np.fft.fft2(a) * k))
    a = (a - a.mean()) / a.std()
    return np.clip(0.5 + a / 5, 0, 1)


def rgb(*c):
    return np.array(c, float)


def mix(a, b, t):
    t = np.asarray(t)[..., None]
    a = a if np.ndim(a) == 3 else np.broadcast_to(a, (*t.shape[:2], 3))
    return a * (1 - t) + b * t


def bumps(h, strength):
    """OpenGL normal map from a height map in pixels."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength / 2
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength / 2
    n = np.dstack((-dx, dy, np.ones_like(h)))
    return (n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5) * 255


def save(name, c, n=None, r=0.8):
    n = np.broadcast_to(rgb(128, 128, 255), c.shape) if n is None else n
    r = np.full(c.shape[:2], r) if np.isscalar(r) else r
    r = np.repeat(np.clip(r, 0, 1)[..., None] * 255, 3, 2)
    for k, a in (("c", c), ("n", n), ("r", r)):
        im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")).convert("RGBA")
        im.save(out / f"{name}_{k}.png")
        small = im.resize((SIZES[k], SIZES[k]), Image.LANCZOS) if im.width != SIZES[k] else im
        (final / f"{name}_{k}.rgba").write_bytes(small.tobytes())
    print(name, c.shape[0], [round(v) for v in c.mean((0, 1))], flush=True)


def tone(a, mean, contrast=1.0, colour=0.0):
    """Recentre a photo on a mean colour, keeping some of its own colour."""
    g = np.repeat(grey(a)[..., None], 3, 2)
    d = (a - g) * colour + (g - g.mean())
    d -= d.mean((0, 1))
    return rgb(*mean) + d * contrast


# ---------------------------------------------------------------- wood
def clapboard():
    """16 boards of 11 cm: tile 1.76 m."""
    rng = np.random.default_rng(4)
    paint, bare = grey(flat(photo("PaintedWood009C"))), photo("PaintedWood007B")
    paint = paint - paint.mean()
    peel = unit(grey(bare))
    c, h, dark = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
    chips = np.zeros((N, N))
    for b in range(16):
        rows = slice(b * 32, b * 32 + 32)
        src_y, src_x = rng.integers(0, N, 2)
        band = np.roll(np.roll(paint, src_y, 0), src_x, 1)[:32]
        t = np.linspace(0, 1, 32)[:, None]  # 0 at the top of the board, 1 at its lower edge
        c[rows] = 226 + rng.normal(0, 2.2) + band * 0.30 + 3 * t
        h[rows] = t * 5 + band * 0.012
        # the lap above throws a shadow on the top of each board, and the lower edge catches light
        dark[rows] = np.exp(-(np.arange(32)[:, None] / 2.1) ** 2) * 0.62
        c[rows][30:] += 7
        chips[rows] = np.clip((np.roll(np.roll(peel, src_x, 0), src_y, 1)[:32] - 0.80) * 6, 0, 1) * (t**2) * (rng.random() < 0.6)
        for _ in range(int(rng.random() < 0.45)):  # butt joints
            x = rng.integers(0, N)
            dark[b * 32 + 2 : b * 32 + 32, x] = np.maximum(dark[b * 32 + 2 : b * 32 + 32, x], 0.45)
            h[b * 32 + 2 : b * 32 + 32, x] -= 1.5
        for x in range(int(rng.integers(0, 60)), N, 116):  # nail heads, one bay apart
            dark[b * 32 + 24 : b * 32 + 26, x : x + 2] = 0.22
    streak = noise(9, 5, 60)
    c = c * (1 - dark) - 5 * unit(streak)
    c = np.repeat(c[..., None], 3, 2) * (rgb(1.0, 0.995, 0.975))
    c = mix(c, rgb(158, 148, 134), chips * 0.55)
    n = bumps(h, 0.55)
    save("clapboard", c, n, 0.62 + 0.2 * chips)


def barnboard():
    """Nine upright boards, tile 2.0 m. Old red paint worn back to grey wood."""
    rng = np.random.default_rng(11)
    grain = np.swapaxes(photo("Planks023A"), 0, 1)
    grain = grey(flat(grain))
    grain -= grain.mean()
    peel = np.swapaxes(unit(grey(photo("PaintedWood007B"))), 0, 1)
    edges = np.concatenate(([0], np.cumsum(rng.uniform(0.75, 1.25, 9))))
    edges = np.round(edges / edges[-1] * N).astype(int)
    for name, low in (("barnboard", 0),):
        rng = np.random.default_rng(11)
        c, h = np.zeros((N, N, 3)), np.zeros((N, N))
        up = 1 - yy / N
        for a, b in zip(edges, edges[1:]):
            w, s = b - a, rng.integers(0, N, 2)
            g = np.roll(np.roll(grain, s[0], 0), s[1], 1)[:, :w]
            p = np.roll(np.roll(peel, s[1], 0), s[0], 1)[:, :w]
            worn = np.clip((p - rng.uniform(0.32, 0.74) + low * 0.75 * np.exp(-(up[:, a:b] / 0.22) ** 1.3)) * 2.2 + 0.16 + g * 0.006, 0, 1)
            red = rgb(126, 50, 41) * rng.uniform(0.86, 1.12) + (g * 0.75)[..., None] * rgb(1, 0.62, 0.55)
            wood = rgb(132, 121, 110) * rng.uniform(0.85, 1.08) + (g * 1.5)[..., None]
            c[:, a:b] = mix(red * rgb(0.94, 1.02, 1.04) + 4, wood, worn * 0.92)
            h[:, a:b] = g * 0.02 - worn * 0.4 + rng.uniform(-1, 1)
            gap = int(rng.integers(2, 5))
            c[:, b - gap : b] *= 0.13
            c[:, a : a + 1] *= 0.8
            h[:, b - gap : b] -= 5
        for y in (int(N * 0.12), int(N * 0.62)):  # nail rows and their rust runs
            for a, b in zip(edges, edges[1:]):
                for x in (a + 6, b - 11):
                    c[y : y + 3, x : x + 3] = rgb(48, 34, 28)
                    run = np.linspace(0.45, 0, 34)[:, None, None]
                    c[y + 3 : y + 37, x : x + 3] = c[y + 3 : y + 37, x : x + 3] * (1 - run) + rgb(62, 36, 26) * run
        save(name, c * (1 - 0.10 * noise(8, 9, 90))[..., None], bumps(h, 0.6), 0.9)


def planks():
    """Weathered boards running up the picture, light, to be tinted grey, brown or painted. Tile 0.9 m."""
    a = np.swapaxes(flat(photo("Planks023A")), 0, 1)
    c = tone(a, (206, 200, 190), 1.25, 0.35)
    h = np.zeros((N, N))
    for i in range(8):
        x = i * 64
        c[:, x : x + 3] *= 0.25
        c[:, x + 3 : x + 64] *= 0.93 + 0.14 * ((i * 37) % 8) / 8
        h[:, x : x + 3] = -4
    save("planks", c, bumps(h + grey(a) * 0.02, 0.6), 0.8)


def louvre():
    """Shutter slats, 5 cm apart. Tile 0.8 m, near white."""
    t = (yy % 32) / 32
    c = np.repeat((150 + 74 * t - 100 * (t < 0.10))[..., None], 3, 2) + (noise(2, 40, 2)[..., None] - 0.5) * 10
    return c


# ---------------------------------------------------------------- masonry
def brick():
    """Old common brick: tile 2.7 m (40 courses)."""
    a = photo("Bricks074")
    g = a.mean(2, keepdims=True)
    cool = np.clip((a[..., 2:3] - a[..., 0:1]) / 40 + 0.35, 0, 1)  # the photo has blue mortar repairs: make them lime
    a = a * (1 - cool) + g * rgb(1.04, 0.98, 0.89) * cool
    c = flat(a, N / 5, 0.35)
    save("brick", tone(c, (134, 82, 67), 1.0, 0.85), photo("Bricks074", "NormalGL"), grey(photo("Bricks074", "Roughness")) / 255)


def fieldstone():
    """Rubble stone laid in lime mortar. Tile 2.2 m."""
    a = flat(photo("Bricks102"), N / 5, 0.3)
    save("fieldstone", tone(a, (134, 128, 116), 0.95, 0.42), photo("Bricks102", "NormalGL"), 0.92)


def block():
    """Painted concrete block, 40 by 20 cm. Tile 1.6 m, near white."""
    rough = grey(flat(photo("Concrete025"), keep=0))
    rough -= rough.mean()
    row = (yy // 64).astype(int)
    x = (xx + (row % 2) * 64) % 128
    d = np.minimum(np.minimum(x, 128 - x), np.minimum(yy % 64, 64 - yy % 64))
    joint = np.exp(-((d / 2.6) ** 2))
    each = np.random.default_rng(3).normal(0, 1.6, (8, 8))[row, ((xx + (row % 2) * 64) // 128).astype(int) % 4]
    c = 218 + each + rough * 0.10 - joint * 20 - 10 * unit(noise(17, 8, 70))
    n = bumps(rough * 0.012 - joint * 2, 0.7)
    c = np.repeat(c[..., None], 3, 2) * rgb(1, 0.99, 0.965)
    save("block", c, n, 0.75)


def concrete():
    """Old slab with stains. Tile 3 m."""
    a = flat(photo("Concrete036"), N / 4, 0.3)
    c = tone(a, (150, 146, 137), 0.62, 0.3)
    c *= (1 - 0.16 * np.clip(noise(31, 9) - 0.62, 0, 1) * 3 - 0.10 * noise(33, 50, 20))[..., None]
    save("concrete_old", c, photo("Concrete036", "NormalGL"), 0.85)


# ---------------------------------------------------------------- roofs
def shingle():
    """Three-tab asphalt shingles seen from above on a 9-in-12 roof: 6 tabs by 16 courses, tile 1.83 m. Mid grey."""
    rng = np.random.default_rng(7)
    grit = grey(flat(photo("Concrete025"), keep=0))
    grit = np.roll(grit, 77, 1) * 0.5 + np.asarray(Image.fromarray(grit.astype("uint8")).resize((N // 2, N // 2)).convert("L"), float).repeat(1, 0)[np.ix_(np.arange(N) % 256, np.arange(N) % 256)] * 0.5
    grit -= grit.mean()
    c, h = np.zeros((N, N)), np.zeros((N, N))
    w = N / 6
    for r in range(16):
        off = (r % 2) * w / 2 + rng.uniform(-3, 3)
        for t in range(6):
            x0 = t * w + off
            m = ((xx - x0) % N < w) & (yy // 32 == r)
            c[m] = 168 + rng.normal(0, 8)
        slot_ = np.minimum((xx - off) % w, w - (xx - off) % w)
        rr = yy // 32 == r
        t = (yy % 32) / 32
        c = np.where(rr, c + 10 * t, c)
        c = np.where(rr & (slot_ < 1.4) & (t > 0.06), c * 0.42, c)
        h = np.where(rr, t * 3, h)
        h = np.where(rr & (slot_ < 1.4), h - 2, h)
    c = np.where(yy % 32 < 2.2, c * 0.50, c) + grit * 0.55
    c *= 1 - 0.13 * unit(noise(14, 7, 80))
    save("shingle", np.repeat(c[..., None], 3, 2) * rgb(1, 0.985, 0.96), bumps(h, 0.5), 0.95)


def tin():
    """Painted or galvanised sheet with age on it (seams are modelled). Tile 2.4 m. tin_rust is an old barn roof."""
    a = flat(photo("Metal024"), N / 4, 0.3)
    save("tin", tone(a, (186, 186, 184), 0.55, 0.5), None, 0.45)
    b = photo("Metal041B")
    warm = np.clip((b[..., 0] - b[..., 2]) / 95, 0, 1)
    warm = np.clip(np.maximum(warm, np.roll(np.roll(warm, 210, 0), 130, 1) * 0.9) + 0.25 * noise(2, 30), 0, 1)
    g = grey(b) - grey(b).mean()
    c = mix(rgb(150, 146, 140) + (g * 0.12)[..., None], rgb(118, 64, 42) + (g * 0.35)[..., None] * rgb(1, 0.7, 0.55), warm)
    save("tin_rust", c * (1 - 0.18 * noise(4, 12)[..., None]), None, 0.7 + 0.2 * warm)


# ---------------------------------------------------------------- inside and small things
def cloth():
    """Net curtain in folds. Tile 0.6 m."""
    f = np.sin(xx / N * 2 * np.pi * 9 + 1.3 * np.sin(xx / N * 2 * np.pi * 2)) * 0.5 + 0.5
    c = 176 + 52 * f + 6 * (noise(3, 3, 60) - 0.5)
    return np.repeat(c[..., None], 3, 2) * rgb(1, 0.985, 0.94)


def logs():
    """The ends of a stack of split firewood. Tile 1.2 m."""
    rng = np.random.default_rng(5)
    im = Image.new("RGB", (N * 3, N * 3), (24, 18, 14))
    d = ImageDraw.Draw(im)
    spots = []
    for _ in range(9000):
        p, r = rng.uniform(0, N, 2), rng.uniform(17, 34)
        gap = [np.hypot(*(np.abs(((p - q) + N / 2) % N - N / 2))) - s for q, s in spots]
        if not gap or min(gap) > r * 0.52:
            spots.append((p, r))
    for p, r in spots:
        tint = rng.uniform(0.72, 1.12)
        a0 = rng.uniform(0, 360)
        wedge = rng.random() < 0.72
        cols = [(92, 66, 46), (176, 138, 96), (190, 154, 110), (168, 128, 86)]
        for i in range(3):
            for j in range(3):
                x, y = p[0] + i * N, p[1] + j * N
                n = 14
                span = rng.choice([150, 120, 200]) if wedge else 360
                rng2 = np.random.default_rng(int(p[0] * 97))
                pts = [(x + r * 1.18 * np.cos(np.radians(a0 + span * k / n)) - (0.35 * r * np.cos(np.radians(a0 + span / 2)) if wedge else 0),
                        y + r * 1.18 * np.sin(np.radians(a0 + span * k / n)) - (0.35 * r * np.sin(np.radians(a0 + span / 2)) if wedge else 0)) for k in range(n + 1)]
                if wedge:
                    pts.append((x - 0.62 * r * np.cos(np.radians(a0 + span / 2)), y - 0.62 * r * np.sin(np.radians(a0 + span / 2))))
                d.polygon(pts, fill=tuple(int(v * tint) for v in cols[1 + int(rng2.integers(0, 3))]), outline=cols[0], width=3)
                for k in range(3):
                    q = rng2.uniform(-0.4, 0.4, 2) * r
                    d.line([(x, y), (x + q[0] * 1.6, y + q[1] * 1.6)], fill=tuple(int(v * tint * 0.72) for v in cols[3]), width=2)
    a = np.asarray(im.crop((N, N, 2 * N, 2 * N)), float)
    g = grey(flat(photo("Planks023A")))
    return a * 0.92 + (g - g.mean())[..., None] * 0.6


def stock(rows=3, wide=1.5, only=None, seed=8):
    """Goods on shelves a third of a metre apart: cans, boxes, bottles and bags. wide = metres across."""
    rng = np.random.default_rng(seed)
    S = 2
    W, H = int(N * S * wide), N * S * rows // 3
    im = Image.new("RGB", (W, H), (58, 54, 48))
    d = ImageDraw.Draw(im)
    hues = [(156, 44, 38), (206, 178, 74), (46, 72, 112), (214, 208, 194), (58, 92, 64), (184, 112, 52), (112, 74, 50), (138, 160, 172), (222, 220, 212), (196, 188, 160)]
    if only == "bottle":  # behind a bar
        hues = [(150, 84, 34), (44, 66, 44), (168, 170, 160), (110, 52, 26), (196, 150, 70), (58, 40, 34), (206, 200, 184), (130, 34, 30), (222, 214, 190)]
    row = N * S / 3

    def tint(c, k):
        return tuple(int(min(255, v * k)) for v in c)

    for r in range(rows):
        base = (r + 1) * row - 10
        x = 4.0
        while x < W - 50:
            kind = only or rng.choice(["can", "box", "bottle", "bag"], p=[0.36, 0.30, 0.18, 0.16])
            w = {"can": 74, "box": rng.uniform(90, 190), "bottle": 50 if only else 72, "bag": 170}[kind]
            hh = row * {"can": 0.30, "box": rng.uniform(0.42, 0.74), "bottle": rng.uniform(0.62, 0.86) if only else rng.uniform(0.52, 0.74), "bag": 0.5}[kind]
            col, lab = hues[rng.integers(0, len(hues))], hues[rng.integers(0, len(hues))]
            high = 2 if kind == "can" and rng.random() < 0.75 else 1
            for _ in range(int(1 if only else rng.integers(2, 6) if w < 80 else rng.integers(1, 3))):
                if x + w > W - 4:
                    break
                if rng.random() < 0.10:  # sold
                    x += w
                    continue
                for tier in range(high):
                    b, k0 = base - tier * hh, rng.uniform(0.8, 1.0)
                    for i in range(int(w) - 2):  # round things shade across their width
                        t = i / (w - 2)
                        k = k0 * ((0.45 + 0.75 * np.sin(np.pi * t)) if kind in ("can", "bottle") else (0.96 - 0.1 * t if kind == "box" else 0.7 + 0.35 * np.sin(np.pi * t)))
                        px = x + i
                        if kind == "can":
                            d.line([px, b - hh + 3, px, b], fill=tint((190, 190, 188), k))
                            d.line([px, b - hh + 6, px, b - 4], fill=tint(lab, k))
                            d.line([px, b - hh * 0.66, px, b - hh * 0.30], fill=tint(col, k))
                        elif kind == "bottle":
                            neck = 0.36 < t < 0.64
                            d.line([px, b - (hh if neck else hh * 0.70), px, b], fill=tint(col, k))
                            d.line([px, b - hh * 0.52, px, b - hh * 0.2], fill=tint(lab, k))
                        elif kind == "box":
                            d.line([px, b - hh, px, b], fill=tint(col, k))
                            d.line([px, b - hh * 0.80, px, b - hh * 0.48], fill=tint(lab, k))
                            if 0.2 < t < 0.8:
                                d.line([px, b - hh * 0.68, px, b - hh * 0.60], fill=tint((236, 232, 218), k))
                                d.line([px, b - hh * 0.30, px, b - hh * 0.26], fill=tint((60, 54, 50), k))
                        else:
                            top = b - hh * (0.92 + 0.08 * np.sin(t * 19))
                            d.line([px, top, px, b], fill=tint(col, k))
                            d.line([px, b - hh * 0.62, px, b - hh * 0.34], fill=tint(lab, k))
                x += w
            x += rng.integers(2, 12 if only else 40)
        d.rectangle([0, base, W, base + 10], fill=(176, 172, 162))
        for t in range(0, W, 118):
            d.rectangle([t + 20, base + 1, t + 46, base + 9], fill=(226, 220, 190))
    a = np.asarray(im, float)
    t = (np.arange(H) % row) / row
    return a * (0.62 + 0.38 * np.clip(t * 1.9, 0, 1))[:, None, None]


def hay():
    """Baled hay: short cut stalks lying every way, mostly flat. Tile 0.8 m."""
    rng = np.random.default_rng(6)
    im = Image.new("RGB", (N * 3, N * 3), (104, 88, 54))
    d = ImageDraw.Draw(im)
    for _ in range(5200):
        x, y, a, r = rng.uniform(0, N), rng.uniform(0, N), rng.normal(0, 0.55), rng.uniform(10, 42)
        t = rng.uniform(0.62, 1.15)
        col = tuple(int(v * t) for v in ((178, 156, 104), (162, 144, 98), (146, 136, 92))[rng.integers(0, 3)])
        for i in range(3):
            for j in range(3):
                u, w = x + i * N, y + j * N
                d.line([u, w, u + r * np.cos(a), w + r * np.sin(a)], fill=col, width=int(rng.integers(1, 4)))
    a = np.asarray(im.crop((N, N, 2 * N, 2 * N)), float)
    return a


def lattice():
    """White diagonal lath over the dark under a porch. 0.64 m each way."""
    k = N / 3
    c = np.full((N, N, 3), 22.0)
    for d, lit in ((xx - yy, 0.90), (xx + yy, 1.0)):
        on = (d % k) < k * 0.29
        edge = ((d % k) < k * 0.03) | (np.abs((d % k) - k * 0.29) < k * 0.03)
        c = np.where(on[..., None], rgb(226, 224, 214) * lit, c)
        c = np.where((edge & on)[..., None], c * 0.72, c)
    return c


def blind():
    """Venetian blind, slats 4 cm. 0.64 m each way."""
    t = (yy % 32) / 32
    c = 150 + 76 * t - 90 * (t < 0.12) + 5 * (noise(4, 60, 2) - 0.5)
    c = np.where(np.minimum(np.abs(xx - N * 0.2), np.abs(xx - N * 0.8)) < 4, 128, c)
    return np.repeat(c[..., None], 3, 2) * rgb(1, 0.99, 0.95)


def stained():
    """A tall leaded window: amber, green and blue diamonds inside a plain border."""
    rng = np.random.default_rng(12)
    hues = np.array([(196, 158, 84), (176, 128, 60), (94, 128, 92), (78, 104, 142), (190, 176, 140), (138, 58, 48)], float)
    u, v = xx / N * 4, yy / N * 8
    i, j = np.floor(u + v).astype(int), np.floor(u - v + 20).astype(int)
    pick = rng.choice(6, (40, 40), p=[0.30, 0.18, 0.16, 0.12, 0.18, 0.06])[i % 40, j % 40]
    c = hues[pick] * (0.80 + 0.3 * noise(8, 14))[..., None]
    lead = np.minimum(np.minimum((u + v) % 1, 1 - (u + v) % 1), np.minimum((u - v) % 1, 1 - (u - v) % 1)) < 0.07
    border = (np.minimum(xx, N - xx) < 52) | (np.minimum(yy, N - yy) < 26)
    c = np.where(border[..., None], rgb(120, 60, 50) * (0.85 + 0.3 * noise(9, 20))[..., None], c)
    ring = np.abs(np.minimum(np.minimum(xx, N - xx) / 52, np.minimum(yy, N - yy) / 26) - 1) < 0.14
    return np.where((ring | (lead & ~border))[..., None], 26.0, c)


def grille():
    """Dark steel louvre for vents, coolers and machines."""
    t = (yy % 42.67) / 42.67
    c = 40 + 74 * t**2 - 30 * (t < 0.2)
    c = np.where((np.minimum(xx, N - xx) < 26) | (np.minimum(yy, N - yy) < 13), 118, c)
    return np.repeat(c[..., None], 3, 2) * rgb(0.98, 1, 1)


def bits():
    """The picture of small things. Cells are given in buildings_kit.CELLS: left, top, width, height in pixels."""
    slat = louvre()
    art = {
        "curtain": cloth(), "logs": logs()[: N // 2, : N // 2], "hay": hay(), "stock": stock(), "bottles": stock(1, 2 / 3, "bottle", 3), "lattice": lattice(), "blind": blind(), "stained": stained(), "grille": grille(),
        "louvre_green": slat * rgb(56, 78, 62) / 224, "louvre_black": slat * rgb(38, 40, 42) / 224, "louvre_red": slat * rgb(112, 40, 36) / 224, "louvre_white": slat * rgb(212, 208, 196) / 224,
    }
    tree = ast.parse((pathlib.Path(__file__).parent / "buildings_kit.py").read_text())
    cells = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == "CELLS")
    im = Image.new("RGB", (N, N), (90, 88, 84))
    for name, (x, y, w, h, *_) in cells.items():
        a = Image.fromarray(np.clip(art[name], 0, 255).astype("uint8"))
        im.paste(a.resize((w, h), Image.LANCZOS), (x, y))
    a = np.asarray(im, float)
    save("bits", a, bumps(grey(a) * 0.012, 0.6), 0.85)


# ---------------------------------------------------------------- signs
FONTS = "/System/Library/Fonts/Supplemental/"


def signs(sheet):
    """One picture holding many signs, each where buildings_signs.pack() puts it."""
    P, S = buildings_signs.SIDE, 4  # drawn four times too big, then shrunk
    im = Image.new("RGB", (P, P), (120, 118, 112))
    for name, (on, left, top, pw, ph) in buildings_signs.pack().items():
        if on != sheet:
            continue
        it = buildings_signs.SIGNS[name]
        w, h = it["size"]
        px, py = pw * S, ph * S
        k = py / h
        art = Image.new("RGB", (px, py), tuple(it["ground"]))
        d = ImageDraw.Draw(art)
        for op in it["art"]:
            kindop = op[0]
            if kindop == "rect":
                _, a, b, c, e, col = op
                d.rectangle([a * px, b * py, c * px - 1, e * py - 1], fill=col)
            elif kindop == "oval":
                _, a, b, c, e, col = op
                d.ellipse([a * px, b * py, c * px, e * py], fill=col)
            elif kindop == "line":
                _, a, b, c, e, wide, col = op
                d.line([a * px, b * py, c * px, e * py], fill=col, width=max(1, int(wide * k)))
            elif kindop == "text":
                _, a, b, size, body, col, face = op[:7]
                size_px = size * k
                f = ImageFont.truetype(FONTS + face, max(6, int(size_px * 1.36)))
                box = d.textbbox((0, 0), body, font=f)
                wide = box[2] - box[0]
                room = (op[7] if len(op) > 7 else 0.94) * px
                if wide > room:
                    f = ImageFont.truetype(FONTS + face, max(6, int(size_px * 1.36 * room / wide)))
                d.text((a * px, b * py), body, font=f, fill=col, anchor="mm")
        a = np.asarray(art, float)
        rng = np.random.default_rng(sum(map(ord, name)) * 131)
        dirt = Image.fromarray((rng.random((max(2, py // 90 + 2), max(2, px // 14 + 2))) * 255).astype("uint8")).resize((px, py), Image.BICUBIC)
        a = a * (1 - it.get("wear", 0.10) * np.asarray(dirt, float)[..., None] / 255)
        if it.get("ghost"):  # paint that has mostly gone, over the brick
            wall = tone(np.tile(photo("Bricks074", px=int(2.7 * k)), (py // int(2.7 * k) + 1, px // int(2.7 * k) + 1, 1)), (134, 82, 67), 1.0, 0.85)[:py, :px]
            fine = Image.fromarray((rng.random((py // 5 + 2, px // 9 + 2)) * 255).astype("uint8")).resize((px, py), Image.BICUBIC)
            keep = np.clip(0.62 * (0.35 + 0.9 * np.asarray(dirt, float) / 255) + 0.35 * (np.asarray(fine, float) / 255 - 0.5), 0.05, 0.72)
            same = (np.abs(np.asarray(art, float) - rgb(*it["ground"])).sum(2) < 60) & bool(it.get("clear"))
            a = mix(wall, a, np.where(same, 0.0, keep))
        art = Image.fromarray(np.clip(a, 0, 255).astype("uint8")).resize((pw, ph), Image.LANCZOS)
        im.paste(art.resize((pw + 2, ph + 2)), (left - 1, top - 1))  # a little over the edge, for the smaller mip levels
        im.paste(art, (left, top))
    save(sheet, np.asarray(im, float), None, 0.5)


ALL = [clapboard, barnboard, planks, brick, block, fieldstone, shingle, tin, concrete, bits]
if __name__ == "__main__":
    for f in ALL:
        if not only or f.__name__ in only:
            f()
    for sheet in ("signs_a", "signs_b", "signs_lit"):
        if not only or sheet in only or "signs" in only:
            signs(sheet)
