# Quest book look

A parchment map behind each of the 13 quest tabs, gold medallion frames for the missions, a wood table and dark and gold panels.
Only pictures and colours: no mods, no change to missions or saved progress. All drawings are ours; the font (Cinzel) is open.
Pedro liked the Act 1 map (2026-12-24 17:50) and wanted all acts in that style.
Checked in the real client: all 13 tabs open and every mission sits on its map.

## Merge
Copy config/openloader/resources/quest_look/ into the client's config/openloader/resources/ (replace the whole folder),
together with the quest build that contains parts/quests/source/images.json. The two must be from the same moment.

## After missions move or change size
1. Build the quests (writes parts/quests/layout.json).
2. `bash source/make_maps.sh` redraws every map around the missions and rewrites parts/quests/source/images.json.
3. Build the quests again.

for-0.6.2/ holds the pictures and images.json that belong to 0.6.2 (before the 32 small early missions). Later versions use config/.

Tabs with named rows (side quests, Getting Started) get their toml from source/side_tabs.py, which follows new rows by itself;
it only needs one landscape per row there. The six main maps have their own toml.
Each tab has a source/<tab>.toml: title, map area, regions, names, big drawings. With `nudge = true`, names and big
drawings move to the nearest free spot. "tight" in the output means one had no free spot: move it in the toml.
source/act_map.py holds the drawings. FTB Quests spaces missions 7/6 apart but sizes pictures without that gap,
so the script writes sizes 7/6 larger.

Frames, table and colours: `python3 source/book.py ORIGINAL_SHAPES config/openloader/resources/quest_look`
(ORIGINAL_SHAPES is assets/ftbquests/textures/shapes from the FTB Quests jar).

## Smaller list of acts (Pedro, 2026-12-25)
mods/oathfall-questbook-1.0.0.jar (ours, client only, source in mod/) draws the list on the left at about 60% size and
starts it with all acts closed. A closed act shows the red reward mark of the tabs inside it.
Merge: add the jar to overrides/mods and `oathfall-questbook` to `client_only` in parts/verify/accepted.json. No settings, no effect on worlds.
It accepts only FTB Quests 2001.4.22, so an update of that mod stops the game at start with a clear message: test, then raise the range in mod/META-INF/mods.toml.
Build: `bash mod/build.sh <minecraft libraries> <FTB Quests jar>:<FTB Library jar> <out.jar>`.
Tested on 0.8.0 in single player at 2480x1340 (43% of the width before, 26% after) and 1920x1080 (22%): open an act, choose a tab, pin, unpin, close and reopen the book.
Distant Horizons, Particle Rain and oathfall-speed were out for speed. Not tested: on a server, Mac.
