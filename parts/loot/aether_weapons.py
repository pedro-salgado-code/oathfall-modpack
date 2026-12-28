#!/usr/bin/env python3
"""Gives every Aether class weapon the numbers of its netherite version.

usage: aether_weapons.py <config dir>   (run it after balance.py has written the class equipment files)
Without this an Act 3 Aether weapon hits as hard as an endgame legendary. Safe to run twice.
"""
import json, os, sys

FILES = ("rogues/equipment_v3", "paladins/equipment_v2", "wizards/equipment_v2", "archers/equipment", "berserker_rpg/equipment_v1",
         "elemental_wizards_rpg/equipment_v1", "forcemaster_rpg/equipment_v2", "bards_rpg/equipment")
STAFFS = {"aether_wizard_staff": "staff_netherite_arcane", "staff_aether": "staff_netherite_aqua"}
for f in FILES:
    path = os.path.join(sys.argv[1], f + ".json")
    data = json.load(open(path))
    for section in data.values():
        if not isinstance(section, dict): continue
        for name in [n for n in section if "aether" in n]:
            if name in STAFFS:
                top = max(a["value"] for a in section[STAFFS[name]]["attributes"])
                for a in section[name]["attributes"]: a["value"] = top
            else:
                section[name] = json.loads(json.dumps(section[name.replace("aether", "netherite")]))
            print(f, name, json.dumps(section[name])[:170])
    json.dump(data, open(path, "w"), indent=2)
