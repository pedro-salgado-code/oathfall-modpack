"""Builds the shop from source/shop.toml. Usage: python3 build_shop.py [registry dump.json to check ids against]
Writes the quest book tab, the coin loot, coins.json (what missions pay) and layout.json (positions, for source/board.py).
Reads the loot part's lists for what belongs to which act, so run it again when those change."""
import hashlib, json, pathlib, shutil, sys, tomllib
here = pathlib.Path(__file__).resolve().parent
PARTS = pathlib.Path("/mnt/project-files/modpack/parts")
LOOT = PARTS / "loot"
KNOWN = json.loads(pathlib.Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else None
COIN = "kubejs:oath_coin"
STEP, ROW = 2.4, 2.55

class Long(int): pass
def snbt(v, ind=0):
    pad = "\t" * (ind + 1)
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, Long): return f"{int(v)}L"
    if isinstance(v, (int, float)): return f"{v}d" if isinstance(v, float) else str(v)
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list): return "[\n" + "\n".join(pad + snbt(x, ind + 1) for x in v) + "\n" + "\t" * ind + "]" if v else "[ ]"
    return "{\n" + "\n".join(f"{pad}{k}: {snbt(x, ind + 1)}" for k, x in v.items()) + "\n" + "\t" * ind + "}"

# The same id rule as the quest book, so code("frostmaw") is the mission frostmaw.
def num(*key): return int(hashlib.sha256("/".join(map(str, key)).encode()).hexdigest()[:16], 16) & 0x7FFFFFFFFFFFFFFF
def code(*key): return f"{num(*key):016X}"
def check(kind, i):
    if KNOWN and kind in KNOWN and i not in KNOWN[kind]: raise SystemExit(f"unknown {kind}: {i}")
    return i
def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False) if not isinstance(obj, str) else obj)

shop = tomllib.loads((here / "source/shop.toml").read_text())
ACTS, PAY = shop["act"], shop["pay"]
MISSIONS = {q["id"]: q | {"act": c.get("act", 0)} for f in sorted((PARTS / "quests/source").glob("[0-9]*.toml")) for c in [tomllib.loads(f.read_text())] for q in c["quest"]}
TAGS = json.loads((LOOT / "source/rpg_series/tag_cache.json").read_text())["cache"]
NAMED = json.loads((here / "source/named_weapons.json").read_text())   # Simply Swords' own list of what may drop

def item(x):
    if isinstance(x, list): x = {"item": x[0], "count": x[1]}
    if "book" in x: x = {"item": "minecraft:enchanted_book", "nbt": {"StoredEnchantments": [{"id": check("enchantments", x["book"]), "lvl": x["level"]}]}}
    if "potion" in x: x = {"item": "minecraft:potion", "nbt": {"Potion": check("potions", x["potion"])}}
    r = {"item": check("items", x["item"])}
    if x.get("nbt"): r["item"] = {"id": x["item"], "Count": 1, "tag": x["nbt"]}
    if x.get("count", 1) > 1: r["count"] = x["count"]
    return r

def choices(spec):
    if isinstance(spec, list): return [item(x) for x in spec]
    if spec.startswith("runes:"): return [item([f"runes:{k}_stone", int(spec[6:])]) for k in "arcane fire frost healing lightning soul".split()] + [item([f"more_rpg_classes:{k}_stone", int(spec[6:])]) for k in "aqua nature storm terra".split()]
    ids = NAMED if spec == "simplyswords" else TAGS[spec]
    if not ids: raise SystemExit("empty list " + spec)
    return [item([i, 1]) for i in ids]

def seal_item(title, egg, boss):
    text = lambda t, c: json.dumps({"text": t, "color": c, "italic": False})
    return {"item": check("items", egg), "nbt": {"oathfall_seal": check("entities", boss), "Enchantments": [{}],
            "display": {"Name": text(title, "gold"), "Lore": [text("Use it on open ground, far from your home.", "gray"), text("The boss appears right there. Be ready first.", "red")]}}}

tables = {}
def table(good, title, entries):
    k = num("shop", good["id"], "table")
    tables[good["id"]] = {"id": f"{k:016X}", "order_index": 1000 + len(tables), "title": title, "icon": good["icon"], "loot_size": 1, "rewards": entries}
    return Long(k)

def build(act, n, good, x, y):
    k, price = good["id"], good["price"]
    needs, how, rewards = [act["opens"]] if "opens" in act else [], None, []
    # One buyer gets it, not the whole party. Never add auto = "enabled": the payment takes coins stack by stack, and an
    # order that finishes by itself starts over with the next stack. With two stacks of coins one click bought twice.
    own = {"team_reward": True, "exclude_from_claim_all": True}
    def reward(i, t, **d): rewards.append({"id": code("shop", k, "reward", i), "type": t} | d | own)
    if "seal" in good:
        boss, mission, egg = good["seal"]
        if MISSIONS[mission].get("boss") != boss: raise SystemExit(f"{k}: mission {mission} is not about {boss}")
        needs, good["icon"] = [mission], egg
        reward(0, "item", **item(seal_item(good["title"], egg, boss)))
        how = "Fight this boss again. Works like the first time: it drops its loot, and it hits just as hard."
    elif "get" in good:
        good.setdefault("icon", (lambda f: "minecraft:potion" if "potion" in f else "minecraft:enchanted_book" if "book" in f else f["item"])(good["get"][0] if isinstance(good["get"][0], dict) else {"item": good["get"][0][0]}))
        for i, g in enumerate(good["get"]): reward(i, "item", **item(g))
        how = good.get("note")
    elif "pick" in good:
        reward(0, "choice", title="Choose one", table_id=table(good, good["title"], choices(good["pick"])))
        how = f"You choose one of {len(tables[k]['rewards'])}."
    else:
        reward(0, "random", title="Surprise", table_id=table(good, good["title"], choices(good["random"])))
        how = f"One of {len(tables[k]['rewards'])}, picked by luck."
    for d in needs:
        if d not in MISSIONS: raise SystemExit(f"{k} needs unknown mission {d}")
    look = {"shape": "hexagon", "size": 1.5} if "seal" in good else {"shape": "octagon", "size": 1.4} if good.get("big") else {"shape": "rsquare", "size": 1.1}
    first = MISSIONS[needs[0]]["title"] if needs else None
    text = ([how, ""] if how else []) + ["&6Click the coins&r to pay, then &6click the reward&r to take it."] + ([f"&7Opens with the mission \"{first}\"."] if first else [])
    return {"id": code("shop", k), "title": good["title"], "subtitle": f"{price} coins", "icon": check("items", good["icon"]), "x": x, "y": y} | look | {
        "description": text, "can_repeat": True, "optional": True, "disable_toast": True, "progression_mode": "linear", "hide_dependency_lines": True} | (
        {"dependencies": [code(d) for d in needs]} if needs else {}) | {
        "tasks": [{"id": code("shop", k, "price"), "type": "item", "title": f"Pay {price} coins", "item": COIN, "count": Long(price), "consume_items": True}], "rewards": rewards}

quests, shelves = [], []
for a, act in enumerate(ACTS, 1):
    row = []
    for n, good in enumerate(act["goods"]):
        x, y = round(n * STEP, 3), round((a - 1) * ROW, 3)
        quests.append(build(act, n, good, x, y))
        row.append({"id": good["id"], "title": good["title"], "price": good["price"], "x": x, "y": y, "size": quests[-1]["size"]})
    shelves.append({"act": a, "name": act["name"], "y": round((a - 1) * ROW, 3), "goods": row})
ids = [q["id"] for q in quests]
if len(set(ids)) != len(ids): raise SystemExit("two goods share an id")

for d in ("config/ftbquests", "config/openloader/data/shop"): shutil.rmtree(here / d, ignore_errors=True)
BOOK = here / "config/ftbquests/quests"
images = json.loads((here / "source/image.json").read_text()) if (here / "source/image.json").exists() else []
write(BOOK / "chapters/shop.snbt", snbt({"id": code("chapter", "shop"), "group": "", "order_index": 1, "filename": "shop", "title": "The Oath Market", "icon": COIN,
      "subtitle": ["Spend the coins you earn. Every act opens a new shelf."], "default_quest_shape": "", "default_hide_dependency_lines": True, "disable_toast": True, "autofocus_id": ids[0],
      "images": [{"rotation": 0.0, "hover": [], "click": "", "dev": False, "corner": False} | i for i in images], "quests": quests, "quest_links": []}) + "\n")
for k, t in tables.items(): write(BOOK / f"reward_tables/shop_{k}.snbt", snbt(t) + "\n")
write(here / "layout.json", shelves)
units = [act["unit"] for act in ACTS]
write(here / "coins.json", {"item": COIN, "acts": {str(a): {kind: round(PAY[kind] * u) for kind in ("mission", "boss", "gate")} for a, u in enumerate([units[0], *units])}})

# Coins in chests and from bosses: added on top of every list, so no loot table of another part changes.
DATA = here / "config/openloader/data/shop"
modifiers = []
def inject(name, list_id, conditions):
    modifiers.append("rpgpack_shop:" + name)
    write(DATA / f"data/rpgpack_shop/loot_modifiers/{name}.json", {"type": "sophisticatedbackpacks:inject_loot", "conditions": conditions, "loot_table": list_id, "loot_table_to_inject_into": "minecraft:empty"})
def coins(act, kind):
    chance, least, most = PAY[kind]; u = units[act - 1]
    name = f"rpgpack_shop:coins/act_{act}_{kind}"
    write(DATA / f"data/rpgpack_shop/loot_tables/coins/act_{act}_{kind}.json", {"type": "minecraft:generic", "pools": [{"rolls": 1, "conditions": [{"condition": "minecraft:random_chance", "chance": chance}] if chance < 1 else [],
          "entries": [{"type": "minecraft:item", "name": COIN, "functions": [{"function": "minecraft:set_count", "count": {"min": max(1, round(least * u)), "max": max(1, round(most * u))}}]}]}]})
    return name
KIND = {"common": "chest_common", "supply": "chest_supply", "treasure": "chest_treasure", "aether_silver": "chest_treasure", "aether_gold": "chest_treasure", "boss": "drop_boss", "gate": "drop_boss"}
lists = {}
for t, v in json.loads((LOOT / "table-acts.json").read_text()).items(): lists.setdefault((v["act"], KIND[v["kind"]]), []).append(t)
is_table = lambda ts: {"condition": "minecraft:any_of", "terms": [{"condition": "forge:loot_table_id", "loot_table_id": t} for t in sorted(ts)]}
for (a, kind), ts in sorted(lists.items()):
    given = [t for t in ts if t.startswith("rpgpack:bosses/")]   # the dragon's loot is handed out by a command, so there is no killer to check
    if given: inject(f"act_{a}_{kind}_given", coins(a, kind), [is_table(given)])
    inject(f"act_{a}_{kind}", coins(a, kind), [is_table(set(ts) - set(given))] + ([{"condition": "minecraft:killed_by_player"}] if kind == "drop_boss" else []))
# Later places that reuse a chest list of an earlier act: the loot part knows them by location.
for f in sorted((LOOT / "config/openloader/data/loot/data/rpgpack/loot_modifiers").glob("act_*.json")):
    a, kind = int(f.name.split("_")[1]), KIND[f.name.split("_")[2]]
    inject("place_" + f.stem, coins(a, kind), json.loads(f.read_text())["conditions"])
write(DATA / "data/forge/loot_modifiers/global_loot_modifiers.json", {"replace": False, "entries": modifiers})
write(here / "config/openloader/resources/shop/assets/ftbquests/lang/en_us.json", {"ftbquests.task.ftbquests.item.valid_for": "%s"})   # the pay window says "Pay 4 coins", not "Valid items for Pay 4 coins"
write(DATA / "pack.mcmeta", {"pack": {"pack_format": 15, "description": "Oath Coins in chests and from bosses"}})

print(len(quests), "goods,", len(modifiers), "coin sources")
def average(kind, unit): return PAY[kind][0] * (max(1, round(PAY[kind][1] * unit)) + max(1, round(PAY[kind][2] * unit))) / 2
for a, act in enumerate(ACTS, 1):
    mine = [q for q in MISSIONS.values() if q["act"] == a]
    pay = {"gate": 0, "boss": 0, "mission": 0}
    for q in mine: pay["gate" if q.get("gate") else "boss" if "boss" in q else "mission"] += 1
    total = sum(round(PAY[k] * act["unit"]) * n for k, n in pay.items())
    prices = [g["price"] for g in act["goods"]]
    print(f"Act {a}: {len(mine)} missions pay {total} coins, chests average {average('chest_common', act['unit']):.2f} (common) and {average('chest_treasure', act['unit']):.2f} (treasure). Prices {min(prices)} to {max(prices)}, one of each {sum(prices)}.")
