# Flashier attacks (part, built on 0.9.0). Pedro chose all three pieces on 2026-12-25; ready to merge

Looks only. Three pieces that also work alone:

| Piece | What it does | Files |
|---|---|---|
| Blade trails | A glowing trail follows the blade, colored by the weapon's element or its combat enchantment. Our own mod, only players need it. | `mods/oathfall-trails-1.0.0.jar`, `config/bettercombat/client.json5` (turns the old grey sweep picture off) |
| Cut marks | Slashh 2.13: a cut on the enemy that was hit, a small camera shake on crits. Client and server. | `mods.json`, `config/slashh-client.toml` (smaller and fainter than its default), `config/openloader/data/flashy_colors` (all our melee weapons get cuts) |
| New moves | Malfu Combat Animation: 618 of 766 weapons get new attack animations. | `config/openloader/data/flashy_moves`, `config/openloader/resources/flashy_moves` (client and server) |

## Rules that keep the balance
- Never add the Malfu mod or its data pack itself: they change damage (a dagger's normal hits go from 0.8 to 1.0). `source/make_moves.py` copies each weapon's own numbers and swaps only the animation names. It stops if any other value differs.
- The combo row is repeated once when a second animation exists, so the numbers come in the same order as before.
- Visceral Combat was left out: its hitstop freezes every enemy it hits, bosses too, and it adds lunges.
- Better Combat Particle was left out: trails are faint and do not follow the blade.

## Merge
1. Jar in `overrides/mods` for players. Slashh from CurseForge for players and server.
2. `config/`, and add `flashy-attacks` to the config list in `mkcfg.sh`. If `config/bettercombat/client.json5` exists already, only change `isSweepingParticleEnabled`.
3. When weapons are added: `attrs.py` (reads the weapon data from the release zips), then `make_moves.py` and `make_colors.py`.

## Settings
`config/oathfall_trails-client.toml` (written on first start): trails on/off, other players' trails, seconds, brightness, reach. Colors: `assets/oathfall_trails/colors.json` in the jar, made by `make_colors.py`.

## Traps
- `source/oathfall-trails/build.sh` needs the libraries of `parts/verify/install.py`.
- Trails must ignore the shadow pass of shader packs, or a second trail appears elsewhere. That is why positions are only read between AFTER_SKY and AFTER_LEVEL.
- Bliss uses a trail's opacity to hide what is behind it. Vertex and texture opacity must follow the glow, or trails become solid, striped bands. Check every change to the trail with Bliss.

## Tested (0.9.0, real server and one client, 2026-12-25)
- `flashy-attacks.mp4`: today and new side by side, Bliss, and enchantment colors. The clips without a shader were filmed just before the Bliss fix; one attack was filmed again afterwards and looks the same.
- Final build: no shader, Complementary and Bliss, with Not Enough Animations. No crash. With Bliss the cut marks are more solid white than without a shader.
- Damage in 12 s on one enemy, today / new (new: one run): longsword 182 and 186 / 192, claymore 167 and 161 / 171, dagger 137 and 135 / 132. The attack numbers in the files are identical.
- 33 zombies, software graphics, no shader, earlier trail build: 20 to 25 fps today, 17 to 26 new; no clear difference.

## Not tested
Two players seeing each other's trails, speed on a real graphics card or with shaders, the parts/verify checks with this part, Mac, most of the 618 changed weapons by eye.
