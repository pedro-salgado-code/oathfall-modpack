# Crash fix: "Accessing LegacyRandomSource from multiple threads"

Pedro's 0.9.0 game crashed with this on 2026-12-25 (single player, new world, land being created). It must go into the next version, for players and the server.

**Cause.** Land is created on other threads. A mod that uses the world's own random generator there can meet the game's thread in it, and Minecraft then stops on purpose. Recorded doing so on 0.9.0: EEEAB's Mobs, `EntityRelicAnnihilator.<init>` from `StructureCoreforgeRuins$Piece`. Other mods may do it too. Pedro's report does not name the other side, so that mod is the likely trigger, not a proven one.

**Fix.** `mods/oathfall-stable-1.0.0.jar` gives every world Minecraft's own thread-safe generator (one redirect in `Level.<init>`). It fits a server or players without it.

**Merge.** Copy the jar to `mods/` of the profile and the server files. No settings, no new world needed.

**Tested** on the exact 0.9.0 files: without the fix a forced meeting of two threads crashes the server with this report; with it, 686 million calls beside the server thread, none refused. A full client with the jar joined a server without it. Not tested: Bliss, Windows, long play.

**Check to add to parts/verify.** `test/try.py <name> <port> no|fix 5` does this with the test mod in `test/diag` (build with `build.sh <libraries> <out.jar>`; paths are /tmp/out). It prints `server gone` on 0.9.0 and `alive after hammer` with the fix. `DIAG OFFTHREAD` lines in the log name the mods that touch the generator from other threads.
