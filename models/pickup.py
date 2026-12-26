"""A full-size regular-cab farm pickup of our own design. Driver on the left (x < 0), origin on the ground midway
between the axles. Run: blender -b --factory-startup -P models/pickup.py -- <outdir>"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)

from kit import MATS, mat, tris  # noqa: E402
import pickup_body  # noqa: E402
import pickup_cabin  # noqa: E402
import pickup_chassis  # noqa: E402
import pickup_engine  # noqa: E402
import pickup_front  # noqa: E402

mat("Paint", (27, 52, 33), 0.50, coat=0.12)
mat("PaintLower", (214, 202, 168), 0.42, coat=0.3)
mat("PaintDark", (15, 32, 24), 0.6)
mat("Underbody", (27, 26, 25), 0.85)
mat("Rubber", (20, 20, 21), 0.8)
mat("PlasticBlack", (28, 26, 25), 0.45)
mat("Void", (4, 4, 4), 0.95)
mat("Chrome", (205, 206, 210), 0.14, metal=1)
mat("Steel", (140, 141, 145), 0.38, metal=1)
mat("BedSteel", (118, 116, 112), 0.45, metal=0.9)
mat("Rust", (74, 42, 27), 0.95)
mat("Glass", (190, 205, 205), 0.03, alpha=0.10)
mat("GlassTint", (60, 92, 80), 0.05, alpha=0.35)

mat("Argent", (158, 160, 160), 0.38, metal=0.7)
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
mat("PlateWhite", (236, 236, 228), 0.4)
mat("PlateGreen", (26, 84, 56), 0.45)
mat("Tyre", (25, 25, 26), 0.85)
mat("TyreLetter", (52, 52, 52), 0.8)
mat("SteelWheel", (206, 196, 168), 0.42)
mat("BrakeDisc", (112, 104, 98), 0.45, metal=0.8)
mat("EngineMetal", (112, 112, 112), 0.55, metal=0.5)
mat("Exhaust", (112, 92, 76), 0.7, metal=0.5)
mat("PlugLead", (28, 28, 30), 0.5)
mat("Loom", (18, 18, 20), 0.6)
mat("RadiatorCore", (20, 20, 21), 0.8)
mat("Battery", (150, 26, 22), 0.5)
mat("BottleWhite", (206, 206, 190), 0.45)
mat("WasherFluid", (74, 128, 170), 0.35)
mat("Zinc", (168, 146, 92), 0.42, metal=0.8)
mat("Tank", (48, 48, 48), 0.6)

mat("PadDark", (46, 33, 24), 0.62, grain=0.5, scale=1100)
mat("PlasticTan", (128, 102, 76), 0.55, grain=0.35, scale=1300)
mat("Vinyl", (92, 64, 44), 0.48, grain=0.6, scale=900)
mat("ClothStripe", (92, 70, 50), 0.95, grain=1.0, scale=1700)
mat("Cloth", (142, 118, 88), 0.95, grain=1.0, scale=1700)
mat("Piping", (54, 38, 28), 0.5)
mat("Belt", (34, 32, 30), 0.85)
mat("Tape", (150, 152, 154), 0.35, metal=0.4)
mat("FloorRubber", (44, 38, 33), 0.75, grain=0.4, scale=500)
mat("Headliner", (202, 197, 184), 1.0, grain=0.4, scale=1200)
mat("WheelRim", (20, 18, 17), 0.32)
mat("DialFace", (14, 14, 15), 0.7)
mat("DialWhite", (235, 238, 235), 0.6, emit=0.35)
mat("Needle", (240, 74, 24), 0.5, emit=0.6)
mat("LampGreen", (30, 110, 52), 0.4)
mat("LampBlue", (34, 78, 170), 0.4)
mat("LampRed", (170, 28, 22), 0.4)
mat("LampAmber", (190, 110, 24), 0.4)
mat("LampDome", (238, 234, 220), 0.35, emit=0.2)
mat("RadioDial", (196, 206, 172), 0.45, emit=0.25)
mat("Sticker", (232, 228, 214), 0.6)
mat("Ticket", (228, 140, 52), 0.8)
mat("Straw", (196, 168, 96), 0.9)

pickup_body.outside()
pickup_front.details()
pickup_chassis.running_gear()
pickup_cabin.inside_cab()
pickup_engine.engine_bay()

for m in MATS.values():
    # Roblox draws only the front of a face, so previews must too.
    m.use_backface_culling = True
total = sum(tris(o) for o in bpy.data.objects)
print("PICKUP objects", len(bpy.data.objects), "triangles", total)
print("HEAVIEST", [(o.name, tris(o)) for o in sorted(bpy.data.objects, key=lambda o: -tris(o))[:12]])
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index("--") + 1] + "/pickup.blend")
