"""python3 build_hordes.py : writes the horde tables and the biome tags of the `events` datapack."""
import json, pathlib, shutil

here = pathlib.Path(__file__).resolve().parent
groups = json.loads((here / "../../monsters/source/biome-groups.json").read_text())
pack = here.parent / "config/openloader/data/events"
MC, TM, VV, IL = "minecraft:", "threateningly_mobs:", "variantsandventures:", "illagerinvasion:"

# Left out because in tests they stayed where they spawned or came far too slowly: flamelarva, re_rock_snail, armor_desert and goblins.
# No spiders except the normal one (Pedro's wish).
# Per land: monster kinds and their relative weight inside the kind.
UNDEAD = {MC+"zombie": 5, MC+"skeleton": 3}
LANDS = {
    "plains": {
        "undead": UNDEAD | {VV+"thicket": 1},
        "everyday": {TM+"mega_aphid": 3, TM+"forest_drake": 3},
        "tough": {TM+"elite_zombie_warrior": 3, TM+"tall_mouse": 3},
        "rare": {TM+"the_earthloong": 1, TM+"lich_re": 1, TM+"moon_priest": 1},
    },
    "forest": {
        "undead": UNDEAD | {VV+"thicket": 2, VV+"verdant": 2},
        "everyday": {TM+"forest_drake": 3, TM+"mega_aphid": 3},
        "tough": {TM+"elite_zombie_warrior": 3, TM+"tall_mouse": 2},
        "rare": {TM+"the_earthloong": 1, TM+"moon_priest": 1, TM+"executioner": 1},
    },
    "wet": {
        "undead": UNDEAD | {VV+"verdant": 3},
        "everyday": {TM+"mega_aphid": 3},
        "tough": {TM+"elite_zombie_warrior": 3, TM+"tall_mouse": 2},
        "rare": {TM+"the_earthloong": 1, TM+"lich_re": 1},
    },
    "dry": {
        "undead": {MC+"husk": 6, MC+"skeleton": 2},
        "everyday": {TM+"sandworm": 3, TM+"nibbler": 2},
        "tough": {TM+"dracoscorpius": 3, TM+"fire_lizard": 2, TM+"elite_zombie_warrior": 2},
        "rare": {TM+"solscarab_maximus": 1, TM+"steelboar": 1},
    },
    "snow": {
        "undead": {MC+"zombie": 4, MC+"stray": 3, VV+"gelid": 3},
        "everyday": {TM+"snow_servent": 1},
        "tough": {TM+"frostbite": 3, TM+"elite_zombie_warrior": 2},
        "rare": {TM+"lich_re": 1, TM+"moon_priest": 1},
    },
}
RAIDERS = {MC+"pillager": 3, IL+"marauder": 3, IL+"basher": 2}

# Percent of a wave per strength: 1 = Act 1, 2 = Act 2, 3 = Acts 3 and 4, 4 = Acts 5 and 6.
SHARES = {
    1: {"undead": 60, "everyday": 40},
    2: {"undead": 45, "everyday": 35, "tough": 12, "raiders": 8},
    3: {"undead": 30, "everyday": 32, "tough": 24, "raiders": 14},
    4: {"undead": 20, "everyday": 28, "tough": 35, "raiders": 17},
}

def write(path, data):
    path = pack / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1) + "\n")

def rows(weights): return [{"entity": k, "weight": w} for k, w in sorted(weights.items())]

shutil.rmtree(pack, ignore_errors=True)
write("pack.mcmeta", {"pack": {"pack_format": 15, "description": "Blood moon hordes"}})
for land, kinds in LANDS.items():
    write(f"data/oathfall_events/tags/worldgen/biome/{land}.json", {"values": [{"id": b, "required": False} for b in groups[land]]})
    write(f"data/oathfall_events/horde_data/tables/{land}_rare.json", rows(kinds["rare"]))
    for strength, shares in SHARES.items():
        weights = {}
        for kind, share in shares.items():
            monsters = RAIDERS if kind == "raiders" else kinds[kind]
            for m, w in monsters.items(): weights[m] = round(1000 * share * w / sum(monsters.values()) / 100)
        write(f"data/oathfall_events/horde_data/tables/{land}_{strength}.json", rows(weights))
