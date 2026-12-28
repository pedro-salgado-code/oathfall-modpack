# Soundtrack (Pedro asked for it 2026-12-25)
Medieval, celtic and fantasy songs that change with place, time of day and danger. Client only.

| Mod | What it does |
|---|---|
| [Reactive Music](https://www.curseforge.com/minecraft/mc-mods/reactive-music) 1.3.5 (`mods.json`, 281 MB) | Picks and plays the songs. The CurseForge file is the same as the tested one. |
| oathfall-music 1.0.0 (ours, `mods/`, 101 MB, source in `mod/`) | Our song list and 21 more songs. Also plays Aquamirae's and Deeper and Darker's own music, which Reactive Music would switch off. |

## What the player hears
- Day, night, sunrise and sunset, rain, snow, mountains, sea, caves, villages (tavern music), near your bed, the Aether, the Nether, the End.
- Boss bar: battle music, unless the boss has its own. Then the soundtrack fades out within about 8 seconds and comes back later.
- Silence in ancient cities, so the Warden is heard. Quiet during blood, blue and harvest moons and near a playing music disc or bard.
- About 45 seconds of nature sounds between songs. A new place takes over after about 12 seconds.
- The normal Minecraft music no longer plays.

## Merge
1. Add the jar from `mods.json` and `mods/oathfall-music-1.0.0.jar` (overrides/mods). Neither goes on the server.
2. Copy `config/ReactiveMusic.json5` (add `music` to the config list in `mkcfg.sh`).
3. Add this line to `config/defaultoptions/options.txt`, like the `tutorialStep` line in `mkcfg.sh`: `soundCategory_music:0.5`. Without it the music is far too loud. It only reaches new game folders.
4. In `parts/verify/accepted.json`, `client_only`, add `reactivemusic` and `oathfall-music`. Add both to `HEAVY` in `parts/verify/client.py` to save memory for the second player.
Nothing here adds blocks or items, so existing worlds are fine. The player profile grows by about 101 MB.

## Changing things
- Songs and places: `mod/ReactiveMusic.yaml`, then `build.sh`. The songs are not stored twice: take `oathfall_music/music/` out of the jar and put it in `mod/music/` first.
- A new mod with its own boss music: add part of its sound name to `soundsMuteMusicIgnoreDistance` in `config/ReactiveMusic.json5`. Names with `music.` or `_theme` are already covered.
- `hasForcedInitialVolume` must stay true, or the mod sets the player's main volume to 50% once.
- Reactive Music updates: our mod only accepts 1.3.5, so another version stops the game at start with a clear message.
- Bosses'Rise plays its music through the part Reactive Music switches off. It works because its change runs first. Check a Yeti again after adding or updating music mods.

## Tested
On the exact 0.8.0 files with a real server and one real client, recording the soundtrack and the game sounds separately.
- 22 bosses started their own music and the soundtrack faded to nothing each time: Frostmaw, Umvuthi, Wroughtnaut, Ignis, Netherite Monstrosity, Ender Guardian, Maledictus, Leviathan, Scylla, Yeti, Sandworm, Infernal Dragon, Kraken, Obliterator, Cloud Golem, Possessed Paladin, Rakoth, Rhyza, Leivekilth, Nameless Guardian, Realm Warden, Twisted Warden. The Wither, which has none, got our battle music.
- The same for the Ender Dragon's and Azazel's music and a music disc, played by command, and for a blood moon. The soundtrack comes back when they stop.
- Right song list by day, by night, in a village, a cave, snow land, at sea, in the Nether, the End and the Aether, and in the menu. Silence in the deep dark. The Otherside and the ice maze play their mods' own music.
- With music at 50% the soundtrack is about as loud as AmbientSounds. The 21 added songs were brought to the level of the others.
- The server runs without both mods and lets the client in. No crash and no error naming either mod. Cost: 0.09 ms per game tick (50 is the limit), and about 4 s longer start.

## Not tested
- How the songs feel to a person: nobody has listened. Volumes were measured, and songs were chosen by name, artist and use in other packs.
- Real fights with bosses that did not start their own music in the test (Immortal, Harbinger, Helvar, Ancient Remnant, Azazel, Ignathos, Hypocritical Saint, Sun Spirit) or were not summoned (other Aether bosses, Sculptor, Captain Cornelia, Skrythe with a song playing, Ender Dragon). Their music names are on the quiet list.
- Rain songs, Mac, Apex, two players, shaders, updating an older game folder, and `quick.py` (needs the built zip).

`preview.mp3`: 12 seconds each of day, village, night, snow, Nether and boss songs.
