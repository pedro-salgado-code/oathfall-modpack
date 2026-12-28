# Druid camp fix (Pedro, 2026-12-27: "Friends of the Forest" done, no camp there)

Cause: druids-forge-1.3+1.20.1-loadfix.jar keeps its camp template, loot tables, recipes and advancements in Minecraft 1.21
folders (`structure/`, `loot_table/`, `recipe/`, `advancement/`) and formats. 1.20.1 reads none of them: `/locate` and the
compass still find a camp, but nothing is built there, and druid gear cannot be crafted.

Fix: data pack `config/openloader/data/druid_camp` (server only), made by `python3 -I build.py <druids jar> <out>`.
`oathfall-druid-camp-server.zip` is what Pedro got: extract in the server folder, restart. **Add it to the next full build.**

Tested on a 0.9.3 server: without it 0 camp blocks at a located camp; with it the camp is built (2 Lootr barrels), the chests
give loot including nature scrolls, and 39 druid recipes load. Item tags are not copied (they would add druid gear to loot lists).
Not looked at in a game client.

Camps already generated stay empty. To build one by hand (op): `/place template druids:druid_camp ~ ~-1 ~`
(19 x 11 x 7 blocks toward east and south, its air clears whatever is in the box).
