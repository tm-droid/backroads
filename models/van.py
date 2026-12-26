"""A full-size American cargo van of our own design, about 1990: bonnet in front, sliding door on the right, two rear
doors, bare steel load bay. Driver on the left (x < 0), origin on the ground midway between the axles.
Run: blender -b --factory-startup -P models/van.py -- <outdir>"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)

from kit import MATS, mat, tris  # noqa: E402

mat("Paint", (206, 205, 197), 0.52, coat=0.08)
mat("PaintDark", (120, 120, 116), 0.6)
mat("GhostPaint", (224, 224, 218), 0.40)
mat("Underbody", (30, 28, 27), 0.85)
mat("Rubber", (21, 21, 22), 0.8)
mat("PlasticBlack", (32, 31, 31), 0.5)
mat("PlasticGrey", (74, 72, 72), 0.6)
mat("Void", (5, 5, 5), 0.95)
mat("Chrome", (205, 206, 210), 0.14, metal=1)
mat("Steel", (140, 141, 145), 0.38, metal=1)
mat("Track", (92, 88, 84), 0.55, metal=0.7)
mat("BedSteel", (150, 148, 142), 0.42, metal=0.5)
mat("Rust", (92, 50, 29), 0.95)
mat("RustPale", (186, 156, 122), 0.95)
mat("RustStain", (150, 88, 44), 0.9, alpha=0.30)
mat("Grime", (92, 80, 62), 0.95, alpha=0.07)
mat("Insulation", (58, 55, 52), 1.0)
mat("Glass", (190, 205, 205), 0.03, alpha=0.10)
mat("GlassTint", (60, 92, 80), 0.05, alpha=0.35)

mat("GrilleGrey", (92, 93, 95), 0.55)
mat("BumperGrey", (148, 148, 146), 0.42, metal=0.35)
mat("GhostEdge", (178, 175, 163), 0.75)
mat("Decal", (40, 44, 58), 0.4)
mat("Sticker", (236, 233, 222), 0.5)
mat("Reflector", (235, 236, 238), 0.08, metal=1)
mat("Mirror", (225, 228, 230), 0.03, metal=1)
mat("LensRed", (150, 14, 12), 0.15)
mat("LampHead", (225, 232, 235), 0.05, alpha=0.32)
mat("LampHigh", (225, 232, 235), 0.05, alpha=0.32)
mat("LampPark", (222, 220, 208), 0.08, coat=1)
mat("LampIndL", (214, 98, 10), 0.08, coat=1)
mat("LampIndR", (214, 98, 10), 0.08, coat=1)
mat("LampBrake", (150, 10, 10), 0.08, coat=1)
mat("LampTail", (120, 8, 9), 0.08, coat=1)
mat("LampReverse", (232, 234, 232), 0.12)
mat("LampPlate", (240, 236, 220), 0.3, emit=0.3)
mat("LampRed", (170, 28, 22), 0.4)
mat("PlateWhite", (236, 236, 228), 0.4)
mat("PlateGreen", (26, 84, 56), 0.45)
mat("Tyre", (25, 25, 26), 0.85)
mat("TyreLetter", (50, 50, 50), 0.8)
mat("SteelWheel", (190, 189, 182), 0.42)
mat("BrakeDisc", (112, 104, 98), 0.45, metal=0.8)
mat("EngineMetal", (112, 112, 112), 0.55, metal=0.5)
mat("Exhaust", (112, 92, 76), 0.7, metal=0.5)
mat("Tank", (48, 48, 48), 0.6)
mat("Plywood", (168, 132, 88), 0.8)
mat("PlyGrain", (128, 94, 58), 0.85)
mat("PlyPale", (192, 160, 116), 0.85)
mat("RackGrey", (74, 78, 80), 0.6)
mat("Quilt", (52, 62, 84), 1.0)
mat("QuiltGreen", (62, 80, 66), 1.0)
mat("Piping", (120, 116, 100), 0.9)
mat("StrapOrange", (206, 104, 26), 0.8)
mat("ExtRed", (168, 24, 20), 0.35)
mat("Loom", (26, 26, 27), 0.7)
mat("LampDome", (236, 230, 208), 0.3, emit=0.1)
mat("PadDark", (44, 41, 42), 0.62, grain=0.5, scale=1100)
mat("PlasticTan", (100, 64, 62), 0.55, grain=0.35, scale=1300)
mat("Vinyl", (92, 48, 47), 0.48, grain=0.6, scale=900)
mat("VisorVinyl", (150, 128, 122), 0.7)
mat("Seatbase", (58, 56, 56), 0.6)
mat("PillarTrim", (104, 70, 67), 0.6)
mat("Welt", (58, 32, 32), 0.5)
mat("Belt", (38, 34, 34), 0.85)
mat("Tape", (92, 94, 97), 0.6)
mat("FloorRubber", (46, 43, 42), 0.75, grain=0.4, scale=500)
mat("HeelWorn", (66, 62, 60), 0.6)
mat("Headliner", (176, 164, 156), 1.0, grain=0.4, scale=1200)
mat("WheelRim", (30, 27, 28), 0.34)
mat("DialFace", (15, 15, 16), 0.7)
mat("DialWhite", (235, 238, 235), 0.6, emit=0.35)
mat("Needle", (240, 74, 24), 0.5, emit=0.6)
mat("Lcd", (92, 176, 140), 0.45, emit=0.25)
mat("LampGreen", (30, 110, 52), 0.4)
mat("LampBlue", (34, 78, 170), 0.4)
mat("LampAmber", (200, 128, 28), 0.4)
mat("Zinc", (168, 146, 92), 0.42, metal=0.8)
mat("CupPaper", (232, 226, 212), 0.7)
mat("CupBand", (118, 78, 46), 0.8)
mat("Hardboard", (112, 76, 48), 0.6)
mat("PenBlue", (32, 58, 148), 0.4)
mat("Ticket", (232, 158, 66), 0.8)
mat("TapeBrown", (156, 112, 62), 0.35)
mat("EngineBlue", (46, 66, 92), 0.6)
mat("RadiatorCore", (22, 22, 23), 0.8)
mat("BatteryLid", (52, 76, 120), 0.5)
mat("Corrosion", (176, 200, 192), 0.95)
mat("BottleWhite", (206, 206, 190), 0.45)
mat("WasherFluid", (74, 128, 170), 0.35)

import van_bay  # noqa: E402
import van_body  # noqa: E402
import van_cabin  # noqa: E402
import van_chassis  # noqa: E402
import van_engine  # noqa: E402
import van_front  # noqa: E402
import van_wear  # noqa: E402

van_body.outside()
van_front.details()
van_chassis.running_gear()
van_bay.load_bay()
van_cabin.inside_cab()
van_engine.engine_bay()
van_wear.wear()

for m in MATS.values():
    # Roblox draws only the front of a face, so previews must too.
    m.use_backface_culling = True
total = sum(tris(o) for o in bpy.data.objects)
print("VAN objects", len(bpy.data.objects), "triangles", total)
print("HEAVIEST", [(o.name, tris(o)) for o in sorted(bpy.data.objects, key=lambda o: -tris(o))[:14]])
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index("--") + 1] + "/van.blend")
