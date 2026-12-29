"""The fruit gear: numbers, texts, recipes, models and boss drops, all from the tables below.
Usage: python3 -I gear/gen.py   (writes into source/oathfall-fruits/resources and kubejs/server_scripts, then run build.sh)"""
import importlib.util, json, shutil
from pathlib import Path
here = Path(__file__).resolve().parent
fruit_classes, root = here.parent, here.parents[2]
res = fruit_classes / "source/oathfall-fruits/resources"
spec = importlib.util.spec_from_file_location("draw", here / "draw.py"); draw = importlib.util.module_from_spec(spec); spec.loader.exec_module(draw)
NS = "oathfall_fruits"

# A legendary weapon of the Arsenal does LEGENDARY damage (what the item adds). A fruit weapon of the same kind does a fifth less in total
# and gives this much more power to its fruit: more on light weapons, because heavy ones already help every fruit through their damage.
KINDS = {  # arsenal damage, speed, fruit power, Better Combat moves, held like
    "claymore": (13, -3.0, .60, "claymore", "claymore_32"), "maul": (16, -3.2, .60, "hammer", "double_axe_24"),
    "axe": (11, -2.8, .65, "double_axe", "double_axe_24"), "glaive": (9.3, -2.6, .75, "glaive", "spear_32"), "scythe": (9.3, -2.6, .75, "scythe", "spear_32"),
    "spear": (8, -2.6, .90, "spear", "spear_32"), "sword": (8, -2.4, .90, "sword", "claymore_24")}
WEAKER = .8
LEGENDARY_BOW, BOW_POWER, RING_POWER, NECKLACE_POWER = 13.5, .55, .35, .30
WEAPONS = {  # fruit: kind, name, a line about it
    "pyro": ("claymore", "Emberheart", "The core never went out."), "nowy": ("glaive", "Winter's Verdict", "It passes only one sentence."),
    "lectro": ("spear", "Stormspike", "It points at the sky when nobody holds it."), "nebu": ("sword", "Mistwalker", "You hear it after it has gone past."),
    "zyra": ("axe", "Worldbreaker", "For when two fists are not enough."), "atsu": ("maul", "Collapsar", "It pulls back."),
    "ope": ("sword", "Meridian", "A clean cut through the space between."), "sonna": ("axe", "Crescendo", "Every swing lands on the beat."),
    "nita": ("claymore", "Starfall", "One star on the blade for each wish."), "vita": ("glaive", "Thornmother", "Water it now and then."),
    "fryda": ("sword", "Final Cut", "There is no second take."), "goddy": ("spear", "Dawnpiercer", "The night ends where it lands."),
    "darky": ("scythe", "Nightreaper", "The eye is always open.")}
GROUPS = {  # bow name, its line, necklace name, fruits
    "skyfire": ("Skyfire", "Its arrows leave a trail like a festival.", "Skyfire Chain", ("pyro", "lectro", "sonna")),
    "hoarfern": ("Hoarfern", "Frost and fern grow on the same branch.", "Hoarfern Chain", ("nowy", "nebu", "vita")),
    "event_horizon": ("Event Horizon", "The arrow has already hit.", "Event Horizon Chain", ("atsu", "ope", "nita")),
    "duskdawn": ("Dusk and Dawn", "One arm for each half of the day.", "Dusk and Dawn Chain", ("zyra", "fryda", "goddy", "darky"))}
RINGS = {f: f"{f.capitalize()} Signet" for f in WEAPONS}
# One armor set per fruit, items of other mods. FruitArmor.java gives them these stats, so that all sets are worth the same (Ignitium has 32 armor, 16 toughness)
ARMOR_POWER = .08   # each piece, for its own fruit
SLOTS = {"helmet": 6, "chestplate": 10, "leggings": 8, "boots": 6}   # armor points
TOUGHNESS, STEADY = 4, .1
TARS_PIECES = dict(zip(SLOTS, ("helm", "brustpanzer", "beinschutz", "stiefel")))
TARS = {"pyro": "dylan", "nowy": "ayaz", "lectro": "arzu", "nebu": "shogun", "zyra": "danilo", "atsu": "demir", "ope": "janus", "sonna": "ezgi",
        "nita": "evren", "vita": "tolga", "fryda": "kayra", "darky": "kaan"}   # Goddy has the Angel set of Epic Paladins, which keeps its own stats
# Any four of these, all dropped by bosses of Acts 5 and 6, a nether star and any fruit make a Fruit Heart
TROPHIES = ["cataclysm:ignitium_ingot", "cataclysm:cursium_ingot", "cataclysm:witherite_ingot", "cataclysm:void_core", "cataclysm:essence_of_the_storm", "cataclysm:lacrima",
            "cataclysm:monstrous_horn", "cataclysm:ancient_metal_ingot", "monsterexpansion:hoarfrost_shard", "monsterexpansion:rhyza_gleam_core"]
# The chance of a Fruit Heart the first time you beat a boss of that act, and every time after
DROPS = {"5": .15, "6": .35}; AGAIN = .05
NO_HEART = {"netherman:azazel", "threateningly_mobs:hypocritical_saint"}   # first forms: the second one counts

power = lambda f: f"{NS}:{f}_power"
gear, lang = [], {}
def add(id, name, line=None, **data):
    gear.append({"id": id, **data}); lang[f"item.{NS}.{id}"] = name
    if line: lang[f"item.{NS}.{id}.line"] = line
def put(rel, data):
    f = res / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(data, indent=1) + "\n")
model = lambda parent, tex: {"parent": parent, "textures": {"layer0": f"{NS}:item/{tex}"}}

add("fruit_heart", "Fruit Heart", "Cut it at a stonecutter into fruit gear of your choice: a weapon, a bow, a ring, a necklace or a piece of armor.", kind="heart")
for f, (kind, name, line) in WEAPONS.items():
    damage, speed, more, moves, held = KINDS[kind]
    add(f"blade_{f}", name, line, kind="blade", damage=round((damage + 1) * WEAKER - 1, 1), speed=speed, power={power(f): more})
    put(f"data/{NS}/weapon_attributes/blade_{f}.json", {"parent": f"bettercombat:{moves}"})
    put(f"assets/{NS}/models/item/blade_{f}.json", model(f"arsenal:item/base/{held}", f"blade_{f}"))
for g, (name, line, chain, fruits) in GROUPS.items():
    add(f"bow_{g}", name, line, kind="bow", damage=round(LEGENDARY_BOW * WEAKER, 1), power={power(f): BOW_POWER for f in fruits})
    put(f"data/{NS}/weapon_attributes/bow_{g}.json", {"parent": "bettercombat:bow_two_handed_heavy"})
    put(f"assets/{NS}/models/item/bow_{g}.json", model("arsenal:item/base/bow_24", f"bow_{g}") | {"overrides": [
        {"predicate": {"pulling": 1, **({"pull": at} if at else {})}, "model": f"{NS}:item/bow_{g}_pulling_{i}"} for i, at in enumerate((0, .65, .9))]})
    for i in range(3): put(f"assets/{NS}/models/item/bow_{g}_pulling_{i}.json", model(f"{NS}:item/bow_{g}", f"bow_{g}_pulling_{i}"))
for f, name in RINGS.items(): add(f"ring_{f}", name, kind="ring", power={power(f): RING_POWER})
for g, (_, _, chain, fruits) in GROUPS.items(): add(f"necklace_{g}", chain, kind="necklace", power={power(f): NECKLACE_POWER for f in fruits})
for item in gear:
    if item["kind"] in ("heart", "ring", "necklace"): put(f"assets/{NS}/models/item/{item['id']}.json", model("minecraft:item/generated", item["id"]))
put(f"{NS}/gear.json", gear)
put("assets/oathfall_fruit_gear/lang/en_us.json", lang)   # its own file: the main one is written by hand

textures = res / f"assets/{NS}/textures/item"; shutil.rmtree(textures, ignore_errors=True); textures.mkdir(parents=True)
for name, picture in draw.pictures(): picture.save(textures / f"{name}.png")

for kind in ("ring", "necklace"):
    put(f"data/curios/tags/items/{kind}.json", {"replace": False, "values": [f"{NS}:{i['id']}" for i in gear if i["kind"] == kind]})
put(f"data/{NS}/tags/items/late_trophies.json", {"replace": False, "values": [{"id": t, "required": False} for t in TROPHIES]})
put(f"data/{NS}/tags/items/fruits.json", {"replace": False, "values": [f"spmovesets:fruta_{f}" for f in WEAPONS]})
put(f"data/{NS}/recipes/fruit_heart.json", {"type": "minecraft:crafting_shapeless", "ingredients": [{"item": "minecraft:nether_star"}, {"tag": f"{NS}:fruits"}] + [{"tag": f"{NS}:late_trophies"}] * 4, "result": {"item": f"{NS}:fruit_heart"}})
for item in gear[1:]:   # from a heart, or from another piece of the same kind when you changed your fruit
    others = [i["id"] for i in gear if i["kind"] == item["kind"] and i != item]
    put(f"data/{NS}/recipes/cut/{item['id']}.json", {"type": "minecraft:stonecutting", "ingredient": [{"item": f"{NS}:{o}"} for o in ["fruit_heart", *others]], "result": f"{NS}:{item['id']}", "count": 1})

armor = {}
for slot, points in SLOTS.items():
    pieces = {f: f"tarsendgamearmor:{name}_{TARS_PIECES[slot]}" for f, name in TARS.items()}
    for f, item in pieces.items():
        armor[item] = {"set": {"minecraft:generic.armor": points, "minecraft:generic.armor_toughness": TOUGHNESS, "minecraft:generic.knockback_resistance": STEADY}, "power": {power(f): ARMOR_POWER}}
    angel = f"epicpaladins:angel_{slot}"
    armor[angel] = {"set": {}, "power": {power("goddy"): ARMOR_POWER}}
    for f, item in (pieces | {"goddy": angel}).items():   # Angel can also be made without a heart, so it cannot be cut into the others
        put(f"data/{NS}/recipes/cut/{slot}_{f}.json", {"type": "minecraft:stonecutting", "ingredient": [{"item": i} for i in (f"{NS}:fruit_heart", *pieces.values()) if i != item], "result": item, "count": 1})
put(f"{NS}/armor.json", armor)

bosses = json.loads((root / "balance/acts.json").read_text())["bosses"]
source = (fruit_classes / "gen.py").read_text(); space = {}
exec(source[source.index("BOSSES = {"):source.index("\n# What Growth.java knows")], space)   # the fruit bosses by act
chance = {b: c for act, c in DROPS.items() for b in [*bosses[act], *(f"spmovesets:{e}" for _, e, _, _ in space["BOSSES"][int(act)])] if b not in NO_HEART}
script = fruit_classes / "kubejs/server_scripts/oathfall_fruit_gear.js"
script.write_text(f"""// Written by parts/fruit-classes/gear/gen.py: late bosses can give a Fruit Heart, which is cut into fruit gear at a stonecutter.
// Each player nearby has their own chance: this much on the first win over a boss, {AGAIN} on every later one.
const HEART_CHANCE = {json.dumps(chance)}
EntityEvents.death(event => {{
  const id = String(event.entity.type), first = HEART_CHANCE[id]
  if (!first) return
  event.server.players.filter(p => p.level.dimension == event.entity.level.dimension && p.distanceToEntitySqr(event.entity) < 4096).forEach(p => {{
    const data = p.persistentData, list = String(data.getString('heart_bosses')), beaten = list ? list.split(' ') : []
    const isNew = beaten.indexOf(id) < 0
    if (isNew) data.putString('heart_bosses', beaten.concat(id).join(' '))
    if (Math.random() >= (isNew ? first : {AGAIN})) return
    p.give('{NS}:fruit_heart')
    p.tell(Text.gold('You found a Fruit Heart. Cut it at a stonecutter into fruit gear of your choice.'))
  }})
}})
""")
first = sum(chance.values()); print(f"{len(gear)} items, {len(chance)} bosses, {first:.1f} hearts on average from beating each once")

# What a hit is worth with Sharpness V or Power V and nothing else, next to the Arsenal legendary of the same kind (OathfallFruits.factor)
factor = lambda gear_power: min(4, 1 + .12 * max(0, gear_power - 6) + .1)
print(f"{'kind':9}{'damage':>14}{'fruit moves':>16}")
for kind, (damage, speed, more, *_) in KINDS.items():
    old, new = damage + 1, (damage + 1) * WEAKER
    a, b = factor((old + 3) * 1.4), factor((new + 3) * 1.4) * (1 + more)
    print(f"{kind:9}{old:6.1f}{new:6.1f}{'':4}{a:6.2f}{b:6.2f}  {b / a - 1:+.0%}")
a, b = factor(LEGENDARY_BOW * 1.5), factor(LEGENDARY_BOW * WEAKER * 1.5) * (1 + BOW_POWER)
print(f"{'bow':9}{LEGENDARY_BOW:6.1f}{LEGENDARY_BOW * WEAKER:6.1f}{'':4}{a:6.2f}{b:6.2f}  {b / a - 1:+.0%}")
