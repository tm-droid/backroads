#!/usr/bin/env python3
"""Turn photographed CC0 surfaces (ambientcg.com, 1K JPG sets) into our skins.
  uv run --with numpy --with pillow models/skins.py <folder of sets> <out>
Colour maps are evened out and lightened so that Look.luau's colours tint them truly."""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

SETS = {  # skin: (source, how much of its own colour to keep, contrast, pixels)
    "asphalt": ("Asphalt031", 0.4, 1.0, 512),
    "gravel": ("Gravel022", 0.75, 1.0, 512),
    "cloth": ("Fabric030", 0.0, 1.1, 512),
    "headliner": ("Fabric082A", 0.0, 0.8, 256),
    "plastic": ("Plastic018A", 0.0, 0.5, 512),
    "concrete": ("Concrete034", 0.3, 0.9, 512),
    "brick": ("Bricks097", 1.0, 1.0, 512),
    "bark": ("Bark012", 0.25, 0.6, 256),
}
src, out = map(pathlib.Path, sys.argv[1:3])
out.mkdir(parents=True, exist_ok=True)


def save(name, a):
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8")).convert("RGBA")
    im.save(out / f"{name}.png")
    (out / f"{name}.rgba").write_bytes(im.tobytes())


for name, (base, keep, contrast, px) in SETS.items():
    def load(kind):
        im = Image.open(src / base / f"{base}_1K-JPG_{kind}.jpg").convert("RGB")
        side = min(im.size)
        return im.crop((0, 0, side, side)).resize((px, px), Image.LANCZOS)

    im = load("Color")
    c = np.asarray(im, float)
    # Take out broad light and dark patches, which would show up as a repeating pattern
    wide = Image.new("RGB", (px * 3, px * 3))
    for i in range(9):
        wide.paste(im, (i % 3 * px, i // 3 * px))
    blur = np.asarray(wide.filter(ImageFilter.GaussianBlur(px / 7)).crop((px, px, 2 * px, 2 * px)), float)
    mean = c.mean((0, 1))
    c = mean + (c - 0.8 * blur - 0.2 * mean) * contrast
    if keep < 1:
        grey = c.mean(2, keepdims=True).repeat(3, 2)
        c = grey + (c - grey) * keep
        c *= 176 / max(c.mean(), 1)
    save(name + "_c", c)
    save(name + "_n", np.asarray(load("NormalGL"), float))
    save(name + "_r", np.asarray(load("Roughness"), float))
    print(name, base, [round(v) for v in c.mean((0, 1))])
