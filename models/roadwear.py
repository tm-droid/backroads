"""What traffic and frost leave on tarmac, as see-through pictures laid over it: <blender's python> models/roadwear.py <out>
wear_c.rgba (256 px, one lane wide, repeats along the road): two wheel tracks and an oil line.
tracks_c.rgba (256 px): the same lane, two strips that traffic has dried or cleared of snow.
ruts_c.rgba (512 px): packed wheel tracks in gravel, for roads and for driveways.
under_c.rgba (128 px): the dark under a car.
paint_c.rgba (512 px): old line paint with chips.
scars_c.rgba (1024 px, four pictures): a frost crack across the road sealed with tar, a seam along a lane, a patch, crazing."""
import pathlib
import sys

import numpy as np

out = pathlib.Path(sys.argv[-1])
out.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(12)


def noise(n, cells, tall=None):
    """Smooth noise that repeats, -1..1, n by n."""
    down = tall or cells
    g = rng.random((down, cells))
    y, x = np.mgrid[0:n, 0:n] / n
    x, y = x * cells, y * down
    i, j = x.astype(int), y.astype(int)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    a = g[j % down, i % cells] * (1 - u) + g[j % down, (i + 1) % cells] * u
    b = g[(j + 1) % down, i % cells] * (1 - u) + g[(j + 1) % down, (i + 1) % cells] * u
    return (a * (1 - v) + b * v) * 2 - 1


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def write(name, rgb, alpha):
    n = alpha.shape[0]
    px = np.empty((n, n, 4))
    px[..., :3] = np.clip(rgb, 0, 1)
    px[..., 3] = np.clip(alpha, 0, 1)
    (out / (name + ".rgba")).write_bytes((px * 255 + 0.5).astype(np.uint8).tobytes())


# Wheel tracks 1.5 m apart, polished darker, and the oil that drips between them
N = 256
o = (np.mgrid[0:N, 0:N][1] + 0.5) / N * 11.2 - 5.6 + 0.16 * noise(N, 1, 3)
d = np.abs(o)
track = np.exp(-((d - 2.7) ** 2) / 1.5)
oil = np.exp(-(d**2) / 0.42)
speck = 0.5 * noise(N, 64) + 0.5 * noise(N, 24)
alpha = 0.23 * track * (1 + 0.16 * noise(N, 3, 6) + 0.22 * speck) + 0.20 * oil * (1 + 0.12 * noise(N, 3, 7) + 0.25 * speck)
alpha *= smooth(5.6, 4.6, d)
write("wear_c", np.array([0.105, 0.102, 0.10]), alpha)

# The same lane where traffic has cleared it: dry strips on a drying road, bare ones in snow. Tarmac's own tone
clear = np.exp(-(((d - 2.7) / 1.02) ** 4))
edge = 0.5 * noise(N, 40) + 0.3 * noise(N, 13, 9) + 0.2 * noise(N, 90)
alpha = smooth(0.05, 0.85, clear + 0.30 * edge) + 0.16 * smooth(4.6, 3.0, d) * (1 + edge)
alpha *= smooth(5.4, 4.4, d)
tone = 0.69 + 0.05 * noise(N, 100) + 0.05 * noise(N, 50) + 0.02 * noise(N, 5)
write("tracks_c", np.repeat(tone[..., None], 3, -1), alpha)

# Gravel, 512 px: on the left the three packed tracks of a road (the middle one shared), on the right the two of a driveway
K = 512
u = (np.mgrid[0:K, 0:K][1] + 0.5) / K
drive = u > 0.5
o = np.where(drive, (u - 0.75) * 4, (u - 0.25) * 4) + 0.03 * noise(K, 2, 4) + 0.015 * noise(K, 8, 14)  # -1 to 1 across
packed = np.where(drive, np.exp(-(((np.abs(o) - 0.46) / 0.17) ** 4)), np.exp(-(((np.abs(o) - 0.56) / 0.13) ** 4)) + 0.85 * np.exp(-((o / 0.16) ** 4)))
stones = noise(K, 128) * 0.6 + noise(K, 200) * 0.4
alpha = packed * (0.62 + 0.16 * noise(K, 6, 12) - 0.55 * smooth(0.25, 0.6, stones)) * smooth(1.0, 0.9, np.abs(o))
tone = 0.50 + 0.035 * noise(K, 10, 18) + 0.03 * stones
write("ruts_c", tone[..., None] * np.array([1.0, 0.93, 0.82]), alpha)

# Old line paint, 512 px over 12 studs: thin where wheels cross it, chipped down to the tarmac
L = 512
thin = 0.5 + 0.5 * noise(L, 3, 2) * 0.7 + 0.3 * noise(L, 7, 5)
chips = 0.55 * noise(L, 170) + 0.45 * noise(L, 80)
alpha = 1 - smooth(0.42, 0.62, chips + 0.42 * (thin - 0.5)) * 0.92
alpha *= 0.90 + 0.10 * noise(L, 200)
tone = 0.75 + 0.07 * noise(L, 5, 9) + 0.06 * noise(L, 120)
write("paint_c", tone[..., None] * np.array([1.0, 0.995, 0.98]), alpha)

# The dark under a car, 128 px: the body fills the middle 80% each way, darkest where the tyres stand
D = 128
y, x = (np.mgrid[0:D, 0:D] + 0.5) / D * 2.5 - 1.25  # the car's own edges lie at -1 and 1
out_x, out_y = np.maximum(np.abs(x) - 0.62, 0), np.maximum(np.abs(y) - 0.80, 0)
body_ = 0.80 * smooth(1.0, 0.0, np.hypot(out_x / 0.56, out_y / 0.40))
tyre = np.exp(-((((np.abs(x) - 0.84) / 0.17) ** 2 + ((np.abs(y) - 0.60) / 0.12) ** 2)))
write("under_c", np.array([0.035, 0.035, 0.04]), np.maximum(body_, 0) + (1 - body_) * 0.72 * tyre)

# Four pictures, each 512 px
M = 512
yy, xx = (np.mgrid[0:M, 0:M] + 0.5) / M
grain = noise(M, 170)
sheet, over = np.zeros((2 * M, 2 * M, 3)) + 0.06, np.zeros((2 * M, 2 * M))


def put(cx, cy, rgb, a):
    s = (slice(cy * M, (cy + 1) * M), slice(cx * M, (cx + 1) * M))
    sheet[s], over[s] = np.clip(rgb, 0, 1), np.clip(a, 0, 1)


def walk(n, step, pull=0.02):
    """A crack's wandering line, -1..1, starting and ending near the middle."""
    at, v, line = 0.0, 0.0, []
    for _ in range(n):
        v = v * 0.86 + rng.normal(0, step)
        at += v - at * pull
        line.append(at)
    return np.array(line)


def tar(dist, half):
    """A band of sealing tar with a slightly blobby edge; dist and half in pixels."""
    return smooth(half + 1.4, half - 1.0, dist + 1.4 * noise(M, 40))


# 1. across the whole road: 24 studs wide, 6 long, so a pixel is 0.047 wide and 0.012 long
line = 0.5 + 0.11 * walk(M, 0.03)
line = np.clip(line, 0.2, 0.8)
dist = np.abs(yy - line[None, :]) * M
a = tar(dist, 11 + 4 * noise(M, 9))
twig = 0.5 + 0.10 * walk(M, 0.04) + 0.26 * smooth(0.30, 0.62, np.arange(M) / M)
a = np.maximum(a, tar(np.abs(yy - np.clip(twig, 0.1, 0.9)[None, :]) * M, 8.0) * smooth(0.30, 0.34, xx) * smooth(0.66, 0.60, xx))
a *= smooth(0.0, 0.03, xx) * smooth(1.0, 0.97, xx)
put(0, 0, np.repeat((0.085 + 0.02 * grain)[..., None], 3, -1), 0.93 * a)

# 2. along a lane: 10 studs wide, 33 long: the seam between two passes of the paver, sealed, with crossings
line = 0.5 + 0.10 * walk(M, 0.03)
a = tar(np.abs(xx - np.clip(line, 0.12, 0.88)[:, None]) * M, 5.5 + 2 * noise(M, 2, 11))
for at, frm, to in ((0.22, 0.12, 0.5), (0.58, 0.48, 0.9), (0.81, 0.2, 0.55)):
    cross = at + 0.012 * walk(M, 0.10)
    a = np.maximum(a, tar(np.abs(yy - cross[None, :]) * M, 2.2) * smooth(frm - 0.02, frm + 0.02, xx) * smooth(to + 0.02, to - 0.02, xx))
a *= smooth(0.0, 0.05, yy) * smooth(1.0, 0.95, yy)
put(1, 0, np.repeat((0.085 + 0.02 * grain)[..., None], 3, -1), 0.93 * a)

# 3. a patch of newer tarmac, its edge sealed
edge = np.minimum(np.minimum(xx - 0.05, 0.95 - xx) * M, np.minimum(yy - 0.05, 0.95 - yy) * M) + 2.5 * noise(M, 14)
inside = smooth(0, 3, edge)
seal = inside * smooth(13, 8, edge)
tone = 0.215 + 0.05 * grain + 0.022 * noise(M, 5) + 0.05 * (noise(M, 128) > 0.75)
put(0, 1, np.repeat((tone * (1 - seal) + 0.085 * seal)[..., None], 3, -1), inside * (0.80 + 0.13 * seal))

# 4. crazed tarmac under a wheel: a net of fine cracks, thinning out towards the edge
pts = (np.stack(np.meshgrid(np.arange(17), np.arange(17)), -1).reshape(-1, 2) + rng.random((289, 2)) * 0.95) / 17 * M
px, py = xx * M + 7 * noise(M, 18) + 2.5 * noise(M, 60), yy * M + 7 * noise(M, 18) + 2.5 * noise(M, 60)
gap = np.stack([np.hypot(px - x, py - y) for x, y in pts])
near = np.argsort(gap, axis=0)[:2]
one, two = np.take_along_axis(gap, near, 0)
apart = np.hypot(*(pts[near[0]] - pts[near[1]]).transpose(2, 0, 1))
net = smooth(2.3, 0.7, (two**2 - one**2) / (2 * apart)) * (0.75 + 0.35 * noise(M, 12))
r = np.hypot((xx - 0.5) / 0.46, (yy - 0.5) / 0.48) + 0.16 * noise(M, 6)
fade = smooth(1.0, 0.55, r)
put(1, 1, np.repeat((0.05 + 0 * grain)[..., None], 3, -1), np.maximum(0.86 * net * fade, 0.20 * fade * (1 + 0.4 * noise(M, 8))))
write("scars_c", sheet, over)
print("WEAR", out)
