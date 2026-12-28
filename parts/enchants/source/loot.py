#!/usr/bin/env python3
"""loot.py <shop part> <loot part>: writes where the power books drop, into ../config/openloader/data/enchants.
The shop part already says which chests and bosses belong to which act, also for places that borrow a list. The books drop in the same places."""
import json, pathlib, shutil, sys
shop, loot = map(pathlib.Path, sys.argv[1:3])
OUT = pathlib.Path(__file__).resolve().parent.parent / "config/openloader/data/enchants"
FIRST_ACT = {"chain_lightning": 1, "ember_step": 1, "frostbite": 2, "battle_rhythm": 2, "maelstrom": 3, "restless_souls": 3, "lifesteal": 4, "last_stand": 4}
CHANCE = {"chest_treasure": 0.06, "drop_boss": 0.25, "gate": 1}
NEW, OLD = 3, 1   # weight of a power in the act that brings it, and later


def write(path, data):
    path = OUT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1) + "\n")


def book(power, act):
    return {"type": "minecraft:item", "name": "minecraft:book", "weight": NEW if FIRST_ACT[power] == act else OLD,
            "functions": [{"function": "minecraft:set_enchantments", "enchantments": {f"oathfall_enchants:{power}": 1}}]}


shutil.rmtree(OUT, ignore_errors=True)
write("pack.mcmeta", {"pack": {"description": "Oathfall Enchantments: where the books drop", "pack_format": 15}})
for act in range(1, 7):
    for kind, chance in CHANCE.items():
        write(f"data/oathfall_enchants/loot_tables/books/act_{act}_{kind}.json", {"type": "minecraft:generic", "pools": [
            {"rolls": 1, "conditions": [{"condition": "minecraft:random_chance", "chance": chance}] if chance < 1 else [], "entries": [book(p, act) for p, a in FIRST_ACT.items() if a <= act]}]})

names = []
def modifier(name, act, kind, conditions):
    names.append(f"oathfall_enchants:{name}")
    write(f"data/oathfall_enchants/loot_modifiers/{name}.json", {"type": "sophisticatedbackpacks:inject_loot", "conditions": conditions,
          "loot_table": f"oathfall_enchants:books/act_{act}_{kind}", "loot_table_to_inject_into": "minecraft:empty"})

for f in sorted((shop / "config/openloader/data/shop/data/rpgpack_shop/loot_modifiers").glob("*.json")):
    coins = json.loads(f.read_text())
    _, act, kind = coins["loot_table"].split("/")[1].split("_", 2)
    if kind in CHANCE:
        modifier(f.stem, act, kind, coins["conditions"])
for table, v in json.loads((loot / "table-acts.json").read_text()).items():
    if v["kind"] == "gate":
        modifier(f"act_{v['act']}_gate", v["act"], "gate", [{"condition": "forge:loot_table_id", "loot_table_id": table}, {"condition": "minecraft:killed_by_player"}])
write("data/forge/loot_modifiers/global_loot_modifiers.json", {"replace": False, "entries": names})
print(len(names), "loot changes")
