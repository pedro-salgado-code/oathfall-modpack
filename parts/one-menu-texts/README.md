# One accessories menu, and missing enchantment texts (in 0.9.3)
`mods/oathfall-tidy-1.0.0.jar`, our own small mod, players only.
- Pedro (2026-12-26 15:45) wants one accessories menu. The mod turns off the Aether's own accessories screen, its button and its I key, also in existing profiles. G (Curios) has all slots, thanks to parts/aether-slots on the server.
- Adds the five enchantment descriptions the mods forgot (Breach, Density, Wind Burst, Dwarfism, Boing). To add more, edit source/oathfall-tidy/assets/<mod>/lang/en_us.json.
Tested with a real server and client that still had the old key and setting: I does nothing, worn gloves stay and show in G, all five texts show. Not tested: Windows, Mac.
Build: source/oathfall-tidy/build.sh, with the Aether jar next to the Forge libraries.
