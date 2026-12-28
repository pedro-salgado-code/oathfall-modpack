# Performance set (Pedro asked for it 2026-12-24)
Four ready mods (`mods.json`) and one tiny mod of ours (`mods/`, source in `mod/`). Embeddium, ModernFix and FerriteCore are already in the pack and stay.

| Mod | Side | What it does |
|---|---|---|
| Radium Re-Reforged 0.15.0 | both | Makes the game's own work (creatures, blocks) cheaper |
| Clumps 12.0.0.4 | both | Merges experience orbs into one |
| Entity Culling 1.12.3 | client | Skips drawing creatures and chests hidden behind walls |
| ImmediatelyFast 1.5.6 | client | Draws text, menus and the HUD in fewer steps |
| oathfall-speed 1.0.0 (ours) | client | Repairs Distant Horizons 3.5.0, which kept about one processor core busy doing nothing |

## Merge
1. Add the four jars from `mods.json` and `mods/oathfall-speed-1.0.0.jar` (goes in overrides/mods, client only).
2. Copy `config/entityculling.json` to the client. It never hides bosses or dragons (list made from `balance/acts.json`; add new big bosses there) and leaves creature behaviour alone (`tickCulling` off).
3. In `parts/verify/accepted.json`, `client_only`, add `entityculling`, `ImmediatelyFast` and `oathfall-speed` with reasons.
4. If Distant Horizons is updated, check our mod first. It only accepts 3.5.0, so any other version stops the game at start with a clear message: take ours out, or test and raise the range in `mod/META-INF/mods.toml`. Build: `bash build.sh <minecraft libraries> <Distant Horizons jar> <out.jar>`.
Nothing here adds blocks or items, so existing worlds are fine.

## Measured on 0.6.2 (4-core cloud machine, no graphics card)
- Tick time, 240 creatures, two servers side by side, 8 samples each with the final set: first round 12.9-15.8 ms against 15.9-19.5 ms; second round, warmed up, 10.0-10.2 against 14.1-14.8 ms (about 30% less). An earlier round with the older Radium 0.12.4 also gave about a third less.
- Distant Horizons' "Chunk Update Queue" thread: 0.84 of a core before, 0.01 with ours. Far land built in the same time is unchanged (582 and 545 chunks without, 547 and 570 with).
- Land creation: no measurable change from Structure Layout Optimizer, Noisium or Radium (8 pairs). The time goes into terrain maths (Tectonic, Terralith). So the first two are left out.
- Long freezes (5 to 16 s) when a player reaches land that does not exist yet: the same with these mods, without Distant Horizons, with its older 3.4.1 and with one thread. NOT solved by this set. Only creating the land beforehand (Chunky, after the peoples mods are in) avoids them.
- Fewer Distant Horizons threads: same freezes, but far land built about four times slower (one run). Keep the default.

## Tested in a real client (`in-game.jpg`)
Joining a server, single player on a world made without these mods, Complementary Unbound on, Ignis, Frostmaw, Raevyx, Leviathan, a wall that hides them and then disappears, health bars, boss bars, minimap, HUD, inventory, JEI, chest, sign, enchanting table, experience orbs (all points arrive). No crash and no error naming these mods. The same scenes without the set look the same.

## Not tested
FPS gain (no graphics card here), Bliss, Mac, Apex, two players at once, the quest book screen, animated armor, parts added after 0.6.2, and `quick.py` (needs the built zip).

## Left out
BadOptimizations, ServerCore, AllTheLeaks (not measured, no need shown); Canary and Saturn (overlap with Radium and ModernFix).
