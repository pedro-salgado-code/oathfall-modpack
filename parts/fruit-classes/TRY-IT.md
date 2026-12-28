# Try the fruit classes (your live world is left alone)

Download SPMovesets 2.1: https://www.curseforge.com/minecraft/mc-mods/spmovesets/files/9975065

## You and your friend
1. In CurseForge, right-click the Oathfall profile and duplicate it. Use the copy for this test.
2. Open the copy's folder. Put the SPMovesets file in `mods`.
3. Extract `fruit-test-players.zip` into the copy's folder.

## Server (Apex)
1. Stop the server.
2. Put the SPMovesets file in `mods`.
3. Upload `fruit-test-server.zip` to the profile folder and use Extract Here.
4. In `kubejs/server_scripts`, move `chunky_when_empty.js` somewhere outside `kubejs`. This stops land creation from running on the test world.
5. In `server.properties`, write down the `level-name` line, then set it to `level-name=fruit-test`.
6. Start the server.

## In game
- Click a fruit in the chat, or type `/fruit`.
- Press X to switch the fruit on. Hold I to charge energy. Keys 1 to 7 are your moves.
- To try every move at once (operator only): `/fruit moves 7`. `/fruit moves 0` goes back.

## Go back to your world
1. Stop the server.
2. Delete `mods/oathfall-fruits-0.1.0.jar`, the SPMovesets file and `kubejs/server_scripts/oathfall_fruits.js`.
3. Put `chunky_when_empty.js` back.
4. Set `level-name` back to what you wrote down.
5. Start the server, and play with your normal profile.
