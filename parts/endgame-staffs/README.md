# Legendary staffs (built 2026-12-27, sent to Pedro; not in a version yet)
- Pedro chose "both": LNE Wizards 1.2.1 (6 staffs) and our 5 (mod oathfall-staffs 1.0.0). Zips: oathfall-staffs-server.zip, oathfall-staffs-players.zip. how-to-get.md = recipes.
- Merge: mods/ on server and players, config/lne_wizards/tweaks_v2.json on the server (keeps its evoker mobs out of raids). Never remove either jar later (items vanish).
- source/: gen.py writes spells, recipes, lang (TEST=1 makes every hit fire the power, for testing only), build.sh compiles, needs lne jar.
- Tested on 0.9.3, real server + one game client: all 11 load, all cast and damage, our 5 powers seen going off. 8 spell power like the other legendaries. Recipes load without errors but were not crafted by hand. Not tested: two players, Mac, parts/verify.
- Traps: LNE makes its staffs only when Loot & Explore is installed, so OathfallStaffs registers them (createConditionalEntries) and gives them spell choices. A first right-click opens a spell picker.
