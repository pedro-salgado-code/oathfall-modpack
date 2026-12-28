# Boss fights with matching gear (tested on 0.8.0, 2026-12-25)
A simulated player fought about 30 bosses on a real server, in the gear of the boss's act. These files fix what was clearly off. No new mods, nothing removed, works in existing worlds.

## Merge
1. `acts.json` and `balance.py` replace the ones in `balance/`. They are the shared files of 2026-12-25 08:49 plus: new `damage_scale` values, `damage_max` and `health` overrides, and step 13 in balance.py. If yours changed since, merge by diff.
2. balance.py step 13 reads `eeeabsmobs-common.toml` from the default config folder, so put the mod's default file there. It sets "Same Damage Max Adaptation Factor" to 0.5.
3. `mod/` replaces `balance/mod/`. `rpgpack-balance-1.3.0.jar` replaces 1.2.0 on the client and the server.
4. `ydtwo-common.toml` replaces `parts/missing-mods/config/ydtwo-common.toml` (`[warden] maxHealth` 350 to 500). The Warden really had 420 health instead of the 600 of its act.
5. `server_checks.py` replaces `parts/verify/server_checks.py`: the boss check reads the `health` override.
6. Run quick.py and the server checks. NOT done here.

## What changed
| Boss | Change |
|---|---|
| Any listed boss | One hit takes at most 80% of the player's max health. The old cap ran too early: Cataclysm's Wetness doubles Scylla's lightning and The Immortal adds half. |
| Overgrown Colossus | damage x0.7 (it was harder than the act's main boss) |
| Ignathos | biggest raw hit 18 |
| The Immortal | ignores at most 50% of repeated damage, was 90% |
| Possessed Paladin | Soul Fracture stops at 2 stacks for players (40% less max health). Five stacks left half a heart. |
| Warden | 600 health, was 420 |
| Ignis | damage scale 1 (was 1.25), biggest raw hit 26 |
| Maledictus | biggest raw hit 32 |
| Azazel, first form | damage scale 6 (was 2.5) |
| True Azazel (final boss) | damage scale 3.5 (was 2.5), 1500 health |

## Results
Downs / seconds to win / biggest boss hit as a share of full health. One fighter, heavy melee gear of the act. "Enchanted" is Protection and Sharpness II (Act 1) to IV and V, plus the act's loot bonus. "Before" is 0.8.0. Plain rows are the backing-off mode where it was run, otherwise the standing one.
| Act | Boss | Enchanted, before | Enchanted, after | Plain, before | Plain, after |
|---|---|---|---|---|---|
| 1 | cataclysm:amethyst_crab | 3 / 70 s / 40% | not refought | 2 / 82 s / 52% | not refought |
| 1 | legendary_monsters:mossy_golem | 0 / 19 s / 0% | not refought | 0 / 24 s / 0% | not refought |
| 1 | legendary_monsters:overgrown_colossus | 13 / 117 s / 40% | 7 / 96 s / 27% | 18 / 146 s / 52% | 14 / 136 s / 35% |
| 1 | mowziesmobs:frostmaw | 2 / 33 s / 29% | not refought | 4 / 42 s / 52% | not refought |
| 2 | block_factorys_bosses:infernal_dragon | 7 / 107 s / 47% | not refought | 15 / 209 s / 73% (not finished, 83 left) | not refought |
| 2 | block_factorys_bosses:yeti | 3 / 61 s / 44% | not refought | 7 / 70 s / 68% | not refought |
| 2 | legendary_monsters:frostbitten_golem | 6 / 56 s / 33% | not refought | 10 / 73 s / 51% | not refought |
| 2 | monsterexpansion:ignathos | 34 / 293 s / 57% | 24 / 276 s / 39% | 55 / 323 s / 73% | 48 / 311 s / 50% |
| 3 | aether:valkyrie_queen | 1 / 95 s / 11% | not refought | 1 / 118 s / 15% | not refought |
| 3 | block_factorys_bosses:underworld_knight | 9 / 145 s / 50% (not finished, 251 left) | not refought | 49 / 450 s / 100% (not finished, 169 left) | not refought |
| 3 | cataclysm:wadjet | 2 / 38 s / 41% | not refought | 10 / 66 s / 82% | not refought |
| 3 | legendary_monsters:withered_abomination | 3 / 53 s / 32% | not refought | 6 / 82 s / 65% | not refought |
| 4 | cataclysm:aptrgangr | 2 / 32 s / 51% | - | 6 / 55 s / 103% | 8 / 44 s / 80% |
| 4 | eeeabsmobs:immortal | 36 / 345 s / 106% (not finished, 174 left) | 11 / 92 s / 51% | 84 / 450 s / 205% (not finished, 222 left) | 28 / 148 s / 80% |
| 4 | legendary_monsters:posessed_paladin | 14 / 121 s / 36% | 7 / 111 s / 36% | 24 / 143 s / 69% | 21 / 144 s / 64% |
| 4 | minecraft:warden | 1 / 47 s / 51% | 2 / 58 s / 51% | 10 / 119 s / 103% | 15 / 137 s / 80% |
| 4 | ydtwo:twisted_warden | 11 / 91 s / 51% | - | 21 / 110 s / 103% | 21 / 105 s / 80% |
| 5 | cataclysm:clawdian | 16 / 173 s / 43% | not refought | - | not refought |
| 5 | cataclysm:ender_golem | 3 / 38 s / 29% | not refought | 10 / 72 s / 76% | not refought |
| 5 | cataclysm:ender_guardian | 8 / 106 s / 50% | - | 35 / 184 s / 117% | 23 / 134 s / 80% |
| 5 | cataclysm:kobolediator | 6 / 39 s / 50% | not refought | - | not refought |
| 5 | cataclysm:netherite_monstrosity | 10 / 114 s / 50% | not refought | 43 / 226 s / 117% | not refought |
| 5 | eeeabsmobs:realm_warden | 9 / 104 s / 92% | - | 30 / 180 s / 172% | 21 / 143 s / 80% |
| 6 | cataclysm:ancient_remnant | 14 / 138 s / 64% | - | - | 19 / 131 s / 80% |
| 6 | cataclysm:ignis | 26 / 172 s / 99% | 23 / 191 s / 68% | 50 / 194 s / 195% | 40 / 207 s / 80% |
| 6 | cataclysm:maledictus | 22 / 121 s / 94% | 14 / 132 s / 69% | 24 / 114 s / 147% | 20 / 120 s / 80% |
| 6 | cataclysm:scylla | 16 / 116 s / 105% | 14 / 122 s / 80% | 28 / 131 s / 330% | 20 / 103 s / 80% |
| 6 | netherman:azazel | 1 / 70 s / 39% | 3 / 86 s / 64% | - | 5 / 93 s / 13% |
| 6 | netherman:azazel_human | 2 / 128 s / 64% | 6 / 178 s / 64% | 16 / 198 s / 147% | 16 / 203 s / 80% |

"Not refought" bosses have the same numbers as before, except that no hit goes over 80%.
A down doesn't end the fight: health is refilled and the fight goes on. The fighter doesn't see attacks coming, so its downs only compare bosses with each other. They don't predict how often a person dies.
The downs can move by a few downs between runs.
Fights that a leftover boss joined are left out (`results/table.py` makes this table).

## Not tested
- Flying bosses (Ender Dragon, Wither, Harbinger and others). The fighter can't reach them.
- Ferrous Wroughtnaut: the fighter can't beat it, only its hits were measured (14.6 of 20 in plain gear). Underworld Knight: only to half health.
- Spells, skill trees, rolls, shields, bows, trinkets, dodging what you see coming, and fun.
- The patched balance.py was run on already tuned files. Its boss numbers were identical to the tested ones.

## Tools
`../fight-test/bosses/` has the runner. Raw data is in `results/` (r = before, n, m and pal = after).
