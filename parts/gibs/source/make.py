#!/usr/bin/env python3
"""Writes ../config/gibbed/general.toml: which monsters fall apart. Run it again after changing measured.json or KEEP_WHOLE.
measured.json: every monster of 0.8.0, killed once in a real client. pieces = how many it breaks into, body_ticks = how long the game keeps its body."""
import json, pathlib

HERE = pathlib.Path(__file__).resolve().parent
OWN_SCENE = 24   # a normal death takes 19 ticks. A longer one is a death scene made by the mod's author, and falling apart would cut it off
KEEP_WHOLE = {   # not enemies, or things that are not a body
    "goblins_tyranny:merchant", "goblins_tyranny:bartender_goblin", "goblins_tyranny:bard", "goblins_tyranny:blacksmith_goblin", "dwarfs_tyranny:dwarf_villager",
    "hordes:zombie_player", "hordes:husk_player", "hordes:drowned_player",   # a dead friend
    "threateningly_mobs:summon_magic", "threateningly_mobs:summon_magic_medium", "threateningly_mobs:summon_magic_large", "threateningly_mobs:saint_summon_magic",
    "threateningly_mobs:flamestorm", "threateningly_mobs:windcannon", "threateningly_mobs:horsehoe_egg", "threateningly_mobs:holy_coffin",
    "netherman:totemus_puzzle", "netherman:statue_bossunit", "netherman:statue_entity", "minecraft:giant"}

mobs = json.loads((HERE / "measured.json").read_text())
yes = sorted(k for k, m in mobs.items() if m["pieces"] >= 2 and 0 < m["body_ticks"] <= OWN_SCENE and not m.get("would_not_die") and k not in KEEP_WHOLE)
out = HERE.parent / "config/gibbed/general.toml"
out.write_text(f"""playerGibChance = 0
entityGibChance = 100
perGibSpawnChance = 100
explosionsAlwaysGib = true
explosionsSpawnAllGibs = true
entityGibBlacklist = {json.dumps(yes)}
entityGibBlacklistIsWhitelist = true
maximumQueuedGibbedEntities = 20
""")
scene = sorted(k for k, m in mobs.items() if m["body_ticks"] > OWN_SCENE)
never = sorted(k for k, m in mobs.items() if m["pieces"] < 2 and 0 < m["body_ticks"] <= OWN_SCENE)
print(len(yes), "fall apart;", len(scene), "keep their own death scene:", *scene, "\nstay whole, no pieces:", *never, "\nwould not die in the test:", *[k for k, m in mobs.items() if m.get("would_not_die")])
