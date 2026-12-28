# Wings stay with you when you die

Pedro, 2026-12-25: dying far away took the wings, so there was no way to fly back. Now wings never leave the player. Everything else still goes into the corpse.

## What it does
- Wings come back in the slot they were in, worn (accessory back slot, chest slot) or carried (hotbar, bag, off hand). They never enter the corpse, so there is no second pair.
- Kept: all Icarus wings, the elytra, the soul elytra, and the four chestplates you can fly with (Ignitium Elytra, Angel, Skybound, Preacher's). Those are the only items in the pack that fly. The list is the item tag `oathfall:kept_wings`, inside the jar; a datapack can add to it.
- The Curse of Vanishing does not destroy wings either.
- Wings packed inside a backpack stay in the backpack, which goes into the corpse as before.

## How
Our own small mod `mods/oathfall-wings-1.0.0.jar`, source in `source/oathfall-wings`. The game's "drop everything" skips wings, Curios is told to always keep them, and on respawn they move to the same slot of the new body. The corpse mod only takes what was dropped.

## Merge
Copy the jar to `mods/` on the server and in `overrides/mods/` of the profile. No settings, no new CurseForge entries, no quest changes. It works in existing worlds. Needs Curios, which the pack has.
`parts/verify/player_checks.py` has the check "Wings stay through death". It also fails when a new mod adds something you can fly with that is not on the list.

## Tested with a real server and a real player's game (2026-12-25)
- 0.8.0 without the mod: the check fails, all wings end up in the corpse. With the mod, same world: it passes. Also passes on the 0.9.0 zips of 10:41 with the jar added.
- Five kinds of wings, worn and carried, each exactly once after death and in the same slot. Sword, helmet and worn backpack go into the corpse once.
- Knocked down and revived; knocked down for the full minute and then dead; dead twice in a row; keepInventory on; quitting while dead with a server restart before respawning.
- After respawning the player took off and flew with the wings that stayed on.

## Not tested
- Single player, two players dying at once, the four flying chestplates in a real death (they are on the list the game reads), and the full `player_checks.py` run with the new check in it.
