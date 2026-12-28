# Evolving a race
In 0.9.3 nobody could evolve: the Races mod's altars are switched off, and the relics only drop in the dwarf capital, which is off because it froze the server. This part gives both through missions. It works in a world that already exists, needs no new land, and only the server needs it.

## What it does
- Three missions in Act 3, Side Quests, open after the Infernal Dragon (`race_relic` > `race_altar` > `race_evolve`). Each player chooses one relic, then one altar. The last one ends when the ritual does and gives 2 Racial Seals.
- One Racial Seal more on `racial_seal`, `frostmaw`, `dune_sentinel`, `cloud_golem`, `frostbitten_golem`, `infernal_dragon`: 6 fixed seals by the end of Act 2. A player needs 8 points, the other 2 come from chests (5% each, about 6 in the 125 chests the missions of Acts 1 and 2 count on).
- Recipes for a lost or wrong relic (4 Infernal Dragon bones, 4 of the race's item, 1 amethyst block) and altar (2 bones, 1 of the race's item, 2 gold blocks, 1 amethyst block, 3 obsidian).

## Merge
1. The missions are already in `../quests/` (source and build, new field `racial_points`). Rebuilding the pack takes them in, then run the water-jewelry merge as before.
2. `config/` of this folder is the data pack with the recipes and the advancement. `balance/mkcfg.sh` has the part in its list.
3. No mods, no client files. Leave altar generation off.
`oathfall-race-evolution-server.zip` is the same for a running 0.9.2 or 0.9.3 server. It shares no file with the 0.9.3 server update or the mineshaft zip, so their order does not matter. A later full update without this part would undo it.

## Tested (0.9.3 server, unchanged 0.9.3 player)
- An older world with finished missions took the zip and kept them.
- One Triton did all of it with mouse and keys: missions, both choices, 8 seals, altar placed in survival, ritual, Reef Triton, 4 more seals, second power (6 absorption, 90 s recharge). Talents were bought by script. Without a final talent the altar refuses and the relic stays.
- The other nine races: talents, relic, altar, ritual and first evolution, by script (`test/`).
- `quick.py` on 0.9.3 plus this part: 8 of 9, the miss is only that both sides carry the same version number.
Not tested: Apex, two players at once, crafting the spare recipes by hand (they load with the right results), the server and player checks of a full release.

## Good to know
- After evolving, race and talents can't be reset any more.
- The altar can't be broken in survival. An operator can remove it with /setblock on its middle.
- Right-clicking with the relic in the air uses it up; so does the mod's compass recipe.
- Some messages of the ritual are in Spanish, the mod has no English for them.
- `source/make.py` writes the data pack.
