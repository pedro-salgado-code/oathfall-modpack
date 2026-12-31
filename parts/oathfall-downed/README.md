# Monsters ignore a downed player (Pedro, 2026-12-31: a Rakoth kept attacking during a K.O.)
Cause: Hardcore Revival tells monsters that a downed player is no valid target, but only those that ask. The Rakoth and the other big
monsters of Monster Expansion pick their target from their own threat list and never ask. Hardcore Revival cancels the damage, but so late
that the push and the stun of the hit still happen.

`oathfall-downed-1.0.0.jar`, server only (players need nothing; also works in single player):
1. No monster can take a downed player as its target, and those already hunting let go within a quarter of a second.
2. A monster's hit on a downed player does nothing: no push, no stun. Death after 60 seconds, lava and the void still work.
3. The big monsters skip a downed player on their threat list and go for the next one, so a standing friend is hunted.
   The Warden does not turn on a downed player.

When nobody is left standing, a monster acts as if its target died: it wanders, and some bosses may go home or heal.

Merge: put the jar in the server's mods folder. It needs Hardcore Revival 20.1.19 and Monster Expansion 0.7.6, and stops the start if
`isThreatExcluded` or `findNthHighestThreat` change there.

## Tested on a real server with the fruit version (fruits 0.2.0), 2026-12-31
- Without the jar, Rakoth against a simulated downed player: hunted for 150 of 190 ticks, 5 hits, thrown 28 blocks. With it: none.
- Without the jar, 48 other monsters: 5 kept hunting or hitting the downed player (Leivekilth, Stalker, Ancient Remnant, Cloud Golem, armor_desert).
- With the jar, 380 monsters of the pack, one at a time: none landed a hit on the downed player. 364 of them had hunted or hit the player before.
  Five big monsters went for the standing friend instead.
- Real game client, downed by a real Rakoth and a real Frostmaw: both walked away. After `/revive` the Rakoth attacked again.
  Left alone, the player died after 60 seconds.
- Together with the fruits 0.3.0 update: starts, and the Rakoth test passes again.
- Not tested: Apex, a revive by a second real player with this jar (it does not touch that part), monsters that change health without a hit.

Build: `source/oathfall-downed/build.sh <Forge libraries> <out.jar> <hardcorerevival.jar>:<monsterexpansion.jar>`.

## Test tools (`test/`, never ship)
`source/` is a test mod with simulated players: `dn list` writes all monsters, `dn run` fights the ones in `downed-test/jobs.json`.
A `+` behind a monster adds a standing friend. `start.py`, `run.py` and `sweep.sh` drive it, `real.py` uses a real client. They use `/tmp/w` paths and
`parts/verify` in `/tmp/verify`. Use a flat world, or making the land takes longer than the test. A new player's race screen can come late.
