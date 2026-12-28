# Quest notes for the next playthrough

**Do not apply to the current playthrough.** Recorded 2026-12-26.

## Pedro's opinion, in Pedro's words
> So the quest of the spawner should just be part of a side quest. Currently melee pillagers are giving me half life of damage since I'm with robes so for me it's not easy to fight them. Is there anything that we can replace this mission with?

## Pedro's follow-up (2026-12-26)
> No the windmill is a good one and pillager camp as well. We should just replace the spawner one for something more interesting / challenging

## Changes to make
1. **Keep** the pillager camp (`campsite`) and the windmill (`windmill`) on the main path. No change.
2. **The spawner mission becomes a side quest:** "Something under the grass" (`small_dungeon`).
3. **Replace it on the main path with something more interesting and challenging.**
   Suggested, not yet agreed: "The sorcerer next door" (`sorcerer_hut`), a duel with a spellcaster who summons purple fire.

## For whoever builds it
- Files: `modpack/parts/quests/source/01_act1.toml` and `layout.toml`. Run `build_quests.py`.
- Never change a mission's `id`.
- `campsite` and `mineshaft` need `small_dungeon`, so relink them.
- `sorcerer_hut` is optional and needs `witch_hut` (end of a side chain). Make it required, need `iron`, and have `campsite` need it.
- Check in game how hard the sorcerer is in iron-level gear and how far the hut is from spawn (dark forests only).
