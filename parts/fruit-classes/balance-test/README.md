# Fruit balance test (test servers only, never ship the fighter)

A simulated player wears an act's melee gear, uses a fruit's moves and fights on a real server.
`run.py` lists its commands. `build.sh` builds the fighter after `source/oathfall-fruits/build.sh` has run.

## What the player can and cannot do
It presses the earned moves in turn, holds each for 1.25 s, charges energy when low and swings its weapon.
It does not aim with clicks, time counters or second presses, shoot bows, roll or use jewelry and skills.
Ope, Goddy, Darky and Atsu depend on those most, so their numbers are too low and were not tuned from this.

## Results, 2026-12-28
Dummy, Act 3 gear, damage a second (weapon alone 19). "Before" is the fruit version as it was, "after" has half the
cooldowns and the first damage multipliers.

| Fruit | Moves alone before | Moves alone after | With weapon before | With weapon after |
|---|---|---|---|---|
| Zyra | 4.1 | 16.5 | 28.3 | 34.6 |
| Nowy | 6.0 | 14.3 | 24.7 | 29.3 |
| Nebu | 4.5 | 12.7 | 21.8 | 28.9 |
| Nita | 4.6 | 11.0 | 15.9 | 22.8 |
| Fryda | 2.9 | 11.0 | 22.1 | 30.2 |
| Lectro | 4.2 | 9.0 | 20.7 | 23.2 |
| Vita | 1.9 | 9.0 | 20.4 | 26.9 |
| Sonna | 3.7 | 8.6 | 15.7 | 21.5 |
| Pyro | 1.6 | 5.5 | 20.1 | 24.0 |
| Darky | 1.6 | 3.6 | 26.5 | 35.3 |
| Atsu | 0.7 | 2.6 | 3.8 | 7.0 |
| Goddy | 0.8 | 0.6 | 22.6 | 29.8 |
| Ope | 0.1 | 0.4 | 19.2 | 21.5 |

After that table Zyra was lowered (1.2 to 0.85) and Pyro, Lectro and Sonna raised (to 2.4, 1.5, 1.5). Boss fights with
those last values were run only for the four of them on two bosses, and for every fruit on the Frostbitten Golem.

Boss fights (one fighter, one fight each, so single results are noisy): of 83 fights with a fruit (Yeti left out), 58 were as
fast as the weapon alone or faster, 12 slower, and in 10 the fruit fighter did not win in 5 minutes where the weapon alone
did (mostly Ope, Goddy, Darky and Atsu). Ignis was not beaten by the weapon alone and was by most fruits.
The Yeti never engaged the fighter, so Act 2 used the Frostbitten Golem.
