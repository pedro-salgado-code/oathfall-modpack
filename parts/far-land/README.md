# Far land on the server (Distant Horizons 3.5.0), tested 2026-12-25 on 0.9.0
Players see land only near where they have been unless the server has Distant Horizons too.
## Merge (server files only, except the speed mod)
- mods/DistantHorizons-3.5.0-1.20.1-fabric-forge.jar: same file as in the game, now also on the server.
- mods/oathfall-speed-1.0.2.jar: replaces 1.0.0 (and 1.0.1, if Pedro put that on Apex) on both sides. Macs need it in the game. 1.0.0 did its work only in the game. Source in speed-mod-source/. The test client still had 1.0.0 and joined fine.
- config/DistantHorizons.toml: SERVER ONLY. Never ship it to players, it would stop their own far land in single player.
- kubejs/server_scripts/far_land.js: needed. When a player joins, the two sides miss each other's greeting and the server sends nothing. The script repeats it 10, 40, 90, 180 and 300 s after joining (one slow test join had missed both of the first two).
- Needs pauseEventServer=false (parts/crash-fix/server-memory) and Chunky as in parts/pregen.
## Use
- Land made after installing adds itself. Land made before: `dh pregen start minecraft:overworld ~ ~ 157` (chunks around spawn; 157 = 2,500 blocks), once, AFTER Chunky finished. While Chunky runs, pregen stands still and does not go on by itself; `dh pregen stop` and start again skips what is done.
## Measured: 6 GB, 2 cores, 1 player, about 1,000 blocks of land
- 20 ticks per second, 17 to 21 ms per tick, Distant Horizons about 0.2 core.
- After cleaning, 1.1 GB of memory in use with a player, 1.65 GB while Chunky creates land. The whole process grew to 5 to 6 GB, because Java keeps what it was allowed to take.
- Reading old land: 84 to 100 chunks/s alone.
## Not tested
Several players, the full 2,500 blocks, Apex itself, Nether/End far land. Two of seven joins timed out at login (slow test client; this was seen before without this part), no cause found.
## Macs (2026-12-25, from a player's log)
Distant Horizons 3.5.0 on macOS fails in GlGenericObjectRenderer.preRender (NullPointerException, "Generic rendering not supported by Mac") and then switches its drawing off. Turning Enable Generic Rendering off, then Enable Rendering off and on, worked on the Mac (Pedro, 22:55).
Lasting fix: oathfall-speed 1.0.2 skips those effects on Macs only, so nobody needs the settings. Tested with Distant Horizons told that it runs on a Mac: 1.0.1 gives the same error as the player's log and no far land, 1.0.2 gives no error and the far land. Not run on a real Mac. The server starts with 1.0.2.
Bliss fails on the M1 Pro ("No more available texture units"). A copy of that here (Bliss failing plus OpenGL 4.1) still showed the far land, so it is not the cause.
