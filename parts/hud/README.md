# Oathfall in-game HUD
A simple see-through background with a thin gold edge behind hearts, armor, food, experience and hotbar, plus dark and gold pictures for all of these, plain boss bars, minimap frame, spell bar and key hints. Armor is shown as knight helmets.
Status: 1.4.0 is the simple HUD Pedro asked for on 2026-12-25 10:41: no wings, no dragon. It replaces 1.2.0 (in 0.7.0 and 0.8.0) and the winged 1.3.0, which must not ship. `hud.jpg` is a real in-game picture.

## Merge (client profile only, nothing for the server)
1. Remove any older `oathfall-hud` jar and copy `mods/oathfall-hud-1.4.0.jar` to `overrides/mods/`. It is our own small mod; it only draws the artwork. Leave it out of the server files.
2. Copy `config/` over the client config:
   - `openloader/resources/hud/`: the pictures.
   - `elementary-races/hud.json`: race ability icon moved to the bottom right, because it covered the first spell once a class has four; the mod's Spanish messages translated to English.
   - `combatroll/hud_config.json`: dodge key hint moved a little right, clear of the edge (same as in 0.8.0).
   - `block_factorys_bosses-client.toml`: hides the roll counter of Bosses' Rise. That roll has no key in our pack, and the counter was hidden behind the dodge hint.

## Good to know
- Opacity: Esc > Mods > Oathfall HUD > Config has two sliders, background (50%) and gold edge (80%), with a live preview. Saved per player in `config/oathfall_hud-client.toml`, which the game writes itself; don't ship that file, or an update resets the player's choice. Hearts, armor, food, experience and items stay solid; the hotbar slots are fixed at about 60%.
- The artwork grows with extra rows (golden hearts, a mount's hearts) and shrinks to the hotbar in creative mode.
- Bosses with their own bar (Cataclysm, Mowzie's Mobs, Aquamirae and others) keep it. Party HUD, Neat, the cast bar and AppleSkin's gold outline on food are unchanged.
- `widgets.png` also holds the grey buttons of the pause and options screens. They are unchanged.

## Rebuild
    python3 source/panel.py mod/assets/oathfall_hud/textures     # back.png and front.png; needs numpy, scipy, Pillow
    bash mod/build.sh MINECRAFT_LIBRARIES $PWD/mods/oathfall-hud-1.4.0.jar
    python3 source/make_hud.py CLIENT_1.20.1.jar MODS_FOLDER config/openloader/resources/hud
    python3 source/race_panel.py DEFAULT_HUD_JSON config/elementary-races/hud.json
WIDTH, HEIGHT and PANEL_TOP in Hud.java must match panel.py. Run make_hud.py again when Xaero's Minimap, Spell Engine, Combat Roll or Elementary Races is updated.

## Tested on the 0.6.1 client and server
Version 1.4.0 (on 0.6.1, not yet inside a newer build): four spells, item names, two rows of golden hearts, creative mode, off-hand item, 854x480 and 1920x1080. Version 1.2.0: defaults in a forest and on snow, both sliders shown, background slider changed, saved and kept after a restart, golden hearts, four spells, 1920x1080. Version 1.1.0: armor, golden hearts, four and five spells, off-hand item, item names, windows of 854x480 and 1920x1080. Version 1.0.0 (same code, larger wings): riding a horse, creative mode, messages, 1280x720. Hotbar and selection, four spells, casting, poison and wither hearts, air bubbles, plain boss bar, party health, minimap. No crash.
Not tested: the translated race messages on screen, hardcore and frozen hearts, a second real player, shaders, together with parts/menu, Mac.
