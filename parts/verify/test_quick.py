#!/usr/bin/env python3
"""Puts each bug we already had back into a good release and checks that quick.py names it. usage: test_quick.py [version]"""
import io, re, sys, zipfile
import quick
from release import Release

VERSION = sys.argv[1] if len(sys.argv) > 1 else "0.7.0"
BASE = Release.named(VERSION)


def edit(r, path, data):
    z = zipfile.ZipFile(io.BytesIO(), "w")
    z.writestr(path, data)
    for side in (r.client, r.server):
        if path in side:
            side[path] = (z, path)


def fresh():
    r = Release.named(VERSION)
    r.manifest["version"] = "test"
    have = {f["projectID"] for f in r.manifest["files"]}
    r.manifest["files"] += [s for s in SHADERS if s["projectID"] not in have]
    r.client.setdefault("mods/oathfall-held-models-1.0.0.jar", (HELD, "x"))
    return r


def drop(r, start, sides=("client", "server")):
    for s in sides:
        for p in [p for p in getattr(r, s) if p.startswith(start)]:
            del getattr(r, s)[p]


def swap(r, path, a, b):
    text = r.read(r.server if path in r.server else r.client, path).decode()
    assert a in text, (path, a)
    edit(r, path, text.replace(a, b, 1))


def list_without(r, word):
    names = {p: n for p, (_, n) in r.listed.items()}
    before = len(r.manifest["files"])
    r.manifest["files"] = [f for f in r.manifest["files"] if word not in (names[f["projectID"]] or "")]
    assert len(r.manifest["files"]) < before, word


REWARD = re.compile(r'(rewards: \[\s*\{\s*id: ").(\w{15}")')
quest = next(p for p in BASE.server if "/quests/chapters/" in p and "act_1" in p or p.endswith("chapters/act1.snbt"))
CASES = [
    ("empty CurseForge list", "CurseForge list is filled and valid", "0 mods", lambda r: r.manifest.update(files=[])),
    ("wrong file id", "CurseForge offers every listed file", "no file 1 ", lambda r: r.manifest["files"][0].update(fileID=1)),
    ("a mod left out", "Nothing disappeared since the last version", "Naturalist".lower(), lambda r: (list_without(r, "naturalist"), drop(r, "mods/naturalist"))),
    ("a settings file left out", "Nothing disappeared since the last version", "armorcurve", lambda r: drop(r, "config/armorcurve")),
    ("one setting left out", "Nothing disappeared since the last version", "prevent_structure_overlap", lambda r: swap(r, "config/structurify.json", '"prevent_structure_overlap"', '"other"')),
    ("quest id changed", "Quest progress survives the update", "mission or task ids are gone", lambda r: swap(r, quest, 'id: "', 'id: "F')),
    ("reward replaced is only a note", "Quest progress survives the update", "NOTE 1 of", lambda r: edit(r, quest, REWARD.sub(r"\g<1>F\2", r.read(r.server, quest).decode(), 1))),
    ("Reforged Armors not on the server", "Server and player files match", "reforged_armors", lambda r: drop(r, "mods/reforged_armors", ["server"])),
    ("different settings on the server", "Server and player files match", "structurify.json", lambda r: r.server.update({"config/structurify.json": r.server["config/ydtwo-common.toml"]})),
    ("Elementary API left out", "Every mod has the mods it needs", "elementaryapi", lambda r: (list_without(r, "elementaryapi"), drop(r, "mods/elementaryapi"))),
    ("broken settings file", "Settings files are readable", "ydtwo", lambda r: edit(r, "config/ydtwo-common.toml", "[[[")),
    ("data pack without pack.mcmeta", "Data packs load and do not fight", "monsters", lambda r: drop(r, "config/openloader/data/monsters/pack.mcmeta")),
    ("dwarf city search on", "Old bugs stay fixed", "dwarf", lambda r: swap(r, "defaultconfigs/elementary_races-settlements.toml", "dwarfCapitalEnabled = false", "dwarfCapitalEnabled = true")),
    ("empty class loot list", "Old bugs stay fixed", "tag_cache", lambda r: edit(r, "config/rpg_series/tag_cache.json", '{"cache": {}}')),
    ("server hangs while stopping", "Old bugs stay fixed", "release_protochunks", lambda r: drop(r, "config/modernfix-mixins.properties")),
    ("modded spiders come back", "Old bugs stay fixed", "modded spiders", lambda r: edit(r, "config/openloader/data/monsters/data/rpgpack_monsters/forge/biome_modifier/monsters/water_100.json", '{"type": "threateningly_mobs:shadow_spider"}')),
    ("shaders left out twice in a row", "Old bugs stay fixed", "Bliss", lambda r: list_without(r, "Bliss")),
    ("R clash", "Old bugs stay fixed", "R reloads", lambda r: swap(r, "config/defaultoptions/keybindings.txt", "iris.keybind.reload:key.keyboard.unknown", "iris.keybind.reload:key.keyboard.r")),
    ("held instruments are a cube", "Old bugs stay fixed", "purple cube", lambda r: drop(r, "mods/oathfall-held-models")),
]
bad = 0
HELD = zipfile.ZipFile(io.BytesIO(), "w")
HELD.writestr("x", (quick.HERE.parent / "held-models/mods/oathfall-held-models-1.0.0.jar").read_bytes())
SHADERS = [{"projectID": 610844, "fileID": 7251787, "required": True}, {"projectID": 385587, "fileID": 10018768, "required": True}]
unbroken = quick.run(fresh(), BASE)
for name, check, words, break_it in CASES:
    r = fresh()
    break_it(r)
    r.__dict__.pop("listed", None)
    found = [p for p in quick.CHECKS[check](r, BASE) if p not in unbroken[check]]
    ok = any(words in p for p in found)
    bad += not ok
    print("ok  " if ok else "MISS", name, "->", (found or ["nothing"])[0][:110])
print(f"{len(CASES) - bad} of {len(CASES)} old bugs caught")
sys.exit(bad > 0)
