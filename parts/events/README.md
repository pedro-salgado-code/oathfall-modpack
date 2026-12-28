# Blood moon hordes

Red moon nights from Enhanced Celestials 2. On each one, a horde of the pack's own monsters from The Hordes hunts every player in the Overworld. For the version after 0.7.0.

## What the player gets
- A blood moon comes about every two weeks of game days (estimated from the mod's schedule, not counted in play). Rain cancels it. Nobody can sleep through it, and about twice as many monsters spawn.
- About 1.5 in-game hours after sunset the horde starts: 4 waves, one a minute. The rarer super blood moon has 6 waves.
- The land decides who comes: plains, forest, wet, dry or snow. Finished acts decide how many and how strong:

| Finished | Monsters per wave | Chance of one rare monster |
|---|---|---|
| nothing yet | 6 | none |
| Act 1 | 8 | 10% |
| Act 2 (Acts 3 and 4) | 10 | 20% |
| Act 4 (Acts 5 and 6) | 12 | 30% |

- The rare monster (220 to 280 health) comes once at most, around the third wave, with a message. A super blood moon doubles the chance. Friends within 100 blocks share one roll.
- Friends close together each get a smaller horde (70%).
- No horde in a player's first hour, in the Nether or the End, or in creative mode.
- No creepers and no ore drills, so bases are not blown up. No spiders except the normal one (Pedro's wish).
- The other moons of the mod stay on: harvest, blue and super moon.

## Files
- `mods.json`: 7 mods. Shader Support is client only and needs Oculus, so leave it out where Oculus is missing.
- `config/hordes-common.toml`: only our script may start hordes. Infection is off. Zombies and skeletons burn in daylight again, and villagers can be cured; the mod turns both off by default.
- `config/hordes-client.toml`: the mod's own red sky is off, because Enhanced Celestials 2 draws it.
- `config/enhancedcelestials2core/translations.json`: hides a chat message about translations.
- `config/openloader/data/events/`: horde tables and biome tags. Generated: change `source/build_hordes.py` and run it. Run it again when `parts/monsters/source/biome-groups.json` changes.
- `kubejs/server_scripts/blood_moon_horde.js`: starts the hordes. Numbers are at the top.
- `tested-jars/`: the exact files used in the tests.

## Keep in mind
- `hordeSpawnDays` must stay very high. With `hordesCommandOnly` on, the mod blocks sleep for good once that day has passed.
- The script knows the last boss missions of Acts 1, 2 and 4 by their quest ids (`frostmaw`, `infernal_dragon`, `warden`). They only change if those missions are renamed in `parts/quests`.
- The mod sends one zombie siege at a village on every blood moon if a player is there.
- To try it: `/time add` until about 11900, `/ec setLunarEvent enhancedcelestials2defaultlunarevents:blood_moon`, then let dusk pass normally. `/time set` skips to another day and cancels the event.

## Tested on 0.7.0 with a real server and real clients
- All 25 tables load and every monster in them can spawn. No script errors in the final version.
- A forced and a naturally scheduled blood moon both started the hordes. On open ground monsters came from about 60 blocks away in roughly 20 seconds.
- A full horde of 4 waves ended by itself. No second one came that night. After dawn a leftover horde stops. A horde goes on after a server restart.
- Two players together got 8 and 7 monsters per wave, as the numbers above say.
- A rare monster came on its own roll, with the message.
- Beds refuse during a blood moon and work on the night after.
- Red moon with Bliss and Complementary Unbound.
- About 150 to 160 monsters are loaded around a player on a blood moon, against 60 to 80 normally. The server needed 14 to 25 ms per tick (50 is the limit).

## Not tested
- How hard it feels with real gear in each act, and the speed on Pedro's PC.
- The forest, wet and snow hordes on a real night (their monsters were tested together in one mixed horde).
