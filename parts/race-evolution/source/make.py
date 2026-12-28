"""Writes the data pack: recipes for a lost relic or altar, and the advancement behind the last mission. Usage: python3 make.py"""
import json, pathlib, shutil
OUT = pathlib.Path(__file__).resolve().parent.parent / "config/openloader/data/race_evolution"
# one ingredient per race, the same one the mod uses for the race's own book (paper for humans)
TOKEN = {"human": "paper", "elf": "oak_leaves", "dwarf": "cobblestone", "orc": "flint", "giant": "lapis_lazuli", "tiefling": "blaze_powder",
         "fairy": "glowstone_dust", "triton": "prismarine_shard", "lupine": "bone", "faun": "wheat"}
shutil.rmtree(OUT, ignore_errors=True)
def write(path, data):
    f = OUT / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(data, indent=1) + "\n")
write("pack.mcmeta", {"pack": {"pack_format": 15, "description": "Evolving a race: spare relics and altars"}})
NS = "data/rpgpack_race_evolution"
for race, token in TOKEN.items():
    key = {"B": {"item": "block_factorys_bosses:dragon_bone"}, "T": {"item": "minecraft:" + token}, "A": {"item": "minecraft:amethyst_block"}}
    write(f"{NS}/recipes/{race}_relic.json", {"type": "minecraft:crafting_shaped", "category": "misc", "pattern": ["BTB", "TAT", "BTB"], "key": key,
          "result": {"item": f"elementary_races:{race}_relic"}})
    write(f"{NS}/recipes/{race}_ritual_altar.json", {"type": "minecraft:crafting_shaped", "category": "misc", "pattern": ["BTB", "GAG", "OOO"],
          "key": key | {"G": {"item": "minecraft:gold_block"}, "O": {"item": "minecraft:obsidian"}}, "result": {"item": f"elementary_races:{race}_ritual_altar"}})
did = lambda r: {"trigger": "minecraft:tick", "conditions": {"player": [{"condition": "minecraft:entity_properties", "entity": "this",
      "predicate": {"type_specific": {"type": "player", "advancements": {f"elementary_races:relics/consecrated_{r}": True}}}}]}}
write(f"{NS}/advancements/consecrated.json", {"criteria": {r: did(r) for r in TOKEN}, "requirements": [list(TOKEN)]})
