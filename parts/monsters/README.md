# Monster mix, dungeon spawners and new bastions
Everything here changes only new land, so it must be in before the real world starts. It covers all six acts.

## What it does
- **Everyday monsters:** about ten extra species per biome type, with 16 to 32 health, take about a third of all night spawns. The tougher ones (40 to 95 health) take 3 to 8%, the deadly ones (220 to 280 health) about 1%. The number of monsters at once is unchanged. The executioner is only added to dark forests, and nothing is added to the deep dark.
- **Dungeon spawners:** 45% of the listed spawners (30% in YUNG crypts and small zombie dungeons, because quests count those kills) switch to other mods' monsters after their first wave. They match the place's theme and act. Traps, animals, boss places and mods' own spawner blocks are untouched. Better Mineshafts and most code-made spawners are untouched too.
- **Bastions:** ZEN's Better Bastions replaces the normal layouts and keeps the id `minecraft:bastion_remnant`. The datapack repeats its placement because Incendium overrides the same file.
- **Room between places:** seven Threateningly Mobs places are moved further apart. The castylosaurus nest came every 8 chunks.
- `config/variantsandventures.json`: jungle, snow and similar variants replace 30% instead of 80% of zombies and skeletons, and no longer replace spawner mobs, so kill quests still count.

## Mods (`mods.json` has all ids)
[Threateningly Mobs](https://www.curseforge.com/minecraft/mc-mods/threateningly-mobs), [Illager Invasion](https://www.curseforge.com/minecraft/mc-mods/illager-invasion), [Variants&Ventures](https://www.curseforge.com/minecraft/mc-mods/variants-and-ventures), [Creeper Overhaul](https://www.curseforge.com/minecraft/mc-mods/creeper-overhaul), [Enderman Overhaul](https://www.curseforge.com/minecraft/mc-mods/enderman-overhaul), [Resourceful Lib](https://www.curseforge.com/minecraft/mc-mods/resourceful-lib) (needed by the two Overhauls), [ZEN's Better Bastions](https://www.curseforge.com/minecraft/mc-mods/zens-better-bastions).
Put ZEN's Better Bastions in both the client and the server, so single-player worlds get it too.

## Merge
Copy `config/` to client and server, and `kubejs/` next to the other parts' scripts. The datapack is `config/openloader/data/monsters`.

## Please add to acts.json (our suggestion)
| Act | Structures |
|---|---|
| 1 | `threateningly_mobs:forestdrake_nest`, `threateningly_mobs:sea_cucumber_nest`, `illagerinvasion:sorcerer_hut` |
| 2 | `threateningly_mobs:worm_nest`, `threateningly_mobs:dracoscorpius_nest`, `threateningly_mobs:castylosaurus_nest`, `threateningly_mobs:zombiewarrior_outpost`, `illagerinvasion:firecaller_hut`, `illagerinvasion:illusioner_tower`, `illagerinvasion:illager_fort` |
| 4 | `illagerinvasion:labyrinth`, `threateningly_mobs:flamepalace`, `threateningly_mobs:icepalace`, `threateningly_mobs:forestpalace` |
| 5 | `threateningly_mobs:titan_summon_altar`, `threateningly_mobs:underwater_altar`, `threateningly_mobs:distortion_dungeon` |
| 6 | `threateningly_mobs:saintpalace` |

**No spiders except Minecraft's own (Pedro, 2026-12-25).** All four spiders of Threateningly Mobs are off: `shadow_spider`, `ice_weaver`, `cave_hunter`, `ice_brood_mother`. Their share went to other monsters of the same land. The ice palace boss is `ferox_iceworm` (375 health). Do not use the four in quests, acts, hordes or loot. The lists `BANNED` and `ROOM_SWAPS` in `source/tables.py` control this.
- `kubejs/server_scripts/no_modded_spiders.js` is needed for worlds that already exist: it removes saved spiders and stops old spawners, which go on with their next monster. In palaces built before this change, a spawner that only knew spiders stays empty.
- `config/simplyswords/unique_effects.toml`: the sword Caelestis no longer summons Riftlings, which are spiders. Its two other creatures take over. The mod fills in the rest of the file by itself.
- Normal spiders, cave spiders and the spider dungeons (which only hold those two) are unchanged.
- Tested on 0.9.1 with a real server: four saved spiders were gone after the update, about 20,000 simulated spawns in 5 kinds of land held none, spawners and commands could not make one, the changed palace rooms load.

The palaces hold bosses such as `terra_dragon_re`, `the_inferno`, `ferox_iceworm`, `the_earthloong` and `the_regalhart`. Threateningly Mobs' bosses have about 375 to 975 health and Illager Invasion's `invoker` has 250. None is in acts.json yet. Their loot is not matched to the acts either.

## Rebuild (from `source/`)
`python3 -I gen_spawns.py spawns-before.txt biome-groups.json <Threateningly Mobs jar> <datapack folder>`
`python3 -I gen_spawners.py <mods folder> <datapack folder> ../../../balance/acts.json`
Edit the numbers in `tables.py`. `SpawnProbe.java` is the test mod; never ship it.

## Tested (server only, 0.5.0 plus the nine world additions)
- Starts on a new world and again on the saved one, with no errors from this pack.
- Natural spawning simulated at midnight and noon in plains, forest, savanna, snow, jungle, dark forest and the Nether. By day almost nothing extra appears on the surface.
- All 30 monsters used in spawners came out of a real spawner in a sealed room.
- Built dungeons and natural ones: about half of the eligible spawners were mixed, always with the right list.
- Two new bastions built in an Incendium Nether, with new rooms and mixed spawners.
- Not tested: the real client, a real fight, the parts in `loot/`, `quests/` and `missing-mods/`, and speed after all parts are merged.
