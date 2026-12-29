"""Makes the files of the fruit version, as an overlay on the released pack.
Usage: python3 make_files.py <server folder of the release> <built oathfall-fruits jar> <out folder> [more jars]
Run gen.py and then parts/quests/build_quests.py first."""
import json, re, shutil, subprocess, sys, zipfile
from pathlib import Path
here = Path(__file__).parent.resolve()
base, jar, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
quests = here.parent / "quests"
BOOK = "config/ftbquests/quests"
shutil.rmtree(out, ignore_errors=True)

def put(rel, text):
    f = out / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)

def block(text, title):
    """Start and end of the mission with this title in a chapter."""
    i = text.index(f'title: "{title}"')
    return text.rindex("\n\t\t{\n", 0, i) + 1, text.index("\n\t\t}", i) + 4

def mission(src, name, change):
    a, b = block(src, name)
    q = src[a:b]
    for key in ("title", "icon", "subtitle"):
        if key in change: q = re.sub(rf'^\t\t\t{key}: ".*"$', lambda m: f'\t\t\t{key}: {json.dumps(change[key])}', q, count=1, flags=re.M)
    lines = "".join(f"\t\t\t\t{json.dumps(l)}\n" for l in change["text"])
    q = re.sub(r"description: \[\n.*?\n\t\t\t\]", lambda m: f"description: [\n{lines}\t\t\t]", q, count=1, flags=re.S)
    task_id = re.search(r'tasks: \[\n\t\t\t\t\{\n\t\t\t\t\tid: "(\w+)"', q)[1]   # saved progress hangs on this id
    body = "".join(f"\t\t\t\t\t{k}: {json.dumps(v)}\n" for k, v in change["task"].items())
    q = re.sub(r"tasks: \[\n.*?\n\t\t\t\]", lambda m: f'tasks: [\n\t\t\t\t{{\n\t\t\t\t\tid: "{task_id}"\n{body}\t\t\t\t}}\n\t\t\t]', q, count=1, flags=re.S)
    return src[:a] + q + src[b:]

def good(src, name, title, item, count, old, price, lines):
    """Another good on a shelf of the shop. The ids stay, saved progress hangs on them."""
    a, b = block(src, name)
    q = src[a:b].replace(f'title: "{name}"', f'title: "{title}"').replace(f'"{old} coins"', f'"{price} coins"').replace(f'"Pay {old} coins"', f'"Pay {price} coins"')
    q = q.replace(f"count: {old}L", f"count: {price}L")
    q = re.sub(r'^\t\t\ticon: ".*"$', f'\t\t\ticon: "{item}"', q, count=1, flags=re.M)
    q = re.sub(r'\t\t\t\t"You choose one of \d+\."\n\t\t\t\t""\n', lambda m: "".join(f"\t\t\t\t{json.dumps(l)}\n" for l in lines), q)
    q = re.sub(r'type: "choice"\n.*?table_id: \d+L\n', f'type: "item"\n\t\t\t\t\titem: "{item}"\n\t\t\t\t\tcount: {count}\n', q, flags=re.S)
    return src[:a] + q + src[b:]

SWAP = [(r'"(?:runes|more_rpg_classes):\w+_stone"', '"minecraft:experience_bottle"'),
        (r'"runes:\w+_rune_pouch"', '"minecraft:golden_apple"'),
        (r"skill_tree_rpgs:class_skills", "skill_tree_rpgs:weapon_skills"),
        (r"1 (?:class|weapon) skill point", "1 mastery point"),
        (r"runes of your choice", "experience bottles"),
        (r"for your spell table", "for better tools"),
        (r"Press &eR&r to roar", "Press &eY&r to roar"),   # R charges the fruit
        (r"your spells, and your wings", "your fruit's moves, and your wings")]

GONE = set(json.loads((here / "source/oathfall-fruits/resources/oathfall_fruits/removed.json").read_text()))

def without_gone(text):
    """Takes the removed mage gear out of a reward table, and picks a new icon if the old one went."""
    text = re.sub(r'\n\t\t\{\n(?:\t\t\t.*\n)*?\t\t\}', lambda m: "" if set(re.findall(r'"([a-z0-9_]+:[a-z0-9_]+)"', m[0])) & GONE else m[0], text)
    left = re.search(r'item: "([^"]+)"', text)
    return re.sub(r'(?m)^(\ticon: )"([^"]+)"', lambda m: f'{m[1]}"{left[1]}"' if left and m[2] in GONE else m[0], text)

for f in sorted((base / BOOK).rglob("*.snbt")):
    rel = f.relative_to(base); old = text = f.read_text()
    for a, b in SWAP: text = re.sub(a, b, text)
    if f.parent.name == "reward_tables": text = without_gone(text)
    if f.name == "getting_started.snbt":
        text = mission(text, "Choose your path", dict(title="Choose your fruit", icon="minecraft:golden_apple", subtitle="Your fruit is your class",
            text=["A menu with the thirteen fruits opens when you arrive. Your fruit is your class for the whole journey.",
                  "", "The number keys are your moves, as many as you have earned. The others still pick what you hold, and so does the mouse wheel. Hold &eR&r to charge energy. &eZ&r locks on to an enemy. &eX&r switches the fruit off and on.",
                  "", "You start with two moves. Every two different bosses give you one more, and a complete fruit brings its own weapon."],
            task={"type": "advancement", "title": "Choose a fruit", "icon": "minecraft:golden_apple", "advancement": "oathfall:fruit_chosen", "criterion": ""}))
    if f.name == "shop.snbt":   # the two goods that were runes
        text = good(text, "32 experience bottles", "5 altar keys", "spmovesets:gacha_fruta_key", 5, 4, 12,
                    ["Draw new fruits at an altar, then eat the one you want.", "Your earned moves stay. The other fruits you carry wither.", ""])
        text = good(text, "64 experience bottles", "8 experience bottles", "minecraft:experience_bottle", 8, 8, 8, [])
        text = text.replace("textures/market_2.png", "textures/market_3.png")
    if f.name == "act_1_side.snbt":
        text = mission(text, "Runes for your spells", dict(title="Know your fruit", icon="minecraft:experience_bottle",
            text=["When you press a move key, a line above the hotbar says how it works: press once, hold, or press again.",
                  "", "Try each of your moves once on a zombie, then tick this."],
            task={"type": "checkmark", "title": "I tried my moves"}))
    if text != old: put(rel, text)

# The new tab, its group and the compass places come from the quest sources
for rel in (f"{BOOK}/chapters/fruit_bosses.snbt", f"{BOOK}/chapter_groups.snbt"): put(rel, (quests / rel).read_text())
compass = (base / "kubejs/server_scripts/quest_compass.js").read_text()
built = (quests / "kubejs/server_scripts/quest_compass.js").read_text()
places = json.JSONDecoder().raw_decode(built[built.index("const QUEST_PLACES = ") + 21:])[0]
extra = "".join(f"  {json.dumps(k)}: {json.dumps(v)},\n" for k, v in places.items() if k.startswith("fruit_"))
put("kubejs/server_scripts/quest_compass.js", compass.replace("const QUEST_PLACES = {\n", "const QUEST_PLACES = {\n" + extra, 1))
put("kubejs/server_scripts/safe_start.js", (here / "kubejs/server_scripts/safe_start.js").read_text())
shop = "config/openloader/resources/shop/assets/rpgpack_shop/textures/market_3.png"   # market_2 with the price of the keys
(out / shop).parent.mkdir(parents=True, exist_ok=True); shutil.copy(here / "market_3.png", out / shop)
shutil.copy(base / (shop.replace("market_3", "market_2") + ".mcmeta"), out / (shop + ".mcmeta"))
put("kubejs/server_scripts/oathfall_fruits.js", (here / "kubejs/server_scripts/oathfall_fruits.js").read_text())

# The class skill tree and the spell scrolls go
pack = "config/openloader/data/fruit_classes"
put(f"{pack}/pack.mcmeta", json.dumps({"pack": {"pack_format": 15, "description": "Fruit classes"}}))
put(f"{pack}/data/skill_tree_rpgs/puffish_skills/config.json", json.dumps({"version": 3, "categories": ["weapon_skills"]}))
put(f"{pack}/data/oathfall/advancements/fruit_chosen.json", json.dumps({"criteria": {"chosen": {"trigger": "minecraft:impossible"}}}))
scrolls = json.loads((base / "config/rpg_series/loot_scrolls_v2.json").read_text())
scrolls["injectors"] = {}
put("config/rpg_series/loot_scrolls_v2.json", json.dumps(scrolls, indent=1))
# Arenas closer together and in more kinds of land, so a mission is not thousands of blocks away
ARENAS = {"mimo": "swamp dark_forest forest", "oni_taiko": "flower_forest meadow plains", "ronin_bruma": "sparse_jungle mangrove_swamp", "kitsune_niebla": "taiga",
          "rey_liche": "forest", "asura_choque": "savanna", "dama_ventisca": "snowy_plains snowy_taiga", "cubo_vacio": "sunflower_plains",
          "monje_vacio": "windswept_hills forest plains",
          "ofanim": "stony_peaks snowy_slopes meadow", "serafin_caido": "forest", "leviatan": "badlands savanna", "tejedora_estrellas": "snowy_plains meadow"}
mod = zipfile.ZipFile(next((base / "mods").glob("spmovesets*.jar")))
for n in mod.namelist():
    if not n.startswith("data/spmovesets/worldgen/structure_set/arena_"): continue
    data = json.loads(mod.read(n)); data["placement"] |= {"spacing": 22, "separation": 8}
    put(f"{pack}/{n}", json.dumps(data))
for name, biomes in ARENAS.items():
    put(f"{pack}/data/spmovesets/tags/worldgen/biome/has_structure/arena_{name}.json", json.dumps({"replace": False, "values": ["minecraft:" + b for b in biomes.split()]}))
# The weapon skill tree is nearly all spells, which are off. Its points buy plain strength in a tree of our own instead.
tree = "data/skill_tree_rpgs/puffish_skills/categories/weapon_skills"
MASTERY = [  # id, title, what it says, icon, attribute, operation, value
    ("power", "Power", "+1 attack damage. Your fruit's moves grow with it.", "blaze_powder", "generic.attack_damage", "addition", 1),
    ("vigor", "Vigor", "+1 heart.", "golden_apple", "generic.max_health", "addition", 2),
    ("guard", "Guard", "+1 armor.", "iron_chestplate", "generic.armor", "addition", 1),
    ("grit", "Grit", "+1 armor toughness.", "netherite_ingot", "generic.armor_toughness", "addition", 1),
    ("swift", "Swift", "3% faster.", "feather", "generic.movement_speed", "multiply_base", 0.03),
    ("steady", "Steady", "Pushed around 10% less.", "anvil", "generic.knockback_resistance", "addition", 0.1)]
definitions, skills, links = {}, {}, []
for column, (key, title, about, icon, attribute, operation, value) in enumerate(MASTERY):
    definitions["fruit_" + key] = {"title": title, "description": about, "icon": {"type": "item", "data": {"item": "minecraft:" + icon}},
        "rewards": [{"type": "puffish_skills:attribute", "data": {"attribute": attribute, "operation": operation, "value": value}}]}
    for step in range(3):
        skills[f"{key}_{step}"] = {"definition": "fruit_" + key, "x": column * 48, "y": step * 48} | ({"root": True} if step == 0 else {})
        if step: links.append([f"{key}_{step - 1}", f"{key}_{step}"])
category = json.loads(zipfile.ZipFile(next((base / "mods").glob("skill_tree*.jar"))).read(f"{tree}/category.json"))
category |= {"title": "Fruit Mastery", "spent_points_limit": 18, "icon": {"type": "item", "data": {"item": "minecraft:golden_apple"}}}
for name, data in (("category", category), ("definitions", definitions), ("skills", skills), ("connections", {"normal": {"bidirectional": links}})):
    put(f"{pack}/{tree}/{name}.json", json.dumps(data))
# What only served spells cannot be made any more
put("kubejs/server_scripts/oathfall_no_spell_items.js", (here / "kubejs/server_scripts/oathfall_no_spell_items.js").read_text())
# The mage gear goes: no crafting (the script), no loot or trades (our jar), not in the item list, and no magic power
# on the other armor that only had it for staffs
put("kubejs/server_scripts/oathfall_removed_gear.js", (here / "kubejs/server_scripts/oathfall_removed_gear.js").read_text())
put("kubejs/client_scripts/oathfall_removed_gear.js", f"const HIDDEN_GEAR = {json.dumps(sorted(GONE))}\nJEIEvents.hideItems(event => HIDDEN_GEAR.forEach(id => event.hide(id)))\n")
put("config/openloader/data/wizard_armor/data/rpgpack_wizard_armor/item_attributes/armor.json", "{}")

# Over-the-shoulder camera: the player turns with the camera and the crosshair marks where a move will really go
if len(sys.argv) > 4: put("config/shouldersurfing-client.toml", (here / "config/shouldersurfing-client.toml").read_text())
put("config/spmovesets_balance.json", (here / "config/spmovesets_balance.json").read_text())
# The keys: this file is for new game folders, the add-on jar moves the keys of older ones
subprocess.run([sys.executable, here.parent.parent / "balance/keybindings.py", out / "config"], check=True)
(out / "mods").mkdir(parents=True); shutil.copy(jar, out / "mods/oathfall-fruits-0.2.0.jar")
for extra in sys.argv[4:]: shutil.copy(extra, out / "mods")   # Shoulder Surfing (MIT), the over-the-shoulder camera
print("\n".join(sorted(str(f.relative_to(out)) for f in out.rglob("*") if f.is_file())))
