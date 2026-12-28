# Typhoon and Stonebloom fix (built 2026-12-27, not in a version yet)

**Cause:** Spell Power 1.6.1 adds up enchantment bonuses from a fixed list of its own four. More RPG Library's Typhoon (water, air) and Stonebloom (earth, nature) are not on it.

**Fix:** own mod `oathfall-typhoon` 1.0.0 (one mixin). Both now work like Sunfire or Energize: +0.03 spell power per level, levels add up across armor pieces.

**Merge:** `mods/oathfall-typhoon-1.0.0.jar` on the server only (players may have it or not). For a single-player or full build, `overrides/mods` as usual. Pedro's upload: `oathfall-typhoon-fix-server.zip`.

**Tested** on the 0.9.3 server (with the endgame staffs), a zombie in Ocean Robes and Netherite Aqua Staff, read with SpellPower.getSpellPower:
- Before: Typhoon and Stonebloom change nothing.
- After: water 16.40 -> 16.55 (one piece, V) -> 17.00 (four, V). Air and earth +0.15 / +0.60. Healing, haste, crit unchanged.
- Not tested: a player joining with the fix only on the server, parts/verify.
