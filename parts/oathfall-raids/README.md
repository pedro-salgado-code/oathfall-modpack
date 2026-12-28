# Raids only where villagers live (Pedro, 2026-12-26: a raid came to the house that keeps villagers in Easy Villagers blocks)
Cause: the game calls a place a village when a bed, bell or workstation there is marked as taken. Easy Villagers removes a picked up villager without giving those back, so the marks stay for good and are saved with the world. The Easy Villagers blocks themselves do not count.

`mods/oathfall-raids-1.0.0.jar`, server only (players need nothing). Two changes:
1. Bad Omen starts a raid only when a living villager within 96 blocks owns a bed, bell or workstation as close as the game asks. Otherwise nothing happens and the player keeps Bad Omen. This also covers houses with old marks.
2. A villager that is picked up gives back its bed, bell and workstation, as one that dies does.

A villager walking free at the house, with a bed or workstation, still makes it a village.
Known rest: marks made before the jar stay until that bed or workstation is broken and placed again. Zombie sieges use the same marks and are not blocked there.

Merge: put the jar in the server's mods folder. It needs Easy Villagers 1.1.39 and stops the start if `pickUp` changes there.

## Tested on a real 0.9.3 server, with a test player and the game's own Bad Omen step
- Without the jar: raid in a house after its villager was picked up. Same world with the jar: no raid, Bad Omen kept.
- New house with the jar: after the pickup it is no village any more. A place where a villager lives still gets its raid, with a second player joining it.
- Check "Raids come only where villagers live" in `../verify/server_checks.py`.
- Not tested: Apex, a real player playing a whole raid.

Build: `source/oathfall-raids/build.sh <Forge libraries> <out.jar> <easy-villagers.jar>`.
