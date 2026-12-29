# End-game gear for the fruits

34 pieces that make one fruit or a few stronger: 13 weapons (one per fruit), 4 bows and 4 necklaces (3 or 4 fruits each), 13 rings (one fruit).
All come from the **Fruit Heart**, cut at a stonecutter. A piece can be cut into another of its kind after a fruit change; like any stonecutting, that gives a fresh item without its enchantments.

- **Where hearts come from:** the first win over a boss gives one with a chance of 15% in Act 5 and 35% in Act 6 (act and fruit bosses), later wins 5%. Each player within 64 blocks has their own chance. About 8 on average from beating every boss once. Or craft one: a nether star, any fruit and any 4 late boss trophies (`late_trophies` tag).
- **The choice:** a fruit weapon does a fifth less damage than the Arsenal legendary of its kind. Its fruit's moves hit 36 to 66% harder than with that legendary, bows 28% (Sharpness V or Power V, no jewelry). `gen.py` prints the table.
- The bonuses are the `oathfall_fruits:<fruit>_power` stats from `FruitPower.java`, so they add up with the converted jewelry.

## Change something
Edit the tables in `gen.py` (numbers, names, groups, drops) or the pictures in `draw.py`, run `python3 -I gear/gen.py`, then `build.sh` and `make_files.py`.
It writes `gear.json`, models, textures, recipes and tags into the jar's resources, and `oathfall_fruit_gear.js` with the drops. The items are made in `FruitArsenal.java`.

## Measured in game (Pyro, one server and one client)
| Gear | Fruit moves | Attack damage |
|---|---|---|
| Nothing | 1.00 | 1 |
| Arsenal claymore, Sharpness V | 3.67 | 14.0 |
| The same with Ring of Fury and Amulet of Torture | 4.00 (the cap) | 17.4 |
| Emberheart, Sharpness V | 4.82 | 11.2 |
| The same with Pyro Signet and Skyfire Chain | 6.78 | 11.2 |
| Starfall (another fruit's weapon) | 3.01 | 11.2 |
| Arsenal longbow, Power V | 2.81 | |
| Skyfire bow, Power V | 3.60 | |

Also tried: all 35 bosses count for the heart, 200 repeat wins gave 11 hearts (10 expected), crafting, cutting, swapping, wearing a ring by right click, bow pull pictures, weapon moves.
Not tried: a whole boss fight with the full set, two players, shaders.

Traps: with several bosses alive in a test, `@e[tag=..]` may hit a leftover one. The Realm Warden has a second phase and survives `/kill`. The accessories screen has one ring slot, although `curios replace ring 1` says it worked.
