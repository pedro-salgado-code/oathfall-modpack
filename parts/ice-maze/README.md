# Ice maze only in patches (2026-12-26)
Aquamirae puts its maze on every `minecraft:deep_frozen_ocean` (tag `aquamirae:ice_maze`). This datapack keeps the biome, the ships,
outpost and shelter (Act 2 missions need them) and only limits the ice walls to noise patches, and spaces arches/spirals further apart.
- Server only: unzip `oathfall-ice-maze-server.zip` into the server folder, restart. New land only; explored land keeps its mazes.
- Next version: copy `config/openloader/data/ice_maze/` into the server files.
- More or less maze: `noise_level` in placed_feature/surface_ice_walls.json (higher = less).
- Tested on a server with 0.9.3: same spot before and after (ice-maze-before-after.png). Not seen from inside the game client.
