"""Small tiling surface textures, made from maths so they are ours: blender -b -P textures.py -- outdir
Each is 256 px: <name>_c (light/dark, tinted in Studio), <name>_n (normal), <name>_r (roughness)."""
import os
import sys

import bpy
import numpy as np

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
N = 256
rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:N, 0:N]


def noise(cells):
    """Smooth tiling noise, -1..1."""
    g = rng.random((cells, cells))
    x, y = xx / N * cells, yy / N * cells
    i, j = x.astype(int), y.astype(int)
    f = lambda t: t * t * (3 - 2 * t)  # noqa: E731
    u, v = f(x - i), f(y - j)
    a = g[j % cells, i % cells] * (1 - u) + g[j % cells, (i + 1) % cells] * u
    b = g[(j + 1) % cells, i % cells] * (1 - u) + g[(j + 1) % cells, (i + 1) % cells] * u
    return (a * (1 - v) + b * v) * 2 - 1


def cells(count):
    """Distance to the nearest and second nearest of some tiling points: leathery grain."""
    p = rng.random((count, 2)) * N
    d = []
    for x, y in p:
        dx, dy = np.abs(xx - x), np.abs(yy - y)
        d.append(np.hypot(np.minimum(dx, N - dx), np.minimum(dy, N - dy)))
    d = np.sort(np.stack(d), axis=0)
    return d[0], d[1]


def save(name, height, colour, rough, strength):
    h = height * strength
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    n = np.stack([-dx, -dy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    maps = {"c": np.repeat(colour[..., None], 3, -1), "n": n * 0.5 + 0.5, "r": np.repeat(rough[..., None], 3, -1)}
    for k, m in maps.items():
        img = bpy.data.images.new(f"{name}_{k}", N, N)
        img.colorspace_settings.name = "Non-Color"
        img.pixels = np.concatenate([np.clip(m, 0, 1), np.ones((N, N, 1))], -1).astype(np.float32).ravel()
        img.filepath_raw, img.file_format = f"{out}/{name}_{k}.png", "PNG"
        img.save()
        # The same picture as raw bytes, top row first, for previews in Studio.
        raw = np.array(img.pixels[:]).reshape(N, N, 4)[::-1]
        open(f"{out}/{name}_{k}.rgba", "wb").write((raw * 255 + 0.5).astype(np.uint8).tobytes())


# Woven cloth: over-and-under threads, with odd lighter threads
T = 32
u, v = xx / N * T, yy / N * T
over = ((u.astype(int) + v.astype(int)) % 2).astype(float)
warp, weft = np.sin((u % 1) * np.pi), np.sin((v % 1) * np.pi)
height = np.where(over > 0, warp * (0.6 + 0.4 * weft), weft * (0.6 + 0.4 * warp))
thread = rng.random((T, T))[v.astype(int) % T, u.astype(int) % T]
colour = 0.62 + 0.24 * height + 0.10 * noise(64) + np.where(thread > 0.93, 0.16, 0) - np.where(thread < 0.08, 0.14, 0)
save("cloth", height, colour, 0.93 + 0 * height, 2.2)
# Vinyl: soft pebbles with fine creases between them
a, b = cells(520)
crease = np.clip((b - a) / 3.2, 0, 1) ** 0.6
save("vinyl", crease + 0.25 * noise(32), 0.80 + 0.14 * crease + 0.03 * noise(8), 0.60 - 0.07 * crease + 0.05 * noise(12), 0.95)
# Moulded plastic: the same idea, finer and flatter
a, b = cells(1500)
crease = np.clip((b - a) / 2.2, 0, 1)
save("plastic", crease, 0.90 + 0.05 * crease + 0.02 * noise(6), 0.62 - 0.05 * crease, 0.42)
# Carpet: short tufts
tuft = 0.5 * noise(128) + 0.35 * noise(64) + 0.25 * noise(24)
save("carpet", tuft, 0.62 + 0.30 * tuft, 0.98 + 0 * tuft, 2.6)
# Old tarmac: pale and dark stones in a dark binder, a few hairline cracks
a, b = cells(1100)
stone = np.clip((b - a) / 3.0, 0, 1)
pick = rng.random((64, 64))[(yy // 4) % 64, (xx // 4) % 64]
crack = np.clip(1 - np.abs(noise(5) + 0.35 * noise(20)) * 26, 0, 1) * (noise(3) > 0.1)
save("asphalt", stone * (0.6 + 0.4 * pick) - 1.6 * crack, 0.52 + 0.20 * stone * pick + 0.10 * noise(48) + 0.05 * noise(4) - 0.34 * crack, 0.90 - 0.08 * stone, 1.3)
# Loose gravel verge
a, b = cells(420)
stone = np.clip((b - a) / 5.0, 0, 1)
save("gravel", stone, 0.46 + 0.34 * stone + 0.14 * noise(40), 0.96 + 0 * stone, 3.0)
print("TEXTURES", sorted(os.listdir(out)))
