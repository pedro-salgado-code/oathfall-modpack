"""Lists the mage gear that the fruit version takes away. Usage: python3 gen_removed.py <server folder of the release>
Writes the list into our jar (loot and villagers) and the script for recipes and loot lists, and nothing else: make_files.py reads it too."""
import json, re, sys, zipfile
from pathlib import Path
here = Path(__file__).parent
PIECE = r"_(head|chest|legs|feet)"
RULES = {  # mod: what goes
    "wizards": rf"(^|_)(wand|staff)(_|$)|_robe{PIECE}$",
    "elemental_wizards_rpg": rf"^(wand|staff|unique_staff)_|{PIECE}$",
    "paladins": rf"(wand|_staff)$|(priest|prior)_robe{PIECE}$",
    "druids": rf"^(wand|staff)_|_armor{PIECE}$",
    "arsenal": r"^unique_staff_",
    "bards_rpg": rf"(^|_)(lute|lyre)(_|$)|_garb{PIECE}$",
    "armory_rpgs": rf"_robe{PIECE}$",
    "runes": r".",   # spells are off, so runes and their pouches do nothing
    "more_rpg_classes": r"_stone$",
}
ids = set()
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
    "// Written by parts/fruit-classes/gen_removed.py: mage gear cannot be crafted, upgraded or reforged into.\n"
    f"const REMOVED_GEAR = {json.dumps(ids)}\n"
    "ServerEvents.recipes(event => { REMOVED_GEAR.forEach(id => event.remove({ output: id })) })\n"
    "// Out of the loot lists too, so that a roll never lands on it and comes up empty\n"
    f"const LOOT_LISTS = {json.dumps(lists)}\n"
    "ServerEvents.tags('item', event => LOOT_LISTS.forEach(tag => event.remove(tag, REMOVED_GEAR)))\n")
print(len(ids), {mod: sum(i.startswith(mod + ":") for i in ids) for mod in RULES})
