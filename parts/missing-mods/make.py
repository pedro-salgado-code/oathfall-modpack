"""Writes the settings for the added mods. Usage: make.py <folder of the pack that holds config/>
Everything goes in its own data pack (rpgpack_newmods), so balance.py never overwrites it."""
import json, sys, pathlib
root = pathlib.Path(sys.argv[1]) / "config"
pack = "openloader/data/rpgpack_newmods/"
def put(p, d):
    p = root / p; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(d if isinstance(d, str) else json.dumps(d, indent=1))
put(pack + "pack.mcmeta", {"pack": {"pack_format": 15, "description": "Settings for the added mods"}})

# class bonuses, percent for a full set, same scale as SETS in balance.py
S = {"melee": "minecraft:generic.attack_damage", "speed": "minecraft:generic.attack_speed", "ranged": "ranged_weapon:damage",
     **{k: "spell_power:" + k for k in "arcane fire frost healing lightning soul air water earth nature".split()}}
SETS = {
 "epicpaladins:assassin": dict(melee=6, speed=6), "epicpaladins:knight": dict(melee=7, healing=35),
 "gears_of_valor:woodland_spirit": dict(ranged=14, nature=45),
 "gears_of_valor:paladin": dict(melee=10, healing=65), "gears_of_valor:arismas_awakening": dict(melee=8, arcane=70),
 "epicpaladins:arclight": dict(melee=11, lightning=75), "epicpaladins:bloodstone": dict(melee=14, fire=55),
 "epicpaladins:cryorium": dict(melee=10, frost=80), "epicpaladins:moonlight": dict(ranged=22, arcane=75),
 "epicpaladins:jade": dict(earth=80, nature=80), "epicpaladins:sculk": dict(melee=12, soul=80),
 "gears_of_valor:reapers_embrace": dict(melee=14, soul=80),
 "epicpaladins:angel": dict(melee=16, healing=95, lightning=80),
}
SLOTS = dict(helmet="head", chestplate="chest", leggings="legs", boots="feet")
put(pack + "data/rpgpack_newmods/item_attributes/armor.json", {
    f"{s}_{p}": {"equipment_slots": {slot: [{"attribute": S[k], "operation": "multiply_base", "action": "add", "amount": round(v / 400, 4)} for k, v in b.items()]}}
    for s, b in SETS.items() for p, slot in SLOTS.items()})

# recipes
def shaped(mod, name, pattern, result, **key):
    put(pack + f"data/{mod}/recipes/{name}.json", {"type": "minecraft:crafting_shaped", "pattern": pattern, "key": {k: {"item": v} for k, v in key.items()}, "result": {"item": result, "count": 1}})
G = "gears_of_valor"
wood = dict(T=G + ":tainted_iron", D="minecraft:diamond")
soul = dict(S=G + ":soulinite", N="minecraft:netherite_ingot", U=G + ":unseen_soul")
for short, piece, w, r in (("helm", "helmet", ["TTT", "TDT"], ["SSS", "SNS", " U "]),
                           ("chest", "chestplate", ["T T", "TDT", "TTT"], ["SUS", "SNS", "SSS"]),
                           ("leggings", "leggings", ["TTT", "TDT", "T T"], ["SSS", "SNS", "SUS"]),
                           ("boots", "boots", ["TDT", "T T"], ["S S", "SNS", " U "])):
    shaped(G, "woodland_spirit_" + short, w, f"{G}:woodland_spirit_{piece}", **wood)
    shaped(G, "reaper_" + short, r, f"{G}:reapers_embrace_{piece}", **soul)
    put(pack + f"data/epicpaladins/recipes/angel_{piece}.json", {"type": "minecraft:smithing_transform", "template": {"item": "epicpaladins:arclight_template"}, "base": {"item": f"epicpaladins:arclight_{piece}"}, "addition": {"item": "cataclysm:ignitium_ingot"}, "result": {"item": f"epicpaladins:angel_{piece}"}})
put(pack + "data/epicpaladins/recipes/steel_template_crafting.json", {"type": "minecraft:crafting_shaped", "pattern": ["#T#", "#N#", "###"], "key": {"#": {"tag": "forge:ingots/steel"}, "N": {"item": "minecraft:cobblestone"}, "T": {"item": "minecraft:iron_block"}}, "result": {"item": "epicpaladins:steel_template"}})

# five new ores were as common as the vanilla ones, now half
for mod, ore, low in ((G, "fallen", {"absolute": -64}), (G, "soulinite", {"absolute": -64}), *(("epicpaladins", o, {"absolute": -64}) for o in ("arclight", "bloodstone", "cryorium"))):
    put(pack + f"data/{mod}/worldgen/placed_feature/{ore}_ore_placed.json", {"feature": f"{mod}:{ore}_ore", "placement": [{"type": "minecraft:count", "count": 2}, {"type": "minecraft:in_square"}, {"type": "minecraft:height_range", "height": {"type": "minecraft:uniform", "min_inclusive": low, "max_inclusive": {"absolute": 30}}}, {"type": "minecraft:biome"}]})
