# More chests in mineshafts (Pedro, 2026-12-26: a whole Act 1 mineshaft without one chest)
Not a bug: YUNG's Better Mineshafts 4.0.4 defaults are very low. Nothing removes the chests; Lootr turns the chest minecarts into its own.

`config/bettermineshafts-forge-1_20.toml` (server side, players don't need it): chest minecarts in the main shaft 0.01 -> 0.04, in small shafts 0.00125 -> 0.004. Everything else is the default.

Same 14 mineshafts, seed 20261224, all land built, chests + barrels + chest minecarts of the mineshaft:
| | average | fewest | most | chest minecarts only |
|---|---|---|---|---|
| 0.9.3 | 3.9 | 1 | 9 | 1.4 |
| this part | 8.9 | 4 | 13 | 6.6 |

An earlier 0.9.3 run of 6 of them gave 4, 8, 3, 1, 2, 0: chests are not the same on every build of the same land.
Coins: 5% chance of 1 to 2 per chest (about 0.075), so about 0.4 coin more per mineshaft. Loot list unchanged.
The zip was unpacked over an existing 0.9.3 test world: starts without errors, settings stay, a newly built mineshaft had 7 chest minecarts, older ones stayed as they were. Not tested: Apex, a player opening them.

Only land built after the change gets the extra chests, so it must be in before Chunky.

Merge: add the config file to the pack (it did not ship before, the mod wrote its defaults).
test/: count.py + tally.py, run from a local copy of parts/verify with verify-with-shaft-probes.js as probes/verify.js.
