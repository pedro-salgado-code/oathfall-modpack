# Longer days and nights

A full cycle lasts 40 real minutes (20 day, 20 night) instead of 20. Pedro's choice, 2026-12-26. For the version after 0.9.2.

**How.** `mods/oathfall-days-1.0.0.jar`, our own small mod. Only the sun is slower. Crops, furnaces and monsters keep their speed. The server guides each player's sun, so players need no file. In single player it also works when the mod is in the profile.

**Change the length.** `config/oathfall_days.properties` on the server, `dayMinutes` and `nightMinutes`. The server reads it again every 5 seconds, no restart.

**Also changed.** `parts/events/kubejs/server_scripts/blood_moon_horde.js`: the rare monster was timed by the sun and would have come after its horde had ended. It now counts game ticks. The two must ship together.

**Merge.** Jar to `mods/` of the profile and the server, `config/` to both, and the current `parts/events/kubejs`. No new world needed. `oathfall-longer-days-server.zip` (this part plus `parts/waystones-free`) is for a running 0.9.1 or 0.9.2 server.

**Tested** on the exact 0.9.2 server files, with a player without the mod (`test/long_days_check.py`, 6 minutes): speed 0.500, the player's sun never steps back, a new length while running, sleeping, a blood moon with its rare monster after 130 s and its end after 240 s.

**Not tested.** Apex, shaders with the slower sun, several players, the Aether (it has its own one-hour day, which this leaves alone).

**Good to know.** Nights are longer, so more monsters come per night. The blood moon horde itself is as long as before. Phantoms count real time, so they come after about one and a half new days without sleep instead of three.

**Traps.** In KubeJS `level.getGameTime()` does not exist, use `level.getLevelData().getGameTime()`. Forge's own settings watching missed changes here, so the mod reads its file itself.
