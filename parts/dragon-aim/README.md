# Dragons could not be aimed at (Pedro 2026-12-27)
Staff spells said "Missing target" and Better Combat weapons missed on Saint's Dragons. Cause: the dragon's body parts
have other ids on the player's computer than on the server, so the server could not find what the player hit.
Fix: `mods/oathfall-aim-1.0.0.jar`, players only (tested with a server that does not have it; harmless there too).
It gives the client's parts the server's ids (parts follow the dragon's id) and aims spells at the dragon itself.
MERGE: add to the players' jars of the next version (and the server list if quick.py wants both sides to match).

## Tested on 0.9.3, real server and client, 2026-12-27
- Before: aqua/wind staff spell at a Cindervane's head or body did nothing, a husk was hit. Netherite sword on its tail did nothing.
- After: wind staff hits Cindervane (head, body), Volitans, Raevyx, Ignivorus, Stegonaut, Varasuchus; sword hits tail (3 of 3);
  own tamed Cindervane is not targeted; husk unchanged.
- Not tested: a flying or moving dragon, a Mac, the aqua staff itself (same targeting code).
- Test scripts in `test/` are run by hand (up.py, then cl.py/t*.py); they are not part of parts/verify yet.
