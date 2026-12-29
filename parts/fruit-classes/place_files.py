"""The data half of the places of gear: where the armor of the Races mod drops, late recipes, names, and what the removed copies were used for.
The numbers are in places/ (gen.py, GearPlaces.java). gear_files.py calls loot(), make_files.py calls write() and relic_mission()."""
import json, zipfile
from pathlib import Path
here = Path(__file__).parent.resolve()
DATA, TEXTS = "config/openloader/data/fruit_classes/data", "config/openloader/resources/fruit_classes/assets"
RACES = "elementary_races:"
# act: the sets of the Races mod that drop in it. They had models but no source.
RACE_SETS = {1: ["explorer", "watcher"], 2: ["shaman", "knight"], 3: ["fairy", "coral_warrior", "coral_assassin"], 4: ["coral_archer", "aquatic"],
             5: ["assassin", "paladin"], 6: ["coral_king", "sentinel"]}
RACE_NAMES = dict(explorer="Oakpath", watcher="Wayfarer", shaman="Clan Voice", knight="Dawn Oath", fairy="Starlight", coral_warrior="Coral Guard", coral_assassin="Coral Assassin",
                  coral_archer="Coral Archer", aquatic="Reef Keeper", assassin="Sage Shadow", paladin="Coral Paladin", coral_king="Coral King", sentinel="Crimson Sentinel")
RACE_SHARE = 1500   # of a list's weight, next to about 4000 for class armor
IGNITIUM, STORM, TEAR = "cataclysm:ignitium_ingot", "cataclysm:essence_of_the_storm", "cataclysm:lacrima"   # from Ignis and Scylla in Act 6
LATE = {  # dragon gear: the pattern with one place (N) for a drop of an Act 6 boss
    "dragonlord_helmet": (["TNT", "SAS", "   "], IGNITIUM), "dragonlord_chestplate": (["A A", "SHS", "WNW"], IGNITIUM), "dragonlord_leggings": (["ANA", "W W", "S S"], IGNITIUM),
    "dragonlord_boots": (["A A", "TNT", "   "], IGNITIUM), "dragonlord_sword": (["  T", "AI ", "NA "], IGNITIUM),
    "blood_tempest_helmet": ([" W ", "SCS", " N "], TEAR), "blood_tempest_chestplate": (["W W", "HNH", "CSC"], STORM), "blood_tempest_leggings": (["CNC", "H H", "S S"], TEAR),
    "blood_tempest_boots": (["C C", "SNS", "   "], TEAR), "blood_tempest_katana": (["  T", "CT ", "NC "], STORM)}
RUNIC = {"claymore": "paladins:netherite_claymore", "greathammer": "paladins:netherite_great_hammer", "glaive": "rogues:netherite_glaive",
         "spear": "archers:netherite_spear", "rapier": "bards_rpg:netherite_rapier"}   # Simply Swords' own netherite ones are gone
DROPS = {"void_gem": ("legendary_monsters:void_gem", 2, 1, "legendary_monsters:entities/withered_abomination"),   # item, count, chance, loot list. Two make the Void Sword
         "goblins_prototype": ("goblins_tyranny:goblins_prototype_chestplate", 1, 0.25, "goblins_tyranny:chests/treasure"),
         "goblins_prototype_engineer": ("goblins_tyranny:goblins_prototype_chestplate", 1, 0.15, "goblins_tyranny:chests/engineer")}
DEAD_SET_BONUS = {"archers_expansion:polar_stalker": ("ranged_weapon:damage", 0.05), "armory_rpgs:justicar": ("minecraft:generic.attack_damage", 0.05),
                  "forcemaster_rpg:billporon": ("minecraft:generic.attack_speed", 0.05)}   # two pieces gave magic power


def race_items():
    known = json.loads((here / "places/stats.json").read_text())
    piece = lambda item: item.split(":")[1].rsplit("_", 1)[0]
    return {act: [i for i in known if i.startswith(RACES) and piece(i) in sets] for act, sets in RACE_SETS.items()}


def loot(lists, tags):
    acts = json.loads((here.parent / "loot/table-acts.json").read_text())
    pieces = race_items()
    for table, pool in lists["injectors"].items():
        place = acts.get(table)
        if not place or place["kind"] not in ("treasure", "boss", "gate"): continue
        enchant = next((e["enchant"] for e in pool["entries"] if "enchant" in e), {"min_power": 20, "max_power": 36, "allow_treasure": True})
        pool["entries"] += [{"id": i, "weight": round(RACE_SHARE / len(pieces[place["act"]])), "enchant": enchant} for i in pieces[place["act"]]]
    # a list with nothing left in it would be a roll for nothing
    empty = {f"#{tag}" for tag, items in tags.items() if not items}
    for group in (lists["injectors"], lists["regex_injectors"]):
        for table, pool in list(group.items()):
            pool["entries"] = [e for e in pool["entries"] if e.get("id") not in empty]
            if not pool["entries"]: del group[table]
    lists["fallback"]["entries"] = [e for e in lists["fallback"]["entries"] if not {i["id"] for i in e["items"]} <= empty]


def set_bonus(mod, armor):
    changed = DEAD_SET_BONUS.get(f"{mod}:{armor['name']}")
    if changed: armor["bonuses"][0]["attributes"]["modifiers"][0] |= dict(zip(("type", "amount"), changed), operation="add_multiplied_base")


def write(put, base):
    read = {}
    for jar in (base / "mods").glob("*.jar"):
        z = zipfile.ZipFile(jar)
        for n in z.namelist():
            if n.startswith(("data/saintsdragons/recipes/", "data/simplyswords/recipes/runic_", "data/monsterexpansion/recipes/guidebook", "data/epicpaladins/recipes/arclight_sword_s")) and n.endswith(".json"):
                read[n[5:-5]] = json.loads(z.read(n))
    def recipe(name, change):
        data = read[name]; change(data); put(f"{DATA}/{name}.json", json.dumps(data))
    for item, (pattern, drop) in LATE.items():
        def late(r):
            r["pattern"] = pattern; r["key"]["N"] = {"item": drop}
            r["key"] = {k: v for k, v in r["key"].items() if k in "".join(pattern)}
        recipe(f"saintsdragons/recipes/{item}", late)
    recipe("epicpaladins/recipes/arclight_sword_smithing", lambda r: r.update(addition={"item": IGNITIUM}))   # makes the Angel Sword
    for kind, item in RUNIC.items(): recipe(f"simplyswords/recipes/runic_{kind}", lambda r: r.update(base={"item": item}))
    for name in ("guidebook", "guidebook_crafting"):
        recipe(f"monsterexpansion/recipes/{name}", lambda r: r["key"].update(M={"item": "minecraft:wooden_axe"}, P={"item": "minecraft:wooden_shovel"}))
    # A piece of a race set can be recut into another piece of that set, so two of the same are not a waste
    for items in race_items().values():
        for item in items:
            same = [{"item": i} for i in items if i != item and i.rsplit("_", 1)[0] == item.rsplit("_", 1)[0]]
            put(f"{DATA}/oathfall/recipes/recut/{item.split(':')[1]}.json", json.dumps({"type": "minecraft:stonecutting", "ingredient": same, "result": item, "count": 1}))
    for name, (item, count, chance, table) in DROPS.items():
        entry = {"type": "minecraft:item", "name": item, "functions": [{"function": "minecraft:set_count", "count": count}]}
        put(f"{DATA}/oathfall/loot_tables/{name}.json", json.dumps({"type": "minecraft:generic", "pools": [
            {"rolls": 1, "entries": [entry], "conditions": [{"condition": "minecraft:random_chance", "chance": chance}]}]}))
        put(f"{DATA}/oathfall/loot_modifiers/{name}.json", json.dumps({"type": "sophisticatedbackpacks:inject_loot", "conditions": [
            {"condition": "forge:loot_table_id", "loot_table_id": table}], "loot_table": f"oathfall:{name}", "loot_table_to_inject_into": table}))
    put(f"{DATA}/forge/loot_modifiers/global_loot_modifiers.json", json.dumps({"replace": False, "entries": [f"oathfall:{name}" for name in DROPS]}))
    names = {f"item.elementary_races.{s}_{p}": f"{name} {p.capitalize()}" for s, name in RACE_NAMES.items() for p in ("helmet", "chestplate", "leggings", "boots")}
    put(f"{TEXTS}/elementary_races/lang/en_us.json", json.dumps(names | {"item.elementary_races.sentinel_lance": "Crimson Sentinel Lance"}, indent=1))


RELIC_MISSION = '''		{
			id: "6C2F41B7D09E5A13"
			title: "Something in there is awake"
			icon: "simplyswords:decaying_relic"
			x: 7.5d
			y: 2.5d
			shape: "rsquare"
			description: [
				"Smelt unique weapons you do not need, or their gems, into Empowered Remnants. Three of them, with iron and glass, make a &bContained Remnant&r."
				""
				"Carry it through the &5End&r together with a &bRunic Tablet&r and it becomes one of three things: a Dormant Relic, an Enigma or a &bDecaying Relic&r."
				""
				"The Decaying Relic can change once more, in the deep dark. Keep it with you and choose how:"
				"Stand on a &3sculk sensor&r for the Magiblade."
				"Stay in the &3Darkness&r of a shrieker for the Magispear."
				"Get hit by the &3Warden's scream&r and live for the Magiscythe."
			]
			dependencies: [
				"0BDB247A2A76E166"
			]
			tasks: [
				{
					id: "6C2F41B7D09E5A14"
					type: "item"
					item: "simplyswords:contained_remnant"
					count: 1L
				}
			]
			rewards: [
				{
					id: "6C2F41B7D09E5A15"
					type: "item"
					item: "simplyswords:runic_tablet"
					count: 1
				}
				{
					id: "6C2F41B7D09E5A16"
					type: "item"
					item: "kubejs:oath_coin"
					count: 6
				}
			]
		}
'''


def relic_mission(chapter):
    return chapter.replace("\tquests: [\n", "\tquests: [\n" + RELIC_MISSION, 1)
