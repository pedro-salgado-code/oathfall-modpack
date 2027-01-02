"""Makes the files of the fruit version, as an overlay on the released pack.
Usage: python3 make_files.py <server folder of the release> <parts folder with the zips> <built oathfall-fruits jar> <out folder> [more jars]
Run gen.py and then parts/quests/build_quests.py first."""
import json, re, shutil, subprocess, sys, zipfile
from pathlib import Path
import fruit_trees, gear_files, mastery, place_files, waiting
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

REBIRTH_PRICE = 30   # must be a price of an Act 1 plate in the market picture, see rebirth()
REBIRTH_TABLE = "5B1D7C0E92A4F36B"

def rebirth(shop):
    """The Fruit of Rebirth: pay, and choose the exact fruit. The cabinet has no free niche, so a second copy of the Act 1 niche with the
    same price hangs on the curtain. Players have the picture already, and FTB Quests can show a part of it, so only the server changes."""
    image = re.search(r"images: \[\n(\t\t\{\n.*?\n\t\t\}\n)", shop, re.S)[1]
    def value(text, key): return float(re.search(rf"^\t+{key}: (-?[\d.]+)d$", text, re.M)[1])
    w, h = value(image, "width") * 6 / 7, value(image, "height") * 6 / 7   # pictures are sized without the gap that missions have
    left, top = value(image, "x") - w / 2, value(image, "y") - h / 2
    niche = next(q for q in re.split(r"(?<=\n\t\t\}\n)", shop) if f'"{REBIRTH_PRICE} coins"' in q and "\t\t\ty: 0.0d\n" in q)
    half, up, down, x = 1.05, 1.2, 1.27, left + 1.07
    u0, u1 = ((value(niche, "x") + side * half - left) / w for side in (-1, 1))
    v0, v1 = ((edge - top) / h for edge in (-up, down))
    hung = image
    for key, new in dict(x=x, y=(down - up) / 2, width=2 * half * 7 / 6, height=(up + down) * 7 / 6).items():
        hung = re.sub(rf"(?m)^(\t+{key}: ).*$", lambda m: f"{m[1]}{new:.4f}d", hung)
    hung = hung.replace('.png"', f'.png; u0={u0:.5f}; v0={v0:.5f}; u1={u1:.5f}; v1={v1:.5f}"')
    quest = niche
    for key, new in dict(id='"5B1D7C0E92A4F368"', title='"Fruit of Rebirth"', icon='"spmovesets:maxear_fruta"', x=f"{x:.4f}d").items():
        quest = re.sub(rf"(?m)^(\t\t\t{key}: ).*$", lambda m: m[1] + new, quest, count=1)
    lines = [f"Choose the exact fruit you want, one of {len(fruit_trees.TREES)}. Your Fruit Handbook shows the moves of each.", "",
             "Then eat it to make it yours. Your earned moves stay, and the tree of your old fruit waits as you left it.", "",
             "Your old fruit is used up when you change.", ""]
    quest = re.sub(r'\t{4}"You choose one of \d+\."\n\t{4}""\n', lambda m: "".join(f"\t\t\t\t{json.dumps(l)}\n" for l in lines), quest)
    for old, new in zip(re.findall(r'^\t{5}id: "(\w+)"', quest, re.M), ("5B1D7C0E92A4F369", "5B1D7C0E92A4F36A"), strict=True): quest = quest.replace(old, new)
    quest = re.sub(r"table_id: \d+L", f"table_id: {int(REBIRTH_TABLE, 16)}L", quest)
    quest = quest.replace('title: "Choose one"', 'title: "Choose your fruit"')
    return shop.replace(image, image + hung, 1).replace(niche, niche + quest, 1)

SWAP = [(r'"(?:runes|more_rpg_classes):\w+_stone"', '"minecraft:experience_bottle"'),
        (r'"runes:\w+_rune_pouch"', '"minecraft:golden_apple"'),
        (r"skill_tree_rpgs:class_skills", "skill_tree_rpgs:weapon_skills"),
        (r"1 (?:class|weapon) skill point", "1 skill point"),
        (r"to open the skill trees", "to open your skill trees"),
        (r"Spend the first one on something you do in every fight\.", "It is a tree: where a branch forks, taking one path closes the other. Every two different bosses give your fruit one more point, up to five. An Orb of Oblivion gives your points back."),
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
                  "", "Look them up in your &dFruit Handbook&r, then eat the one you like. Keep the others and eat one whenever you want to change. &6The Oath Market&r sells more keys, and the &dFruit of Rebirth&r if you want one exact fruit.",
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
                    ["Draw new fruits at an altar, then eat the one you want.", "Your earned moves stay. Keep the other fruits to change again later.", "If you want one exact fruit, buy the Fruit of Rebirth beside this shelf.", ""])
        text = text.replace("64 experience bottles", "Supplies of your choice")   # its icon and price stay
        text = text.replace("textures/market_2.png", "textures/market_3.png")
    if f.name == "act_1_side.snbt":
        text = mission(text, "Runes for your spells", dict(title="Know your fruit", icon="spmovesets:manual",
            text=["When you press a move key, a line above the hotbar says how it works: press once, hold, or press again.",
                  "", "Try each of your moves once on a zombie, then tick this."],
            task={"type": "checkmark", "title": "I tried my moves"}))
    if f.name == "act_5_side.snbt": text = place_files.relic_mission(text)
    if f.name == "shop.snbt": text = rebirth(true_counts(text))
    if text != old: put(rel, text)

FRUIT_NAMES = re.findall(r"^  (\w+): \{ name: '([^']+)'", (here / "kubejs/server_scripts/oathfall_fruits.js").read_text(), re.M)   # the list shows no tooltips, so it says what each is
assert {f for f, _ in FRUIT_NAMES} == set(fruit_trees.TREES)
put(f"{BOOK}/reward_tables/shop_rebirth.snbt", f'''{{
	id: "{REBIRTH_TABLE}"
	order_index: 1019
	title: "Fruit of Rebirth"
	icon: "spmovesets:maxear_fruta"
	loot_size: 1
	rewards: [
''' + "".join(f'\t\t{{\n\t\t\titem: "spmovesets:fruta_{fruit}"\n\t\t\ttitle: "{name}"\n\t\t}}\n' for fruit, name in FRUIT_NAMES) + "\t]\n}\n")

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
# The mod's own text file wins over one inside our jar, so ours goes into a resource folder, which is on top
texts = "config/openloader/resources/fruit_classes"
put(f"{texts}/pack.mcmeta", json.dumps({"pack": {"pack_format": 15, "description": "Fruit texts"}}))
put(f"{texts}/assets/skill_tree_rpgs/lang/en_us.json", json.dumps({"item.skill_tree_rpgs.orb_of_oblivion.lore.0": "Use it to get all your skill points back."}))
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
scrolls["fallback"]["entries"] = []   # what fills every chest that has no list of its own
put("config/rpg_series/loot_scrolls_v2.json", json.dumps(scrolls, indent=1))
put(f"{pack}/data/spell_engine/loot_tables/blocks/spell_binding.json", json.dumps({"type": "minecraft:block", "pools": []}))
put(f"{pack}/data/spell_engine/curios/entities/spell_engine.json", json.dumps({"entities": ["minecraft:player"], "slots": ["spell_quiver", "spell_trinket"]}))   # no place for a spell book
# Bowls and the book are craftable. The mod only has these recipes in its Survival mode, which this pack never uses
RECIPES = {BOWL + "1": ([" R ", "M M", " M "], dict(R="amethyst_shard", M="copper_ingot")), BOWL + "2": ([" R ", "M M", " M "], dict(R="amethyst_block", M="gold_ingot")),
           BOWL + "3": ([" R ", "M M", " M "], dict(R="calibrated_sculk_sensor", M="diamond")), BOWL + "4": ([" E ", "G G", " N "], dict(E="echo_shard", G="gold_ingot", N="netherite_ingot")),
           "spmovesets:manual": (["BA"], dict(B="book", A="apple"))}
for item, (pattern, key) in RECIPES.items():
    put(f"{pack}/data/oathfall/recipes/{item.split(':')[1]}.json", json.dumps({"type": "minecraft:crafting_shaped", "category": "misc", "pattern": pattern,
        "key": {k: {"item": "minecraft:" + v} for k, v in key.items()}, "result": {"item": item}}))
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
# The weapon skill tree is nearly all spells, which are off. Its points go into a tree of our own instead (mastery.py)
tree = "data/skill_tree_rpgs/puffish_skills/categories/weapon_skills"
category = json.loads(zipfile.ZipFile(next((base / "mods").glob("skill_tree*.jar"))).read(f"{tree}/category.json"))
category |= {"title": "Weapon and Body", "spent_points_limit": mastery.BUYABLE, "icon": {"type": "texture", "data": {"texture": "oathfall_fruits:textures/tree/mastery/weapon.png"}}}
for name, data in ({"category": category} | mastery.tree().files()).items(): put(f"{pack}/{tree}/{name}.json", json.dumps(data))
# And every fruit has a tree of its own (fruit_trees.py). FruitTree.java shows a player only that of the fruit they have
put(f"{pack}/data/oathfall_fruits/puffish_skills/config.json", json.dumps({"version": 3, "categories": list(fruit_trees.TREES)}))
for fruit, about in fruit_trees.TREES.items():
    category |= {"title": about["name"], "unlocked_by_default": False, "spent_points_limit": fruit_trees.BUYABLE,
                 "icon": {"type": "item", "data": {"item": f"spmovesets:fruta_{fruit}"}},
                 "background": {"texture": f"spmovesets:textures/gui/skilltree/{fruit}.png", "width": 320, "height": 180, "position": "fill"}}
    for name, data in ({"category": category} | fruit_trees.tree(fruit).files()).items():
        put(f"{pack}/data/oathfall_fruits/puffish_skills/categories/{fruit}/{name}.json", json.dumps(data))
# The server no longer pulls back fast flyers after a hang
put("kubejs/server_scripts/wings_keep_speed.js", (here / "kubejs/server_scripts/wings_keep_speed.js").read_text())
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
    "spmovesets:" + i for i in ("dark_root", "fragmento_llave", "manual_survival", "maxear_fruta")] + [
    "spell_engine:" + i for i in ("spell_scroll", "spell_book", "spell_binding")]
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
