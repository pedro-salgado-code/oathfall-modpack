# Party members through walls and on the maps (Pedro, 2026-12-25 21:45)
Xaero's Minimap and World Map support FTB Teams parties, but only when they are on the server too. Players already have both. No setting is needed: the defaults show only your own party. Picture: `party-map.jpg`.

## Merge
1. Put the two jars from `mods/` on the server, the same files players have. `party-map-server.zip` holds just these two, for the live server.
2. Remove `xaerominimap` and `xaeroworldmap` from `client_only` in `verify/accepted.json`.
3. Keep `everyone_tracks_everyone = false` in `config/xaero/lib/common.cfg`. True would show every player, party or not.

## Trap: the map starts empty
With the mods on the server, the game uses a new map folder (`mw$<number>` instead of `mw$default`). Explored land and waypoints disappear from view, but the old files stay. To get them back, each player closes the game and changes `ignoreServerLevelId:false` to `true` in
`<profile>/xaero/world-map/Multiplayer_<server address>/server_config.txt`. It can be done later too. What was explored in between stays in the other folder.
New players and new worlds don't need this.

## Tested on 0.9.1 with two real clients
- Head and name through walls 14 and about 420 blocks away, head on the minimap edge, head on the full map 250 blocks away.
- The icon goes away when the friend is in another dimension.
- After the edit, the old explored map and a saved waypoint are back, and the party icons still work.
- One join out of about 15 timed out and worked on the next try, as seen before without these mods.
- Not tested: Apex, a Mac.
