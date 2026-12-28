# Oathfall main menu
Waiting for Pedro's OK on the look (`main-menu.jpg` is a real in-game picture). Tested on the 0.6.1 client.

## Merge (client profile only, nothing for the server)
1. Add the three mods in `mods.json` (FancyMenu, Konkrete, Melody).
2. Copy `config/` over the client config. `defaultoptions/options.txt` sits next to the existing `keybindings.txt`.

## What the files do
- `fancymenu/`: background, logo, buttons, window title "Oathfall". The editor bar is hidden (`modpack_mode`).
- `obscuria/aquamirae-early.json`: turns off Aquamirae's own logo and background with its official switch.
- `aether-client.toml`: hides the Aether's "T" and "W" menu buttons. The game fills in its other settings.
- `defaultoptions/options.txt`: skips the narrator screen on a first start. Language and Accessibility are under Options.
- `fml.toml`: turns off Forge's update check, which put a green marker on the Mods button.

## Change it
Edit `source/make_menu.py` (layout, scene) or `source/logo.py` (logo) and run `python3 source/make_menu.py`. Never edit `config/` by hand. `source/scene-*.jpg` are our own pictures of the pack (Saint's Dragons, a When Dungeons Arise tower, Complementary shader).

## Tested
First start without `options.txt`; Singleplayer, Multiplayer, Options and Mods buttons; window sizes 854x480, 1011x764, 1280x720 and 1920x1080.
Not tested: Mac, ultrawide screens, the CurseForge import.
