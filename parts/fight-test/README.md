# Fight test: simulated players that really fight (never ship this jar)
Put `fighttest.jar` in the `mods/` folder of a **test server only**. No client needed.

- `ft start <name> <json or path of a json file>` (path is relative to the server folder), `ft status`, `ft stop <name>`. Several fighters at once work; each needs its own name.
- Results: `fight-test/<name>.json` (time, downs, potions, damage taken per attacker, ticks per kill) and `<name>.hits.jsonl` (each hit: raw before armor, final, attacker, damage type) once the fighter is finished or stopped.
- Job: `{"dim":"minecraft:overworld","pos":[x,y,z],"gear":{"head":"id{nbt}","chest":"","legs":"","feet":"","mainhand":"","offhand":""},"target":{"tag":"boss"} or {"type":"mod:id"} or {"box":[x1,z1,x2,z2]},"mode":"trade" or "dodge","potions":8 (-1 = no limit, 0 = none),"potion":"item id{nbt}" (default Healing II),"drinkAt":0.45,"food":16,"maxTicks":30000}`

How it fights: `trade` stands and swings; `dodge` hits and backs away in a circle while the weapon recovers. It uses Better Combat's reach, arc and combo numbers, hits at full recovery only, drinks at `drinkAt` of its health (real drinking time) and eats when hungry. A hit that would down it is counted, its health is refilled and the fight goes on.
It does NOT use spells, rolls, shields, bows or trinkets, and does not see attacks coming. A person does better than `dodge`.
A fighter that gets stuck is put within 7 blocks of its target (`teleports`). A target it could not hurt for 30 seconds is skipped (`skipped`).
Damage that a mod does by setting health directly is not in the hit log.

Rebuild: `maps.py` writes `o2s.tsrg`; ForgeAutoRenamingTool with `--map o2s.tsrg --reverse` turns the srg server jar plus the Forge server and universal jars into `lib/official.jar`; then `build.sh <libraries> <out.jar>`.
