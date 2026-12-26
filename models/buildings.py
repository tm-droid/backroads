"""Buildings of Corbin County. Metres, front facing -y, origin on the ground in the middle of the plot.
  blender -b --factory-startup -P models/buildings.py -- <outfolder> [kind ...]
Skins are looked for in <outfolder>/skins (made by building_skins.py). Each kind is saved as <outfolder>/<kind>.blend."""
import os
import re
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
out, *wanted = sys.argv[sys.argv.index("--") + 1 :]
os.environ.setdefault("BUILDING_SKINS", os.path.join(out, "skins"))

import buildings_big
import buildings_farm
import buildings_gas
import buildings_halls
import buildings_houses
import buildings_kit
import buildings_main
import buildings_shops
import buildings_town
import buildings_works
import buildings_yard

S = 0.28
MAKE = {
    "farmhouse": buildings_houses.farmhouse,
    "village_house": buildings_houses.village_house,
    "barn": buildings_farm.barn,
    "silo": buildings_farm.silo,
    "shopfront_a": buildings_shops.shopfront_a,
    "shopfront_b": buildings_shops.shopfront_b,
    "shopfront_c": buildings_shops.shopfront_c,
    "shopfront_d": buildings_shops.shopfront_d,
    "gas_shop": buildings_gas.gas_shop,
    "gas_canopy": buildings_gas.gas_canopy,
    "diner": buildings_town.diner,
    "garage": buildings_works.garage,
    "church": buildings_halls.church,
    "fire_hall": buildings_halls.fire_hall,
    "fire_hall_2": buildings_halls.fire_hall,
    "ranch_house": buildings_houses.ranch_house,
    "cape_house": buildings_houses.cape_house,
    "general_store": buildings_shops.general_store,
    "camp": buildings_houses.camp,
    "depot": buildings_works.depot,
    "feed_store": buildings_works.feed_store,
    "mill": buildings_big.mill,
    "market": buildings_big.market,
    "motel": buildings_big.motel,
    "town_hall": buildings_halls.town_hall,
    "school": buildings_halls.school,
    "library": buildings_halls.library,
    "post_office": buildings_halls.post_office,
    "theatre": buildings_halls.theatre,
    "county_garage": buildings_yard.county_garage,
    "salt_shed": buildings_yard.salt_shed,
    "gravel_plant": buildings_yard.gravel_plant,
    "sugar_shack": buildings_yard.sugar_shack,
    "farm_stand": buildings_yard.farm_stand,
    "trailer_home": buildings_yard.trailer_home,
    "schoolhouse": buildings_yard.schoolhouse,
    "snack_bar": buildings_yard.snack_bar,
    "salvage": buildings_yard.salvage,
    "water_tower": buildings_yard.water_tower,
    "machine_shed": buildings_yard.machine_shed,
    "bandstand": buildings_yard.bandstand,
    **{k: buildings_main.maker(k) for k in buildings_main.SHOPS},
}
# triangles allowed: a house 5,000, a shop or hall 7,000, the big one-offs 9,000, sheds and stands 2,500
MOST = {k: n for n, ks in {
    9000: "shop_books shop_bakery mill school town_hall church theatre",
    7000: "shopfront_a shopfront_b shopfront_c shopfront_d " + " ".join(set(buildings_main.SHOPS) - {"shop_books", "shop_bakery"}) + " gas_shop gas_canopy diner garage fire_hall fire_hall_2 general_store depot feed_store market motel library post_office county_garage",
    2500: "silo salt_shed sugar_shack farm_stand machine_shed bandstand water_tower snack_bar",
}.items() for k in ks.split()}
text = open(os.path.join(HERE, "../src/shared/County/Kinds.luau")).read()
SIZE = {m[0]: tuple(map(float, m[1:])) for m in re.findall(r'id = "(\w+)",\s*w = ([\d.]+),\s*d = ([\d.]+),\s*h = ([\d.]+)', text)}

for kind in wanted or MAKE:
    make, most = MAKE[kind], MOST.get(kind, 5000)
    w, d, h = SIZE["shopfront" if kind.startswith("shop") else kind.removesuffix("_2")]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    b = buildings_kit.Builder(kind)
    make(b)
    b.build()
    drawn = [o for o in bpy.data.objects if o.type == "MESH" and "solid" not in o]
    total = 0
    lo, hi = [1e9] * 3, [-1e9] * 3
    for o in drawn:
        o.data.calc_loop_triangles()
        total += len(o.data.loop_triangles)
        for v in o.data.vertices:
            for i in range(3):
                lo[i], hi[i] = min(lo[i], v.co[i]), max(hi[i], v.co[i])
    print("BUILDING", kind, "objects", len(drawn), "triangles", total)
    size = (hi[0] - lo[0], hi[1] - lo[1], hi[2])
    off = [100 * (a / (b_ * S) - 1) for a, b_ in zip(size, (w, d, h))]
    print("  size %.2f x %.2f x %.2f m, off the plan by %.1f%% %.1f%% %.1f%%, centre %.2f %.2f, foot %.2f" % (*size, *off, (hi[0] + lo[0]) / 2, (hi[1] + lo[1]) / 2, lo[2]))
    if max(map(abs, off)) > 3:
        print("  WARNING: more than 3 percent off the size in Kinds")
    tally = {}
    for o in drawn:
        for t in o.data.loop_triangles:
            n = o.data.materials[t.material_index].name
            tally[n] = tally.get(n, 0) + 1
    own = {n: t for n, t in tally.items() if buildings_kit.LIB[n][0] or n.startswith(("Window", "Lamp"))}
    plain = {n: t for n, t in tally.items() if n not in own}
    print("  meshes in the game", len(own) + bool(plain), dict(sorted(own.items(), key=lambda kv: -kv[1])), "Plain", sum(plain.values()))
    print("  plain", dict(sorted(plain.items(), key=lambda kv: -kv[1])), "hidden faces dropped", b.hidden, "solids", len(b.solids), "lights", len(b.lights))
    if total > most or len(own) + bool(plain) > 12 or len(b.solids) > 6:
        print("  WARNING: over the limit of", most, "triangles, 12 meshes or 6 solids")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, kind + ".blend"), check_existing=False)
    old = os.path.join(out, kind + ".blend1")
    if os.path.exists(old):
        os.remove(old)
