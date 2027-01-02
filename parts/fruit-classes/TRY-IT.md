# Try the fruit version

It is the released 0.9.3 with the files of `fruit-full.zip` on top. Your live server and world are not touched.

## On your PC, in a fresh copy of Oathfall 0.9.3 (single player)
1. In CurseForge, make a new copy of the released Oathfall 0.9.3 (no fruit files in it). Do not use your live one.
2. Open its folder (the three dots, Open Folder).
3. Put `fruit-profile.zip` in that folder, right click, Extract All, and choose to replace files. It holds everything, SPMovesets included.
4. Start the game and make a new world.

To update the "Oathfall Fruits test" copy you already have, extract it there the same way; delete every older
`mods/oathfall-fruits-*.jar` first, because two copies stop the game from starting.

## Update a server and players that already have the fruit version (0.2.0 or 0.3.0 to 0.4.0)
The world stays as it is. Only the names of the old jars differ, so delete whichever `mods/oathfall-fruits-*.jar` is there: two copies stop the start.
1. Server: stop it. Delete the older `mods/oathfall-fruits-*.jar`. Extract `oathfall-fruits-server-0.4.0.zip` in the server's main folder and replace files. Start it.
   It also has `oathfall-downed-1.0.0.jar` (monsters ignore a downed player), which only the server needs.
2. Every player: close the game. Delete the older `mods/oathfall-fruits-*.jar`. Extract `oathfall-fruits-players-0.4.0.zip` and put the jar from its `mods` folder into the game's
   `mods` folder. On a Mac, move the jar and not the folder, because replacing a folder there deletes what was in it.

## On a test server
Do the same in a copy of the server folder, never the live one. If you use the live server instead, stop it, move
`kubejs/server_scripts/chunky_when_empty.js` (if it is there) out of `kubejs`, set `level-name=fruit-test` in `server.properties`
(write the old line down), and undo all of it afterwards. Delete the old jar, extract `fruit-full.zip` there, and keep `spmovesets-2.1.jar` in `mods`. Each player extracts `fruit-profile.zip` into their own copy of the game, as above.
SPMovesets 2.1 is downloaded from https://www.curseforge.com/minecraft/mc-mods/spmovesets/files/9975065
Tars Endgame Armor 1.2.2 (`tarsendgamearmor-1.2.2.jar`, both sides) is from https://www.curseforge.com/minecraft/mc-mods/tarsendgamearmor/files/9371902

## In the game
- You start with 5 altar keys, and a line above the hotbar points to the altar in your village. Right click the altar with a key, wait for the wheel, and take the fruit. Five keys give five different fruits. Point at a fruit to read what it does, then hold right click to eat the one you want. Its power awakens in a scene of 8 seconds in which you stand still, so do it somewhere safe. Keep the others.
- To change fruit later, eat another one you kept. For more, buy 5 altar keys for 12 coins in the shop and use any altar (most villages have one). To get one exact fruit, buy the Fruit of Rebirth for 30 coins and choose it from the list. The moves you earned stay. Keys also turn up in shrine chests, and rarely in others.
- The fruit is on as soon as you eat it (X switches it off for your hotbar, and on again). Number keys are the moves, hold R to charge energy, Z locks on to an enemy, U opens the fruit menu.
- What does a move do? Press K and point at it in your fruit tree (U, then Abilities, opens the same tree): what it does, how to use it and what it is good for. The Fruit Handbook says the same for all 13 fruits, so you can read before you choose. The line above the hotbar is the short version, and a new move is explained in chat when you earn it.
- Your race power has its own column beside the moves, with its picture, key (N) and recharge. The second power (comma) joins above it once an evolved race learns it. The first uses explain what the power does; the full text is in the race talents (J).
- You start with 2 moves and get 1 more for every 2 different bosses: up to 4 in Act 1, all but the last in Act 2, and the last from an Act 3 boss. A complete fruit gives you its weapon.
- From Act 3 on, every new fruit boss awakens one of your moves: it comes back sooner and your whole fruit hits harder. Gold gems beside a move show it.
- The Fruit Handbook in your bag has the rules, every fruit's moves and the bosses.
- The mission "Choose your fruit" gives your first Resonance Bowl. Hold it, right click, and pass the trial to raise your energy level. A failed try costs nothing.
- Left Alt dodges while the fruit is on. The old roll is gone, and R charges energy now.
- For testing, `/fruit moves 7` gives every move at once and `/fruit awaken 14` awakens them all twice. With 0 each goes back to what you earned.
- The camera sits over your shoulder and the crosshair marks where a move goes. F5 changes the view, arrow keys move the camera.
- Four fruit bosses (Ophanim, Fallen Seraph, Nebula Leviathan, Star Weaver) wait behind a portal: right click its lock.
- The first win over each fruit boss gives a new rune, never a repeat (drag it onto a slot under Artifacts in the fruit menu).
- Bosses of Acts 5 and 6 can give a Fruit Heart. Cut it at a stonecutter into a weapon, bow, ring, necklace or piece of armor for your fruit. Every fruit has its own armor set, one heart for each piece. For testing: `/give @s oathfall_fruits:fruit_heart`.
- Armor and weapons say on their tooltip which fruits they help. Gear you looted before this version keeps its old numbers. A piece of a new armor set (Oakpath, Coral King, Crimson Sentinel and ten more) can be recut into another piece of that set at a stonecutter.
- Skill points (K) go in turn to the tree of your fruit and to "Weapon and Body". Every 2 different bosses give your fruit one more, up to 5. You can spend 20 on a fruit and 15 on Weapon and Body. A fruit's tree shows its passive and its moves, earned or not. Points make the earned moves better, and for each move you choose one of two special upgrades. Changing fruit costs nothing: each tree stays as you left it. An Orb of Oblivion gives all points back.
- Moves no longer hurt tamed animals or villagers. Your moves do not hit other players either. Healing moves reach your mission party, which you make with the teams button at the top left of your inventory. `friendlyFire` in `config/oathfall_fruits.json` turns hits between players back on.
- Fruit bosses have their own tab in the quest book, one row per act. The compass links find their arenas, which are farther out for later acts and only in land nobody has visited.

## Keys
| Key | What it does |
|---|---|
| 1 to 7 | Your moves, once earned. Until then, and with the fruit off, they pick what you hold. The mouse wheel always does. |
| Hold R | Charge energy |
| X | Fruit off and on |
| Z | Lock on to an enemy |
| Left Alt | Dodge (go down, on a dragon) |
| U | Fruit menu |
| V | Your fruit's passive, or pick up the villager you look at |
| C | Power of the dragon you ride, the dragon sword you hold or the relic you wear |
| G, H | Accessories (G) and helmet power (H). On a dragon, its other two powers |
| Y, I | Chestplate power, boots power. I also switches a dragon between bites and claws |
| N, comma, J | Race power, second race power, race talents |
| B, M, P, K | Backpack, map, waypoints, skill tree |
| O | Sandstorm in a Bottle |
| L | Zoom |
| [ and ] | Pick up a cat, put it down |
| F9 | Size and place of the move and race columns |
| F7, F8 | Camera over the other shoulder, shader menu |
| - , =, ; and \ | Invisibility cloak, sculk transmitter, move items between backpack and chest, call your Arborix |

A game folder from an earlier version gets these keys once, at the first start. Keys you changed yourself stay as you set them.
