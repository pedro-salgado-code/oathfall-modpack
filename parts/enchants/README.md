# Fun combat enchantments

Eight enchantments that change how a fight feels instead of only adding damage. One small own mod, `oathfall-enchants-1.0.0.jar`, plus the loot that drops its books. For the version after 0.8.0. Works in existing worlds.

| Enchantment | Goes on | From act | What it does |
|---|---|---|---|
| Chain Lightning | weapon | 1 | Lightning jumps from the enemy you hit to up to three others, for 40, 30 and 20% of the hit. Once per 1.5 s. |
| Ember Step | boots | 1 | Rolling leaves fire for 3 s. It burns enemies for 20% of your usual hit per second, not blocks. |
| Frostbite | weapon | 2 | Every fourth hit freezes an enemy for 1.5 s. Killed while frozen, it shatters for half your usual hit within 3 blocks. |
| Battle Rhythm | weapon | 2 | Each hit gives 3% attack, cast and draw speed, up to 15%. Lost when an enemy hurts you or after 4 s without a hit. |
| Maelstrom | weapon | 3 | Every fifth hit pulls enemies within 6 blocks together. Once per 4 s. |
| Restless Souls | weapon | 3 | A kill sends a spirit at the next enemy for half your usual hit. If that kills, another flies, three at most. |
| Lifesteal | weapon | 4 | A hit heals half a heart, once per 2 s. |
| Last Stand | chest armor | 4 | A hit that leaves you under 30% health pushes enemies away and gives 2 extra hearts for 10 s. Once per 90 s. |

## Rules that keep it balanced
- One level only. A weapon holds one of the six weapon powers, together with any normal enchantment.
- Damage is a share of your own hits, so it grows with the gear and needs no tuning per act.
- Enemies with 150 health or more, and bosses, can't be frozen, pulled or pushed. Frostbite gives its fourth hit 15% more there (about 4% damage in all), Lifesteal works once per 4 s. On a lone boss the lightning, pull and spirits do nothing.
- Effects never set off each other. They never touch players, pets, villagers, iron golems or calm creatures.

## Where the books come from
Only from loot: 25% per boss, 6% per treasure chest, always one from the boss that ends an act. A power never drops before its act, and is three times as likely in the act that brings it. No enchanting table, infuser or villager offers them. An anvil puts them on for 2 levels.

## Merge
1. `mods/oathfall-enchants-1.0.0.jar` on client AND server. It is our own jar, so it goes in `overrides/mods` like the cats jar. Needs Combat Roll and Better Combat, both in the pack.
2. `config/`, and add `enchants` to the config list in `mkcfg.sh`.
3. When the shop or loot part changes its chests or bosses: `python3 -I source/loot.py ../shop ../loot`.

All numbers are in `config/oathfall_enchants-common.toml` (20 ticks are one second). Rebuild the jar with `source/oathfall-enchants/build.sh`; it lets you write Java with readable Minecraft names, also useful for other small mods.

## Tested on 0.8.0 with a real server and a real player (2026-12-25)
- All eight effects, with the numbers above read from the enemies' health. Sword with real clicks through several enemies, bow (also when the weapon is switched while the arrow flies), fire and arcane staff, two daggers with a power on only the second one, real rolls. Bow and staffs were tried with Chain Lightning only.
- A struck zombie beside a cow, villager, iron golem, wolf, enderman, zombified piglin and skeleton: the lightning went to the skeleton only.
- 490 weapons of all mods accept them, pickaxes don't. 900 enchanting table rolls gave none. Anvil: works on sword, staff, bow and boots; refuses a second weapon power, wrong items, and two equal books don't get stronger.
- Loot: 7,742 rolls over the boss, act-ending and treasure lists, no power before its act.
- Wadjet, ten fights of up to 75 s with a simulated player in netherite: 7.9 to 8.1 damage per second with any power, 6.4 and 7.9 without. The fights differ more by luck than by enchantment. The fighter gets hit often, so Battle Rhythm rarely stays up; a careful player can get its full 15%.

## Not tested
- Two players, shaders, Mac, how it feels over hours of play. The version checks in parts/verify were not run with it.
- Every other weapon type by hand, and spells that hit many times a second.

## Traps
- Hurting something in the name of a player who has died or left stops the whole server (the races mod does not allow it). Anything delayed must check that the player is alive.
- In a Better Combat swing with the second weapon, the main hand still holds the first. Ask `EntityPlayer_BetterCombat.getCurrentAttack()`.
- Tests: `fighttest.jar` on the server only kept a real client from joining. Rolling chest lists with treasure maps can freeze the server until players are thrown out, so limit the time per list. A tap on R was too short for a roll; hold it for 0.2 s.
