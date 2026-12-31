"""Makes the files of the fruit version, as an overlay on the released pack.
Usage: python3 make_files.py <server folder of the release> <parts folder with the zips> <built oathfall-fruits jar> <out folder> [more jars]
Run gen.py and then parts/quests/build_quests.py first."""
import json, re, shutil, subprocess, sys, tomllib, zipfile
from pathlib import Path
import gear_files, place_files, waiting
here = Path(__file__).parent.resolve()
release, parts, jar, out = map(Path, sys.argv[1:5])
quests = here.parent / "quests"
VERSION = re.search(r'^version="(.+)"', (here / "source/oathfall-fruits/resources/META-INF/mods.toml").read_text(), re.M)[1]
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
    for key, value in change.get("place", {}).items(): q = re.sub(rf"^\t\t\t{key}: .*$", f"\t\t\t{key}: {value}d", q, count=1, flags=re.M)
    if "after" in change: q = re.sub(r"dependencies: \[\n.*?\n\t\t\t\]", f'dependencies: [\n\t\t\t\t"{change["after"]}"\n\t\t\t]', q, count=1, flags=re.S)
    if "rewards" in change: q = re.sub(r"rewards: \[\n.*?\n\t\t\t\]", lambda m: f"rewards: [\n{rewards(change['rewards'])}\t\t\t]", q, count=1, flags=re.S)
    return src[:a] + q + src[b:]

KEY = "spmovesets:gacha_fruta_key"
FRUIT_GEMS = ("topaz", "citrine", "tanzanite", "aquamarine", "peridot")   # each serves other fruits, see FruitGear.java
SUPPLIES = [("minecraft:experience_bottle", 8), ("minecraft:ender_pearl", 5), ("minecraft:blaze_rod", 4), ("minecraft:lapis_lazuli", 48), ("minecraft:diamond", 1)]
IN_PLACE_OF_RUNES = {  # reward tables where swapping each kind of rune for the same thing left no choice
    "pick_mage_tower": [(f"jewelry:{gem}", 3) for gem in FRUIT_GEMS],
    "pick_sorcerer_hut": [(KEY, 2), ("minecraft:experience_bottle", 12), ("jewelry:topaz", 1), ("jewelry:tanzanite", 1)],
    "shop_runes_3": SUPPLIES,   # each worth about the 8 coins of the shelf
    **{f"act_{n}_dungeon": [(KEY, 2), ("minecraft:golden_apple", 2)] for n in range(1, 7)},
}
RUNE = re.compile(r'\n\t\t\{\n(?:\t\t\t(?!item).*\n)*\t\t\titem: "(?:runes|more_rpg_classes):\w+_stone"\n(?:\t\t\t.*\n)*?\t\t\}')

def without_runes(text, goods):
    entries = "".join(f'\n\t\t{{\n\t\t\titem: "{item}"\n\t\t\tcount: {count}\n\t\t}}' for item, count in goods)
    text, n = RUNE.subn("", RUNE.sub(lambda m: entries + m[0], text, count=1))
    assert n > 1, "no runes here"
    text = re.sub(r'(?m)^(\ttitle: )"\d+ runes of your choice"', r'\1"Supplies of your choice"', text)
    return re.sub(r'(?m)^(\ticon: )"(?:runes|more_rpg_classes):\w+"', rf'\1"{goods[0][0]}"', text)

def rewards_in(text):
    return len(re.findall(r"(?m)^\t\t\{$", text[text.index("rewards: ["):]))

def good(src, name, title, item, count, old, price, lines):
    """Another good on a shelf of the shop. The ids stay, saved progress hangs on them."""
    a, b = block(src, name)
    q = src[a:b].replace(f'title: "{name}"', f'title: "{title}"').replace(f'"{old} coins"', f'"{price} coins"').replace(f'"Pay {old} coins"', f'"Pay {price} coins"')
    q = q.replace(f"count: {old}L", f"count: {price}L")
    q = re.sub(r'^\t\t\ticon: ".*"$', f'\t\t\ticon: "{item}"', q, count=1, flags=re.M)
    q = re.sub(r'\t\t\t\t"You choose one of \d+\."\n\t\t\t\t""\n', lambda m: "".join(f"\t\t\t\t{json.dumps(l)}\n" for l in lines), q)
    q = re.sub(r'type: "choice"\n.*?table_id: \d+L\n', f'type: "item"\n\t\t\t\t\titem: "{item}"\n\t\t\t\t\tcount: {count}\n', q, flags=re.S)
    return src[:a] + q + src[b:]

def rewards(items):
    """Reward lines from (id, item, count)."""
    return "".join(f'\t\t\t\t{{\n\t\t\t\t\tid: "{i}"\n\t\t\t\t\ttype: "item"\n\t\t\t\t\titem: "{item}"\n\t\t\t\t\tcount: {n}\n\t\t\t\t}}\n' for i, item, n in items)

def also_give(src, name, *items):
    a, b = block(src, name)
    return src[:a] + src[a:b].replace("rewards: [\n", "rewards: [\n" + rewards(items), 1) + src[b:]

def keys(line):
    """A line where {name} becomes the key that the player has set for it."""
    parts = re.split(r"\{(\w+)\}", line)
    return json.dumps({"text": "", "extra": [{"text": p} if n % 2 == 0 else {"keybind": "key.spmovesets." + p, "color": "yellow"} for n, p in enumerate(parts) if p]})

BOWL = "spmovesets:calavera_resonancia_"
QUIET_MIND = '''		{
			id: "5B1D7C0E92A4F361"
			title: "A quiet mind"
			icon: "spmovesets:calavera_resonancia_1"
			x: -2.5d
			y: -2.5d
			shape: "rsquare"
			subtitle: "More energy, for good"
			description: [
				"Meditation raises your energy level. First your energy leaks away more slowly, and from the second trial on it also charges faster. The level stays when you change your fruit."
				""
				"Go somewhere safe, hold the Resonance Bowl and right click. Pass its trial to gain the level. A failed try costs nothing."
				""
				"Three stronger bowls wait with the Sunbird, Frostmaw and Ashlord."
			]
			dependencies: [
				"0889113E04D3203F"
			]
			tasks: [
				{
					id: "5B1D7C0E92A4F362"
					type: "advancement"
					title: "Pass your first trial"
					icon: "spmovesets:calavera_resonancia_1"
					advancement: "spmovesets:energylvl2"
					criterion: ""
				}
			]
			rewards: [
''' + rewards([("5B1D7C0E92A4F363", "minecraft:experience_bottle", 8), ("5B1D7C0E92A4F364", "kubejs:oath_coin", 2)]) + '''			]
		}
'''

SWAP = [(r'"(?:runes|more_rpg_classes):\w+_stone"', '"minecraft:experience_bottle"'),
        (r'"runes:\w+_rune_pouch"', '"minecraft:golden_apple"'),
        (r"skill_tree_rpgs:class_skills", "skill_tree_rpgs:weapon_skills"),
        (r"1 (?:class|weapon) skill point", "1 mastery point"),
        (r"runes of your choice", "experience bottles"),
        (r"for your spell table", "for better tools"),
        (r"Press &eR&r to roar", "Press &eY&r to roar"),   # R charges the fruit
        (r"roll out of the way", "dodge out of the way"),   # the fruit's dodge is the only one
        (r"Roll through the swing", "Dodge through the swing"),
        (r"a good roll", "a good dodge"),
        (r"your spells, and your wings", "your fruit's moves, and your wings")]

GONE = set(json.loads((here / "source/oathfall-fruits/resources/oathfall_fruits/removed.json").read_text()))
base = waiting.merge(release.resolve(), parts, out, GONE)

def without_gone(text):
    """Takes the removed mage gear out of a reward table, and picks a new icon if the old one went."""
    text = re.sub(r'\n\t\t\{\n(?:\t\t\t.*\n)*?\t\t\}', lambda m: "" if set(re.findall(r'"([a-z0-9_]+:[a-z0-9_]+)"', m[0])) & GONE else m[0], text)
    left = re.search(r'item: "([^"]+)"', text)
    return re.sub(r'(?m)^(\ticon: )"([^"]+)"', lambda m: f'{m[1]}"{left[1]}"' if left and m[2] in GONE else m[0], text)

def true_counts(shop):
    """The shelves say out of how many you choose. The shop comes last, so the tables are read as they were written."""
    sizes = {}
    for f in (base / BOOK / "reward_tables").glob("*.snbt"):
        text = (out / BOOK / "reward_tables" / f.name if (out / BOOK / "reward_tables" / f.name).exists() else f).read_text()
        sizes[str(int(re.search(r'id: "(\w+)"', text)[1], 16))] = rewards_in(text)
    parts = re.split(r"(?<=\n\t\t\}\n)", shop)
    for i, part in enumerate(parts):
        table = re.search(r"table_id: (\d+)L", part)
        if table: parts[i] = re.sub(r'(hoose one of |"One of )\d+', lambda m: m[1] + str(sizes[table[1]]), part)
    return "".join(parts)

for f in sorted((base / BOOK).rglob("*.snbt"), key=lambda f: (f.name == "shop.snbt", f)):
    rel = f.relative_to(base); old = text = f.read_text()
    if f.stem in IN_PLACE_OF_RUNES: text = without_runes(text, IN_PLACE_OF_RUNES[f.stem])
    for a, b in SWAP: text = re.sub(a, b, text)
    if f.parent.name == "reward_tables": text = without_gone(text)
    if f.name == "getting_started.snbt":
        bottles = r'\t\t\t\t\{\n(?:\t{5}.*\n)*?\t{5}item: "minecraft:experience_bottle"\n(?:\t{5}.*\n)*?\t\t\t\t\}\n'
        text = re.sub(f"({bottles})(?:{bottles})+", r"\1", text)   # four kinds of runes became the same thing four times
        text = mission(text, "Choose your path", dict(title="Choose your fruit", icon="spmovesets:gacha_fruta_key", subtitle="Your fruit is your class",
            place={"x": 0.0, "y": -2.5}, after="129CE50DD90BF244",
            text=["The village where you start has a shrine with a &dfruit altar&r. Right click it with your 5 altar keys. Each key gives you a different fruit.",
                  "", "Look them up in your &dFruit Handbook&r, then eat the one you like. Keep the others and eat one whenever you want to change. &6The Oath Market&r sells more keys.",
                  "", keys("{ability_1} and {ability_2} are your moves. Hold {charge_energy} to charge energy. {toggle_fruit} switches the fruit off when you need your hotbar."),
                  keys("{dodge} dodges and {lock_on} locks on to an enemy."),
                  "", "You start with two moves. Every two different bosses give you one more, and the last one waits in Act 3. From then on, fruit bosses make your moves stronger."],
            task={"type": "advancement", "title": "Eat a fruit", "icon": "spmovesets:gacha_fruta_key", "advancement": "oathfall:fruit_chosen", "criterion": ""},
            rewards=[("34968727917F67A5", BOWL + "1", 1), ("5C8C3B7F0F9512FD", "minecraft:experience_bottle", 8), ("3EC7D0AA718193CE", "kubejs:oath_coin", 2)]))
        at = block(text, "Choose your fruit")[1]
        text = text[:at] + "\n" + QUIET_MIND.rstrip("\n") + text[at:]
    if f.name == "act_1.snbt":
        text = also_give(text, "The Sunbird's throne", ("5B1D7C0E92A4F365", BOWL + "2", 1))
        text = also_give(text, "Frostmaw", ("5B1D7C0E92A4F366", BOWL + "3", 1))
    if f.name == "act_2.snbt": text = also_give(text, "Ashlord, the Infernal Dragon", ("5B1D7C0E92A4F367", BOWL + "4", 1))
    if f.name == "shop.snbt":   # the two goods that were runes
        text = good(text, "32 experience bottles", "5 altar keys", "spmovesets:gacha_fruta_key", 5, 4, 12,
                    ["Draw new fruits at an altar, then eat the one you want.", "Your earned moves stay. Keep the other fruits to change again later.", ""])
        text = text.replace("64 experience bottles", "Supplies of your choice")   # its icon and price stay
        text = text.replace("textures/market_2.png", "textures/market_3.png")
    if f.name == "act_1_side.snbt":
        text = mission(text, "Runes for your spells", dict(title="Know your fruit", icon="spmovesets:manual",
            text=["When you press a move key, a line above the hotbar says how it works: press once, hold, or press again.",
                  "", "Try each of your moves once on a zombie, then tick this."],
            task={"type": "checkmark", "title": "I tried my moves"}))
    if f.name == "act_5_side.snbt": text = place_files.relic_mission(text)
    if f.name == "shop.snbt": text = true_counts(text)
    if text != old: put(rel, text)

# The new tab, its group and the compass places come from the quest sources
for rel in (f"{BOOK}/chapters/fruit_bosses.snbt", f"{BOOK}/chapter_groups.snbt"): put(rel, (quests / rel).read_text())
put("kubejs/server_scripts/quest_compass.js", (quests / "kubejs/server_scripts/quest_compass.js").read_text())
put("kubejs/server_scripts/safe_start.js", (here / "kubejs/server_scripts/safe_start.js").read_text())
shop = "config/openloader/resources/shop/assets/rpgpack_shop/textures/market_3.png"   # market_2 with the price of the keys
(out / shop).parent.mkdir(parents=True, exist_ok=True); shutil.copy(here / "market_3.png", out / shop)
shutil.copy(base / (shop.replace("market_3", "market_2") + ".mcmeta"), out / (shop + ".mcmeta"))
put("kubejs/server_scripts/oathfall_fruits.js", (here / "kubejs/server_scripts/oathfall_fruits.js").read_text())

# The class skill tree and the spell scrolls go
pack = "config/openloader/data/fruit_classes"
put(f"{pack}/pack.mcmeta", json.dumps({"pack": {"pack_format": 15, "description": "Fruit classes"}}))
# The mod's own text file wins over one inside our jar, so ours goes into a resource folder, which is on top
texts = "config/openloader/resources/fruit_classes"
put(f"{texts}/pack.mcmeta", json.dumps({"pack": {"pack_format": 15, "description": "Fruit texts"}}))
for mod_id in ("spmovesets", "combatroll"):
    rel = f"{texts}/assets/{mod_id}/lang/en_us.json"; put(rel, (here / rel).read_text())
# The fruit's dodge always goes as far, so the enchantment for longer rolls would do nothing
put("config/combatroll/enchantments.json", json.dumps({
    "longfooted": {"enabled": False, "max_level": 5, "min_cost": 12, "step_cost": 12, "bonus_per_level": 1.0},
    "acrobat": {"enabled": True, "max_level": 10, "min_cost": 15, "step_cost": 14, "bonus_per_level": 0.1},
    "multi_roll": {"enabled": True, "max_level": 4, "min_cost": 15, "step_cost": 17, "bonus_per_level": 1.0}}, indent=2))
put(f"{pack}/data/skill_tree_rpgs/puffish_skills/config.json", json.dumps({"version": 3, "categories": ["weapon_skills"]}))
put(f"{pack}/data/druids/puffish_skills/config.json", json.dumps({"version": 3, "categories": []}))   # its tree is for druid spells
put(f"{pack}/data/oathfall/advancements/fruit_chosen.json", json.dumps({"criteria": {"chosen": {"trigger": "minecraft:impossible"}}}))
scrolls = json.loads((base / "config/rpg_series/loot_scrolls_v2.json").read_text())
scrolls["injectors"] = {}
put("config/rpg_series/loot_scrolls_v2.json", json.dumps(scrolls, indent=1))
# Bowls and the book are craftable. The mod only has these recipes in its Survival mode, which this pack never uses
RECIPES = {BOWL + "1": ([" R ", "M M", " M "], dict(R="amethyst_shard", M="copper_ingot")), BOWL + "2": ([" R ", "M M", " M "], dict(R="amethyst_block", M="gold_ingot")),
           BOWL + "3": ([" R ", "M M", " M "], dict(R="calibrated_sculk_sensor", M="diamond")), BOWL + "4": ([" E ", "G G", " N "], dict(E="echo_shard", G="gold_ingot", N="netherite_ingot")),
           "spmovesets:manual": (["BA"], dict(B="book", A="apple"))}
for item, (pattern, key) in RECIPES.items():
    put(f"{pack}/data/oathfall/recipes/{item.split(':')[1]}.json", json.dumps({"type": "minecraft:crafting_shaped", "category": "misc", "pattern": pattern,
        "key": {k: {"item": "minecraft:" + v} for k, v in key.items()}, "result": {"item": item}}))
# Arenas closer together and in more kinds of land, so a mission is not thousands of blocks away. From Act 3 on they start far out
# anyway, and at 22 one desert had four Magma Colossus arenas and six Leviathan portals. Changing these numbers hides
# the arenas in land that exists from the compass.
ARENA_ACT = {q["place"].split("_", 1)[1]: q["act"] for q in tomllib.loads((quests / "source/07_fruit_bosses.toml").read_text())["quest"]}
ARENAS = {"mimo": "swamp dark_forest forest", "oni_taiko": "flower_forest meadow plains", "ronin_bruma": "sparse_jungle mangrove_swamp", "kitsune_niebla": "taiga",
          "rey_liche": "forest", "asura_choque": "savanna", "dama_ventisca": "snowy_plains snowy_taiga", "cubo_vacio": "sunflower_plains",
          "monje_vacio": "windswept_hills forest plains",
          "ofanim": "stony_peaks snowy_slopes meadow", "serafin_caido": "forest", "leviatan": "badlands savanna", "tejedora_estrellas": "snowy_plains meadow"}
mod = zipfile.ZipFile(next((base / "mods").glob("spmovesets*.jar")))
for n in mod.namelist():
    if not n.startswith("data/spmovesets/worldgen/structure_set/arena_"): continue
    act = ARENA_ACT[n.split("/arena_")[1][:-5]]
    data = json.loads(mod.read(n)); data["placement"] |= {"spacing": 22, "separation": 8} if act < 3 else {"spacing": 40, "separation": 24}
    put(f"{pack}/{n}", json.dumps(data))
for name, biomes in ARENAS.items():
    put(f"{pack}/data/spmovesets/tags/worldgen/biome/has_structure/arena_{name}.json", json.dumps({"replace": False, "values": ["minecraft:" + b for b in biomes.split()]}))
# The weapon skill tree is nearly all spells, which are off. Its points buy plain strength in a tree of our own instead:
# three branches of four columns with four steps each. There are fewer points than steps, so a player chooses.
tree = "data/skill_tree_rpgs/puffish_skills/categories/weapon_skills"
STEPS, BUYABLE, COLUMN, BRANCH_GAP, ROW = 4, 36, 40, 32, 40
FRUIT, BOW = "oathfall_fruits:", "ranged_weapon:"
MASTERY = [  # a branch: id, title, what it says, icon, attribute, operation, value
    [("force", "Fruit: Force", "All fruit moves hit 2% harder.", "nether_star", FRUIT + "fruit_power", "multiply_base", 0.02),
     ("haste", "Fruit: Haste", "All fruit moves come back 2% sooner.", "clock", FRUIT + "move_haste", "multiply_base", 0.02),
     ("focus", "Fruit: Focus", "Your energy charges 5% faster.", "lightning_rod", FRUIT + "charge_speed", "multiply_base", 0.05),
     ("nimble", "Fruit: Nimble", "Your dodge comes back 5% sooner.", "rabbit_foot", "combatroll:recharge", "multiply_base", 0.05)],
    [("power", "Weapon: Power", "+1 attack damage. Fruit moves grow with your weapon too.", "blaze_powder", "generic.attack_damage", "addition", 1),
     ("tempo", "Weapon: Tempo", "You swing 3% faster.", "iron_sword", "generic.attack_speed", "multiply_base", 0.03),
     ("aim", "Weapon: Aim", "Bows and crossbows hit 4% harder.", "arrow", BOW + "damage", "multiply_base", 0.04),
     ("draw", "Weapon: Draw", "You draw bows and crossbows 4% faster.", "bow", BOW + "haste", "multiply_base", 0.04)],
    [("vigor", "Body: Vigor", "+1 heart.", "golden_apple", "generic.max_health", "addition", 2),
     ("guard", "Body: Guard", "+1 armor.", "iron_chestplate", "generic.armor", "addition", 1),
     ("swift", "Body: Swift", "You move 3% faster.", "feather", "generic.movement_speed", "multiply_base", 0.03),
     ("steady", "Body: Steady", "Pushed around 10% less.", "anvil", "generic.knockback_resistance", "addition", 0.1)]]
definitions, skills, links = {}, {}, []
for b, branch in enumerate(MASTERY):
    for c, (key, title, about, icon, attribute, operation, value) in enumerate(branch):
        definitions["fruit_" + key] = {"title": title, "description": about, "icon": {"type": "item", "data": {"item": "minecraft:" + icon}},
            "rewards": [{"type": "puffish_skills:attribute", "data": {"attribute": attribute, "operation": operation, "value": value}}]}
        for step in range(STEPS):
            skills[f"{key}_{step}"] = {"definition": "fruit_" + key, "x": b * (len(branch) * COLUMN + BRANCH_GAP) + c * COLUMN, "y": step * ROW} | ({"root": True} if step == 0 else {})
            if step: links.append([f"{key}_{step - 1}", f"{key}_{step}"])
category = json.loads(zipfile.ZipFile(next((base / "mods").glob("skill_tree*.jar"))).read(f"{tree}/category.json"))
category |= {"title": "Fruit Mastery", "spent_points_limit": BUYABLE, "icon": {"type": "item", "data": {"item": "minecraft:golden_apple"}}}
for name, data in (("category", category), ("definitions", definitions), ("skills", skills), ("connections", {"normal": {"bidirectional": links}})):
    put(f"{pack}/{tree}/{name}.json", json.dumps(data))
# What only served spells cannot be made any more
put("kubejs/server_scripts/oathfall_no_spell_items.js", (here / "kubejs/server_scripts/oathfall_no_spell_items.js").read_text())
# The mage gear and the worse copies of weapons go: no crafting (the script), no loot or trades (our jar), not in the item list, and no magic power
# on the other armor that only had it for staffs
put("kubejs/server_scripts/oathfall_removed_gear.js", (here / "kubejs/server_scripts/oathfall_removed_gear.js").read_text())
# The end-game gear for the fruits (gear/gen.py): which bosses can give a Fruit Heart
put("kubejs/server_scripts/oathfall_fruit_gear.js", (here / "kubejs/server_scripts/oathfall_fruit_gear.js").read_text())
put("kubejs/client_scripts/oathfall_removed_gear.js", f"const HIDDEN_GEAR = {json.dumps(sorted(GONE))}\nJEIEvents.hideItems(event => HIDDEN_GEAR.forEach(id => event.hide(id)))\n")
# Tars Endgame Armor is here for the looks of the 12 sets in gear/gen.py: nothing else of it can be found, made or seen
TARS_SETS = "|".join(sorted({i.split(":")[1].split("_")[0] for i in json.loads((here / "source/oathfall-fruits/resources/oathfall_fruits/armor.json").read_text()) if i.startswith("tars")}))
put("kubejs/server_scripts/oathfall_fruit_armor.js", "ServerEvents.recipes(event => event.remove({ mod: 'tarsendgamearmor' }))\n")
put("kubejs/client_scripts/oathfall_fruit_armor.js", f"JEIEvents.hideItems(event => event.hide(/^tarsendgamearmor:(?!({TARS_SETS})_(helm|brustpanzer|beinschutz|stiefel)$).*/))\n")
put(f"{pack}/data/tarsendgamearmor/worldgen/structure/altar.json", json.dumps({"type": "tarsendgamearmor:altar", "biomes": [], "step": "surface_structures", "terrain_adaptation": "none", "spawn_overrides": {}}))
# Things of the mod with no use here stay out of the item list
UNUSED = [f"spmovesets:orbe_{fruit}" for fruit in "nowy pyro lectro nebu zyra atsu ope sonna nita vita fryda goddy darky".split()] + [
    "spmovesets:" + i for i in ("dark_root", "fragmento_llave", "manual_survival", "maxear_fruta")]
put("kubejs/client_scripts/oathfall_fruit_items.js", f"const UNUSED_FRUIT_ITEMS = {json.dumps(UNUSED)}\nJEIEvents.hideItems(event => UNUSED_FRUIT_ITEMS.forEach(id => event.hide(id)))\n")
put("config/openloader/data/wizard_armor/data/rpgpack_wizard_armor/item_attributes/armor.json", "{}")

gear_files.write(put, base, GONE)
place_files.write(put, base)
# Later fruit bosses live farther out, like the other bosses of their act
far = out / "config/structurify.json"
subprocess.run([sys.executable, here.parent / "act-distances/make_config.py", far, far], check=True)

# Over-the-shoulder camera: the player turns with the camera and the crosshair marks where a move will really go
if len(sys.argv) > 5: put("config/shouldersurfing-client.toml", (here / "config/shouldersurfing-client.toml").read_text())
put("config/spmovesets_balance.json", (here / "config/spmovesets_balance.json").read_text())
# The keys: this file is for new game folders, the add-on jar moves the keys of older ones
subprocess.run([sys.executable, here.parent.parent / "balance/keybindings.py", out / "config"], check=True)
(out / "mods").mkdir(parents=True, exist_ok=True); shutil.copy(jar, out / f"mods/oathfall-fruits-{VERSION}.jar")   # a new number for every build that goes out
for extra in sys.argv[5:]: shutil.copy(extra, out / "mods")   # Shoulder Surfing (MIT), the over-the-shoulder camera
print("\n".join(sorted(str(f.relative_to(out)) for f in out.rglob("*") if f.is_file())))
