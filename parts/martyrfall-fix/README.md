# Cindervane died from its own Martyrfall (Pedro 2026-12-27)
Cause (mod bug, saintsdragons 1.0.0): the blast (200) skips the dragon but not its body-part hitboxes, which pass the damage back.
Meant cost is only 40 of 80 health. Fix: oathfall-martyr-1.0.0.jar, server only (no player download): an explosion never
hits the parts of its own cause. Zip: Extract Here in the Apex profile folder, restart.
Tested on a 0.9.3 server, 3 runs each: without it the dragon died every time; with it 41-45 health left, a husk nearby still died.
MERGE: add the jar to the server mods of the next version. Test scripts: run.py + CvTest.java (needs parts/verify on disk).
