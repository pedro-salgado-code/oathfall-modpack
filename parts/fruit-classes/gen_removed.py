"""Lists the gear that the fruit version takes away: mage gear, and weapons that are a worse copy of another one. Usage: python3 gen_removed.py <server folder of the release>
Writes the list into our jar (loot and villagers) and the script for recipes and loot lists, and nothing else: make_files.py reads it too."""
import json, re, sys, zipfile
from pathlib import Path
here = Path(__file__).parent
PIECE = r"_(head|chest|legs|feet)"
RULES = {  # mod: what goes
    "simplyswords": r"^gold_|^(iron|diamond|netherite)_(claymore|greathammer|glaive|spear|rapier)$",   # each has a class weapon of the same name
    "rogues": r"^golden_", "archers": r"^golden_", "berserker_rpg": r"^golden_", "forcemaster_rpg": r"^golden_",   # weaker than iron
    "monsterexpansion": r"^(wooden|stone|iron|golden|diamond|netherite)_(mace|spear)$",
    "aether": r"^candy_cane_sword$",
    "elementary_races": r"^coral_(civilian|artisan)_",   # a villager's clothes
    "wizards": rf"(^|_)(wand|staff)(_|$)|_robe{PIECE}$",
    "elemental_wizards_rpg": rf"^(wand|staff|unique_staff)_|{PIECE}$",
    "paladins": rf"^golden_|(wand|_staff)$|(priest|prior)_robe{PIECE}$",
    "druids": rf"^(wand|staff)_|_armor{PIECE}$",
    "arsenal": r"^unique_staff_",
    "bards_rpg": rf"^golden_|(^|_)(lute|lyre)(_|$)|_garb{PIECE}$",
    "armory_rpgs": rf"_robe{PIECE}$|^conqueror_(forgotten_)?upgrade_crystal$",   # crystals for armor that is gone
    "runes": r".",   # spells are off, so runes and their pouches do nothing
    "more_rpg_classes": r"_stone$|^(warden|virtuoso)_upgrade_crystal$",
}
ids = {"monsterexpansion:test_sword"}   # has no name, so the rules cannot find it
for jar in (Path(sys.argv[1]) / "mods").glob("*.jar"):
    z = zipfile.ZipFile(jar)
    for mod, rule in RULES.items():
        name = f"assets/{mod}/lang/en_us.json"
        if name not in z.namelist(): continue
        for key in json.loads(z.read(name)):
            m = re.fullmatch(rf"item\.{mod}\.([a-z0-9_]+)", key)
            if m and re.search(rule, m[1]): ids.add(f"{mod}:{m[1]}")
ids = sorted(ids)
cache = json.loads((Path(sys.argv[1]) / "config/rpg_series/tag_cache.json").read_text())["cache"]
lists = sorted(tag for tag, items in cache.items() if tag.startswith("rpg_series:loot_") and set(items) & set(ids))
(here / "source/oathfall-fruits/resources/oathfall_fruits").mkdir(exist_ok=True)
(here / "source/oathfall-fruits/resources/oathfall_fruits/removed.json").write_text(json.dumps(ids, indent=1) + "\n")
(here / "kubejs/server_scripts/oathfall_removed_gear.js").write_text(
    "// Written by parts/fruit-classes/gen_removed.py: gear that is gone cannot be crafted, upgraded or reforged into.\n"
    f"const REMOVED_GEAR = {json.dumps(ids)}\n"
    "ServerEvents.recipes(event => { REMOVED_GEAR.forEach(id => event.remove({ output: id })) })\n"
    "// Out of the loot lists too, so that a roll never lands on it and comes up empty\n"
    f"const LOOT_LISTS = {json.dumps(lists)}\n"
    "ServerEvents.tags('item', event => LOOT_LISTS.forEach(tag => event.remove(tag, REMOVED_GEAR)))\n")
print(len(ids), {mod: sum(i.startswith(mod + ":") for i in ids) for mod in RULES})
