# Proof of concept: Iron's Spells + SPMovesets (2026-12-28, not merged, not on the server)
Tried on 0.9.3 in a test server and one client, no shaders.
- Mods added: irons_spellbooks 1.20.1-3.16.5 (CurseForge 855414 / file 10427296), irons_lib 2.5.0 (Modrinth), SPMovesets 2.1 (CurseForge 1761617 / file 9975065). Other needs are already in the pack. All three load on both sides.
- poc_movesets.js (server kubejs/server_scripts): the class weapon grants a moveset through advancements spmovesets:<fruit>, <fruit>_abN, energylvlN. No fruit items. aqua -> nowy, terra -> atsu, warrior weapons -> zyra.
- Granting only <fruit>_ab6 leaves one move (checked: other keys do nothing). Not checked for other fruits (some have 7).
- SPMovesets has its own Server mode (`/spmovesets modo server`, config/spmovesets_server.json): no arenas, shrines or recipes.
## Everything at once (warrior, everything-at-once.png)
Right click + 2,3,4 class spells; 1-6 fruit; N race; R roll; Iron book (R wheel, V cast).
## Clashes seen or read
- Seen: with fruit on, key 2 fired the fruit move AND the class spell. Seen: G (charge energy) opens accessories; fruit column covers the race icon.
- Read from options.txt: R roll/Iron wheel; V Iron cast/fruit passive; Alt Iron/spell engine/fruit dodge; X fruit toggle vs several.
## Not tested
Water and earth movesets in game, two players, boss balance, shaders, Iron's own loot/structures in the pack's progression.
