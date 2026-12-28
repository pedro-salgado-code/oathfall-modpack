# Peoples: dwarves, kobolds and goblins
Pedro chose these three on 2026-12-24 17:16. For the version after 0.6.1. Pictures: peoples.jpg.

## Merge
- Add the three mods in mods.json (client and server, all on CurseForge). No new dependencies: GeckoLib 4.8.6 is already in the pack.
- Copy config/ over the pack's config/ (one Open Loader datapack named `peoples`). REQUIRED: without it, searching for a goblin village froze the server for 28 to 67 s.
- Leave Races as it is, with dwarfCapitalEnabled=false. With its search moved off the main thread it still found no site in about 10 minutes, and these dwarf villages replace it.

## What the datapack does
| File | Change |
|---|---|
| goblins_tyranny worldgen/structure/goblinscamp | plain minecraft:jigsaw instead of the mod's own type, whose site check builds every neighbouring structure. Search now 0.2 to 5 s |
| goblins_tyranny structure_set/goblinscamp | spacing 32/18 (mod: 12/6) |
| dwarfs_tyranny structure_set/village | spacing 36/18 (mod: 18/10) |
| kobolds structure_set/kobold_den | spacing 16/10 (mod: 12/8) |
| goblins_tyranny biome modifiers | cave and wanderer goblins only in the Overworld (mod: everywhere, including Nether, End and other dimensions) |
| dwarfs_tyranny shop_offers/innkeeper | no shulker shell, chorus fruit or echo shard, which skip acts |

## Places (for quests, danger titles, compass)
| Structure id | Where | Who | Suggested act |
|---|---|---|---|
| kobolds:kobold_den | under forests and taigas, y 12 to 32 | friendly traders, 18 health | 1 |
| kobolds:kobold_den_pirate | under jungles, rare | pirate kobolds | 1 |
| goblins_tyranny:goblins_spot, goblins_caravan | surface | few goblins, merchant | 1 |
| goblins_tyranny:goblinscamp | plains and savanna | mostly hostile unless you wear the goblin disguise; knight 60, leader 80, champion 100 health, 6 damage | 1 to 2 |
| dwarfs_tyranny:village | underground, about y -32 to -20 | friendly; king with quests, guards, blacksmith, innkeeper, jeweler; pay with reputation | 2 |
| dwarfs_tyranny:abandoned_village | same depth | skeleton king 64 health / 9.6 damage, guards 32 / 5.6 | 2 |

Health and damage are the mods' own base values. Dungeon Difficulty and acts.json do not list these places yet.
Mythril armor is diamond level and dwarf netherite armor is netherite level. We did not rebalance either. Goblin chests are iron level. Dungeon and mineshaft chests have a 10% chance of a dwarf village map.

## Tested (0.6.1 server files plus this part)
- Starts without errors from the three mods, on a world first created without them. New places appear only in land not yet explored.
- Real client joined and visited every kind of place except the pirate den, which was only located.
- Creating land: 26/23/52 s for three areas with the mods, 26/21/52 s without. Measured with Goblin's Tyranny 1.2.3. With 1.2.5b, three other areas took 26 to 53 s, with no matching run without the mods.
- Races' human city and giant settlement do appear and look fine. Each exists once per world; in our two sightings the city was about 2,400 blocks from spawn. Some tree leaves float over the city.

## Not tested
Trading by hand, the dwarf king's quests, the goblin disguise, two players, shaders and Distant Horizons with these places. Peoples.jpg shows one goblin picture from mod version 1.2.3.
Goblin's Tyranny and Dwarf's Tyranny are all rights reserved: keep them as CurseForge manifest entries, not in overrides.
