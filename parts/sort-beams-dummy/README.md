# Client Sort, Loot Beams, training dummy (for the version after 0.8.0)

## Merge
1. Add the jars in `mods.json` (ids are CurseForge project and file).
2. Copy `mods/lootbeams-refork-forge-1.20.1-3.4.7-oathfall.jar` into the overrides of the client only. Do NOT use the CurseForge file (1150640/8358513): it crashes the game when a Simply Swords item is dropped.
3. Copy `config/lootbeams/` into the client config.
4. Moonlight Lib and the dummy go on server and client. Client Sort is optional on the server, but makes sorting instant. Nirvana Library was tested on the client only.
5. No quest, loot or world changes.

## How it plays
- Client Sort: middle mouse button over a chest or the inventory sorts it. The small button next to the grid should do the same (clicked only on a chest that was already sorted).
- Loot Beams: beams only on the legendary items in `source/legendary-items.json`, plus totem, nether star and enchanted golden apple. Change the list there and run `source/make_beams.py`.
- Dummy: hay block above an armor stand. It shows damage per second.

## The Loot Beams crash
3.4.7 calls `HelperMethods.getStyle`, which our Simply Swords lacks. `source/patch_lootbeams.py <original.jar> <out.jar>` changes one text in one class so that part never starts. License MIT.

## Tested on 0.8.0 (real server, one client, light mode)
- Start and join; no server errors reported, no freeze over 20 s.
- Sorting and stacking in a chest, and in the inventory with a backpack open.
- Dummy numbers appear. 3,911 different items dropped without a crash after the patch.
- Gold beams on legendaries, none on common items, diamonds or coins.

## Not tested
Shaders, Distant Horizons, Oculus, Lootr chests and Tom's storage with Client Sort, beam sounds, two players, Apex, Mac, an older world.
Middle mouse is also pick block, the backpack mod's sort and a JEI cheat key.
