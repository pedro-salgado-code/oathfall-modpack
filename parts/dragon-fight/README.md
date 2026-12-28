# Ender Dragon fight

Adds [True Ending](https://www.curseforge.com/minecraft/mc-mods/true-ending) 1.1.0c: new attacks, phases, a final phase and boss music for the Ender Dragon. No new world or new End land is needed, so it can be added to an existing world. It works from the next fight on.

## Merge

1. Add the mod in `mods.json` to the client and the server.
2. Copy `config/openloader/data/dragon_fight/`. It is needed: without it the guards never appear and the dragon ignores our health settings.

## What the datapack changes

- **Health** comes from the act settings (Dungeon Difficulty) instead of True Ending's fixed 300. It was 500 with one player.
- **Guards.** YUNG's Better End Island moves the pillars and builds other cages, so True Ending's flying guards never appeared. They now appear next to every caged crystal. Killing the guard breaks the cage.
- **Always at least two guards** (2026-12-25, new). YUNG's gives each pillar a cage only by a 20% chance, so some fights had few or no guards. `dragon_entity_spawn` now cages random crystals itself until there are two (`boss/phantom/build_cage`). Tested with 0, 1 and 3 cages at the start: 2, 2 and 3 guards.
- **Big attacks start earlier** (2026-12-25, new). `boss/a_main` is True Ending's file with two changes: the fireball volley comes at 90% health instead of 66% and repeats more often, and one laser comes at 66% instead of the first at 33%. Before, a full-health dragon only had the dive, which looked like the normal fight.

Update these files if True Ending or YUNG's Better End Island is updated. YUNG's page calls True Ending "not recommended" because of small mismatches; the guards were the one we found.

## For quests and loot

- The dragon is still `minecraft:ender_dragon` and dies normally. `minecraft:end/kill_dragon` is granted to all players within 128 blocks.
- The fight needs no special items. The dragon appears when a player gets near the bell tower in the middle of the End island. A second fight starts with four End crystals, as usual.
- At 10% health it can't be hurt until it hovers over the middle. Players step on the glowing spots to float up and land the last hit.
- Copies of the dragon appear during its triple dive. They can't be hurt and give no loot.

## Tested on a server (0.5.0, the nine additions, monsters and loot parts)

First fight up to the last hit, guards and cages, triple dive, health steps, final phase, death, exit portal, our Act 5 loot, and a second summoning. Tested with a simulated player, so how hard it feels, the music and the look are not checked.

## Tested in the real game (0.7.0, single player, 2026-12-25)

Guards and cages, cage opening after its guard dies, volley at 88% health, laser at 65%, dive, triple dive, final phase, death, Act 5 loot in the inventory, exit portal. The dragon's health was set by command to reach each step, so how hard the whole fight feels is not checked. Works in existing worlds from the next fight on.

Ender Dragon Fight Remastered 4.3 was left out: it sets its own health, replaces the dragon's loot list and prints test text in chat.
