#!/usr/bin/env python3
"""Builds config/ from the mod's own default settings: which of our monsters live in the dungeons and what the chests give.
usage: build.py <config/dungeon_difficulty/difficulty_v2.json of the pack>   (prints nothing when all is well)"""
import json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "config"
TM, VV, IL = "threateningly_mobs:", "variantsandventures:", "illagerinvasion:"
EE, BF, LM, KO = "eeeabsmobs:", "block_factorys_bosses:", "legendary_monsters:", "kobolds:"

# None of these drops a weapon of its own mod (draugr, marauders, deeplings and haunted knights do, so they are left out).
# Deepling anglers keep calling lionfish, which filled a dungeon with over 70 of them in minutes, so they are out too.
# The strong ones must drop what they carry, or a locked chest never opens. EEEAB's immortals did not in the test, so they are only ordinary monsters here.
# Ordinary monsters, then the strong ones that guard chests and carry the chest keys (the mod gives those half again as much health).
MONSTERS = {
    "basicEnemySet1": [VV+"verdant", VV+"thicket", IL+"surrendered", KO+"kobold_skeleton", KO+"kobold_zombie"],
    "basicEnemySet2": [TM+"elite_zombie_warrior", IL+"necromancer", IL+"basher", IL+"sorcerer", BF+"dragon_guard_sword"],
    "advancedEnemySet1": [EE+"immortal_skeleton", EE+"immortal_warrior", EE+"corpse", IL+"firecaller", IL+"archivist"],
    # one name in eleven is the paladin: a small boss, about one in each dungeon. More of them, or the inquisitor (27 damage a hit), down players in Act 4 gear again and again.
    "advancedEnemySet2": [LM+"fractured", TM+"skeleton_minion", TM+"elite_zombie_warrior", IL+"basher", BF+"dragon_guard_sword"] * 2 + [TM+"undead_paladin"],
    # rare dungeons, opened with a key some monsters carry: Nether brick, open air, sewers
    "themeEnemySet1_1": [TM+"flamelarva", TM+"nibbler", BF+"flaming_skeleton_guard_sword"],
    "themeEnemySet2_1": [TM+"fire_lizard", BF+"soul_knight_wither_skeleton", BF+"flaming_skeleton_guard_fireball"],
    "themeEnemySet1_2": [TM+"sandworm", TM+"nibbler", "minecraft:husk"],
    "themeEnemySet2_2": [TM+"dracoscorpius", TM+"elite_zombie_warrior", IL+"basher"],
    "themeEnemySet1_3": [VV+"murk", "minecraft:drowned", KO+"kobold_zombie"],
    "themeEnemySet2_3": [TM+"cannon_crab", TM+"elite_zombie_warrior"],
}
COMMON = {**{k: json.dumps(v) for k, v in MONSTERS.items()}, "advancedEnemyHealthScaling": "1.25"}  # the pack's difficulty already adds health
SERVER = {"disablePersonalBuildDimension": "true"}
LEVEL = 3  # same strength as the rest of Act 3


def settings(name, to, values):  # one is per game, the other is copied into each world
    text = (HERE / name).read_text()
    for k, v in values.items():
        text, n = re.subn(rf"(?m)^(\s*{k} = ).*$", lambda m: m[1] + v, text)
        assert n == 1, k
    p = HERE.parent / to
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def data(path, obj):
    p = OUT / "openloader/data/random_dungeons" / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1))


def item(name, weight, low=1, high=1, nbt=None):
    e = {"type": "minecraft:item", "name": name, "weight": weight, "functions": []}
    if high > 1:
        e["functions"].append({"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": low, "max": high}})
    if nbt:
        e["functions"].append({"function": "minecraft:set_nbt", "tag": nbt})
    return e


def chest(name, *pools):
    data(f"data/dimdungeons/loot_tables/chests/{name}.json", {"type": "minecraft:chest", "pools": [{"rolls": 1, "entries": p} for p in pools]})


def act(n, kind, chance=100):
    """The gear of our own acts. The list is empty in our loot jar and RPG Series fills it with class gear."""
    return [{"type": "minecraft:loot_table", "name": f"rpgpack:chests/act_{n}_{kind}", "weight": chance}] + ([{"type": "minecraft:empty", "weight": 100 - chance}] if chance < 100 else [])


SUPPLIES = [item("minecraft:cooked_beef", 4, 2, 5), item("minecraft:golden_carrot", 2, 2, 4), item("minecraft:arrow", 4, 8, 20), item("minecraft:experience_bottle", 3, 2, 5),
            item("minecraft:potion", 4, nbt='{Potion:"minecraft:strong_healing"}'), item("minecraft:ender_pearl", 2, 1, 3), item("dimdungeons:item_homeward_pearl", 1)]
KEYS = [item("dimdungeons:item_portal_key", 1), {"type": "minecraft:empty", "weight": 3}]

OUT.mkdir(exist_ok=True)
settings("default-common.toml", "config/dimdungeons-common-r207.toml", COMMON)
settings("default-server.toml", "defaultconfigs/dimdungeons-server.toml", SERVER)
data("pack.mcmeta", {"pack": {"pack_format": 15, "description": "Random dungeons with our own loot"}})
# A dungeon has 5 to 15 good chests, so only some hold gear. A whole run gives about as much as two bosses.
for kind, n, chance in (("basic", 3, 40), ("advanced", 4, 25)):
    chest(f"chestloot_{kind}_easy", SUPPLIES, act(n, "supply"))
    chest(f"chestloot_{kind}_hard", SUPPLIES, act(n, "treasure", chance), KEYS)
chest("chestloot_lucky", act(3, "treasure"))
chest("chestloot_crazy", act(4, "treasure"))
# Two rooms name these lists directly.
chest("chestloot_1", SUPPLIES, act(3, "supply"))
chest("chestloot_2", SUPPLIES, act(3, "treasure", 40))
chest("kit_random", SUPPLIES, SUPPLIES)
# A key is made ready on the portal itself. The mod asks for a stronghold, which is Act 4.
data("data/dimdungeons/tags/blocks/key_activation_blocks.json", {"replace": False, "values": ["dimdungeons:block_gilded_portal"]})
# The bigger dungeons need two crowns. They were chest loot; the echo shard ties them to Act 4.
data("data/dimdungeons/recipes/recipe_block_portal_crown.json", {"type": "minecraft:crafting_shapeless", "ingredients": [{"item": "dimdungeons:block_gilded_portal"}, {"item": "minecraft:echo_shard"}],
     "result": {"item": "dimdungeons:block_portal_crown"}})

d = json.loads(pathlib.Path(sys.argv[1]).read_text())
d["dimensions"] = [x for x in d["dimensions"] if x["world_matches"]["dimension"] != "dimdungeons:dungeon_dimension"]
d["dimensions"].append({"world_matches": {"dimension": "dimdungeons:dungeon_dimension"}, "difficulty": {"name": "dungeon", "level": LEVEL}, "zones": []})
(HERE / "difficulty_v2.with-dungeons.json").write_text(json.dumps(d, indent=2))
