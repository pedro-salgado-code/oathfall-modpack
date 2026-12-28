# Aether slots in the accessories screen (G)
Pedro, 2026-12-26: leather gloves were worn but not shown in the accessories screen, and a second pair could not be put on.

- Cause: The Aether hides its slots from the Curios screen (`use_native_gui: false` in its built-in pack) and shows them only on its own screen (I, or its button in the inventory). The G screen has two unrelated "Hands" slots from Cataclysm.
- Fix: `config/openloader/data/aether_slots/` shows the 6 Aether slot types in G. `"replace": true` is required: without it Curios keeps `false`.
- Do not use the Aether setting "Use default Curios' menu": it moves items to other slots and warns that worn ones must be taken off first.
- Side effect: the Aether's own screen (I) then shows its slots empty, so G is the only place. When merging, also set "Disables the accessories button" = true in aether-client.toml and leave the I key without an action.
- Server only for multiplayer. Ship it to players too, for single player.
- Tested on 0.9.2 with a real server and client: gloves worn before the fix stay on, show in G, can be taken off and put on again, survive a restart. Not tested: the live Apex server, small windows with a large interface size.
- To merge: add `aether-slots` to the config list in `balance/mkcfg.sh`. `verify/quick.py` now fails without it. Once a version has it, add a case to `test_quick.py`.
- `oathfall-gloves-fix-server.zip`: the same files for the live server, extract in the profile folder and restart.
