# Quests for Acts 5 and 6

68 missions: Act 5 (37) and Act 6 (31), with the end of the story. They use the generator of `../quests/`, so there is no second copy of it here. `missions.md` is the review list for Pedro, `pictures/` shows both acts in the game.

## Merge

1. Copy `source/05_act5.toml` and `source/06_act6.toml` to `../quests/source/`. They need the files of Acts 3 and 4, because Act 5 starts after the mission `warden`.
2. In `../quests/source/quest_compass.template.js`, add `'threateningly_mobs:distortion_dimension': 'the Distortion Land'` to `QC_DIMENSIONS`. Without it the compass says "undefined" for two missions.
3. Run `build_quests.py`.
4. Copy `kubejs/server_scripts/quest_azazel_credit.js` and `config/openloader/data/quests_acts_5_6/` into the pack.

Needs the mods of `../quests/`, `../monsters/` and `../missing-mods/`, plus `../dragon-fight/` (the dragon mission describes that fight) and Nullscape.

## What the two extra files do

- **quest_azazel_credit.js.** Both forms of Azazel vanish at the end of the fight without dying, so the last two story missions would never complete. This credits them. If a player gives up the weapon and Azazel leaves, it does not count.
- **quests_acts_5_6 datapack.** YUNG's Better Nether Fortresses replaces the normal fortress, so Cataclysm's Ignited Berserkers never appeared. They now spawn in the new fortresses. They drop the embers for the Ignis key.

## Decisions to know

- The gate of Act 5 is the Ender Guardian. The gate of Act 6 is the True Azazel, not Ignis.
- Act 5: three keepers and the Ender Guardian held a seal. Act 6: five lords swore an oath to Azazel and must fall first (Ancient Remnant, Maledictus, Leviathan, Scylla, Ignis). Then comes his chariot, his name in the pines, the maze, and a closing page.
- The Realmwarden never appears in the world. The Netherite Monstrosity mission gives its spawn egg, renamed to "Seal of the Realmwarden", like the seals in Act 4.
- No mission is about spiders. The two bosses without a mission of their own are inside others: the titan rabbit in "Who is out there?", the Saint and the Corrupted Heroic Soul in "The Hypocritical Saint".

## Tested on a server with the real client

- All six acts build together with every id checked against the game, and load without script errors.
- The compass found all 30 places it was tried on, in four dimensions. The four boss missions added later (Prowler, Clawdian, Kobolediator, Bell Guardian) reuse three of those places and the maze.
- The game reports the death of every boss used here. The two Azazels do not die, and their credit was checked with a joined player.
- Ignited Berserkers are in the spawn list of the new fortresses.

## Not tested

Nobody has fought these bosses or solved the puzzles by hand. The steps for waking bosses, the letters, the ritual and the keys come from the mod files.
