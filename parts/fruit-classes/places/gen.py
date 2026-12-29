"""Gives every armor and weapon its place: bonuses for its fruits, damage of its act, no magic stats that do nothing.
Usage: python3 gen.py [gear-dump.json]   Reads armor.txt and weapons.txt, writes the table for our jar (GearPlaces.java).
With a dump from a running server (dump.js, taken with the old gear_places.json emptied) it first renews stats.json, the mods' own numbers."""
import collections, json, re, sys
from pathlib import Path
here = Path(__file__).parent
RESOURCES = here.parent / "source/oathfall-fruits/resources/oathfall_fruits"
SET_POWER = {1: .05, 2: .08, 3: .10, 4: .16, 5: .20, 6: .25}
WEAPON_POWER = {1: .05, 2: .06, 3: .08, 4: .10, 5: .12, 6: .15}
OWN_POWER, SINGLE_POWER = .25, .05   # a fruit's own weapon, and a single piece without a set
OWN = dict(colmillo_salamandra="pyro", lanza_glacial="nowy", pulseras_choque="zyra", baston_tesla="lectro", katana_niebla="nebu", mazo_gravitatorio="atsu", nodachi_cirujano="ope",
           cuchillas_festival="sonna", aro_zodiacal="nita", baculo_arbol="vita", estoque_celuloide="fryda", lanza_serafin="goddy", guadana_heraldo="darky")
STAT = {"attack": "minecraft:generic.attack_damage", "speed": "minecraft:generic.attack_speed", "ranged": "ranged_weapon:damage", "draw": "ranged_weapon:haste"}
ARMOR, TOUGHNESS, HEALTH = "minecraft:generic.armor", "minecraft:generic.armor_toughness", "minecraft:generic.max_health"
PIECE = r"_?(helmet|helm|hood|hat|head|mask|cap|crown|chestplate|chestpiece|chest|tunic|robe|leggings|legs|pants|boots|feet|shoes|skull|cloak|greaves)$"
SLOTS = ("head", "chest", "legs", "feet")


def lines(name):
    return [l for l in (here / name).read_text().splitlines() if l and l[0] != "#"]


sets = [[c.strip() for c in l.split("|")] for l in lines("armor.txt") if "|" in l]
singles = [l.split() for l in lines("armor.txt") if "|" not in l]
groups = [([c.strip() for c in re.split(" ~ ?", l)] + [""])[:6] for l in lines("weapons.txt")]
removed = set(json.loads((RESOURCES / "removed.json").read_text()))


def renew(dump):
    """item -> [slot, armor, toughness] or ["mainhand", damage, speed, bow damage] or ["offhand"] for a shield"""
    known = {}
    prefixes = {p for ids, *_ in sets for p in full(ids)} | {s[0] for s in singles}
    for item, x in json.loads(Path(dump).read_text())["items"].items():
        total = collections.Counter()
        for attribute, how, value in x["slots"].get(x["equip"], []): total[attribute, how] += value
        plain = lambda a: round(total[a, "ADDITION"], 3)
        if x["equip"] in SLOTS:
            if re.sub(PIECE, "", item) in prefixes: known[item] = [x["equip"], plain(ARMOR), plain(TOUGHNESS)]
        elif item not in removed and not re.search("pickaxe|shovel|_hoe$|jewelry|relics", item) and any(re.search(g[0], item) for g in groups):
            if x["shield"]: known[item] = ["offhand"]
            elif plain(STAT["attack"]) or plain(STAT["ranged"]): known[item] = ["mainhand", plain(STAT["attack"]), plain(STAT["speed"]), plain(STAT["ranged"])]
    (here / "stats.json").write_text("{\n" + ",\n".join(f" {json.dumps(i)}: {json.dumps(s)}" for i, s in sorted(known.items())) + "\n}\n")


def full(ids):
    first, *more = ids.split()
    return [first] + [first.split(":")[0] + ":" + m for m in more]


places = collections.defaultdict(lambda: collections.defaultdict(list))   # item -> slot -> [attribute, operation, amount]


def add(item, slot, attribute, amount, how="MULTIPLY_BASE"):
    if amount: places[item][slot].append([attribute, how, round(amount, 4)])


def fruit_power(item, slot, fruits, amount):
    for fruit in fruits: add(item, slot, f"oathfall_fruits:{fruit.lower()}_power", amount)


def armor(stats):
    for ids, name, act, _, fruits, extra in sets:
        pieces = {i: s for i, s in stats.items() if s[0] in SLOTS and re.sub(PIECE, "", i) in full(ids)}
        assert pieces, ids
        share = len({s[0] for s in pieces.values()})
        extra = dict(e.split("=") for e in extra.split())
        power = float(extra.pop("power", SET_POWER[int(act)]))
        if "armor" in extra:
            want, tough = map(float, extra.pop("armor").split("/"))
            now = sum(s[1] for s in pieces.values())
            new = {i: round(want * s[1] / now) for i, s in pieces.items()}
            new[next(i for i in pieces if pieces[i][0] == "chest")] += want - sum(new.values())
            for i, s in pieces.items():
                add(i, s[0], ARMOR, new[i] - s[1], "ADDITION")
                add(i, s[0], TOUGHNESS, tough / share - s[2], "ADDITION")
        for i, (slot, *_) in pieces.items():
            if fruits != "any": fruit_power(i, slot, fruits.split(), power / share)
            for key, value in extra.items():
                if key == "health": add(i, slot, HEALTH, float(value) / share, "ADDITION")
                else: add(i, slot, STAT[key], float(value) / share)
    for prefix, fruit in singles:
        for i, s in stats.items():
            if s[0] in SLOTS and re.sub(PIECE, "", i) == prefix: fruit_power(i, s[0], [fruit], SINGLE_POWER)


def weapons(stats):
    found = set()
    for item, (slot, *numbers) in stats.items():
        if slot in SLOTS: continue
        group = next(g for g in groups if re.search(g[0], item))
        found.add(group[1])
        _, _, act, _, fruits, changes = group
        name = item.split(":")[1]
        if fruits == "own": fruit_power(item, slot, [OWN[name]], OWN_POWER)
        else:
            for part in fruits.split() if fruits != "any" else []:
                only, _, those = part.rpartition(":")
                if re.search(only, name):
                    fruit_power(item, slot, those.split(","), WEAPON_POWER[int(act)])
                    break
        for change in changes.split():
            only, what, how, value = re.fullmatch(r"(.*?)(:ranged|\+health|)(>=|<=|=)([\d.]+)", change).groups()
            value = float(value)
            if not re.search(only, name) or (slot == "offhand") != (what == "+health"): continue
            if what == "+health": add(item, slot, HEALTH, value, "ADDITION")
            elif what == ":ranged":
                for hand in ("mainhand", "offhand"): add(item, hand, STAT["ranged"], value - numbers[2], "ADDITION")
            elif numbers[0]:
                rate = 4 + numbers[1]
                now = (1 + numbers[0]) * rate
                if how == "=" or (now < value if how == ">=" else now > value): add(item, slot, STAT["attack"], round(value / rate - 1 - numbers[0], 1), "ADDITION")
    assert found == {g[1] for g in groups}, {g[1] for g in groups} - found


if len(sys.argv) > 1: renew(sys.argv[1])
stats = {i: s for i, s in json.loads((here / "stats.json").read_text()).items() if i not in removed}
armor(stats)
weapons(stats)
(RESOURCES / "gear_places.json").write_text("{\n" + ",\n".join(f" {json.dumps(i)}: {json.dumps(s)}" for i, s in sorted(places.items())) + "\n}\n")
print(len(stats), "items,", len(places), "changed")
