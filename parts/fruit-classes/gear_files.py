"""The data half of the gear that was for mages and is now for fruits. The numbers of jewelry and relics are in FruitGear.java.
make_files.py calls write()."""
import json, zipfile
from pathlib import Path
here = Path(__file__).parent.resolve()
DATA, TEXTS = "config/openloader/data/fruit_classes", "config/openloader/resources/fruit_classes"
SCHOOLS = {"arcane": ("nita", "ope"), "fire": ("pyro", "sonna"), "frost": ("nowy", "darky"), "healing": ("goddy", "lectro"),   # as in FruitGear
           "water": ("nebu",), "air": ("fryda",), "earth": ("atsu", "zyra"), "nature": ("vita",)}
SET_BONUS = 0.15   # fruit power for a whole armor set, where its bonus improved a class spell


def orb_texts():
    out = {}
    for school, fruits in SCHOOLS.items():
        name = " and ".join(f.capitalize() for f in fruits)
        effect = f"relics_rpgs.medium_{school}_power"
        out[f"effect.{effect}"] = f"{name} Power"
        out[f"effect.{effect}.description"] = f"{name} moves hit harder."
        out[f"spell.relics_rpgs.medium_use_{school}_power.description"] = (
            f"Use: Increases {name} power by {{effect|relics_rpgs:medium_{school}_power|0|oathfall_fruits:{fruits[0]}_power}} for {{effect_duration}} seconds.")
    return out


def relic(spell, name):
    """Two relics waited for healing spells. They now answer to fruit hits and to getting hurt."""
    if name == "greater_perk_healing_cleanse":
        spell["passive"]["triggers"] = [{"type": "SPELL_IMPACT_SPECIFIC", "chance": 0.2, "target_override": "CASTER", "impact": {"impact_type": "DAMAGE"},
                                         "caster_conditions": [{"entity_predicate_id": "spell_engine:has_bad_effect"}]}]
    else:
        spell["passive"]["triggers"] = [{"type": "DAMAGE_TAKEN", "target_override": "CASTER", "caster_conditions": [{"health_percent_below": 0.5}]}]
    return spell


def write(put, base, gone):
    put(f"{TEXTS}/pack.mcmeta", json.dumps({"pack": {"pack_format": 15, "description": "Texts of the fruit gear"}}))
    texts = json.loads((here / "gear/texts.json").read_text()) | orb_texts()
    put(f"{TEXTS}/assets/relics_rpgs/lang/en_us.json", json.dumps(texts, indent=1))
    for jar in sorted((base / "mods").glob("*.jar")):
        z = zipfile.ZipFile(jar)
        for n in z.namelist():
            path = n.split("/")
            if path[0] != "data" or not n.endswith(".json"): continue
            if path[1:3] == ["relics_rpgs", "spell"] and path[-1][:-5] in ("greater_perk_healing_cleanse", "greater_perk_heal_danger"):
                put(f"{DATA}/{n}", json.dumps(relic(json.loads(z.read(n)), path[-1][:-5])))
            if path[2:3] == ["equipment_set"]:
                armor = json.loads(z.read(n))
                if set(armor["items"]) & gone: continue
                for bonus in armor["bonuses"]:
                    if bonus.pop("spells", None):
                        bonus["attributes"] = {"modifiers": [{"type": "oathfall_fruits:fruit_power", "amount": SET_BONUS, "id": f"{path[1]}:full_set_bonus",
                                                              "operation": "add_multiplied_base", "slot": "armor"}]}
                put(f"{DATA}/{n}", json.dumps(armor))
    # The loot lists: the cached one is what a first start reads, the script takes the gear out of the tags it comes from
    tags = json.loads((base / "config/rpg_series/tag_cache.json").read_text())
    tags["cache"] = {tag: [i for i in items if i not in gone] for tag, items in tags["cache"].items()}
    put("config/rpg_series/tag_cache.json", json.dumps(tags, indent=1))
    loot = json.loads((base / "config/rpg_series/loot_equipment_v2.json").read_text())
    for pool in [*loot["injectors"].values(), *loot["regex_injectors"].values()]:
        pool["entries"] = [e for e in pool["entries"] if e.get("id") not in gone]
    put("config/rpg_series/loot_equipment_v2.json", json.dumps(loot, indent=1))
