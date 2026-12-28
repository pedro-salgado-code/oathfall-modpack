# Quest book
Current release: **early steps** (320 missions), for the version after 0.6.2. **It needs the coin shop part** (`../shop/`): every mission pays coins, and the shop tab is inside our `config/ftbquests/quests`. Merge both or the coin rewards are broken.

New: 32 small missions, 11 of them in Getting Started (first wood, stone tools, iron, village and so on) and 21 in a row called "New things to try" across the acts. Most use advancements and statistics the game already saved, so things done before the update count as soon as the player joins. Tested for tools, iron, armor, food, the first fight, a villager and a chest. Racial Seal, chorus fruit, ender chest and shulker shells count only while they are in the inventory. No mission or task id changed since 0.6.1.

Every tab shows a drawn map from `../quest-look/`. Copy `quest-look/config/openloader/resources/quest_look/` into the client's `config/openloader/resources/` too, or the tabs miss their picture. After moving missions: build, run `../quest-look/source/make_maps.sh`, build again.

## How to merge
1. Add the five mods in `mods.json` to client and server.
2. Copy `config/` and `kubejs/` into the game folder. **`kubejs/` sits next to `config/`, not inside it.** In a CurseForge profile both go in `overrides/`.
3. Set `allow-flight=true` in the server's `server.properties`. With `false` the server kicked our test player with "Flying is not enabled on this server" while they were floating with Slow Falling. The starting wings can run into the same check.
4. On later updates, replace `config/ftbquests/quests`, `config/openloader/data/quests` and our three `kubejs/server_scripts/quest_*.js` as a whole.

The biome fix below only changes land nobody has explored, so it should be in the first version Pedro plays.

## What is in it
- `config/ftbquests/quests`: the quest book.
- `kubejs/server_scripts/quest_compass.js`: the blue line in a mission points the player's Explorer's Compass at the place, spread over time so the server does not freeze. The "Found" message also says how deep a buried place is, and within 24 blocks the held compass shows how far below or above you it is.
- `quest_boss_credit.js`: a boss kill counts for everyone within 64 blocks. The Infernal Dragon and the Yeti counted for nobody without it.
- `source/layout.toml`: the tabs. `layout.json` is written by the build and holds every position, for the art.
- `quest_menu.js`: keeps the list of acts open the first time a player joins.
- `config/openloader/data/quests`: gives the quest book on first join. Also adds cave biomes to the foundry, plague asylum and mining system of Dungeons Arise, which never generated because of Terralith, and plains-like biomes to the coliseum, windmill and valley lodge. Nothing moves closer together.
- Boss gems, "pick one big reward" and the random finds come from `../loot/quest-rewards.json`. Rebuild when it changes. All other rewards are written in `source/*.toml`.
- Loot boxes (random finds) are on 39 missions, down from 187: act bosses, bosses without a reward of their own and the big counting goals. Nine missions give a skill point through the Pufferfish's Skills command (5 class of 13 that can be spent, 4 weapon of 6), and it works for players without operator rights.

No mod was edited.

## Versions
Built on 0.5.0 plus the monsters part. FTB Quests 2001.4.22, FTB Library 2001.2.13, FTB Teams 2001.3.2, KubeJS 2001.6.5 build 26, Rhino 2001.2.3 build 10.

## Tested on a real client and server
- New player gets the book, the menu opens with the acts on the left. The "Who are you?" mission about race powers was written from the key list and not tried with the Races mod.
- All 85 places of both acts: the compass finds one from the start point, and standing in it completes the visit.
- All 12 bosses of both acts count. They were killed by script, not in a real fight.
- The four small monsters of the new missions (sorcerer, elite zombie warrior, firecaller, illusioner) count when killed.
- On the full 0.6.1 server: every reward item and every choice list resolves, and all nine skill points arrive. Claimed by clicking in the client: a choice, an enchanted book, items and a skill point.
- The act groups with their two tabs open in the client, in the right order in the sidebar.
- Normal, random and choose-one rewards, both compass lines, item, advancement and waystone tasks.
- Compass search: longest server stall 2.5 seconds over the first 77 places, under 0.1 seconds for the 10 new ones.

## Not tested
- Two real players at once, the counters for fishing, trading, sleeping, gliding and chests, and running together with the loot and missing-mods parts.

`GUIDE.md` explains how to add missions.

## If the compass leads to nothing
Structurify's `prevent_structure_overlap` gives a spot to whichever structure is looked at first. In 18 tries a normal server restart kept every place. In my test world two places were gone after several restarts, for a reason I did not find. Clicking the blue line again finds a real one.
