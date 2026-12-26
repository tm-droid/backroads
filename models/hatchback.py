"""The player's first car: a small three-door economy hatchback of about 1990, of our own design. Faded teal, cheap, honest and tired.
blender -b --factory-startup -P models/hatchback.py -- outdir"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hatchback_body  # noqa: E402
from hatchback_mats import materials  # noqa: E402
import hatchback_bay  # noqa: E402
import hatchback_cabin  # noqa: E402
import hatchback_trim  # noqa: E402
import hatchback_under  # noqa: E402
from kit import tris  # noqa: E402


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    s = hatchback_body.build()
    hatchback_trim.build(s)
    hatchback_under.build()
    hatchback_bay.build(s)
    hatchback_cabin.build(s)
    obs = sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: -tris(o))
    print("HATCHBACK objects", len(obs), "triangles", sum(tris(o) for o in obs))
    print("HEAVIEST", [(o.name, tris(o)) for o in obs[:30]])
    bpy.ops.wm.save_as_mainfile(filepath=out + "/hatchback.blend")


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
