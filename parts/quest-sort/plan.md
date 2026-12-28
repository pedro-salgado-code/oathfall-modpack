# Sorting place missions: main / side / extras (built 2026-12-28)
Pedro's rule: thin places (lone spawner, one-chest building, far for little) never sit on a path that unlocks other missions.
Each act gets three tabs: Main Quests (gate chain only), Side Quests (good dungeons and bosses, chains only between good ones), Extras (no arrows).
Never change a mission id. Rewards stay with their mission. Chest counts: count_loot.py (reads mod jars; upper bound for random layouts). Distances not measured.

## Built
Pedro (2026-12-28): dungeons and big structures stay where they were; only small ones or ones without a challenge move.
- Extras tabs: `../quests/source/layout.toml` (`extra = true`); `build_quests.py` relinks missions that waited for an extra. Any later build keeps this.
- Server zip: `oathfall-quest-extras-server.zip` (quest book + race-evolution data pack), built as build_quests.py then ../water-jewelry/merge.py. Players need no files.
- Map pictures were not redrawn: the lines are drawn by the game. Extras tabs have no picture.
- Tested: 0.9.3 server loads 383 quests, 19 chapters; no quest or task id changed, no reward id lost. Not looked at in a game client.
- State before the change: before/
