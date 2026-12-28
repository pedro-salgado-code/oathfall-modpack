# Enemies fall apart on death (Pedro asked for it 2026-12-25)

When an enemy dies, its body breaks into its own parts (head, arms, legs), which fly off, land, and fade after about 6 seconds. For the version after 0.8.0. Only what players see changes: loot, experience and the server stay the same.

## Merge
1. Add `gibbed-forge-1.20.1-2.0.1.jar` from `mods.json` and `mods/oathfall-gibs-1.0.0.jar` (goes in overrides/mods). Both are for players only, not for the server. Cloth Config, which Gibbed needs, is already in the pack.
2. Copy `config/` to the client and add `gibs` to the list in `balance/mkcfg.sh`. No kubejs, no world data, so existing worlds are fine.
3. In `parts/verify/accepted.json`, `client_only`, add `gibbed` and `oathfall-gibs` with reasons.

## What falls apart
- 248 enemies are listed in `config/gibbed/general.toml`. The list says who falls apart, so anything not on it stays whole: pets, cats, animals, villagers, traders, guards, players, and every monster of a mod added later.
- 76 monsters and bosses stay out because their own death scene lasts longer than the normal 1 second, and falling apart would cut it off (Ignis, Frostmaw, Warden, Leviathan, most of Legendary Monsters and others).
- Bosses that end with a normal death do fall apart, for example the Wither, Valkyrie Queen and Rhyza.
- New monsters: add them to `source/measured.json` and run `python3 source/make.py`. Do not edit the list by hand.

## Our small add-on
Gibbed understands the usual kinds of monster models, but not those of Lionfish API, which L_Ender's Cataclysm uses. Without `oathfall-gibs`, 11 of Cataclysm's ordinary monsters just tip over. It is Gibbed's own Citadel support, adapted (LGPL-3.0, source in `mod/`). It accepts only Gibbed 2.0.1, so test it again before updating Gibbed. Build: `bash mod/build.sh <minecraft libraries> <out.jar> <gibbed jar>:<lionfishapi jar>`.

## Tested on 0.8.0 with a real server and a real client
- 364 kinds of monster tried (6 of them refuse to die by command and stay off the list) (`source/measured.json`): pieces and how long the body stays. No crash.
- All 28 kinds of monster in the blood moon hordes fall apart.
- A blood moon night with monsters attacking, and Complementary Unbound on (`with-shader-and-pets.jpg`: cat, wolf and villager stay whole).
- Yeti, Underworld Knight, Infernal Dragon and Sandworm were hit the normal way too. Infernal Dragon and Sandworm played their own ending and left no pieces. The other two did not die in the test's time.
- Speed, without a graphics card: 12 enemies dying at once made about 108 pieces and cost about 4 ms per frame, with no change in the game's own work. 120 enemies dying within 6 seconds made 700 pieces: 18 frames per second, against 20 while they were alive and 33 with normal deaths.

## Keep in mind
- Below about 20 frames per second, or in a stutter, a body dies the normal way. The mod needs one picture between two game steps. Nothing breaks.
- Two bandits of the races mod (`human_bandit`, `dwarf_bandit`), slimes and magma cubes stay whole.
- Blood: `config/gibbed/textures.toml`, `stainGibsWithGore = false` removes the red stains; `particles.toml` turns off the drops. The game writes both files at the first start.

## Not tested
Speed on Pedro's PC, sounds, Bliss, Mac, two players, a horde started by our script in this test (its night and its monsters were tested), and the checks in `parts/verify`, which need the built zips.

## Not chosen
- Physics Mod (the best known): 60 MB, and its own notes say modded monsters made with GeckoLib get no ragdolls on Forge. Not played.
- Mob Dismemberment port: says nothing about modded monsters. Sever: 43 downloads, needs the server. PPs Dismemberment: changes the fights and is no longer updated.
