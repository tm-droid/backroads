"""The first car: an ordinary early-90s four-door sedan of our own design, burgundy, a little worn.
blender -b --factory-startup -P models/sedan.py -- outdir"""
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cabin  # noqa: E402
import sedan_bay  # noqa: E402
import sedan_body  # noqa: E402
import sedan_trim  # noqa: E402
import sedan_under  # noqa: E402
from kit import join, mat, tris  # noqa: E402
from sedan_kit import moving  # noqa: E402
from sedan_surf import body, gradient  # noqa: E402


def materials():
    cabin.materials()
    mat("PaintDark", (40, 11, 14), 0.55, metal=0.2)
    mat("GlassTint", (70, 104, 96), 0.05, alpha=0.45)
    mat("GlassLens", (226, 232, 234), 0.04, alpha=0.16)
    mat("LensRed", (150, 14, 16), 0.12, alpha=0.88, coat=1)
    mat("LensAmber", (232, 122, 22), 0.12, alpha=0.88, coat=1)
    mat("Reflector", (222, 224, 226), 0.12, metal=1)
    mat("Tyre", (25, 25, 26), 0.88)
    mat("AlloyWheel", (168, 170, 174), 0.34, metal=1)
    mat("SteelWheel", (44, 45, 48), 0.5, metal=0.4)
    mat("BrakeDisc", (128, 124, 120), 0.35, metal=1)
    mat("Underbody", (42, 41, 40), 0.9)
    mat("EngineMetal", (138, 138, 136), 0.45, metal=0.9)
    mat("PlateWhite", (226, 228, 224), 0.45)
    mat("TyreText", (70, 70, 70), 0.9)
    mat("Exhaust", (92, 78, 68), 0.7, metal=0.6)
    mat("PlateGreen", (24, 74, 52), 0.45)
    # lamps that light up each have their own material
    mat("LampHead", (222, 224, 226), 0.10, metal=1)
    mat("LampHigh", (222, 224, 226), 0.10, metal=1)
    mat("LampPark", (238, 214, 168), 0.10, alpha=0.85, coat=1)
    mat("LampInd", (232, 122, 22), 0.12, alpha=0.88, coat=1)
    mat("LampBrake", (158, 12, 16), 0.10, alpha=0.92, coat=1)
    mat("LampTail", (128, 10, 14), 0.10, alpha=0.92, coat=1)
    mat("LampReverse", (226, 230, 230), 0.10, alpha=0.75, coat=1)
    mat("LampPlate", (238, 236, 220), 0.3)


def tuck(names, depth):
    """Pull trim that would come through the skin back to just inside it."""
    for o in bpy.data.objects:
        if o.name.split(".")[0] not in names:
            continue
        p = np.array([v.co for v in o.data.vertices], float)
        for _ in range(6):
            d = body(p) + depth
            out = d > 0
            if not out.any():
                break
            p[out] -= gradient(body, p[out]) * d[out][:, None]
        for v, q in zip(o.data.vertices, p):
            v.co = q
        o.data.update()


def door_cards():
    """Hand the inside of each door over to the door that carries it."""
    fixed = ("Door", "RearDoor", "CardPiping", "WindowSwitchPlate", "Speaker", "LockPull", "AshTray", "Map")
    for o in list(bpy.data.objects):
        base = o.name.split(".")[0]
        if o.type != "MESH" or (base not in fixed and base not in ("DoorHandle", "WindowSwitch")) or o.name.startswith("Door_"):
            continue
        c = sum((v.co for v in o.data.vertices), o.data.vertices[0].co * 0) / len(o.data.vertices)
        o["to"] = ("F" if c.y > -0.345 else "R") + ("L" if c.x < 0 else "R")
        o["kind"] = "Card" if base in fixed else base
    for d in ("FL", "FR", "RL", "RR"):
        skin = bpy.data.objects["Door_" + d]
        hinge = (skin["pivot"], skin["axis"], skin["axis_dir"])
        mine = [o for o in bpy.data.objects if o.get("to") == d]
        card = [o for o in mine if o["kind"] == "Card"]
        big = max(card, key=tris)
        handle = next(o for o in mine if o["kind"] == "DoorHandle")
        switches = [o for o in mine if o["kind"] == "WindowSwitch"]
        j = join(f"Door_{d}.Card", [big] + [o for o in card if o is not big])
        handle.name = f"Door_{d}.InnerHandle"
        for o in (j, handle):
            moving(o, *hinge)
        for o in switches:
            o.name = f"Door_{d}.Switch_" + o["use"]
            o["parent_part"] = "Door_" + d
    for o in bpy.data.objects:
        for k in ("to", "kind"):
            if k in o:
                del o[k]


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    cabin.build(alone=False)
    tuck(("PillarB",), 0.052)
    tuck(("PillarA", "PillarC", "RoofRail", "RearSideTrim"), 0.036)
    for o in bpy.data.objects:  # cut the front corners of floor and dash back for the wheel housings
        if o.name in ("Floor", "Dash"):
            for v in o.data.vertices:
                if abs(v.co.x) > 0.59 and v.co.y > 0.945 and v.co.z < 0.60:
                    v.co.y = 0.945
    tuck(("Door", "RearDoor", "Headliner", "Sill"), 0.030)
    s = sedan_body.build()
    sedan_trim.build(s)
    sedan_under.build()
    tuck(("Liner",), 0.014)
    sedan_bay.build(s)
    door_cards()
    obs = sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: -tris(o))
    print("SEDAN objects", len(obs), "triangles", sum(tris(o) for o in obs))
    print("HEAVIEST", [(o.name, tris(o)) for o in obs[:10]])
    bpy.ops.wm.save_as_mainfile(filepath=out + "/sedan.blend")


main(sys.argv[sys.argv.index("--") + 1])
