# Fruit classes: full version for testing (not for the live world yet)

Your fruit (SPMovesets) is your class. Built on 0.9.3.

## Files
- `source/oathfall-fruits/`: our add-on. `build.sh <libraries> <spell_engine jar> <spmovesets jar> <out.jar>`
- `kubejs/server_scripts/oathfall_fruits.js`: `/fruit`, moves earned from act and fruit bosses
- `gen.py`: fruit boss list, their quest source and their numbers (`config/spmovesets_balance.json`)
- `make_files.py`: makes the overlay on a release (quest changes, datapack, jar). Its output zipped is `fruit-full.zip`
- Settings: `config/oathfall_fruits.json` (written on first start)
- SPMovesets 2.1 is not ours and not stored: CurseForge project 1761617, file 9975065

## What it does
- 13 fruits. 2 moves at the start, 1 more for every 2 different act or fruit bosses. A complete fruit gives its weapon (+6 damage).
- All Spell Engine spells are off, the class skill tree and spell scroll loot are removed, rune rewards are now experience bottles.
- 18 fruit bosses, one tab in the quest book, by act. Health and hardest hit follow `balance/acts.json`. Their arenas are built
  while the world stays in SPMovesets' Server mode (mixins), closer together and in more biomes than the mod's own.
- A line above the hotbar says how each move works. Keys that collided with fruit keys are moved (list in TRY-IT.md).
- Fruit damage x (1 + 0.12 per point of gear power above 6, at most 4). Gear power is the higher of
  weapon damage x 1.4 and the best school spell power.

## Next
1. Pedro plays it; tune damage, boss strength, unlock pace.
2. Drop some of the old act bosses (none removed yet).
3. Waiting quest sorting (parts/quest-sort) and more acts.

## Tested
One test server and one client, shaders not checked. Server starts with 14/14 scripts and no mixin failures. Choosing a fruit,
the hint line, the moved keys, the arenas being found by `/locate` (about 950 to 3600 blocks in the test world), the Glacial
Stag appearing in its arena with 350 health, its death counting toward the next move, the weapon on the last move, and the
new quest tab showing. The boss takes at most about 50 damage from one hit (the mod's own cap). Damage numbers measured in
the first test still apply.

## Not tested
Ophanim, Fallen Seraph, Nebula Leviathan and Star Weaver (portal arenas, left out). Fights against most fruit bosses, two players, shaders, Apex, updating a world with progress, Mac.
