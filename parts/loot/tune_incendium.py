#!/usr/bin/env python3
"""Lowers two Incendium swords that beat endgame weapons, inside the Incendium pack itself.

usage: tune_incendium.py <Incendium zip, jar or folder>...   Safe to run twice.
A separate data pack can't do this reliably, because Open Loader does not load packs in a fixed order.
"""
import json, os, shutil, sys, zipfile

BASE = "data/incendium/loot_tables/artifact/"
DAMAGE = {BASE + "weapon/greatsword_of_sacrifice.json": {"min": 10, "max": 13},  # was 13 to 20
          BASE + "patron/warping_witherblade.json": 8}                           # was 13

def tuned(name, text):
    table = json.loads(text)
    hits = [m for f in table["pools"][0]["entries"][0]["functions"] for m in f.get("modifiers", []) if m["attribute"].endswith("attack_damage")]
    assert len(hits) == 1, name
    hits[0]["amount"] = DAMAGE[name]
    return json.dumps(table)

for pack in sys.argv[1:]:
    if os.path.isdir(pack):
        for name in DAMAGE:
            path = os.path.join(pack, name)
            text = tuned(name, open(path).read())
            open(path, "w").write(text)
    else:
        with zipfile.ZipFile(pack) as src, zipfile.ZipFile(pack + ".tmp", "w", zipfile.ZIP_DEFLATED) as dst:
            assert set(DAMAGE) <= set(src.namelist()), pack
            for info in src.infolist():
                body = src.read(info)
                dst.writestr(info, tuned(info.filename, body) if info.filename in DAMAGE else body, zipfile.ZIP_DEFLATED)
        shutil.move(pack + ".tmp", pack)
    print("tuned", pack)
