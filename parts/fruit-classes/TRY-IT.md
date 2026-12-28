# Try the fruit version

It is the released 0.9.3 with the files of `fruit-full.zip` on top. Your live server and world are not touched.

## On your PC, in the test copy you already have (single player)
1. Close the game.
2. Open the "Oathfall Fruits test" folder (CurseForge, the three dots, Open Folder).
3. In `mods`, delete `oathfall-fruits-0.1.0.jar`. With two copies the game does not start.
4. Put `fruit-full.zip` in the folder itself, right click, Extract All, and choose to replace files.
5. Start the game. Make a new world if you want to see the fruit boss arenas near you.

## On a test server
Do the same in a copy of the server folder, never the live one. If you use the live server instead, stop it, move
`kubejs/server_scripts/chunky_when_empty.js` (if it is there) out of `kubejs`, set `level-name=fruit-test` in `server.properties`
(write the old line down), and undo all of it afterwards. Delete the old jar, extract `fruit-full.zip` there, and keep `spmovesets-2.1.jar` in `mods`. Players need `spmovesets-2.1.jar` and `oathfall-fruits-0.2.0.jar` in their `mods`.
SPMovesets 2.1 is downloaded from https://www.curseforge.com/minecraft/mc-mods/spmovesets/files/9975065

## In the game
- `/fruit` and click one of the 13 fruits. An operator can change it later.
- X switches the fruit on, number keys are the moves, hold I to charge energy, Z locks on to an enemy, \ opens the fruit menu.
- A line above the hotbar says for each move whether you press, hold, or press again.
- You start with 2 moves and get 1 more for every 2 different bosses. A complete fruit gives you its weapon.
- `/fruit moves 7` gives every move at once for testing. `/fruit moves 0` goes back.
- Fruit bosses have their own tab in the quest book, one row per act. The compass links find their arenas, which are at least 500 blocks from the middle of the world and only in land nobody has visited.

## Keys that moved
They moved because they collided with the fruit keys, and only if you had not changed them yourself:
cataclysm ability and the other X abilities to H, zoom from Z to ;, fruit menu from U to \, charge from G to I. The dragon "flex" on 4 has no key now.
