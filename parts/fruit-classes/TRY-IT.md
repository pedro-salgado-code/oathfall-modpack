# Try the fruit version

It is the released 0.9.3 with the files of `fruit-full.zip` on top. Your live server and world are not touched.

## On your PC, in the test copy you already have (single player)
1. Close the game.
2. Open the "Oathfall Fruits test" folder (CurseForge, the three dots, Open Folder).
3. In `mods`, delete `oathfall-fruits-0.1.0.jar` if it is there. With two copies the game does not start.
4. Put `fruit-full.zip` in the folder itself, right click, Extract All, and choose to replace files.
5. Start the game. Make a new world if you want to see the fruit boss arenas near you.

## On a test server
Do the same in a copy of the server folder, never the live one. If you use the live server instead, stop it, move
`kubejs/server_scripts/chunky_when_empty.js` (if it is there) out of `kubejs`, set `level-name=fruit-test` in `server.properties`
(write the old line down), and undo all of it afterwards. Delete the old jar, extract `fruit-full.zip` there, and keep `spmovesets-2.1.jar` in `mods`. Players need `spmovesets-2.1.jar`, plus the two jars from the zip's `mods` folder, in their `mods`.
SPMovesets 2.1 is downloaded from https://www.curseforge.com/minecraft/mc-mods/spmovesets/files/9975065

## In the game
- A menu with the 13 fruits opens by itself after you pick your race. Click one to see its moves, then **Choose this fruit** twice. If you closed it, press F6 (on a Mac, fn + F6). An operator can change it later with `/fruit choose <name>`.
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
