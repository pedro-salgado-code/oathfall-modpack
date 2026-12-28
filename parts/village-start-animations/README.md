# Village start and player animations (for the version after 0.8.0, Pedro said yes 2026-12-25 10:17)

## Merge
1. Add the three jars in `mods.json` (CurseForge ids, SHA-1 equal to the tested Modrinth files). Village Spawn Point and its library Collective go on both sides, so single player has it too. Not Enough Animations is client only.
2. Copy `config/serilum/villagespawnpoint.json` to server and client. Two values differ from the default:
   - `spawnNewPlayersInsideUndergroundVillages` = false. With true, a new player started in the dark cellar of a village house.
   - `maximumVillageSearchSeconds` = 300 instead of 60. One search took 55 seconds here, close to the limit where the mod gives up.
3. Copy `kubejs/server_scripts/safe_start.js` (server, and client for single player).
4. Not Enough Animations keeps its default settings.

## Tested on 0.8.0 (real server, one client, light mode)
- World made with 0.8.0, mod added later: the starting point stayed the same (4 73 79).
- Four new worlds (seeds 1, 2, 3, 20261224): all started in a village, up to about 1,000 blocks from 0 0. The search added 12 to 55 seconds, only on the first start of a new world.
- With our settings, two new players in each of two worlds (seeds 20261224 and 1). In 20261224 both were seen outside in the village. In 1 the picture shows one on the race screen and the other knocked out.
- Animations: same poses with and without the mod for claymore, daggers, glaive, bow, fire wand and fire staff casting. Eating, map, torch, shield and ladder work with it. No crash.

## No deadly boss next to the starting village (safe_start.js)
In seed 1 the boss Skrythe lives at 144 160, about 95 blocks from the first start, and killed a new player. It notices players from 100 blocks.
- Runs once a server has started, and only while the world's game time is 0, so before anyone has played. It moves the starting point, never a place.
- Roaming bosses (Monster Expansion, Ignivorus roost, dragon tower) must be 192 blocks away, bosses that stay at their place 128. Lists and distances are at the top of the file; add new surface bosses there.
- If the first village is too close, the next closest real village without a boss is used. After 25 seconds it gives up and keeps the first start, with a warning in the log.
- It calculates the places without creating land. Only a village it is about to use is looked up in the world, as /locate does.

Tested on 0.8.0:
- Seed 1: start moved from 236 124 to 275 -521 in 10 seconds. Skrythe is still at 144 160. A new player stood there three minutes and lost no health.
- Seed 3 (Skrythe about 215 blocks away): start kept. Seeds 2 and 20261224: start kept with an earlier version of the script that used larger distances.
- Played world with the start set next to Skrythe on purpose: untouched after a restart.
- `/quest_compass skrythe` finds a Skrythe place from the new start.
Trap: a village the calculation expects can be missing, because Structurify removes overlapping places. That is why the script asks the world before using one.

## Not tested
The 25 second limit itself. Shaders, two players looking at each other, single player, Apex, Mac, Epic Paladins and Rogue skills.
