# Boss fights (test servers only, never ship)
- `bossfight.jar` (source/ticks): `/sprint <ticks>` runs ticks without waiting, about 800 a second when idle, `/sprint 0` stops. `/scaled <act> <item>` gives an item its act's loot bonus. `/wipe` removes all non-players; call it, sprint 60 ticks, call it again, or leftovers of the last boss join the next fight. `/bossinfo` prints the boss.
- `fighter/`: changed copy of `../fighttest.jar`. Job field `wait` keeps fighting while the target can't be hurt yet, `giveUp` is the number of ticks without a hit before it skips a target. It lacks the lava avoidance of the original.
- `run.py a <out.jsonl> <plan.json>` fights a list of bosses; `srv.py a` keeps the server up; `tab.py <files>` prints a table. They use `/tmp/verify/game.py` from parts/verify.
- Don't set spawn-animals=false: it deletes Mossy Golem and Ignathos. After `ft stop` or a win the fighter's effects no longer run out.
- `tool/`: write Java with Mojang names, `build.sh <mod folder> <out.jar>` renames it for Forge. First make `srg2moj.tsrg` with `maps.py` and the two `-moj.jar` files with `remap.sh`.
