# Rare elite monsters

Now and then one ordinary monster near a player is an elite: a few special powers, more health, harder hits and better loot. For the version after 0.8.0. No new mod and no new items, only two KubeJS scripts.

## What the player gets
- After 20 minutes of play the first monster that spawns naturally near the player becomes an elite. The next one comes 15 to 25 minutes of play later. Friends within 64 blocks share it.
- It has a name such as "Burning Husk", particles in the look of its powers and a 25% bigger model (the hitbox stays, so it fits in tunnels). When it attacks, a line above the hotbar says what to watch for.
- Strength and loot follow the act, which is the number of act-ending boss missions finished in order:

| Act | Health | Hit before armor | Powers | Coins | Chance of gear |
|---|---|---|---|---|---|
| 1 | 60 | 7 | 1 | 1 | 40% |
| 2 | 85 | 10 | 2 | 1 | 40% |
| 3 | 110 | 14 | 2 | 2 | 40% |
| 4 | 150 | 16 | 2 | 2 | 35% |
| 5 | 190 | 17 | 3 | 3 | 25% |
| 6 | 250 | 19 | 3 | 3 | 20% |

- Health is about a quarter of a boss of that act, a hit about 60%. Each extra friend adds half the health.
- Gear is one roll of our own list `rpgpack:chests/act_<n>_treasure`: class weapons, armor, jewelry and relics of that act. In Act 6 about 3% of elites give an Arsenal legendary. Every player within 32 blocks causes one share, by their own act.

| Power | What it does |
|---|---|
| Swift | 30% faster |
| Vampiric | each hit heals it by 8% |
| Frostbound, Venomous, Burning | hits slow, poison or burn |
| Stoneskin | half damage until half health |
| Warlord | calls two normal monsters of its kind at half health |
| Volatile (Act 2 on) | explodes 1.6 s after death, breaks no blocks |
| Blinking (Act 2 on) | teleports next to you every 8 s when far away |
| Stormcalling (Act 2 on) | marks your spot with sparks, lightning strikes there 1.6 s later, no fire |

Swift never comes with Frostbound or Blinking, and Vampiric never with Stoneskin.

## Who can be one
19 kinds of ordinary monsters, plus endermen in the End only. The list is `ELITE_KINDS`. No spiders (Pedro wants no big ones), creepers, bosses or villagers.
Never: monsters from spawners, eggs, hordes or raids, any monster on a blood moon night, or within 48 blocks of a creature with 200 health or more that is attacking a player. Tamed and calm wild dragons don't count. So elites can't be farmed and don't pile onto a horde or boss fight.
If an elite vanishes or dies without a player's help, the next one comes after 2 minutes.

## Merge
Copy `kubejs/` to client and server (`overrides/` in the profile), startup script included. Add `elites` to the kubejs list in `mkcfg.sh`. Nothing else changes. Works in existing worlds.
Do not ship `source/elite_probe.js`, it is only for tests.

## Keep in mind
- `ELITE_ACT_ENDS` holds the quest ids of the last boss missions of Acts 1 to 5 (`frostmaw`, `infernal_dragon`, `underworld_knight`, `warden`, `ender_guardian`). They only change if those missions are renamed.
- The loot tables `act_1` to `act_6_treasure` come from `rpgpack-loot`; keep them.
- All server scripts share one scope, so every name here starts with elite.
- Try one with cheats: `/elite`, `/elite 3`, `/elite 3 minecraft:husk fire,storm`. Power names are the keys of `ELITE_POWERS`.

## Traps
- An error in a KubeJS `ForgeEvents` handler stops the whole server. The hit handler is wrapped so it only logs.
- KubeJS renames `DamageSource.getEntity` to `actual`; `distanceToSqr(x, y, z)` and `spawnAtLocation(stack)` can't be called.
- `/kubejs reload server_scripts` is not enough for these scripts; use `/reload`. The startup script needs a restart.

## Tested on 0.8.0 with a real server and real clients (2026-12-25)
- Every power does what the table says, measured on a player. Hits are exactly 7 in Act 1 and 19 in Act 6.
- All 19 kinds attacked with the right damage; the Shattered only after it was hit, because it is blind. An enderman in the End became an elite.
- Natural spawning at night brings one elite, then the clock starts again. A vanished one gives the clock back. None from a monster spawner, on a blood moon, or during a boss fight.
- The act follows the finished boss missions in order; Act 4's boss before Act 3's does not skip an act.
- 40 kills in Act 1: a coin each time and iron-level class gear in about 4 of 10. Each act's list was also rolled 400 times.
- Two players: shared elite with 1.5 times the health, one share each by their own act. An elite survives a server restart.
- No script errors in the final version.

## Not tested
- How hard an elite feels with real gear in each act. Tune `ELITE_ACTS`.
- Shaders, Pedro's PC, single player, and a wild elite over hours of normal play.
