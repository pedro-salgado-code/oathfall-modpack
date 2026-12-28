# Random dungeons (approved by Pedro 2026-12-25 10:18)

[Dimensional Dungeons](https://modrinth.com/mod/dimensional-dungeons) 207 for Forge 1.20.1 (`dimdungeons-207-neoforge-1.20.1.jar`, also on CurseForge). All rights reserved, unmodified file, no other mod needed. A key in a portal opens a dungeon of up to 25 rooms in its own dimension.

## What we changed
- **Monsters:** all lists hold our own monsters (`MONSTERS` in `source/build.py`). A few rooms still place the mod's fixed witches, guardians, endermen and trap spawns.
- **Chests:** none of the mod's own chest gear. The basic dungeon gives Act 3 class gear, the bigger one Act 4. By the rolled averages a full run gives about 4 pieces (basic) or 6 (bigger) to each player, because Lootr gives everyone their own chest.
- **Displays:** rooms show netherite armor, nether stars and diamond swords on stands and in frames. `kubejs/server_scripts/dungeon_displays.js` makes them decoration.
- **Strength:** the dungeon dimension is level 3, like the Nether.
- **Way in:** a new key is activated by using it on the portal's gold block (the mod asks for a stronghold, Act 4). Blaze rod and eye of ender keep it in Act 3. The bigger dungeon needs keys found in basic ones and two crowns, now crafted with an echo shard.
- The mod's private building dimension is off.

## Merge
1. Add the jar to client and server. The CurseForge ids are in `mods.json` (read from the site's file list; the jar used in the tests is the same version from Modrinth).
2. Copy `config/`, `defaultconfigs/` and `kubejs/` to both. An existing world also needs `defaultconfigs/dimdungeons-server.toml` in `world/serverconfig/`.
3. Add `dim("dimdungeons:dungeon_dimension", 3)` to the dimensions in `balance/balance.py`. `source/difficulty_v2.with-dungeons.json` is the 0.8.0 file with that entry.
4. Run the three checks in `parts/verify`. They have not been run with this part, because they need the built zips.

Rebuild: `python3 -I source/build.py <pack's config/dungeon_difficulty/difficulty_v2.json>`. `source/scan_rooms.py <unpacked jar>` lists every item, monster and list inside the ready-made rooms; run it again when the mod is updated.

## Tested on 0.8.0 (2026-12-25)
- Server and a real client: key activated, portal open in about 7 seconds, walked in, came back to the portal.
- 18 dungeons built. 206 chests, spawners and portals of the first nine were still there after a restart.
- Every chest list rolled 400 times: nothing above its act.
- Each strong monster killed 20 times "by a player": the key it carries always drops, and no weapon of its own mod. EEEAB's immortals dropped nothing, so they never carry keys.
- Displayed armor and items can't be taken or broken in survival (they can in the normal world).
- Fights: see below.
- Not tested: puzzles, a real person fighting, classes with spells or light armor, a Mac, shaders, the bigger portal with crowns.

## Fight runs (2026-12-25)
Simulated players from `parts/fight-test/` fought through whole dungeons in berserker armor with a double axe, at most 8 Healing II potions each. They stand and swing or back away between swings. They use no spells, rolls or shields, so a person should do better. A knockdown refills their health and they go on. Runs were stopped after about 3 minutes 45 seconds of fighting if a few monsters were left.

| Dungeon and gear | Runs | Knockdowns per player | Potions |
|---|---|---|---|
| Normal, Act 3 gear, Protection III, Sharpness III | 4 | 0, 0, 0, 1 | 3 to 8 |
| Normal, Act 3 gear without enchantments | 2 | 2, 3 | 5 to 8 |
| Bigger, Act 4 gear, Protection IV, Sharpness IV, first monster list | 4 | 5, 9, 10, 11 | 5 to 8 |
| The same without the inquisitor | 3 alone, one pair | 6, 9, 10; pair 4 and 0 | 0 to 8 |
| The same with the paladin made rare (what ships) | 5 alone, one pair | 0, 1, 1, 1, 3; pair 1 and 0 | 3 to 8 |
| Nether brick / open air, Act 3 gear | 1 each | 0 / 0 | 8 / 2 |
| Sewers, first list, then with fewer cannon crabs | 1, then 2 | 5, then 0 and 1 | 8, then 1 and 6 |

The inquisitor took 10.5 of 20 health a hit from Act 4 gear and the paladin 7.1. In the final list nothing common takes more than about 5. Strongest hit in the normal dungeon: elite zombie warrior, 7.3 with Protection III and up to 9.7 without.
Some fighters skipped one or two monsters they could not reach. `source/fight-runs/` has the scripts and all results.

## Traps
- Deepling anglers keep calling lionfish: over 70 in one dungeon after minutes. Don't use them.
- Draugr, marauders, deeplings and haunted knights drop their own mod's weapons or weapon parts.
- A chest key only drops when a player kills the monster, not a pet.
- Dungeons are never deleted, so the world folder grows with each key.
- The inquisitor and too many undead paladins make the bigger dungeon unfair; check with `parts/fight-test/` before adding strong monsters.
- The list may hold a name more than once; that is how the paladin is made rare.
