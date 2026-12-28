# Stronger racial powers
Pedro found the racial powers too weak ("4 seconds is not a lot"). Every base power, final talent power and second power of the Races mod (4.0.0) is now stronger or recharges faster. Second powers mostly just recharge in half the time.

## Merge (client profile and server files)
1. Copy `mods/oathfall-races-1.0.0.jar` to the client `overrides/mods/` and the server `mods/`. It is our own mod and must be on both sides.
2. Copy `config/` over the pack's config, on both sides:
   - `elementary_races-common.toml`: 112 changed numbers. REQUIRED, also for existing worlds. The pack never shipped this file before, so each player's game wrote one with the old numbers. The setting belongs to the game folder, not to the world, so replacing the file is enough.
   - `openloader/resources/races/`: the new descriptions.
3. No new CurseForge mods and nothing in `defaultconfigs/`. Do not update Races without testing: the mod accepts 4.0.0 only.

## Base powers (key N)
| Race | Before | Now |
|---|---|---|
| Human | 2 hearts, every 120 s | 4 hearts, every 60 s |
| Elf | Speed I 4 s, every 45 s | Speed II 8 s, every 40 s |
| Dwarf | Resistance I 5 s, every 60 s | Resistance II 8 s, every 60 s |
| Orc | Strength I 4 s, every 80 s | Strength II 8 s, every 60 s |
| Giant | push, Slowness I 2 s, no damage, every 70 s | 3 hearts + gear, push, Slowness II 4 s, wider, every 45 s |
| Tiefling | 2 hearts, 4 blocks, burns 3 s, every 60 s | 3 hearts + gear, 6 blocks, burns 5 s, every 45 s |
| Fairy | flight 6 s, every 120 s | flight 10 s, every 75 s |
| Triton | dash in water only, every 25 s | stronger dash, also on land (4 blocks), every 15 s |
| Lupine | sees enemies 5 s, 16 blocks, every 45 s | Strength I + Speed I 8 s, sees enemies 8 s, 24 blocks, every 45 s |
| Faun | leap, every 25 s | longer leap, every 12 s |

"+ gear" is half of the player's best of melee damage, bow damage and spell power, so the damage grows with the acts.

## Final talents and second powers
- A final talent recharges as fast as the base power (exceptions: Ocean Carapace 40 s, Forest Dance 40 s) and is stronger. Before, most recharged more slowly. Exact numbers: `source/make.py`, and the code in `mod/`.
- Second powers of evolved races (comma key) recharge in half the time: 45 to 120 s. Their damage also gets "+ gear", except Runic Fury. Blood Frenzy gives Strength III, because it costs health and War Cry is now Strength II for free.
- Forest Step and Stone Skin used to refuse when the player had any Speed or Resistance. Now only level II or higher stops them.
- Size compared with class spells: Paladins' Divine Protection lasts 8 s every 30 s, wizard Fire Meteor returns every 10 s.

## Rebuild
    bash mod/build.sh MINECRAFT_LIBRARIES RACES_JAR $PWD/mods/oathfall-races-1.0.0.jar
    python3 source/make.py RACES_JAR
Stomp numbers and the three human final talents have no setting. They are in `mod/src/oathfall/races/mixin/` (SpellNumbersMixin, HumanMixin), and effect levels are in the mixin of each race. Change the texts in `make.py` with them.

## Tested on 0.6.2
- All 60 powers cast on a real server, old and new side by side, with a stand-in player and a zombie: `test/old-0.6.2.json`, `test/new.json`, compared by `test/cmp.py`. Stray losses of 1 to 10 health in powers without damage are the zombie burning in daylight. Effects on a second player were included for the powers that help allies, except Fairy Dust.
- A world made with 0.6.2 and its old settings file: after copying this part, the new numbers applied.
- Real client: triton dash on land (4.3 blocks), elf Speed II over an existing Speed I, giant stomp on a zombie, race and talent screens with the new texts.
- `test/RaceTest.java` is for test servers only. A server with its stand-in players does not stop by itself; that also happens without this part.

## Not tested
How it feels in a long fight or against bosses, two real players, single player, Pedro's own world, landing damage of Thunder Descent and Hunting Leap from a real jump (only their damage bonus).
