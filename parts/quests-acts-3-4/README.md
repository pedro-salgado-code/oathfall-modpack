# Quests for Acts 3 and 4

99 missions: Act 3 (51) and Act 4 (48). `missions.md` lists them, `pictures/` shows both acts in the game. They use the generator of `../quests/`, so there is no second copy of it here.

## Merge

1. Copy `source/03_act3.toml` and `source/04_act4.toml` to `../quests/source/`.
2. Add the line in `source/biomes_acts_3_4.toml` to `../quests/source/biomes.toml`. Do not copy the file itself.
3. Run `build_quests.py`. It was run with the files of Acts 1, 2, 5 and 6 together and gave no errors.
4. In `config/betterdungeons-forge-1_20.toml` set `"Enable Small Nether Dungeons" = true`. The mod ships with it off, and the mission "Hot storage" needs one.
5. Fix Structurify, see below. This matters for Act 1 too.

Needs the mods of `../quests/`, `../monsters/` and `../missing-mods/`, plus Incendium, YUNG's Better Ocean Monuments and Guard Villagers.

## Structurify forgets places

With `prevent_structure_overlap` on, Structurify checks finished places again whenever something looks them up. Its list of taken ground is empty after every server start. If two places are close together, the one that is looked up second loses its record for good. The building stays, but the compass, the mission visit and the place's own monsters stop working.

In my test at least 9 of 52 places lost their record after one restart. Among them were the Nether fortress, the arena of the Act 3 gate boss, the ocean monument and the kraken's ship. This is also the unexplained loss described in `../quests/README.md`.

There are two ways to fix it:

- **Patch (tested).** `tools/fix_structurify.py` removes the second check and keeps the one that runs while new land is created. In a fresh world with the patch, all 52 places survived a restart. The patched jar is in `mods/` and replaces the original on server and client. Structurify's license (CC BY-NC-ND 4.0) does not allow passing on changed copies, so each player would have to run the script on their own copy.
- **Setting (not tested).** Set `prevent_structure_overlap` to `false` in `config/structurify.json`. Nothing gets forgotten, but some places can then grow into each other.

## Decisions to know

- Gate bosses: `underworld_knight` (Act 3) and `warden` (Act 4). Act 5 starts with `needs = ["warden"]`.
- The Immortal and the Nameless Guardian never appear in the world. Two missions give their spawn eggs, renamed to "Seal of the Immortal" and "Seal of the Nameless Guardian".
- Left out, because they only live in places of later acts: Bell Guardian, Kobolediator and Clawdian (Act 6), Prowler (Act 5).
- Keep Kayra stands in swamps, which are rare with Terralith. The nearest was 10,700 blocks away, and 8,150 with the extra biomes. Its mission is optional and nothing waits for it.
- No mission is about spiders. The champion of the ice palace is the Ferox Iceworm, as planned by the world gaps thread. If that changes, edit `iceworm` in Act 4.

## Tested (server and real client, all six acts loaded together)

- `build_quests.py` found every item, monster, place, statistic and advancement in the real game registry.
- Places: a position was found for all 53 kinds of place. For 52 of them, standing there counts as a visit. The small Nether dungeon was switched on later, so only its position was checked.
- Boss kills: every boss and counted monster of both acts sends the death event that gives credit. With a real player, Helvar, the Warden, the Kraken, the Possessed Paladin, the Immortal and the Nameless Guardian ticked off their mission. Nothing has to be added to `SILENT_BOSSES`.
- The Possessed Paladin has a second life at half health, takes about 7 damage per hit whatever the weapon (his armor plus the mod's cap of 21), and cannot be hit again for 1.5 seconds. That makes at least two minutes of fighting. The caps are in `config/legendary_monsters-common.toml`.

Not tested: real fights in normal gear, two players, and the advancements that need play (taming, hatching, brewing).
