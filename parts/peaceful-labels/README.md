# No danger label on peaceful places (Pedro, 2026-12-26)
`oathfall-peaceful-places-server.zip`: server only, two settings files (danger level 1 and 2 lists of Dungeon Difficulty), Extract Here into the profile folder, restart. Made for 0.9.3.

The label is the danger level itself, so these places also lose the stronger monsters and the small chest bonus that came with it.

Removed (16): the PEACEFUL set in ../../balance/balance.py, which already writes the lists without them, so the next build keeps this.
Rule: no enemy, spawner or spawn list in the place's own files. Kept although friendly-looking: Greenwood Pub, fishing hut (both have monster spawners), witch hut (witch), desert outpost (pillagers).
Villages never had a label (not in any list).

Tested on a real server (0.9.3 + these files): 13 of the 16 found, none named; fishing hut and illager campsite still named; plains, desert and taiga villages not named. Not found in the test world: Ivy's House, small prairie house, underground cabin. Not tested: Apex.
