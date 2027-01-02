# Early places close by, later ones counted from the start (Pedro, 2026-12-31: first camp 2,952 blocks away, same arenas all around)
Causes: a camp only stands in plains and meadows, one of 19 places sharing one spot per 480 blocks. Distances of later acts were counted
from 0 0, but the start village can be thousands of blocks away (Pedro's: about 3,000). Every fruit arena had spacing 22 (the mod: 40).

`oathfall-closer-places-server-1.1.zip`, server only. Extract into the server folder over the old files, restart. Works on 0.7.2 and on a world in use.
The jar inside is version 1.1.0 but keeps the file name `oathfall-start-1.0.0.jar`, so it replaces the old one. Two copies would stop the server.
1. **Compass builds what is missing** (`../quests/source/quest_compass.template.js`, `questNear`). A mission with `near` in `../quests/source/01_act1.toml`
   whose nearest place is over 1,000 blocks away gets one 250 to 900 blocks from the player, once per world (`quest_place_<mission>` in the server's data).
   `any`: any dry land. `own`: only its own kind of land. `under`: under any land. It is recorded like a natural place.
   At least 150 blocks from others built this way. A place under 24 blocks wide (Frostmaw) also gets 24 blocks of free, flat land around it.
   Never on water, steep land, other places, chests, built ground, or land where players spent over 10 minutes.
   Since 1.1 also the Sunbird's grove, Frostmaw and the Amethyst Crab's nest (Pedro, 2027-01-02: the grove was 5,650 blocks away).
   Mowzie's Mobs checks the land a second time by itself; `MowzieLandMixin` skips that, only while the compass plans a place.
   Spots are first judged from the world's shape (`Planner.glance`), so wet or steep land is not made for nothing.
2. **Distances from the start** (`source/oathfall-start`, a mixin on Structurify, and the compass). Also plans the places of 1 off the main thread, or the server stands still for up to 20 s.
3. **Arenas of Acts 3 to 6**: spacing 40, separation 24 (`../fruit-classes/make_files.py`). Acts 1 and 2 stay at 22 and 8.

2 and 3 change new land only. Arenas of Acts 3 to 6 in land that exists stay, but the compass no longer finds them.

## Merge
Nothing by hand: `waiting.py` takes the jar, `make_files.py` writes the rest. Rebuild the jar with `source/oathfall-start/build.sh`.

## Tested (real server and a real game client, fruits 0.3.0 and 0.4.0)
- Seed 11: camp, windmill, pub, druid camp, merchant, bathhouse, blimp, mossy temple built after 1 to 51 s. Still found after a restart.
- Windmill, pub, druid camp, merchant, temple: recorded, a visit counts in the first room and 12 blocks away. Illagers live in the windmill, pub and merchant camp.
- Server pauses of 2 to 5 s while it built on new land.
- With the start moved to untouched land, the nearest of 6 later places kept their distance; 5 of 6 had been nearer without a start there.
- `make_files.py` output differs from the shipped fruit-profile.zip only in these files.
- 1.1 on 0.7.2, seeds 11 and 12: grove, Frostmaw and nest built 220 to 780 blocks away, also in a world that had 1.0. Each has its boss, a visit counts
  (the nest only from inside), and all are found again after a restart. In jungle and mountain land that did not exist yet a search took up to 112 s.
  Once no spot was free (an area of water and mountains) and the compass kept the natural grove, 1,208 blocks away.
- Not tested: killing these bosses for the mission, Apex, Pedro's own world, two players asking at once.
- Known: land made while the start is being chosen can still hold a later place (a buried Wrought Chamber 76 blocks from one start).

## Traps
- KubeJS: `is(tag)` is ambiguous on blocks and biomes, compare tag names. `putIntArray` with script numbers fails, use a string.
- `/reload` takes over a minute here; `kubejs reload server_scripts` is quick, but commands keep the old script, so a real player's search never ends. Restart instead.
