"""The Fruit Mastery tree: one seed, three branches, and on each branch a fork into two paths. Taking one side of a fork closes the other.
A path has two lanes that end in a choice between two talents, and a last upgrade below them. make_files.py writes it with files().

The stats and talents are attributes. Ours are registered in FruitPower.java and Mastery.java, and Mastery.java says what a talent does.
Times and limits in the texts below stand in Mastery.java too, so change both. Change PREFIX when the shape of the tree changes:
the skills mod counts only upgrades that exist, so new names give everyone their points back (oathfall_fruits.js tells them)."""
import re

PREFIX, BUYABLE, LAST_COST = "tree_", 30, 3
OURS, BOW = "oathfall_fruits:", "ranged_weapon:"
LANE, PATH, ROW = 20, 92, 38   # half the distance between two lanes, the distance between two paths, and between two rows
TOP = -58   # the screen opens with its middle at 0, so the seed is the first thing in view

STATS = {  # attribute, operation, how a line says it
    "fruit": (OURS + "fruit_power", "multiply_base", "Fruit moves hit {:g}% {}", ("harder", "softer")),
    "haste": (OURS + "move_haste", "multiply_base", "Fruit moves come back {:g}% {}", ("sooner", "later")),
    "charge": (OURS + "charge_speed", "multiply_base", "Energy charges {:g}% {}", ("faster", "slower")),
    "thrift": (OURS + "energy_saved", "addition", "Fruit moves cost {:g}% {} energy", ("less", "more")),
    "nimble": ("combatroll:recharge", "multiply_base", "Your dodge comes back {:g}% {}", ("sooner", "later")),
    "attack": ("generic.attack_damage", "addition", "{:g} {} attack damage", ("more", "less")),
    "swing": ("generic.attack_speed", "multiply_base", "You swing {:g}% {}", ("faster", "slower")),
    "aim": (BOW + "damage", "multiply_base", "Bows and crossbows hit {:g}% {}", ("harder", "softer")),
    "draw": (BOW + "haste", "multiply_base", "You draw bows and crossbows {:g}% {}", ("faster", "slower")),
    "health": ("generic.max_health", "addition", "{:g} {}", ("more hearts", "fewer hearts")),
    "armor": ("generic.armor", "addition", "{:g} {} armor", ("more", "less")),
    "speed": ("generic.movement_speed", "multiply_base", "You move {:g}% {}", ("faster", "slower")),
}

def path(id, name, icon, about, gives, left, right, talents, last):
    return dict(id=id, name=name, icon=icon, about=about, gives=gives, lanes=(left, right), talents=talents, last=last)

# A lane is (name, icon, stat, value). A talent is (id, name, icon, what it says, value); {} in the text is the value.
SEED = ("The Seed", "glow_berries", dict(health=2))
BRANCHES = [
    dict(id="fruit", name="Fruit", icon="nether_star", about="For those who win with their moves.", gives=dict(fruit=.02), paths=[
        path("meteor", "Meteor", "fire_charge", "Few moves, but heavy ones.", dict(fruit=.10, haste=-.08),
             ("Force", "blaze_powder", "fruit", .02), ("Focus", "lightning_rod", "charge", .05),
             [("opening_blow", "Opening Blow", "firework_star", "Fruit moves hit {}% harder on enemies with more than 80% of their health.", .15),
              ("finishing_blow", "Finishing Blow", "netherite_axe", "Fruit moves hit {}% harder on enemies with less than 35% of their health.", .15)],
             ("full_charge", "Full Charge", "beacon", "Start a move with at least 95 energy, and your moves hit {}% harder for 4 seconds.", .25)),
        path("tempest", "Tempest", "trident", "Many quick moves, one after the other.", dict(haste=.10, fruit=-.04),
             ("Haste", "clock", "haste", .02), ("Thrift", "amethyst_shard", "thrift", .03),
             [("kill_energy", "Harvest", "wheat", "Every enemy you kill gives you {} energy.", 12),
              ("move_energy", "Flow", "heart_of_the_sea", "Fruit moves that hit give you {} energy, at most twice a second.", 2)],
             ("storm", "Eye of the Storm", "ender_eye", "Every move you start makes your moves hit {}% harder for 6 seconds. This adds up to 5 times.", .04))]),
    dict(id="weapon", name="Weapon", icon="iron_sword", about="For those who fight between their moves.", gives=dict(swing=.03), paths=[
        path("blade", "Blade", "diamond_sword", "Stay close and never stop swinging.", dict(attack=1, aim=-.10),
             ("Power", "iron_axe", "attack", 1), ("Tempo", "feather", "swing", .03),
             [("strike_energy", "Soul Drinker", "redstone", "Hitting with a melee weapon gives you {} energy, at most twice a second.", 4),
              ("spellblade", "Spellblade", "enchanted_book", "After you start a move, your next melee hit within 5 seconds does {}% more.", .4)],
             ("blade_dance", "Blade Dance", "netherite_sword", "Every melee hit stores {}% for your next move, up to 5 times. The move then hits that much harder for 4 seconds.", .06)),
        path("hunter", "Hunter", "bow", "Keep your distance and pick your prey.", dict(aim=.08, swing=-.05),
             ("Aim", "arrow", "aim", .04), ("Draw", "string", "draw", .04),
             [("mark", "Marked Prey", "spectral_arrow", "Your arrows mark an enemy for 6 seconds. Fruit moves hit it {}% harder.", .2),
              ("shot_energy", "Siphon Shot", "tipped_arrow", "Hitting with an arrow gives you {} energy, at most twice a second.", 6)],
             ("long_shot", "Eagle Eye", "spyglass", "Arrows hit {}% harder on enemies more than 12 blocks away.", .25))]),
    dict(id="body", name="Body", icon="iron_chestplate", about="For those who want to stay standing.", gives=dict(armor=1), paths=[
        path("mountain", "Mountain", "shield", "Take the hit and stay where you are.", dict(health=4, speed=-.04),
             ("Vigor", "golden_apple", "health", 2), ("Guard", "netherite_scrap", "armor", 1),
             [("last_stand", "Last Stand", "goat_horn", "Below 35% of your health you take {}% less damage.", .2),
              ("iron_will", "Iron Will", "anvil", "While you charge energy you take {}% less damage.", .35)],
             ("undying", "Undying", "totem_of_undying", "A hit that would kill you leaves you with a quarter of your health. Works once every 5 minutes.", 1)),
        path("wind", "Wind", "elytra", "What cannot be caught cannot be hurt.", dict(speed=.05, health=-2),
             ("Swift", "leather_boots", "speed", .03), ("Nimble", "rabbit_foot", "nimble", .05),
             [("slipstream", "Slipstream", "phantom_membrane", "Every dodge gives you {} energy.", 8),
              ("riposte", "Riposte", "prismarine_shard", "For 3 seconds after a dodge, your moves and weapons hit {}% harder.", .15)],
             ("ghost_step", "Ghost Step", "white_candle", "For 2 seconds after a dodge you take {}% less damage.", .3))]),
]
MIDDLE = PATH * (2 * len(BRANCHES) - 1) // 2

def number(value):
    return f"{round(value * 100, 1):g}" if value < 1 else f"{value:g}"

def line(stat, value):
    _, operation, text, (up, down) = STATS[stat]
    shown = value / 2 if stat == "health" else value * 100 if "%" in text else value
    said = text.format(round(abs(shown), 1), up if value > 0 else down)
    return re.sub(r"^1 (\w+) hearts", r"1 \1 heart", said).replace("fewer heart", "less heart") if abs(shown) == 1 else said

def give(attribute, operation, value):
    return {"type": "puffish_skills:attribute", "data": {"attribute": attribute, "operation": operation, "value": value}}

def files():
    """definitions, skills and connections, as the skills mod reads them."""
    definitions, skills, links, rivals = {}, {}, [], []

    def node(id, title, icon, x, y, *parents, about=None, stats=None, talent=None, choice=None, **more):
        stats = stats or {}
        text = [{"text": t, "color": c} for t, c in (
            [(about, "gray" if stats else "white")] if about else []) + [(line(s, v) + ".", "green" if v > 0 else "red") for s, v in stats.items()]
            + ([(f"Choose one: this closes {choice}.", "gold")] if choice else [])
            + ([(f"Costs {more['cost']} points.", "gold")] if "cost" in more else [])]
        for t in text[:-1]: t["text"] += "\n"
        rewards = [give(STATS[s][0], STATS[s][1], v) for s, v in stats.items()] + ([give(OURS + talent[0], "addition", talent[1])] if talent else [])
        definitions[PREFIX + id] = {"title": title, "description": ["", *text], "icon": {"type": "item", "data": {"item": "minecraft:" + icon}}, "rewards": rewards, **more}
        skills[PREFIX + id] = {"definition": PREFIX + id, "x": x - MIDDLE, "y": round(TOP + y * ROW), **({} if parents else {"root": True})}
        links.extend([PREFIX + p, PREFIX + id] for p in parents)

    name, icon, gives = SEED
    node("seed", name, icon, MIDDLE, 0, about="Everything grows from here.", stats=gives, frame="goal", size=1.25)
    for b, branch in enumerate(BRANCHES):
        center = PATH * (2 * b) + PATH // 2
        node(branch["id"], branch["name"], branch["icon"], center, 1.4, "seed", about=branch["about"], stats=branch["gives"], frame="goal", size=1.15)
        for side, p in enumerate(branch["paths"]):
            x, other = PATH * (2 * b + side), branch["paths"][1 - side]
            node(p["id"], "Path: " + p["name"], p["icon"], x, 2.6, branch["id"], about=p["about"], stats=p["gives"], choice="the path " + other["name"], frame="goal", size=1.15)
            ends = []
            for lane, ((title, icon, stat, value), talent) in enumerate(zip(p["lanes"], p["talents"])):
                at, id = x + (LANE if lane else -LANE), p["id"] + "_" + stat
                node(id + "_1", title, icon, at, 3.8, p["id"], stats={stat: value})
                node(id + "_2", title, icon, at, 4.8, id + "_1", stats={stat: value})
                key, title2, icon2, text, much = talent
                node(key, title2, icon2, at, 5.8, id + "_2", about=text.format(number(much)), talent=(key, much), choice=p["talents"][1 - lane][1], frame="challenge")
                node(id + "_3", title, icon, at, 6.8, key, stats={stat: value})
                ends.append(id + "_3")
            key, title, icon, text, much = p["last"]
            node(key, title, icon, x, 8, *ends, about=text.format(number(much)), talent=(key, much), cost=LAST_COST, frame="challenge", size=1.35)
            rivals.append([PREFIX + t[0] for t in p["talents"]])
        rivals.append([PREFIX + p["id"] for p in branch["paths"]])
    return {"definitions": definitions, "skills": skills, "connections": {"normal": {"bidirectional": links}, "exclusive": {"bidirectional": rivals}}}

if __name__ == "__main__":
    tree = files()
    costs = {id: d.get("cost", 1) for id, d in tree["definitions"].items()}
    print(len(costs), "upgrades,", BUYABLE, "points to spend")
    for id, d in tree["definitions"].items(): print(f"  {id}: {d['title']}: " + "".join(t["text"] for t in d["description"][1:]).replace("\n", " "))
