#!/usr/bin/env python3
"""merge.py <config folder>: offers the elemental jewelry and relics wherever the pack lists jewelry and relics by name. Run it after all other parts. Safe to run twice."""
import json, pathlib, re, sys
CONFIG = pathlib.Path(sys.argv[1])
TABLES = CONFIG / "ftbquests/quests/reward_tables"
SHOP = CONFIG / "ftbquests/quests/chapters/shop.snbt"
GEMS = ("aquamarine", "peridot")
LISTS = pathlib.Path(__file__).resolve().parent / "source/oathfall-water/resources/data/rpg_series/tags/items/loot_tier"
NEW = {f.stem: json.loads(f.read_text())["values"] for f in sorted(LISTS.glob("*.json"))}
SHELVES = {"shop_jewelry_2": "tier_2_accessories", "shop_jewelry_3": "tier_3_accessories", "shop_jewelry_4": "tier_4_accessories", "shop_relic_2": "tier_2_relics"}

path = CONFIG / "rpg_series/tag_cache.json"
data = json.loads(path.read_text())
for tier, items in NEW.items():
    known = data["cache"][f"rpg_series:loot_tier/{tier}"]
    known += [i for i in items if i not in known]
path.write_text(json.dumps(data, indent=1) + "\n")


def add(table, *entries):
    """Puts reward entries at the end, so the ones that players know keep their place."""
    text = table.read_text()
    fresh = [e for e in entries if re.search(r'item: "([^"]+)"', e)[0] not in text]
    if fresh:
        head, tail = text.rsplit("\t]\n", 1)
        table.write_text(head + "".join(fresh) + "\t]\n" + tail)
        print(table.stem, "+", len(fresh))


for name, tier in SHELVES.items():
    add(TABLES / f"{name}.snbt", *(f'\t\t{{\n\t\t\titem: "{i}"\n\t\t}}\n' for i in NEW[tier]))
for table in sorted(TABLES.glob("*.snbt")):
    text = table.read_text()
    gem = re.search(r'\t\t\{[^{}]*item: "jewelry:tanzanite"[^{}]*\}\n', text)
    if gem and "jewelry:ruby\"" in text:
        add(table, *(gem[0].replace("tanzanite", g) for g in GEMS))

text = SHOP.read_text()
start = text.index('title: "2 gems of your choice"')
SHOP.write_text(text[:start] + text[start:].replace("You choose one of 6.", f"You choose one of {6 + len(GEMS)}.", 1))
