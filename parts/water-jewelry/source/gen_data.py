#!/usr/bin/env python3
"""gen_data.py <jewelry jar extracted> <relics jar extracted>: writes the texts, models, recipes, item lists and the orb's spell of the elemental sets.
Each file is a copy of what the topaz gem or the Frost Orb has, so these sets work the same way."""
import json, pathlib, sys
JEWELRY, RELICS = map(pathlib.Path, sys.argv[1:3])
OUT = pathlib.Path(__file__).resolve().parent / "oathfall-water/resources"
GEMS = {"aquamarine": "Dolphin", "peridot": "Frog"}
# school: particles of its orb, spark color, and the names and lore of its legendary ring and necklace
SCHOOLS = {
    "water": ("big_splash", 0x4DDAFFFF, ("Pearl of the Drowned King", "The sea gave back the ring. It kept the king."),
              ("Tidecaller's Shell", "Hold it to your ear and the sea asks for you by name.")),
    "air": ("small_gust", 0xE4F4F0FF, ("Ring of the Quiet Storm", "It hums a little before the wind turns."),
            ("Feather of the First Flight", "No bird has ever been found that it belongs to.")),
    "earth": ("stone_particle", 0xD79A4AFF, ("Heart of the Mountain", "Warm, heavy, and very slowly beating."),
              ("Stonemother's Pendant", "She carved one for every child the mountain took.")),
    "nature": ("leaf", 0x5FD868FF, ("Band of the Last Grove", "The wood is still alive. Water it now and then."),
               ("Everbloom Necklace", "Picked a thousand years ago, and still opens at dawn.")),
}
RINGS_AND_NECKLACES = {   # by loot tier
    2: [f"{g}_{kind}" for g in GEMS for kind in ("ring", "necklace")],
    3: [f"netherite_{g}_{kind}" for g in GEMS for kind in ("ring", "necklace")],
    4: [f"unique_{s}_{kind}" for s in SCHOOLS for kind in ("ring", "necklace")],
}
JEWELS = sum(RINGS_AND_NECKLACES.values(), [])
FIGURINES = [f"jewel_figurine_{g}" for g in GEMS]
ORBS = [f"medium_proc_{s}_power" for s in SCHOOLS]


def write(path, data):
    p = OUT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=1) + "\n")


def tag(path, *ids):
    write(f"data/{path}.json", {"replace": False, "values": list(ids)})


def model(mod, item):
    write(f"assets/{mod}/models/item/{item}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{mod}:item/{item}"}})


for i in [*GEMS, *JEWELS]:
    model("jewelry", i)
for i in FIGURINES + ORBS:
    model("relics_rpgs", i)

for gem in GEMS:
    for f in sorted((JEWELRY / "data/jewelry/recipes").glob("*topaz*.json")):
        write(f"data/jewelry/recipes/{f.name.replace('topaz', gem)}", json.loads(f.read_text().replace("topaz", gem)))
    write(f"data/relics_rpgs/recipes/jewel_{gem}_figurine.json", json.loads((RELICS / "data/relics_rpgs/recipes/jewel_topaz_figurnie.json").read_text().replace("topaz", gem)))

jewelry, relics = (lambda names: [f"jewelry:{i}" for i in names]), (lambda names: [f"relics_rpgs:{i}" for i in names])
tag("jewelry/tags/items/gems", *jewelry(GEMS))
for kind in ("ring", "necklace"):
    tag(f"jewelry/tags/items/{kind}s", *jewelry(i for i in JEWELS if i.endswith(kind)))
for tier, names in RINGS_AND_NECKLACES.items():
    tag(f"rpg_series/tags/items/loot_tier/tier_{tier}_accessories", *jewelry(names))
tag("relics_rpgs/tags/items/all", *relics(FIGURINES + ORBS))
tag("rpg_series/tags/items/loot_theme/generic", *relics(FIGURINES + ORBS))
tag("rpg_series/tags/items/loot_tier/tier_1_relics", *relics(FIGURINES))
tag("rpg_series/tags/items/loot_tier/tier_2_relics", *relics(ORBS))

texts, relic_texts = {}, {}
for gem, animal in GEMS.items():
    name = gem.title()
    texts |= {f"item.jewelry.{gem}": name}
    for kind in ("ring", "necklace"):
        texts |= {f"item.jewelry.{gem}_{kind}": f"{name} {kind.title()}", f"item.jewelry.netherite_{gem}_{kind}": f"Netherite {name} {kind.title()}"}
    relic_texts[f"item.relics_rpgs.jewel_figurine_{gem}"] = f"{name} {animal} Figurine"
for school, (particle, color, *legendary) in SCHOOLS.items():
    spell = json.loads((RELICS / "data/relics_rpgs/spell/medium_use_frost_power.json").read_text().replace("frost", school))
    first, sparks = spell["release"]["visuals"]["particles"]
    first["id"] = f"more_rpg_classes:{particle}"
    sparks["appearance"]["color"] = color
    write(f"data/relics_rpgs/spell/medium_use_{school}_power.json", spell)
    for kind, (name, lore) in zip(("ring", "necklace"), legendary):
        texts |= {f"item.jewelry.unique_{school}_{kind}": name, f"item.jewelry.unique_{school}_{kind}.lore": lore}
    relic_texts |= {
        f"item.relics_rpgs.medium_proc_{school}_power": f"{school.title()} Orb",
        f"effect.relics_rpgs.medium_{school}_power": f"{school.title()} Power",
        f"effect.relics_rpgs.medium_{school}_power.description": "Increases spell power.",
        f"spell.relics_rpgs.medium_use_{school}_power.name": f"{school.title()} Power",
        f"spell.relics_rpgs.medium_use_{school}_power.description": f"Use: Increases {school} spell power by {{effect|relics_rpgs:medium_{school}_power}} for {{effect_duration}} seconds.",
    }
write("assets/jewelry/lang/en_us.json", texts)
write("assets/relics_rpgs/lang/en_us.json", relic_texts)

PACK = OUT.parents[2] / "config/openloader/data/water_jewelry"
for vein in ("gem_vein", "deepslate_gem_vein"):
    table = json.loads((JEWELRY / f"data/jewelry/loot_tables/blocks/{vein}.json").read_text())
    gems = table["pools"][0]["entries"][0]["children"][1]["children"]
    gems += [{**gems[-1], "name": f"jewelry:{gem}"} for gem in GEMS]
    p = PACK / f"data/jewelry/loot_tables/blocks/{vein}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(table, indent=1) + "\n")
(PACK / "pack.mcmeta").write_text('{"pack": {"description": "Gem veins also give aquamarine and peridot", "pack_format": 15}}\n')
