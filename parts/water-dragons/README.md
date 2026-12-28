# Fewer water dragons (Saint's Dragons Volitans), 2026-12-26
Pedro: a water dragon arrived nearly every time they went into the sea.
Cause: the mod's spawner adds one within 40-96 blocks every 45 s whenever none is within 128 blocks
(16 tries per pass make its 25% chance almost certain), and wild Volitans attack on sight (aggressive_wild).
Change (server only, config/saintsdragons/server/spawning.toml, [volitans]):
spawnChance 25->20, spawnIntervalSeconds 45->300, attemptsPerPlayer 16->1, distance 40-96 -> 64-112.
Expected: at most about one new one per 25 minutes at sea (calculated from the mod's code, not counted in game).
Ones already in the world despawn after 5 minutes with no player within 64 blocks (mod code).
balance.py already updated, so the next version includes it. Install: Extract Here in the Apex profile folder, restart.
