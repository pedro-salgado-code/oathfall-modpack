# Texture packs: DON'T MERGE. Pedro, 2026-12-25 10:47: "let's not use alacrity or any texture pack for now"
Pedro had picked Alacrity at 10:42 and took it back. If it ever returns:
- CurseForge project 520028, file 8890480 (Update #39, supports 1.20.1). It goes in `resourcepacks/`, but the verify client puts every listed zip in `shaderpacks/`.
- To switch it on for new players, add to defaultoptions/options.txt: `resourcePacks:["vanilla","mod_resources","file/Alacrity.zip"]` (never tried).
- `source/oathfall-menus`: small client mod for light menu titles. It compiles, never run.

## Trial on 0.8.0
Same village and inventory in the real client, with and without Bliss 2.1.2. Only pictures here, nothing to merge yet.

| Pack (Modrinth slug) | Style | Our mod textures it redraws | Notes |
|---|---|---|---|
| alacrity (32x), + alacrity-jei-support | detailed, dark menus, lattice windows | 0.3% | Recommended. Also on CurseForge. "Crafting" label nearly unreadable |
| jicklus (16x) | warm, rustic | 0% | Personal use only, no public redistribution; no CurseForge page found, so players would add it by hand |
| whimscape (16x) + exploration, sophisticated, rpg-series, toms-simple-storage add-ons | bright, cartoony | 3.6% | Redraws about half of the class gear; paladin armor looks very different |
| ashen (16x) + 8 add-ons | brown, muted | 3.4% | Closest to Excalibur |
| patrix-32x | realistic | 0% | Out: grass shows "enable connected texture" text without a connected-textures mod |

- Share = png files with the same path as in our 0.8.0 jars (13,420 mod textures). Add-ons were found by name on Modrinth, so some may be missing.
- Our HUD art stayed above all five packs. Quest map seen with Jicklus, shop with Jicklus and Alacrity: layout unchanged, only vanilla item icons change.
- Not checked: frame rate, main menu, Nether, End, dungeons, Complementary shader, CurseForge import.
- Test traps: don't run `locate` while the player is joining (server blocks, client times out). Swapping the content of one folder pack and pressing F3+T changes packs in about 10 s. Bliss does render in the container.
