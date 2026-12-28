# Added mods: Races, Yazz's, Epic Paladins, Gears of Valor, Reforged Armors

All work with build 0.5.0 (1.20.1, Forge 47.4.32). Nothing had to be left out and no jar was repaired.

## Files (CurseForge project id, file id)
| Mod | Project | File | Server | Needed by |
|---|---|---|---|---|
| Races (Elementary RPG) 4.0.0 | 1753609 | 9971559 | yes | |
| Elementary API 0.1.5 | 1845889 | 9960805 | yes | Races (CurseForge does not list it as a dependency) |
| Pehkui 3.8.2 | 319596 | 5393101 | yes | Races |
| Yazz's Dungeons: The Sequel 1.0.1 | 1623162 | 8626439 | yes | |
| Epic Paladins 1.0.2 | 635165 | 6379291 | yes | |
| Gears of Valor 1.4.0 | 1240760 | 9720192 | yes | |
| AzureLib 3.2.16 | 817423 | 10495196 | yes | Gears of Valor |
| Reforged Armors 1.0.0 | 1603159 | 8401704 | yes, required | |

The jars are in `mods/` for the server files. Patchouli is not needed with Races 4.0.0.

## How to merge
1. Copy `config/` over the pack's config, in both the client and server files. It has its own data pack, `rpgpack_newmods`, so `balance.py` does not overwrite it. `make.py <pack folder>` writes that data pack again after an edit.
2. In `acts.json`, act 4 bosses, add `"ydtwo:twisted_warden": [500, 20]`. Leave `minecraft:warden` at `[500, 30]`.
3. Key changes for `keybindings.py` (G opens the Curios screen and used the race power at the same time; H is a dragon ability; V is used by five mods):
   - `"key.elementary_races.ability": "n"`
   - `"key.elementary_races.subrace": "m"`
   - `"key.reforged_armors.open_menu": None`
   These were worked out from the server mods only. Check N and M against the client-only mods.

## Settings, and why
- Yazz's changes the normal Warden to 300 health and 15 armor. `ydtwo-common.toml` sets 350, which gives 420 in game. With the armor that is my estimate of the old 600.
- Gears of Valor, Woodland Spirit cost only iron and coal: each piece now also needs a diamond.
- Gears of Valor, Reaper's Embrace cost only ore and wool but blocks as much as Ignitium: each piece now needs a netherite ingot and an Unseen Soul (Wither drop).
- Epic Paladins, Angel armor (38 armor and elytra flight) needed only Nether Stars: each piece now needs an Ignitium Ingot from Ignis (act 6).
- Epic Paladins, Steel Template needed a netherite template for iron-level armor: now steel, cobblestone and an iron block, so Knight and Assassin fit act 1.
- Five new Overworld ores are half as common.
- Races, dwarf capital: searching for its site froze the server about 30 seconds at a time (found by the "Plan mods for custom modpack" thread). 0.6.0 ships `defaultconfigs/elementary_races-settlements.toml` with `dwarfCapitalEnabled = false`, kept in `/mnt/project-files/modpack/balance/defaultconfigs/`.
- Reforged Armors must be on the server too: without it, clients crash when an armored zombie appears (found by the same thread). My tests always had it on both sides, so they missed this.
- Class bonuses for the 13 new sets are in `make.py`, same scale as `SETS` in `balance.py`.

## Where it fits in the acts
- Act 1: race choice on first join; Knight and Assassin armor. Act 2: Woodland Spirit. Acts 3 to 4: Paladin, Arisma's, the six gem sets, Reaper's Embrace. Act 6: Angel.
- Act 4: the Twisted Warden, summoned at the Twisted Shrieker in the middle of an ancient city with souls caught in a Wraithlight Lantern. Good act finale.
- Yazz's adds no other dungeon. Excavators and Flame Constructs only come when the Twisted Warden calls them.
- Races places a human and a giant settlement and up to 3 bandit camps by itself. Not visited in testing. The dwarf capital is turned off, see Settings.
- The armor sets of Races have no recipe, and I found no other source in its files. They have iron-level armor, so they suit early quest rewards.

## Adding it to an existing world
Ancient cities and ores only change in land that was not explored yet. So all of this belongs in the version Pedro starts the world with.

## Tested
- Server: new world, stop, restart. An ancient city generated with the arena, the shrieker and the reinforced deepslate frame that Deeper and Darker uses.
- 100 new chunks: 19.3, 22.0 and 30.5 s with 0.5.0; 18.3, 23.8 and 32.6 s with the new mods.
- Client joined the server (software graphics, no sound): race screen, all 10 races selected, orc power, a Spell Engine spell from a Races maul, all 16 armor looks, 30 s against the Twisted Warden with both helpers.
- Damage taken (health points; 2 = one heart), full set, plain then Protection IV, from hits of 18 / 26 / 32:
  - Netherite 6.2 / 10.6 / 14.6, then 4.2 / 7.2 / 9.9
  - Gears Paladin 5.5 / 9.6 / 13.3, then 3.7 / 6.5 / 9.1
  - Reaper, Angel and Ignitium 5.8 / 8.3 / 10.2, then 3.9 / 5.7 / 7.0
- For the balance: with Protection IV, an act 6 hit of 32 on Ignitium takes 3.5 hearts. The goal was 4 to 5.
- Not tested: shaders and Distant Horizons together with these mods, two players, race talents and subraces, crafting the changed recipes by hand (they load and unlock).
- The log once showed three "POI data mismatch" lines in new land with these mods. No effect seen.
