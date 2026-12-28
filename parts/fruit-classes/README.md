# Fruit classes: first test (not for the live world yet)

Your fruit (SPMovesets) is your class. Built on 0.9.3.

## Files
- `source/oathfall-fruits/`: our add-on. `build.sh <libraries> <spell_engine jar> <spmovesets jar> <out.jar>`
- `kubejs/server_scripts/oathfall_fruits.js`: `/fruit`, moves earned from act bosses
- Settings: `config/oathfall_fruits.json` (written on first start)
- SPMovesets 2.1 is not ours and not stored: CurseForge project 1761617, file 9975065

## What it does
- Three fruits: Nowy (frost), Pyro (fire), Zyra (brawler). Operators can change a fruit and use `/fruit moves 7`.
- 2 moves at the start, 1 more for every 2 different act bosses (all by about the end of Act 2).
- All Spell Engine spells are off. Weapons and armor stay.
- Fruit damage x (1 + 0.12 per point of gear power above 6, at most 4). Gear power is the higher of
  weapon damage x 1.4 and the best school spell power.
- The fruit's charge-energy key moves from G (accessories) to I.

## Priorities
1. This test.
2. Pedro plays it; tune damage, cooldowns, unlock pace.
3. Bring SPMovesets' bosses into the acts and drop weaker ones of ours.
4. More acts.
5. All 13 fruits and their weapons; class parts of quests, loot and shop.

## Tested (one test server and one client, no shaders)
Choosing a fruit, moves shown and cast, two act bosses giving a third move, no spell bar with a staff.
Damage on a still target with netherite frost mage gear (2.1x), each move once:
- Nowy: 32, 9, 20, 0, 0, 27, 147 (ultimate)
- Pyro: 9, 0, 0, 12, 0, 0, 53
- Zyra (netherite axe, target 2.5 blocks away, 1.55x, before weapon damage was raised to count 1.4x): 0, 0, 12, 0, 14, 26
A 0 can be a movement or defence move, or a miss on a still target.

## Not tested
Two players, real boss fights, shaders, Apex, updating an existing world, the automatic key move on a Mac.
