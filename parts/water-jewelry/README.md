# Elemental jewelry and trinkets (water, wind, earth, nature)

Jewelry and Relics have nothing for the spell power of elemental wizards and druids. This part adds it, as strong as the sets for fire and arcane. For the version after 0.9.2. Works in existing worlds, also with gem veins that are already in the ground.

| Item | Gives | From |
|---|---|---|
| Aquamarine, Peridot | the gems | gem veins (as likely as each other gem), dungeon mission rewards, "2 gems of your choice" in the shop |
| Aquamarine Ring, Necklace | 4% water and air | crafting, jeweler level 4 and 5, chests, shop |
| Peridot Ring, Necklace | 4% earth and nature | the same |
| the four in netherite | 8% | crafting, chests and bosses, shop |
| Water: Pearl of the Drowned King, Tidecaller's Shell | 8%, 3% critical chance, 3% haste | late chests and bosses, shop |
| Air: Ring of the Quiet Storm, Feather of the First Flight | 8%, 6% haste | the same |
| Earth: Heart of the Mountain, Stonemother's Pendant | 8%, 3% critical chance, 10% critical damage | the same |
| Nature: Band of the Last Grove, Everbloom Necklace | 8%, 3% haste, 10% critical damage | the same |
| Aquamarine Dolphin, Peridot Frog Figurine (trinkets) | 5% of the gem's two powers | crafting, chests |
| Water, Air, Earth, Nature Orb (trinkets) | 20% for 10 s, once a minute | chests, "Medium relic" in the shop |

The mods Jewelry and Relics register the items themselves, so the ids start with `jewelry:` and `relics_rpgs:`. The mod id stays `oathfall_water`.

## Merge
1. `mods/oathfall-water-1.1.0.jar` on client AND server (`overrides/mods`, our own jar). Pedro may have 1.0.0 (water only) installed by hand: tell them to delete that file, because two copies stop the game from starting. Its items stay.
2. Copy `config/` (gem veins), and add `water-jewelry` to the config list in `mkcfg.sh`.
3. After all other parts: `python3 merge.py <config folder>`. It adds the items to the loot lists, the shop and the mission rewards, and reads them from `source/`. Run it again whenever loot, quests or shop are rebuilt.
4. Never remove the jar from a later version, or the items vanish.

`oathfall-elements-server.zip` is the same for a server that already runs 0.9.2: unpack it into the server folder. Players then only need the jar. It holds the quest and shop files of 0.9.2, so don't unpack it over a later version. `pack.sh <config folder>` makes it for another version.

## Change something
Strength: `OathfallWater.java`. Both mods write the numbers to `config/jewelry/items_v8.json` and `config/relics/`, but this mod replaces its own entries there at every start, so editing those files does nothing for these items. Then, with the Jewelry and Relics jars unpacked:
`python3 source/art.py <jewelry> <relics>`, `python3 source/gen_data.py <jewelry> <relics>`, `bash source/oathfall-water/build.sh <libraries of parts/verify> <server mods> mods/oathfall-water-1.1.0.jar`.
`source/art.py` builds on pictures of those two mods, so this is for our private pack only.

## Tested on 0.9.2 (2026-12-26), real server and one real player
- 1.0.0 on a world made before it, then 1.1.0 over it with the exact zip and jar: carried and worn water items stayed, and the aquamarine jewelry got its air power.
- Spell power read in the game with 7 power from the weapon, for all four: 8.0 bare, 8.64 with gem ring and necklace, 9.28 in netherite, 9.28 plus the extras with each legendary pair, 8.4 with a figurine. The fire staff gives the same 9.28 with its own pairs. Every orb was used with the key and gave 20%.
- 43,731 chest rolls: every item drops, about as often as its fire counterpart. 400 gem veins gave 42 aquamarines and 54 peridots. Jewelers sell all four. All 11 shop and mission lists hold them. An aquamarine ring was crafted by hand; the game knows the other recipes.

## Not tested
Two players, shaders, a Mac, and the checks in parts/verify (they need a full version).

## Side effect
More kinds share the same drops, so each other ring, necklace and medium relic is found less often: gem level 12 kinds became 16, legendary 20 became 28, medium relics 11 became 15. The number of drops is unchanged.
