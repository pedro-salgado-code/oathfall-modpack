# The End: End's Phantasm

Pedro said yes on 2026-12-25. Adds [End's Phantasm](https://www.curseforge.com/minecraft/mc-mods/phantasm) 1.4 (Forge 1.20.1): two landscapes (Dreaming Den, Acidburnt Abysses), Behemoths, Crysties, ruins and shattered towers. License GPL-3.0, unmodified file.

## Merge
1. Add the jar in `mods.json` to the client and the server. It needs no other mod.
2. Copy `config/` (`phantasm.json` and the datapack `config/openloader/data/end`).
3. Copy `../dragon-fight/config/` again: `dragon_entity_spawn` now stops at two added cages.
4. Please add `phantasm:shattered_tower` and `phantasm:acidburnt_ruin` to tier 5 in `balance/acts.json`. The whole End is level 5 already, so only place names and danger titles depend on it.

## Settings that must stay
The mod's own defaults would break our acts:
- `outer_end_before_dragon` false: otherwise End portals skip the dragon's island and lead to the outer islands.
- `boost_advancement` empty: otherwise fireworks don't boost an elytra until the dragon is dead.
- `has_challenge` false: End ships keep the normal elytra.
- `show_cutscene`, `beautify`, `explosive_fireballs` false; `datapack_compatibility` "nullscape".

## Loot
The mod's tower chests held iron gear. They now also give our Act 5 treasure in 40% of chests, and the tower challenge always does. Ruins keep food and small items because they are common. `end` replaces two of the mod's loot tables, so compare them if the mod is updated.

## Tested with 0.7.0 (2026-12-25)
- Single player, new world: portal leads to the dragon's island, dragon with two or more guards, tower and challenge loot, elytra boost with a firework, both landscapes beside Nullscape's, Behemoth (135 health, 33.75 damage at level 5, asleep until someone comes close).
- Dedicated server with a world that had already visited the End: starts, builds new land with the new landscapes, restarts. Height steps at the border with old land are like those inside new land (8.3% against 8.0% over 8 blocks).
- Not tested: a full tower challenge played by hand, two players, shaders.

Known, harmless: a dragon fireball outside the dragon fight blows up the ground even with the setting off (bug in the mod). True Ending replaces all of the dragon's fireballs, so it doesn't happen in our fight.
