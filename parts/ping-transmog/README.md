# Ping Wheel and Transmog (approved by Pedro 2026-12-24)
Two small mods, both on client and server. No libraries needed. Ids in `mods.json`; both CurseForge files are byte-identical to the Modrinth ones I tested.
- [Ping Wheel](https://www.curseforge.com/minecraft/mc-mods/ping-wheel) 1.13.1 (every 1.20.1 build is marked beta). Marks a place, chest or enemy for the other player. Hold Tab to see who pinged. The mark follows moving monsters, and an arrow shows marks outside the screen.
- [Transmog](https://www.curseforge.com/minecraft/mc-mods/transmog) 1.3.0. A crafted table gives armor or a weapon the look of another item. Costs amethyst shards (one shard = three changes); the item copied is not used up. Stats stay those of the real item.

## Merge
1. Add both jars (client and server).
2. Copy `config/pingwheel.json` (bigger marks: 150%) and `config/transmog.json` to the client, both into client and server is harmless.
3. Add to `balance/keybindings.py`: `"key.pingwheel.ping_location":"grave.accent",` The mod's own default is a side mouse button, which not every mouse has. This is the key left of 1; nothing else in 0.6.2 uses it.

`tooltipDetailLevel` is MINIMAL on purpose. With the default FULL, a changed item also lists the set bonus of the look, though it does not get that bonus.
Recipes are the mod's own: void fragment (3 obsidian, 1 ender pearl, 1 amethyst shard) and table (1 void fragment, 2 glass, 4 amethyst blocks). The JEI page shows them.
Both only add things, so an existing world is fine.

## Tested
On Oathfall 0.6.2 with a real server and two real clients in light mode (without Distant Horizons, Oculus, AmbientSounds, CreativeCore, Particle Rain).

- Server and both clients start, join and restart. No crash reports, no error lines naming either mod.
- Pings on a monster and a Lootr chest reach the other player, with distance. Tab shows who pinged. The key left of 1 works from Default Options and clashes with nothing in 0.6.2.
- Six animated or class armor looks on netherite match the real sets. An iron sword showed an Arsenal claymore look.
- Armor, damage and set bonuses follow the real item, not the look.
- The transmog table works by hand: it uses 1 amethyst shard and keeps the copied item.
- Changed looks survive a server restart.

## Not tested
Shaders, Distant Horizons, first-person view of changed gear, dropping it or dying with it, updating an older 0.6.2 world, Apex, Mac, and key clashes with parts added after 0.6.2.
