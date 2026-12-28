# More armor choices for water, air, earth and nature

Six armor sets or pieces that already exist now also give magic power. Nothing was taken away, no new mod. For the version after 0.9.2.

| Armor | Full set gives | From |
|---|---|---|
| Cryorium (Epic Paladins) | +80% water | netherite armor, Cryorium and a Nether Star per piece (acts 3 to 4) |
| Leivekilth (Monster Expansion) | +85% water | Leivekilth, frozen ocean, act 5 |
| Cursium (Cataclysm) | +95% water | Maledictus, act 6 |
| Angel (Epic Paladins) | +95% air, +95% nature | Arclight armor plus Ignitium from Ignis, act 6 |
| Bone Reptile (Cataclysm), helmet and chestplate only | +40% earth, +40% nature | Koboletons and Kobolediator |
| Mossy Chestplate (Legendary Monsters), one piece | +15% nature | Overgrown Colossus, act 1 |

For comparison, class robes give 75%, netherite robes 90%, final robes 105%. Robes stay the strongest for damage.

## Merge
Copy `config/`, and add `wizard-armor` to the config list in `mkcfg.sh`. It is its own data pack (`wizard_armor`) and only adds to the bonuses of `balance.py` and `missing-mods`, in any load order. Change numbers in `make.py`, then `python3 make.py .`.
`oathfall-wizard-armor-server.zip` is the same for a server that already runs 0.9.2: unpack it into the server folder and restart. Only the server needs it: Attribute Modify has its own packet that sends the numbers to players (seen in the mod's files, not tried with a player).

## Tested on 0.9.2 (2026-12-26), real server
- All armor in the pack read before and after, also after a restart with the exact zip: 19 pieces gained, none lost anything.
- Water spell power with the netherite water staff: 8 alone, robes 14 / 15.2 / 16.4 (final, without its set bonus), Neptune 13.2, Cryorium 14.4, Leivekilth 14.8, Cursium 15.6. Angel gives 15.6 for air and nature.

## Not tested
A real player wearing the sets, the tooltip on the player's side, and the checks in parts/verify (they need a full version).

## Left out
- Ebonlord armor: would suit earth, but a full set needs 16 ingots, and each ingot takes a trophy of a big boss and four of other big creatures.
- Desert armor: earth already has early choices. Atmospheric Boots: they break after 26 hits.
