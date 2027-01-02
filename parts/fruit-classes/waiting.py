"""Fixes made for 0.9.3 that were never put into a release. The fruit version carries them, except what only served mages:
legendary staffs, the Typhoon fix, spell looks, and the druid staff and robe recipes. make_files.py calls merge()."""
import json, os, shutil, tempfile, zipfile
from pathlib import Path

ZIPS = {  # part: its zip, as Pedro got it
    "mineshaft-chests": "oathfall-mineshaft-chests-server.zip",
    "oathfall-visits": "oathfall-lair-fix-server.zip",
    "oathfall-raids": "oathfall-raids-server.zip",
    "worn-totem": "oathfall-totem-server.zip",
    "water-dragons": "oathfall-fewer-water-dragons-server.zip",
    "ice-maze": "oathfall-ice-maze-server.zip",
    "act-distances": "oathfall-act-distances-server.zip",
    "closer-places": "oathfall-closer-places-server-1.1.zip",   # its jar; make_files.py writes the compass and the arenas anew
    "druid-camp": "oathfall-druid-camp-server.zip",
    "dragon-aim": "oathfall-dragon-fix-players.zip",
    "fort-monsters": "oathfall-dungeon-monsters-server.zip",
    "martyrfall-fix": "oathfall-martyrfall-fix-server.zip",
    "oathfall-downed": "oathfall-downed-server.zip",
    "quest-sort": "oathfall-quest-extras-server.zip",   # the Extras tabs, and the missions to evolve a race
}
CAMP = "config/openloader/data/druid_camp/data/druids/"


def files(parts):
    for part, name in ZIPS.items():
        z = zipfile.ZipFile(parts / part / name)
        for n in z.namelist():
            if n.endswith("/") or n.startswith((CAMP + "recipes", CAMP + "advancements")): continue
            yield n, z.read(n)
    yield "config/hordes-common.toml", (parts / "crash-fix/server-memory/hordes-common.toml").read_bytes()


def camp_chest(data, gone):
    """The camp's chests without druid gear and spell scrolls. A few nature gems lie there in place of the runes, and an altar key in place of the staff."""
    table = json.loads(data)
    for pool in table["pools"]:
        for entry in pool["entries"]:
            if entry.get("name") == "more_rpg_classes:nature_stone": 
                entry["name"], entry["functions"][0]["count"] = "jewelry:peridot", 1
            if entry.get("name") == "druids:staff_nature": entry["name"] = "spmovesets:gacha_fruta_key"
        pool["entries"] = [e for e in pool["entries"] if e.get("name") not in gone and e.get("name") != "spell_engine:spell_scroll"]
    table["pools"] = [p for p in table["pools"] if p["entries"]]
    return json.dumps(table, indent=1).encode()


def merge(release, parts, out, gone):
    """Puts the files in the overlay, and gives back the release as it is with them in."""
    whole = Path(tempfile.mkdtemp()) / "release"
    shutil.copytree(release, whole, copy_function=os.symlink)
    for name, data in files(parts):
        if name.startswith(CAMP + "loot_tables"): data = camp_chest(data, gone)
        for root in (whole, out):
            f = root / name
            f.parent.mkdir(parents=True, exist_ok=True); f.unlink(missing_ok=True); f.write_bytes(data)
    return whole
