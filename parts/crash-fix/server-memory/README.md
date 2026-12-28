# Server out of memory while Chunky creates land (Apex, 2026-12-25 17:35)

**Cause.** `pauseEventServer = true` in `config/hordes-common.toml` (The Hordes, its line 69) cancels the whole world tick while nobody is online. Finished land is only cleared from memory in that tick, so Chunky on an empty server keeps every chunk. Pedro's report: 296 MB free of 6,144, an OutOfMemoryError in a thread, one step of 65 s, then the server shut itself down. Wrong in 0.8.0 (events part) up to 0.9.1.

**Fix.** `pauseEventServer = false`. Already changed in `parts/events/config`, so mkcfg.sh picks it up. The server needs it; players don't. Time then goes on while nobody is online, like on a normal server.

**Measured on 0.9.0, 6 GB, 2,500-block Overworld task.** With `true` none of the finished chunks was ever cleared: 6,084 loaded after 5,525 created, waiting-to-unload list growing. With `false` that list stays at 0 and loaded chunks stay at about 4,500 after 23,146 created, 2.3 GB in use. The slow growth left is mostly the game's cache of building plans, at most 1.8 GB for all 6,351 plans in the pack. Not tested: the full area, Apex.

**Check to add.** `../test/leak.py <name> <port> <minutes> /tmp/out/diag.jar`: `f_140139_` in the `DIAG SIZES` lines must stay near 0 on an empty server.
