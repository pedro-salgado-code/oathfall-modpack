# Toned-down monsters in Dungeons Arise places (2026-12-27)
Pedro's ask: fort vindicators (90 health, two hits down a healer) were too much. Server only, works in existing worlds.
- Cause: Dungeons Arise gives placed monsters high base health (fort vindicator and pillager 60); Dungeon Difficulty adds +50% in Act 2.
- `kubejs/server_scripts/dungeon_monsters.js`: inside `dungeons_arise:` places, caps base health of vanilla monsters (32 for most), limits melee to 7.3 before act scaling, removes added knockback resistance. Elites are left alone.
- Server zip: `oathfall-dungeon-monsters-server.zip` (extract into the server folder, restart).
- For the next version: add `fort-monsters` to the kubejs list in `mkcfg.sh`.

## Tested on the 0.9.3 server files with a generated illager fort (no players)
Same world before and after, and after one more restart: vindicators 90 -> 48 health, hit 19.5 -> 10.95, knockback resistance 1 -> 0; pillagers 90 -> 48 (one backpack carrier 138: +60 from Sophisticated Backpacks).
Not tested: a real fight, spawners in other places, the checks in parts/verify.
