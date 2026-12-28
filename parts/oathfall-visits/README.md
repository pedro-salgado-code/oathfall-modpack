# Visits count only inside buried places (Pedro, 2026-12-26: "Forgotten rails" was done 100 blocks above the mineshaft)
Cause: FTB Quests asks whether the player stands in the box of any piece of the place. YUNG's Better Mineshafts gives its entrance shaft a box of 49 by 49 blocks from the shaft's bottom up to height 320 and never shrinks it, so everyone who walks over it finishes the mission.

`mods/oathfall-visits-1.0.0.jar` (version 1.1.0 inside; the file name is kept so a copy replaces the old one, because two copies stop the server), server only (players may have it, it does nothing there). For places in its tag `oathfall_visits:underground` a visit needs both: a box under 200 blocks tall around the player, and ground or a roof at least 4 blocks above their feet (leaves and water are no roof). Everything else counts as before. No quest file, id or saved progress changes.

- Survey of all 164 different mission places, two examples of each (0.9.3, seed 20261224): only mineshafts had this. A spider dungeon's entrance also reached the grass, the 4 blocks of cover handle that.
- Do NOT use the 200 rule for places on the surface: Keep Kayra (Act 4) is one real box of 250 blocks.
- A new mission with `underground = true` needs its place in `source/oathfall-visits/data/.../underground.json` (`python3 source/make_tag.py`, then build). The server check fails when it is missing and the place counts from above.

Merge: put the jar in the server's mods folder. The check "Buried places count inside, not on the ground above" is in `../verify/server_checks.py`.

## Tested on 0.9.3
- Script, all 19 different buried places (21 missions): every floor looked at inside counts, no spot on the ground above does. Without the jar the same test fails for the mineshaft (216 of 232 spots above it counted) and the spider dungeon (266 of 396).
- Real game client WITHOUT the jar joins a server that has it. Above a mineshaft: not counted; in its tunnel: counted. Same for a spider dungeon. Keep Kayra and the illager campsite, which stand on the surface, still count.
- Not tested: Apex, two players at once (the check is per player, the party shares the result as before).

Build: `source/oathfall-visits/build.sh <Forge libraries> <out.jar> <ftb-quests>:<ftb-library>:<ftb-teams>`.
Test trap: a mission is only "completed" when the missions before it are done, so tests must read the task's progress (probe `visited`), and clear it first.

## 1.1.0: the danger title too (Pedro, 2026-12-26: names of underground places came up on the surface)
Dungeon Difficulty tests one box around the whole place (`PatternMatching.isInsideStructure`), which for a mineshaft reaches the sky. `NearPlaceMixin` adds, for places in the tag `oathfall_visits:buried`: under at least 4 blocks of ground, and within 8 blocks of a room. The same test drives monster strength and chest loot, so monsters on the ground above are no longer made stronger either.
- Script on 0.9.3: without it the title showed on the ground above mineshaft, spider dungeon, asylum, foundry and netherman places; with it, never for the place itself, and on every floor looked at inside.
- Real game on 0.9.3 (client without the jar): "Mineshaft - Danger 1" came up on the sea above a mineshaft without it, not with it, and in the tunnel with it.
- Server check: the same entry in `../verify/server_checks.py` now asks for the title too (fails with 1.0.0, passes with 1.1.0).

## 1.2.0: places on the ground count when you come close (Pedro, 2026-12-27: beat Frostmaw, "Find Frostmaw's lair" stayed open)
Cause: Frostmaw's lair is only 6 by 7 blocks of air around the sleeping boss, and a visit needed the player inside it. The five Monster Expansion lairs (Ignathos, Skrythe, Rakoth, Rhyza, Leivekilth) are one single block. Druid camp (2x2) and Azazel's monument (3x3) were nearly as bad.
- Fix: for every place not in the `underground` tag, a visit counts within 24 blocks of one of its pieces (20 up or down). Underground places behave as before.
- `parts/quests/source/quest_boss_credit.js`: whoever gets credit for a mission's boss also gets its "Find the place" task, for a boss that left its lair.
- Send: `oathfall-lair-fix-server.zip` (the jar, same file name as before, and the script). Server only, then restart. Supersedes `oathfall-visits-server.zip`.
- Tested on 0.9.3 with stand-in players: Frostmaw, the five lairs and the monument count 0 to 20 blocks away, not at 28; old jar fails them. All underground checks still pass; the kill credit marks both tasks. Not tested: a real client, Apex.
- Merge: the next version takes this jar and the script.
