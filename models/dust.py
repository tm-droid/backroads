"""Brake dust on the wheels: python3 models/dust.py <car.json>...
Darkens the rims' own colours, brown and patchy: thickest deep between the spokes and at the rim's edge, and twice as thick
in front, where a car does most of its braking. A file that has it already is left alone."""
import json
import math
import pathlib
import sys

DUST = (0.30, 0.25, 0.20)  # what clean metal is multiplied by where it lies thickest
RIMS = ("AlloyWheel", "SteelWheel", "Chrome", "PlasticGrey", "PlainMetal", "Plain")
STEPS = 8


def ease(a, b, x):
    t = min(max((x - a) / (b - a), 0), 1)
    return t * t * (3 - 2 * t)


def patchy(angle, r):
    return 0.5 + 0.22 * math.sin(3 * angle + 1.3) + 0.16 * math.sin(7 * angle + 5 * r) + 0.12 * math.sin(17 * angle - 9 * r)


for name in sys.argv[1:]:
    file = pathlib.Path(name)
    parts = json.loads(file.read_text())
    wheels = {}
    for d in parts:
        if d["name"].startswith("Wheel_") and d["mat"] in RIMS:
            wheels.setdefault(d["name"], []).append(d)
    done = 0
    for wheel, own in wheels.items():
        if any(d.get("dusty") for d in own):
            continue
        px, py, pz = own[0]["pivot"]
        out = 1 if px > 0 else -1
        # The rim ends where the light colours end; what is dark and further out is the tyre
        rim, face = 0, -1e9
        for d in own:
            for i in range(0, len(d["f"]), 12):
                for k in range(3):
                    v, c = d["f"][i + k] * 3, d["f"][i + 6 + k]
                    light = max(d["c"][c * 3 : c * 3 + 3]) if d.get("tinted") else 1
                    if d["mat"] in ("AlloyWheel", "SteelWheel") or d.get("tinted") and light > 0.3:
                        rim = max(rim, math.hypot(d["v"][v + 1] - py, d["v"][v + 2] - pz))
                        face = max(face, out * d["v"][v])
        if not rim:
            continue
        much = 0.80 if "_F" in wheel else 0.45
        for d in own:
            old, tinted = d["c"], d.get("tinted")
            new, known = [], {}
            for i in range(0, len(d["f"]), 12):
                for k in range(3):
                    v, c = d["f"][i + k] * 3, d["f"][i + 6 + k]
                    x, y, z = d["v"][v] * out, d["v"][v + 1] - py, d["v"][v + 2] - pz
                    r = math.hypot(y, z) / rim
                    base = old[c * 3 : c * 3 + 3] if tinted else [old[c], old[c] * 0.985, old[c] * 0.97]
                    deep = ease(0.0, 0.16, face - x)
                    here = much * (0.30 + 0.70 * deep) * (0.55 + 0.45 * ease(0.35, 1.0, r)) * (0.55 + 0.9 * patchy(math.atan2(y, z), r))
                    if r > 1.02 or tinted and max(base) < 0.2:
                        here = 0  # rubber
                    key = (c, round(min(max(here, 0), 1) * STEPS))
                    if key not in known:
                        known[key] = len(new) // 3
                        t = key[1] / STEPS
                        new += [round(b * (1 - t + t * m), 3) for b, m in zip(base, DUST)]
                    d["f"][i + 6 + k] = known[key]
            d["c"], d["tinted"], d["dusty"] = new, True, True
            done += 1
    if done:
        file.write_text(json.dumps(parts, separators=(",", ":")))
    print("DUST", file.name, done, "parts")
