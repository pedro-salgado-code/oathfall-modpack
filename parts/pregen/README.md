# Create land ahead of time (Pedro asked 2026-12-25)
Server only. Friends don't need either file.

- `mods/Chunky-1.3.146.jar`: CurseForge project 485681, file 5320028.
- `kubejs/server_scripts/chunky_when_empty.js` (ours): pauses Chunky when someone joins, continues one minute after the last player left or the server started. Nothing happens until a task is started by hand. In single player it does nothing.

## Merge
Add the jar to the server files only and list `Chunky` as server only in `parts/verify/accepted.json` if the checks ask. The script can ship in both. Together with `parts/crash-fix`.

## Commands for the console (no slash)
    chunky quiet 60
    chunky world overworld
    chunky spawn
    chunky radius 2500
    chunky start
After "Task finished":
    chunky world the_nether
    chunky center 0 0
    chunky radius 1000
    chunky start
`chunky progress`, `chunky pause`, `chunky continue`. Never `chunky trim`: it deletes land. A larger radius later skips land that exists.

## Measured, 0.9.0 + crash fix, -Xmx6G, 4-core cloud machine
- Overworld 15 to 28 chunks per second, 16 KB each. 2,500 blocks each way = about 99,000 chunks, 1 to 2 hours, 1.6 GB. Nether about 30 per second, 11 KB each; 1,000 blocks = 16,000 chunks, 10 minutes, 0.2 GB. End 36 per second (one small area).
- Memory: heap peaked at 2.4 GB in the first two minutes of creation; whole process 4.7 GB with one player.
- Of the 130 Overworld mission places (compass from spawn), 80% lie within 2,500 blocks; Nether 80% within 700, all within 1,600.
- Real player joined during creation: paused by itself within 10 s, went on after leaving. Stopped and restarted in the middle: went on by itself, finished.
- Places planned, server restarted, land created, server restarted: all 36 places inside the finished land still recorded, no compass answer changed (Overworld and Nether).

## Not tested
Apex, a whole 2,500 area, several players, playing while creation runs for long, and the End with its dragon fight (True Ending needs a real player near the centre, so leave the End until tested). Mods that create land on several cores (C2ME for Forge, FastChunkGen) were found but not tried; they would help beyond the finished area.
