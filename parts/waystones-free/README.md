# Waystones without XP cost

Pedro asked for this on 2026-12-26. With the settings Waystones 14.1.21 writes by itself, travel already costs 0 levels: every cost is multiplied by 0. Pedro's own game folder has those settings too. The settings on the Apex server were not seen.

`config/waystones-common.toml` is that same file with `maximumBaseXpCost` and `dimensionalWarpXpCost` also at 0. Cooldowns are unchanged. **Merge:** copy to `config/` of the profile and the server.

**Tested** on 0.9.2 with a real player using the menu (`waystone_check.py <version> [settings file]`, 3 minutes): 5,000 blocks away and to the Nether, 30 levels before and after. The menu showed no cost when tried with the mod's own settings.
