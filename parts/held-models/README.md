# Held lutes, lyres and knuckles were a purple cube

Pedro's picture on 2026-12-26 (Oathfall 0.9.2 mods): an enchanted lute in the hand was a big purple and black cube. The small picture in the hotbar was fine.

**Cause.** `bards_rpg` 3.0.2 and `forcemaster_rpg` 3.1.2 give the names of their held 3D models to Spell Engine in client setup. On Forge the game loads its models at the same time and has usually asked for the list already. Models that are not on the list become the cube. It hits every lute, lyre and knuckle: 21 items in this pack. Pressing F3+T should help until the game restarts (from reading the code, not tested).

**Fix.** `mods/oathfall-held-models-1.0.0.jar` names every `models/item/*_model.json` of these two mods at the moment the game asks. It changes no other mod. Only players need it; a server or player without it is fine.

**Merge.** Copy the jar to `mods/` of the profile. No settings, no new world. `verify/quick.py` fails a version that has these mods without the jar.

**Tested** with the exact 0.9.2 files and a real client: 21 of 21 held models were the cube without the jar, 0 of 21 with it, and a client with the jar joined a server without it. No other item's normal model is the cube. Not tested: Windows, Mac, shaders.

**Repeat the test.** Build `test/diag` with its `build.sh <libraries> /tmp/w/held-diag.jar`, copy `test/held.py` next to `client.py` in a local copy of `verify`, run it. It takes about 5 minutes. Look for `HELDDIAG` lines.
