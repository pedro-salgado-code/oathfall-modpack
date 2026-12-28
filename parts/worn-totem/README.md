# A slot for the Totem of Undying (Pedro, 2026-12-26)
The accessories screen (G) gets a Charm slot. A totem there works like one in the hand, so both hands stay free.

`mods/oathfall-totem-1.0.0.jar` (our own, source in `source/oathfall-totem`):
- turns on Curios' `charm` slot for players and lets the totem into it;
- on a deadly hit, when neither hand has a totem, the game gets the worn one as the off-hand one. So it is used up, heals, gives its effects and animation as usual. A totem in the hand goes first.
- `netherman:chance_totem` (another mod tags it `charm`) can now also go in that slot.

Server only for multiplayer: players need nothing. `oathfall-totem-server.zip` = extract in the server's profile folder and restart. Single player needs the jar in the game's mods.

Merge: copy the jar to the server mods and `overrides/mods/` of the profile. No settings, no CurseForge entry, no quest changes. Works in existing worlds.

Tested on 0.9.3 with a real server and player's game, jar on the server only (2026-12-26): totem shift-clicked into the slot in G, stays after a restart, saves from a deadly hit with sword and shield in the hands, is used once; without the jar the check fails.
`parts/verify/player_checks.py` has "A worn totem saves you"; it fails on versions without the jar. Not tested: the full player_checks.py run with it, lava or falling, single player, the live Apex server.
