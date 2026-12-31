# Later acts farther out (Pedro, 2026-12-27: chose "Keep this world")
Overworld boss places of later acts keep a least distance from the start (from 0 0 without `../closer-places`): Act 2 800, 3 1400, 4 2000, 5 2800, 6 3500 (`distances.json`). Server only: `oathfall-act-distances-server.zip` (two files), extract into the server folder, restart.
- `config/structurify.json` (made by `make_config.py <old> <new>`): new land only.
- The quest compass skips nearer places, also in land that exists. Source: `../quests/source/quest_compass.template.js`; `build_quests.py` reads `distances.json`. If nothing far enough is in reach it searches from the player, then takes the nearest after all.
## Merge
Copy `config/structurify.json` over the build's one (it is carried from version to version). Rebuild quests as usual.
## Tested on 0.9.3, seed 20261224, real server, stand-in player
- With the settings: the nearest of all 32 places is beyond its distance and really there.
- Compass from 0,0 for all 34 missions, on new land with the settings and on land without them: all but `aptrgangr` found one far enough. `aptrgangr` finds nothing with the shipped compass either.
- Places built before the settings are still recorded after a restart with them (5 checked).
- Stalls of 3 to 9 s during first searches, also seen with the shipped compass.
- Not tested: Apex, Pedro's world, a real game client, searches started far from 0,0.
