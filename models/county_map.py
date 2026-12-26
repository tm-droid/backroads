#!/usr/bin/env python3
"""Draws the county as a printed survey map: county_map.py <export folder> <out.png> [check]
Run with Blender's own Python, which has numpy. The export folder comes from: lune run tests/run.luau export <folder>
With `check` it also draws clear-view triangles, poles, rails, signs and spawn points."""
import json
import math
import struct
import sys
import zlib

import numpy as np

folder, out = sys.argv[1], sys.argv[2]
check = "check" in sys.argv[3:]
data = json.load(open(folder + "/county.json"))
n, half = data["grid"], data["half"]
SIZE = 4000  # drawn at 2 studs a dot, then halved
SCALE = SIZE / (2 * half)

INK = (58, 52, 48)
PAPER, WOODS, BRUSH, CROP, TOWN = (250, 249, 240), (205, 223, 180), (226, 235, 208), (244, 238, 214), (240, 226, 214)
WATER, SHORE, LINE = (176, 211, 232), (74, 134, 176), (196, 152, 108)
ROAD = {  # casing width, casing colour, fill width, fill colour; widths in studs
    "highway": (62, (120, 40, 24), 46, (232, 126, 58)),
    "ramp": (30, (120, 40, 24), 18, (240, 160, 92)),
    "state": (44, (110, 28, 28), 30, (214, 62, 52)),
    "county": (36, INK, 23, (252, 214, 92)),
    "main": (46, (110, 28, 28), 32, (214, 62, 52)),
    "street": (32, INK, 20, (255, 255, 255)),
    "lane": (24, INK, 14, (246, 240, 224)),
    "drive": (0, INK, 7, (120, 110, 100)),
}
ORDER = ["drive", "lane", "ramp", "street", "county", "main", "state", "highway"]


def grow(a):
    """The coarse grid, smoothly enlarged to the picture."""
    t = (np.arange(SIZE) + 0.5) / SIZE * n - 0.5
    i = np.clip(t.astype(int), 0, n - 2)
    f = np.clip(t - i, 0, 1)[:, None]
    a = a[i] * (1 - f) + a[i + 1] * f
    f = f.T
    return a[:, i] * (1 - f) + a[:, i + 1] * f


height = grow(np.fromfile(folder + "/heights.bin", "<f4").reshape(n, n)).astype(np.float32)
cover = np.fromfile(folder + "/cover.bin", np.uint8).reshape(n, n)
img = np.empty((SIZE, SIZE, 3), np.float32)
img[:] = PAPER
for codes, colour in (((4,), WOODS), ((5,), BRUSH), ((2,), CROP), ((6,), TOWN)):
    m = grow(np.isin(cover, codes).astype(np.float32))[..., None]
    img = img * (1 - m) + np.float32(colour) * m
# Contour lines, every fifth one heavier, and soft hill shading
gz, gx = np.gradient(height, 2 * half / SIZE)
steep = np.hypot(gx, gz) + 1e-4
for step, width, dark in ((12, 0.9, 0.45), (60, 1.5, 0.9)):
    off = np.abs((height / step + 0.5) % 1 - 0.5) * step / steep / (2 * half / SIZE)
    m = np.clip(width + 0.5 - off, 0, 1)[..., None] * dark
    img = img * (1 - m) + np.float32(LINE) * m
img *= np.clip(1 - 0.55 * (gx * 0.7 + gz * 0.7), 0.72, 1.12)[..., None]
wet = grow((cover == 9).astype(np.float32))
m = np.clip((wet - 0.40) * 9, 0, 1)[..., None]
img = img * (1 - m) + np.float32(SHORE) * m
m = np.clip((wet - 0.62) * 9, 0, 1)[..., None]
img = img * (1 - m) + np.float32(WATER) * m


def dot(x, z, radius, colour):
    px, pz, r = (x + half) * SCALE, (z + half) * SCALE, radius * SCALE
    i0, i1, j0, j1 = max(0, int(px - r - 1)), min(SIZE, int(px + r + 2)), max(0, int(pz - r - 1)), min(SIZE, int(pz + r + 2))
    if i0 >= i1 or j0 >= j1:
        return
    yy, xx = np.mgrid[j0:j1, i0:i1]
    m = np.clip(r + 0.5 - np.hypot(xx + 0.5 - px, yy + 0.5 - pz), 0, 1)[..., None]
    img[j0:j1, i0:i1] = img[j0:j1, i0:i1] * (1 - m) + np.float32(colour) * m


def shape(points, colour, solid=1.0):
    """Fills a polygon given as x, z pairs."""
    p = (np.array(points, float) + half) * SCALE
    i0, j0 = np.maximum(np.floor(p.min(0)).astype(int), 0)
    i1, j1 = np.minimum(np.ceil(p.max(0)).astype(int) + 1, SIZE)
    if i0 >= i1 or j0 >= j1:
        return
    yy, xx = np.mgrid[j0:j1, i0:i1] + 0.5
    inside = np.zeros(xx.shape, bool)
    for a, b in zip(p, np.roll(p, 1, 0)):
        cross = (a[1] > yy) != (b[1] > yy)
        inside ^= cross & (xx < (b[0] - a[0]) * (yy - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    m = inside[..., None] * solid
    img[j0:j1, i0:i1] = img[j0:j1, i0:i1] * (1 - m) + np.float32(colour) * m


def stroke(xs, zs, width, colour, dash=0):
    far = 0.0
    for i in range(1, len(xs)):
        step = math.hypot(xs[i] - xs[i - 1], zs[i] - zs[i - 1])
        k = max(1, int(step / 2.5))
        for j in range(k):
            f = j / k
            far += step / k
            if not dash or far % dash < dash * 0.6:
                dot(xs[i - 1] + (xs[i] - xs[i - 1]) * f, zs[i - 1] + (zs[i] - zs[i - 1]) * f, width / 2, colour)


def pieces(r):
    """A road cut where its class changes."""
    parts = r["parts"]
    for i, p in enumerate(parts):
        a = int(p["s"] / r["ds"])
        b = int(parts[i + 1]["s"] / r["ds"]) + 1 if i + 1 < len(parts) else r["n"]
        yield p["class"], r["x"][a:b], r["z"][a:b]


for layer in ORDER:
    for case in (True, False):
        for r in data["roads"]:
            for cls, xs, zs in pieces(r):
                if cls == layer:
                    w0, c0, w1, c1 = ROAD[cls]
                    if case and w0:
                        stroke(xs, zs, w0, c0, 36 if cls == "lane" else 0)
                    elif not case:
                        stroke(xs, zs, w1, c1)
for r in data["roads"]:  # bridges: a dark bar on each side
    for span in r["spans"]:
        a, b = int(span["a"] / r["ds"]), int(span["b"] / r["ds"])
        for side in (-1, 1):
            o = side * (ROAD[r["class"]][0] / 2 + 5)
            stroke([r["x"][i] - r["hz"][i] * o for i in range(a, b)], [r["z"][i] + r["hx"][i] * o for i in range(a, b)], 6, INK)
for site in data["sites"]:
    for b in site["buildings"]:
        fx, fz, w, d = b["fx"], b["fz"], b["w"] / 2 + 1, b["d"] / 2 + 1
        shape([(b["x"] + fx * i * d - fz * j * w, b["z"] + fz * i * d + fx * j * w) for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1))], INK if site["serves"] == "home" else (150, 36, 30))
if check:
    for z in data["zones"]:
        shape(list(zip(z["x"], z["z"])), (90, 60, 200), 0.35)
    for t in data["scenery"]["trees"]:
        dot(t["x"], t["z"], 7, (60, 120, 60))
    for line in data["scenery"]["lines"]:
        stroke([p[0] for p in line["points"]], [p[1] for p in line["points"]], 5, (110, 110, 110) if line["kind"] == "wall" else (150, 90, 40))
    for p in data["scenery"]["poles"]:
        dot(p["x"], p["z"], 6, (20, 20, 20))
    roads = {r["id"]: r for r in data["roads"]}
    for rail in data["rails"]:
        r = roads[rail["road"]]
        span = range(int(rail["a"] / r["ds"]), int(rail["b"] / r["ds"]))
        o = [rail["side"] * (r["pr" if rail["side"] > 0 else "pl"][i] + 2.5) for i in span]
        stroke([r["x"][i] - r["hz"][i] * q for i, q in zip(span, o)], [r["z"][i] + r["hx"][i] * q for i, q in zip(span, o)], 6, (220, 0, 200))
    for s in data["signs"]:
        dot(s["x"], s["z"], 6, (0, 90, 220))
    for site in data["sites"]:
        dot(site["stop"]["x"], site["stop"]["z"], 6, (0, 170, 0))
        if site["spawn"]:
            dot(site["x"], site["z"], 26, (255, 0, 200))

small = img.reshape(SIZE // 2, 2, SIZE // 2, 2, 3).mean((1, 3))
pixels = np.clip(small + 0.5, 0, 255).astype(np.uint8)
size = SIZE // 2
raw = np.concatenate([np.zeros((size, 1), np.uint8), pixels.reshape(size, -1)], 1).tobytes()


def chunk(kind, body):
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))


with open(out, "wb") as f:
    f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))
print("MAP", out, size, "x", size)
