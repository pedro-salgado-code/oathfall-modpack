# Party health, health bars, danger titles and zoom
Built on 0.5.0 plus the world additions and the parts `quests`, `monsters`, `missing-mods` and `loot`. Neat is an edited jar since 2026-12-24 evening (see below).

## Mods (ids in `mods.json`)
- [Party HUD](https://www.curseforge.com/minecraft/mc-mods/party-hud) 2.1.0, client and server. Shows the health of your FTB Teams party on the left, so the party is the same one that shares missions. When someone is down, it shows the seconds left to revive them (Hardcore Revival).
- [Neat](https://www.curseforge.com/minecraft/mc-mods/neat) 1.20.1-41, client only, our edited jar in `mods/`. One bar, for the enemy or player you point at.
- [Zume](https://www.curseforge.com/minecraft/mc-mods/zume) 1.2.2, client only. Hold Z to zoom, scroll to zoom further. Chosen over Just Zoom because it needs no extra library.

Danger titles need no new mod: Dungeon Difficulty already had them, but with raw names and "Dungeon 2". Now they read "Frostbitten Temple / Boss place - Moderate - Danger 2".

## Merge
1. Add Party HUD and Zume from `mods.json`. Put `mods/Neat-1.20.1-41-FORGE-oathfall.jar` in the client profile's `overrides/mods/`. **Remove Neat (project 238372, file 5838485) from the CurseForge manifest**, or the game finds it twice. Not on the server. Copy `config/` to client and server.
2. In `balance.py`, right before the line `put("dungeon_difficulty/difficulty_v2.json", d)`, add:
   ```python
   sys.path.insert(0, str(here.parent / "parts/interface/source")); import make
   d = make.difficulty(d, A)
   ```
   Or, after `balance.py` has run: `make.py <acts.json> <config folder>`, which changes the finished file and is safe to repeat.
3. After places in `acts.json` change, run `make.py ../balance/acts.json <config folder>` again. A new place gets a name made from its id. Add nicer names to `NAMES`, and places with a boss to `BOSS`.
4. Add to `keybindings.py`:
   ```python
   "gui.xaero_enlarge_map": None,                    # shared Z with zoom; M opens the full map
   "key.block_factorys_bosses.dodge_roll": None,     # shared Z with zoom; the pack already rolls with R
   "key.partyhud.open_screen": "period",             # H is a dragon ability
   ```

## Health bars, second version (Pedro, 2026-12-24 19:04 and 19:05)
Pedro could not read the white number on bright green, wanted no bars on friendly units, and wanted the bar only on the enemy pointed at. Picture: `health-bars.jpg`.
- One large outlined "18 / 25" on a darker bar, up to 32 blocks away. The bar stays 1.5 s after you look away, and grass doesn't block it. From 7 blocks on it keeps its size, and the monster's own body can't cover it.
- No bar on villagers, golems, guards, townspeople, traders, friendly peoples (`FRIENDS` in `make.py`) or anything with an owner (tamed or summoned). Pirate kobolds, bandits, wild dragons and dangerous animals keep theirs.
- Party health on the left and boss bars at the top are unchanged.
- Fixed 2026-12-25 (Pedro: the bar jumps up and down while walking): the bar is drawn 3 blocks from the eye, and walking shifts near things more than far ones. `patch.py` now takes that shift back. In 5 s of walking the bar went back down 55 pixels before and 3 after on 0.9.0; the same with Complementary on. `player_checks.py` checks it on every version.
- With Complementary on, the bar's colors are duller against the sky, but readable. That was so before the fix too.
- Rebuild: `neat-edit/build.sh <original Neat jar> <decompiled HealthBarRenderer.java> <game libraries folder> <out.jar>`. `patch.py` holds the edits. Neat's code is MIT, its pictures CC BY-NC-SA.
- Tested on 0.6.2 plus peoples and HUD with one real client: zombie, skeleton, Ender Golem (375), wild Cindervane; none on a villager or an owned wolf; a dragon next to a monster doesn't take its bar.
- Not tested: Bliss, another player's bar with this version, tamed dragons.

## Good to know
- Monster strength is unchanged. The new title types take all numbers from the type `dungeon`.
- Levels: 1 Easy, 2 Moderate, 3 Hard, 4 Very hard, 5 Deadly, 6 Nightmare, the same as the acts.
- In the Nether, Aether, End and Otherside the title also shows once on arrival: the biome's name and "Open land - Danger 3".
- A title does not repeat when you step out and back in. It returns after two other titles or after dying.
- Without ../oathfall-visits (1.1.0), a title also shows on the surface above a mineshaft, because the game counts that as inside.
- Bosses with a bar at the top of the screen get none above the head. Harmless animals get none either; Jade shows theirs. Both lists are in `make.py`.

## Tested on a real server with two real clients
- Party made and joined, health going down, a downed player with countdown.
- Bars on zombies, skeletons, players and the Frostbitten Golem; none on a cow; no double name on players.
- Titles in a mushroom house, a mineshaft and the frostbitten temple (boss place).
- A zombie in the frostbitten temple has 37 health and 4.65 damage with two players, as balance.py intends.
- Zoom with scrolling. With the key changes, Z only zooms.

## Not tested
- Bars together with shaders, Distant Horizons on the second client, the arrival title in the Nether, and the other places' titles one by one.
