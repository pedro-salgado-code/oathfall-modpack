# Try the fruit version

It is the released 0.9.3 with the files of `fruit-full.zip` on top. Your live server and world are not touched.

## On your PC, in a fresh copy of Oathfall 0.9.3 (single player)
1. In CurseForge, make a new copy of the released Oathfall 0.9.3 (no fruit files in it). Do not use your live one.
2. Open its folder (the three dots, Open Folder).
3. Put `fruit-profile.zip` in that folder, right click, Extract All, and choose to replace files. It holds everything, SPMovesets included.
4. Start the game and make a new world.

To update the "Oathfall Fruits test" copy you already have, extract it there the same way; delete `mods/oathfall-fruits-0.1.0.jar`
first if it is there, because two copies stop the game from starting.

## On a test server
Do the same in a copy of the server folder, never the live one. If you use the live server instead, stop it, move
`kubejs/server_scripts/chunky_when_empty.js` (if it is there) out of `kubejs`, set `level-name=fruit-test` in `server.properties`
(write the old line down), and undo all of it afterwards. Delete the old jar, extract `fruit-full.zip` there, and keep `spmovesets-2.1.jar` in `mods`. Players need `spmovesets-2.1.jar`, plus the two jars from the zip's `mods` folder, in their `mods`.
SPMovesets 2.1 is downloaded from https://www.curseforge.com/minecraft/mc-mods/spmovesets/files/9975065

## In the game
- A menu with the 13 fruits opens by itself after you pick your race. Click one to see its moves, then **Choose this fruit** twice. If you closed it, press F6 (on a Mac, fn + F6). To swap it, use a fruit altar: half of the villages have a shrine with an altar and a chest with keys on top. Right click the altar with a key, pick up the fruit and eat it; the moves you earned stay. Keys also turn up rarely in other chests. For testing: `/locate structure minecraft:village_plains`, `/give @s spmovesets:gacha_fruta_key`.
- The fruit is on as soon as you choose it (X switches it off for your hotbar, and on again). Number keys are the moves, hold I to charge energy, Z locks on to an enemy, \ opens the fruit menu.
- A line above the hotbar says for each move whether you press, hold, or press again.
- You start with 2 moves and get 1 more for every 2 different bosses. A complete fruit gives you its weapon.
- `/fruit moves 7` gives every move at once for testing. `/fruit moves 0` goes back.
- The camera sits over your shoulder and the crosshair marks where a move goes. F5 changes the view, arrow keys move the camera.
- Four fruit bosses (Ophanim, Fallen Seraph, Nebula Leviathan, Star Weaver) wait behind a portal: right click its lock.
- The first win over each fruit boss gives a fruit artifact (put it on from the fruit menu).
- Skill points now go into "Fruit Mastery": damage, hearts, armor, speed.
- Moves no longer hurt tamed animals or villagers. Your moves do not hit other players either. A party (`/spmovesets party create`, `join <name>`, `accept <name>`) is only needed for healing moves and the party panel. `friendlyFire` in `config/oathfall_fruits.json` turns hits between players back on.
- Fruit bosses have their own tab in the quest book, one row per act. The compass links find their arenas, which are at least 500 blocks from the middle of the world and only in land nobody has visited.

## Keys that moved
They moved because they collided with the fruit keys, and only if you had not changed them yourself:
cataclysm ability and the other X abilities to H, zoom from Z to ;, fruit menu from U to \, charge from G to I. The dragon "flex" on 4 has no key now.
