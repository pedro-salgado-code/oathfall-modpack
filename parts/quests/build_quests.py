"""Builds the quest book from source/*.toml. Usage: python3 build_quests.py [registry dump.json to check ids against]
LAST_ACT=1 in the environment leaves out the acts after that one, for a release while later acts are still in the works.
Reads ../../balance/acts.json for the tag lists and ../loot/quest-rewards.json (when it exists) for the reward pools."""
import hashlib, json, os, pathlib, shutil, sys, tomllib
here = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path("/mnt/project-files/modpack")
LOOT = ROOT / "parts/loot/quest-rewards.json"
SHOP = ROOT / "parts/shop"   # the coin shop: coins.json says what a mission pays
COINS = json.loads((SHOP / "coins.json").read_text()) if (SHOP / "coins.json").exists() else None
OUT = here / "config/ftbquests/quests"
DATA = here / "config/openloader/data/quests"
KNOWN = json.loads(pathlib.Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else None

# Bosses that disappear without a death event. Test each boss of a new act; add it here when the kill does not count.
SILENT_BOSSES = ["block_factorys_bosses:yeti"]

class Long(int): pass
def snbt(v, ind=0):
    pad = "\t" * (ind + 1)
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, Long): return f"{int(v)}L"
    if isinstance(v, int): return str(v)
    if isinstance(v, float): return f"{v}d"
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list): return "[\n" + "\n".join(pad + snbt(x, ind + 1) for x in v) + "\n" + "\t" * ind + "]" if v else "[ ]"
    return "{\n" + "\n".join(f"{pad}{k}: {snbt(x, ind + 1)}" for k, x in v.items()) + "\n" + "\t" * ind + "}"

def num(*key): return int(hashlib.sha256("/".join(map(str, key)).encode()).hexdigest()[:16], 16) & 0x7FFFFFFFFFFFFFFF
def code(*key): return f"{num(*key):016X}"
def check(kind, i):
    if KNOWN and kind in KNOWN and i not in KNOWN[kind]: raise SystemExit(f"unknown {kind}: {i}")
    return i

acts = [tomllib.loads(f.read_text()) for f in sorted((here / "source").glob("[0-9]*.toml"))]
LAST = int(os.environ.get("LAST_ACT", 6))
quests, ACT = {}, {}
for c in acts:
    for q in c["quest"]:
        if q["id"] in quests: raise SystemExit("two quests are called " + q["id"])
        if c.get("act", 0) <= LAST: quests[q["id"]] = q; ACT[q["id"]] = c.get("act", 0)

# source/layout.toml puts the missions into tabs. Its head explains the rows.
LAYOUT = tomllib.loads((here / "source/layout.toml").read_text())
IMAGES = json.loads((here / "source/images.json").read_text()) if (here / "source/images.json").exists() else {}
OPENS_ACT = {0: [], 1: ["iron"], 2: ["frostmaw"], 3: ["infernal_dragon"], 4: ["underworld_knight"], 5: ["warden"], 6: ["ender_guardian"]}
STEP = 2.5
# Places too small or too tame for a path: a tab with extra = true takes them off their map, and no mission waits for them.
EXTRA = {w for t in LAYOUT["tab"] if t.get("extra") for r in t["rows"] for w in r.split() if w != "."}
NEEDS = {k: list(q.get("needs", [])) for k, q in quests.items()}   # as written in the act files

SIDE = {w.lstrip("^") for t in LAYOUT["tab"] for r in t.get("rows", []) for w in r.split()}

def place(tab):
    """Turns the rows of a tab into positions and order. Returns its mission ids, reading order."""
    if "map" in tab: return [k for k, q in quests.items() if ACT[k] == tab["map"] and k not in SIDE]
    grid, ids = {}, []
    for y, row in enumerate(tab["rows"]):
        x, last, arrow = -1, None, False
        for w in row.split():
            if w in (">", "."): arrow = w == ">"; continue
            x += 1
            if w == "-": last, arrow = None, False; continue
            k = w.lstrip("^")
            if k not in quests:
                if any(k == q["id"] for c in acts for q in c["quest"]): last, arrow = None, False; continue
                raise SystemExit(f"{tab['file']}: no mission called {k}")
            q = quests[k]
            if "at" in q and not tab.get("extra"): raise SystemExit(k + " is in the layout twice")
            above = next((grid[x, n] for n in range(y - 1, -1, -1) if (x, n) in grid), None)
            q["at"] = [x * STEP, y * STEP]
            q["needs"] = tab.get("needs", {}).get(k) or ([above] if w[0] == "^" else [last] if arrow and last else tab.get("opens_with") or OPENS_ACT[ACT[k]])
            grid[x, y] = last = k; arrow = False; ids.append(k)
    if len(tab.get("labels", tab["rows"])) != len(tab["rows"]): raise SystemExit(f"{tab['file']}: one label per row, please")
    for k in tab.get("needs", {}):
        if k in quests and k not in ids: raise SystemExit(f"{tab['file']}: needs names {k}, which is not in the rows")
    return ids

tabs = [t | {"ids": place(t)} for t in LAYOUT["tab"]]
tabs = [t for t in tabs if t["ids"]]
def path(d):
    """A needed mission, or what that one needed if it is now an extra."""
    return [x for n in NEEDS[d] for x in path(n)] if d in EXTRA else [d]
for k, q in quests.items():
    if k in EXTRA: q["optional"] = True
    elif set(q.get("needs", [])) & EXTRA:
        q["needs"] = list(dict.fromkeys(x for d in q["needs"] for x in path(d))) or OPENS_ACT[ACT[k]]
if lost := [k for k, q in quests.items() if "at" not in q]: raise SystemExit("not in the layout: " + ", ".join(lost))
TAB_OF = {k: t for t in tabs for k in t["ids"]}
PLAIN = tomllib.loads((here / "source/rewards.fallback").read_text())
loot = json.loads(LOOT.read_text()) if LOOT.exists() else {}
pools = {a: {k: loot.get(a, {}).get(k) or PLAIN.get(a, {}).get(k) or [] for k in ("dungeon", "gate")} | {"bosses": loot.get(a, {}).get("bosses", {})} for a in "123456"}

def item(x):
    if isinstance(x, list): x = {"item": x[0], "count": x[1]}
    if "book" in x: x = {"item": "minecraft:enchanted_book", "nbt": {"StoredEnchantments": [{"id": check("enchantments", x["book"]), "lvl": x["level"]}]}}
    if "potion" in x: x = {"item": "minecraft:potion", "nbt": {"Potion": check("potions", x["potion"])}}
    r = {"item": check("items", x["item"])}
    if x.get("nbt"): r["item"] = {"id": x["item"], "Count": 1, "tag": x["nbt"]}
    if x.get("count", 1) > 1: r["count"] = x["count"]
    return r

places, tags, tables = {}, {}, []
def table(act, kind, title):
    pool = pools[act][kind]
    if not pool: return None
    k = num("table", act, kind)
    if all(t["id"] != f"{k:016X}" for t in tables):
        tables.append({"id": f"{k:016X}", "order_index": len(tables), "title": title, "icon": "minecraft:chest", "loot_size": 1,
                       "rewards": [item(x) | ({"weight": float(x["weight"])} if isinstance(x, dict) and "weight" in x else {}) for x in pool], "_file": f"act_{act}_{kind}"})
    return Long(k)

def pick_table(k, q):
    n = num("pick", k)
    if all(t["id"] != f"{n:016X}" for t in tables):
        tables.append({"id": f"{n:016X}", "order_index": len(tables), "title": "Choose one", "icon": q["icon"], "loot_size": 1, "rewards": [item(x) for x in q["pick"]], "_file": "pick_" + k})
    return Long(n)

SKILL = {"class": ("class_skills", "1 class skill point", "minecraft:nether_star"), "weapon": ("weapon_skills", "1 weapon skill point", "minecraft:iron_sword")}

def link(text, command, color):
    return json.dumps({"text": text, "color": color, "underlined": True, "clickEvent": {"action": "run_command", "value": command}, "hoverEvent": {"action": "show_text", "contents": "Carry your Explorer's Compass and click"}})

def build(q):
    k, tab = q["id"], TAB_OF[q["id"]]
    act = str(ACT[k])
    text, tasks, rewards = [l for l in q["text"].strip().split("\n")], [], []
    seen = {}
    def own(kind, t):  # saved progress hangs on these ids, so they must not depend on what else the mission has
        seen[kind, t] = seen.get((kind, t), -1) + 1
        return code(k, kind, t, seen[kind, t])
    def task(t, **d): tasks.append({"id": own("task", t), "type": t} | d)
    if p := q.get("place"):
        ids = p if isinstance(p, list) else [p]
        for i in ids: check("structures", i)
        name = q.get("place_name", q["title"])
        places[k] = {"name": name, "ids": ids, "dim": q.get("dim", "minecraft:overworld")}
        if len(ids) > 1: tags[k] = ids
        deep = q.get("underground")
        if deep and not q.get("own_directions"): text += ["", "&bThis place is under the ground.&r " + (deep if isinstance(deep, str) else "Go where the needle points and dig down in steps.") + " Hold the compass to see how deep it is."]
        if q.get("visit", True): task("structure", title=q.get("visit", "Find " + name) + (" (underground)" if deep and "underground" not in name else ""), icon="minecraft:filled_map", structure=ids[0] if len(ids) == 1 else "#quests:" + k)
        text += ["", link("» Point my compass here", f"/quest_compass {k}", "aqua"), link("» Find a different one", f"/quest_compass {k} next", "gray")]
    for b in [q["boss"]] if "boss" in q else []:
        task("kill", title="Defeat " + q.get("boss_name", q["title"]), entity=check("entities", b), value=Long(1))
    for e, n, name in q.get("kill", []): task("kill", title=f"Defeat {n} {name}", entity=check("entities", e), value=Long(n))
    for i, n in q.get("items", []): task("item", item=check("items", i), count=Long(n))
    if "stat" in q: task("stat", title=q["stat"][2], icon="minecraft:chest", stat=check("stats", q["stat"][0]), value=q["stat"][1])
    if "advancement" in q: task("advancement", title=q["advancement"][1], icon=q["icon"], advancement=check("advancements", q["advancement"][0]), criterion="")
    if q.get("read"): task("checkmark", title=q["read"])
    if not tasks: raise SystemExit("no task in " + k)

    def reward(t, **d): rewards.append({"id": own("reward", t), "type": t} | d)
    for x in q.get("rewards", []): reward("item", **item(x))
    if "boss" in q:
        for x in pools.get(act, {}).get("bosses", {}).get(q["boss"], []): reward("item", **item(x))
    if "pick" in q: reward("choice", title="Choose one", table_id=pick_table(k, q))
    if "skill_point" in q:
        category, title, icon = SKILL[q["skill_point"]]
        reward("command", title=title, icon=icon, command=f"/puffish_skills points add {{p}} skill_tree_rpgs:{category} 1", elevate_perms=True, silent=True)
    if n := q.get("racial_points"): rewards.append({"id": own("racial_seal", "item"), "type": "item"} | item(["elementary_races:racial_seal", n]))   # its own kind, so no other reward's id moves
    if q.get("gate") and (t := table(act, "gate", "Choose one")): reward("choice", table_id=t)
    if act in pools and (q.get("pool") or q.get("gate") or "boss" in q and not ("rewards" in q or "pick" in q)) and (t := table(act, "dungeon", f"Act {act} find")): reward("random", table_id=t)
    if n := q.get("levels", 5 if "boss" in q else 2 if q.get("place") else 0): reward("xp_levels", xp_levels=n)
    if COINS:   # "coins" is its own kind, so no other reward's id moves
        kind = "gate" if q.get("gate") else "boss" if "boss" in q else "mission"
        rewards.append({"id": own("coins", "item"), "type": "item"} | item([COINS["item"], COINS["acts"][act][kind]]))

    for d in q.get("needs", []):
        if d not in quests: raise SystemExit(f"{k} needs unknown quest {d}")
    look = {"shape": "gear", "size": 2.5} if q.get("gate") else {"shape": "hexagon", "size": 1.75} if "boss" in q else {} if q.get("place") else {"shape": q.get("shape", "rsquare")}
    r = {"id": code(k), "title": q["title"], "icon": check("items", q["icon"]), "x": float(q["at"][0]), "y": float(q["at"][1])} | look
    if k == tab["start"]: r |= {"shape": "octagon", "size": 1.5} if r.get("size", 1) < 1.5 else {}
    if "subtitle" in q: r["subtitle"] = q["subtitle"]
    r["description"] = text
    if q.get("needs"): r["dependencies"] = [code(d) for d in q["needs"]]
    if q.get("optional"): r["optional"] = True
    r["tasks"] = tasks
    if rewards: r["rewards"] = rewards
    return r

shutil.rmtree(OUT, ignore_errors=True); shutil.rmtree(DATA, ignore_errors=True)
for d in (OUT / "chapters", OUT / "reward_tables", DATA / "data/quests/tags/worldgen/structure", here / "kubejs/server_scripts"): d.mkdir(parents=True, exist_ok=True)
groups = {g["title"]: code("group", g["title"]) for g in LAYOUT["group"]}
def door(t, n, k):
    """A shortcut to a mission of another tab, in a row under the missions."""
    y = (len(t["rows"]) + .4) * STEP
    return {"id": code("door", t["file"], k), "linked_quest": code(k), "x": n * STEP, "y": y, "shape": "diamond"}
where = {}
for n, t in enumerate(tabs):
    f = t["file"]
    if n: n += 1  # 1 is the shop
    start = t["start"] = t.get("start") or next((k for k in t["ids"] if quests[k]["at"][0] == 0), min(t["ids"], key=lambda k: quests[k]["at"][0]))
    t["ids"].sort(key=lambda k: k != start)
    body = [build(quests[k]) for k in t["ids"]]
    doors = [k for k in t.get("doors", []) if k in quests]
    (OUT / f"chapters/{f}.snbt").write_text(snbt({"id": code("chapter", f), "group": groups.get(t.get("group"), ""), "order_index": n, "filename": f, "title": t["title"], "icon": check("items", t["icon"]),
        "subtitle": [t["goal"], f"Start with: {quests[start]['title']}"], "default_quest_shape": "", "default_hide_dependency_lines": False, "autofocus_id": code(start)}
        | ({"images": [{"rotation": 0.0, "hover": [], "click": "", "dev": False, "corner": False} | {a: float(b) if a in ("x", "y", "width", "height") else b for a, b in i.items()} for i in IMAGES[f]]} if f in IMAGES else {})
        | {"quests": body, "quest_links": [door(t, m, k) for m, k in enumerate(doors)]}) + "\n")
    where[f] = {"group": t.get("group", ""), "title": t["title"], "goal": t["goal"], "start": start, "labels": [{"text": l, "y": y * STEP} for y, l in enumerate(t.get("labels", []))],
                "missions": [{"id": k, "title": quests[k]["title"], "x": quests[k]["at"][0], "y": quests[k]["at"][1], "size": b.get("size", 1), "shape": b.get("shape", "circle"), "needs": [d for d in quests[k]["needs"] if d in t["ids"]]} for k, b in zip(t["ids"], body)],
                "doors": [{"to": k, "tab": TAB_OF[k]["file"], "x": m * STEP, "y": (len(t["rows"]) + .4) * STEP} for m, k in enumerate(doors)]}
(here / "layout.json").write_text(json.dumps(where, indent=1, ensure_ascii=False))
if (SHOP / "config/ftbquests/quests").exists(): shutil.copytree(SHOP / "config/ftbquests/quests", OUT, dirs_exist_ok=True)  # the shop tab
for t in tables:
    f = t.pop("_file"); (OUT / f"reward_tables/{f}.snbt").write_text(snbt(t) + "\n")
(OUT / "chapter_groups.snbt").write_text(snbt({"chapter_groups": [{"id": groups[g["title"]], "title": g["title"], "icon": check("items", g["icon"])} for g in LAYOUT["group"] if any(t.get("group") == g["title"] for t in tabs)]}) + "\n")
(OUT / "data.snbt").write_text(snbt({"version": 13, "title": "Oathfall", "icon": "minecraft:writable_book", "default_reward_team": False, "default_consume_items": False, "default_autoclaim_rewards": "disabled",
    "default_quest_shape": "circle", "default_quest_disable_jei": False, "emergency_items_cooldown": 300, "drop_loot_crates": False, "loot_crate_no_drop": {"passive": 4000, "monster": 600, "boss": 0},
    "disable_gui": False, "grid_scale": 0.5, "pause_game": False, "lock_message": "", "progression_mode": "flexible", "detection_delay": 20, "drop_book_on_death": False, "show_lock_icons": True}) + "\n")
(DATA / "pack.mcmeta").write_text(json.dumps({"pack": {"pack_format": 15, "description": "Structure groups for the quest book"}}, indent=2))
for k, ids in tags.items(): (DATA / f"data/quests/tags/worldgen/structure/{k}.json").write_text(json.dumps({"values": [{"id": i, "required": False} for i in ids]}, indent=1))
# Least distance from the world's middle for places of later acts (parts/act-distances).
FAR = {p: a["min"] for a in json.loads((here.parent / "act-distances/distances.json").read_text()).values() for p in a["places"]}
for p in places.values():
    if far := min(FAR.get(i, 0) for i in p["ids"]): p["min"] = far
js = (here / "source/quest_compass.template.js").read_text().replace("/*PLACES*/", json.dumps(places, indent=1, ensure_ascii=False))
(here / "kubejs/server_scripts/quest_compass.js").write_text(js)
for f in ("quest_boss_credit.js", "quest_menu.js"): (here / "kubejs/server_scripts" / f).write_text((here / "source" / f).read_text())
NAMES = json.loads((here / "source/names.json").read_text())  # in-game names, only for missions.md
def name(i):
    tag = i.get("tag", {}) if isinstance(i, dict) else {}
    short = lambda x: x.split(":")[1].replace("ts.", "").replace("_", " ")
    if e := tag.get("StoredEnchantments"): return f"enchanted book ({short(e[0]['id']).title()} {e[0]['lvl']})"
    if p := tag.get("Potion"): return "Potion of " + short(p.replace("long_", "").replace("strong_", "")).title() + (" (long)" if "long_" in p else " (strong)" if "strong_" in p else "")
    if d := tag.get("display"): return json.loads(d["Name"])["text"]
    i = i["id"] if isinstance(i, dict) else i
    return short(i) if "music_disc" in i else NAMES.get(i) or short(i)
md = ["# All missions", "", "Side missions are marked with (side). Change anything you like and tell us."]
group = None
for t in tabs:
    if t.get("group") != group: group = t.get("group"); md += ["", f"## {group}"]
    md += ["", ("### " if group else "## ") + t["title"], t["goal"], "", "| Mission | What to do | Reward |", "|---|---|---|"]
    for q in (quests[k] for k in t["ids"]):
        r = build(q)
        picks = [item(x) for x in q.get("pick", [])]
        do = [t.get("title") or f"Get {int(t['count'])} {name(t['item'])}" for t in r["tasks"]]
        get = [f"{x.get('count', 1)} {name(x['item'])}" if x["type"] == "item" else f"{x['xp_levels']} level{'s' * (x['xp_levels'] > 1)}" if x["type"] == "xp_levels" else "random find" if x["type"] == "random" else x["title"] if x["type"] == "command"
               else "choose " + " / ".join(f"{i.get('count', 1)} {name(i['item'])}" for i in picks) if picks else "pick one big reward" for x in r.get("rewards", [])]
        md.append(f"| {q['title']}{' (side)' if q.get('optional') else ''} | {'; '.join(do)} | {', '.join(get)} |")
(here / "missions.md").write_text("\n".join(md) + "\n")
plan = json.loads((ROOT / "balance/acts.json").read_text())
used = {i for p in places.values() for i in p["ids"]}; bosses = {q.get("boss") for q in quests.values()}
for a in map(str, range(1, LAST + 1)):
    print(f"Act {a}: {sum(ACT[k] == int(a) for k in quests)} missions. No mission for:", ", ".join(sorted(set(plan["structures"][a]) - used) + sorted(set(plan["bosses"][a]) - bosses)) or "nothing")
print(len(quests), "missions in", len(tabs), "tabs")
for k, ids in tomllib.loads((here / "source/biomes.toml").read_text()).items():
    ns, name = k.split(":"); f = DATA / f"data/{ns}/tags/worldgen/biome/{name}.json"; f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"values": [{"id": i, "required": False} for i in ids]}, indent=1))
fn = DATA / "data/quests"; (fn / "advancements").mkdir(); (fn / "functions").mkdir()
(fn / "advancements/starting_book.json").write_text(json.dumps({"criteria": {"joined": {"trigger": "minecraft:tick"}}, "rewards": {"function": "quests:starting_book"}}))
(fn / "functions/starting_book.mcfunction").write_text("give @s ftbquests:book\n")
for b in SILENT_BOSSES:
    n = "killed_" + b.split(":")[1]
    (fn / f"advancements/{n}.json").write_text(json.dumps({"criteria": {"killed": {"trigger": "minecraft:player_killed_entity", "conditions": {"entity": {"type": check("entities", b)}}}}, "rewards": {"function": f"quests:{n}"}}))
    (fn / f"functions/{n}.mcfunction").write_text(f"advancement revoke @s only quests:{n}\nquest_credit {b}\n")
print("rewards from", "the loot list" if loot else "the plain fallback")
