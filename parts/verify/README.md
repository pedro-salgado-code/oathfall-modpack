# Checks for every version of the pack

Every version must pass all of these before Pedro gets it. The scripts read the exact zips in `../../full-test-1.20.1/`.

| When | Command | Time | Memory |
|---|---|---|---|
| After every change, and before sending | `python3 -B quick.py <new> <previous>` | 10 to 30 s | small |
| Before sending | `python3 -B server_checks.py <new>` | about 15 min | 6 GB |
| Before sending | `python3 -B player_checks.py <new> <version Pedro plays now>` | about 15 min | 11 GB |
| When the shader check says `????` | `python3 -B player_checks.py <new> shaders` on another machine | about 5 min | 8 GB |
| After editing `quick.py` | `python3 -B test_quick.py` | 5 s | small |

Versions are written like `0.6.1`. For zips that are not in the shared folder yet: `quick.py --files <profile.zip> <server.zip>,<server part 2> <previous>`.
Copy this folder to local disk first (`cp -r ... /tmp/verify`). Run the two long checks in the background, one after the other. Two runs of `server_checks.py` with different ports fit together in 15 GB.

## Set up a new machine
`apt-get install -y openjdk-17-jdk-headless openjdk-17-jre xvfb xdotool imagemagick ffmpeg python3-numpy`. The first long check installs Minecraft and Forge into `/tmp/verify-cache` in half a minute. The server accepts the Minecraft EULA, which Pedro agreed to for our private test servers of this pack.

## What is checked
- **quick**: the CurseForge list is filled and every file is still offered. The server has the same file as players. No mod, shader pack, setting or quest id disappeared. Every mod has the mods it needs. Settings are readable, data packs load, old bugs stay fixed.
- **server**: a new world starts, waits without freezing, and starts again. Boss health and damage match `balance/acts.json`. 399 loot lists give nothing above their act, on the very first start. Armor bonuses and weapon limits work. Every mission place exists and is still there after a restart. A visit to a buried place counts on its floors and not on the ground above it.
- **keys**: `balance/keybindings.py` is the one table of keys. In the fruit version the game writes `Shared key` lines to its log for keys that can still answer together.
- **players**: a real player's items, chests and finished missions survive the update. Then two real players join: armored zombies, party missions, a real revive with the mouse (with an empty hand and with the quest book in it), the limit on boss hits, wings that stay after a death while everything else goes into the corpse, a totem worn in the Charm slot, the flying guards of the Ender Dragon, a health bar that stays steady while walking, a forced blood moon with a horde for each player that ends in the morning, shader packs, key conflicts, crashes.

It cannot tell whether a fight is fun, too hard or looks good. Sounds, a Mac, the CurseForge app itself and Bliss in the world are not tested either. The shader test draws the world with Complementary.

## When a check fails
1. Read the line and look at the pack. Do not send the version.
2. Fix the pack, or if the change was wanted, write it down with the reason in `accepted.json`:
   `removed` > version > the text the check printed, up to the bracket; `client_only`; `shared_keys`.
3. Run that check again.

## When Pedro finds a bug
Add a check that fails on the version Pedro had, see it fail there, then see it pass on the fixed version. File problems go in `old_bugs` in `quick.py` with a case in `test_quick.py`. Problems in the world go in `server_checks.py`, problems with players in `player_checks.py`. Questions to the running game are answered by `probes/verify.js`, which is copied only into test servers.

## Traps
- A remote command may have only 1,460 letters, so questions go through a file.
- Places are forgotten only in this order: found in one session, their land built in the next, looked up in the one after. Earlier versions of the restart check did it in fewer sessions and passed 0.6.0, which has the bug. When you change this check, run it on 0.6.0 and see it fail.
- A new player starts on the race screen, and it takes all key presses. The test clicks "Choose race" until the screen is gone. Buttons are clicked by position on an 854x480 screen, so a changed screen can break a test and not the pack. Look at the pictures.
- The pack's key settings only reach a new game folder. A folder that already ran an older version keeps its old keys, so key clashes fixed in a new version stay there. The test uses a new folder, like the CurseForge app does for every import.
- A test that passes on some runs and fails on others may have found a real bug. The revive did that because the first item in the hand was random, and the quest book stops the rescue.
- A player can time out while joining, seen once in about 15 joins on 0.7.0 and once in 8 on 0.9.0, without a cause found (the server never answered the login). The check then stops with a picture, `not-joined.png`. Run it again, and look for the cause if it repeats.
- One wave for two friends can be 3 to 5 monsters. The blood moon check counts them over two waves, by the names the horde lists.
- A blood moon must be set before dusk, and dusk must pass at normal speed. `time set` cancels it, `time add` does not. A horde waits until a player has played for an hour, so the test adds that time.
- `????` means this machine could not run a check. It is not a pass. Shaders are drawn by the processor here, and on some machines that code is invalid (exit code -4, `llvmpipe trap invalid opcode` in dmesg).
- Party commands only work when the player types them. The server cannot run them for a player.
- With too little memory, players time out and it looks like a pack bug. The long checks refuse to start then.
- Treasure map chests search the world on every roll, so each list gets at most 1.5 s.
- The checks read `acts.json` and `parts/loot/table-acts.json` as they are now. When those change after a version was built, an older version shows differences.
- In probes, `e.type` is the id of a creature; `e.getType()` does not give one. Corpses and items far from every player are not loaded: `forceload` their land before counting them. A killed corpse drops what it holds.
