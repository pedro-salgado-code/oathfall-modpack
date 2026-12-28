# More cave entrances on the surface
Pedro, 2026-12-24 19:14: few cave entrances on the surface, digging down blind feels bad.

## Merge
Copy config/tectonic.json into the pack's config/ for client AND server. The pack shipped no such file, so it ran on Tectonic's defaults. No new mods.
Only change from those defaults: `caves.depth_cutoff_start` 0.1 -> -0.1.
It must be in place BEFORE any land is created in advance (Chunky, see parts/performance): it only affects new land.

## Why
Tectonic 3.0.17 removes noise caves from roughly the top 13 blocks and thins them down to about 26. Normal Minecraft does not.

## Measured
Same seed, same nine 256x256 areas. A cave mouth = walkable opening to a cave that goes 20+ blocks down (count_entrances.py). Per km2 of land:
| World | Mouths | Large ones |
|---|---|---|
| Normal Minecraft | 184 | 116 |
| Our terrain, default (start 0.1) | 48 | 27 |
| start 0.0 | 51 | 31 |
| start -0.04 | 58 | 31 |
| start -0.1 (chosen) | 124 | 76 |
The counts are small (14 mouths before, 36 after), so read this as about 2 to 3 times as many. Normal Minecraft has different terrain in those areas.

- These worlds had only Tectonic, Terralith and Lithostitched. The whole pack (0.6.1 server files + parts/peoples) gave 19 mouths in two of the areas, the same as the light world, and started normally.
- Existing world: created with the default, then upgraded. Explored land stayed the same. Across 8 borders the height step was 0.02 to 0.39 blocks, within the range elsewhere (mean 0.08 to 0.38). Underground, a cave can end at a flat wall on the border.
- Outside the openings, the surface is the same: 96 to 99% of columns have the same height.

## Not tested
0.7.0 itself, land creation time compared with the default, villages or other buildings sitting over a new opening.
