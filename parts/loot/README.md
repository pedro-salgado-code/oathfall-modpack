# Loot by act
Every chest and boss list now belongs to one act (`table-acts.json`, 403 lists). It covers all six acts, so it can go into the Act 1 version as it is. No early place gives late gear.

| Act | Class weapons and armor | Special |
|---|---|---|
| 1 | iron level; Frostmaw also gives diamond level | first spell scrolls |
| 2 | diamond level | mod weapons kept below netherite |
| 3 | diamond level; the Underworld Knight also gives netherite level | Aether weapons from the gold dungeon, equal to netherite |
| 4 | netherite level | Simply Swords uniques start, 1.5 to 8% |
| 5 | netherite level | first Armory upgrades, about 2 to 3 Arsenal legendaries over all bosses |
| 6 | Armory upgrades | about 1 legendary per boss, about 9 over the whole act |

Two unwanted legendaries plus a netherite class weapon craft a legendary of that weapon's type. A stonecutter swaps legendaries of the same type and swaps Armory crystals. A swap gives a fresh item, so enchantments and dungeon bonuses are lost.

## How to merge
1. Copy `mods/rpgpack-loot-1.0.0.jar` into the client and server mods. RPG Series ignores loot tables from data packs, so our new tables ship in this small mod. It has no code.
2. Copy `config/`. The datapack is `config/openloader/data/loot`.
3. Run `python3 aether_weapons.py <config dir>` after `balance.py`. It gives Aether weapons their netherite version's numbers. Without it they hit as hard as legendaries.
   Also run `python3 tune_incendium.py <Incendium zip or folder>` once on the shipped pack. It lowers two swords that hit harder than endgame weapons: Greatsword of Sacrifice 13-20 to 10-13, Warping Witherblade 13 to 8.
4. `config/rpg_series/tag_cache.json` must ship. Without it the first start of a server gives almost no class loot until the second start.
5. If another part overrides a chest or boss loot table in a data pack, that table loses its class loot. Tell the loot thread.

## Rebuild
`python3 -I gen_loot.py ../../balance/acts.json source/rpg_series/tag_cache.json source/items.json <folder with each mod's data/ extracted> <out>`
`acts.json` decides the act of each boss and Dungeons Arise place. Refresh `tag_cache.json` from a test server when an RPG Series mod is added.

## Tested on 0.5.0 plus the missing-mods part (server only)
- First start with a new world: loot works. Each list was rolled 400 times: no netherite-level, Aether, Armory, Arsenal or Simply Swords unique before its act.
- 61 bosses killed (0.5.0 only, without the Twisted Warden, whose list was rolled instead). All drop their act's gear, except Azazel's first form, which the second form (Azazel, human) covers.
- The Ender Dragon gives its loot straight to every player within 256 blocks (tested with two simulated players).
- Later places that reuse vanilla chests give their act's gear by location (8 places tested). Dungeon Difficulty bonuses apply to all added gear.
- Not tested: a real player in a real world. The new armor from `missing-mods/` is crafted, so this part does not drop it. Foundry, Scorched Mines and frozen chests in Act 2 lost their netherite and enchanted golden apples.

## Places added in 0.6.0
Incendium (Acts 3 and 4), Ancient City Overhaul (Act 4) and Better Ocean Monuments (Act 3) now give their act's gear. Nullscape's dragon skeleton has no chest. Incendium and Ancient City Overhaul replace the loot tables of the Wither and the ancient city chests, which had removed their class loot. `DATAPACK_TABLES` in `gen_loot.py` puts it back. Each list was rolled 400 times on a server with 0.5.0, the missing-mods part and these four packs.

## Monster mix (Threateningly Mobs, Illager Invasion, ZEN's Better Bastions)
- Chests: huts and drake nests Act 1; desert dungeon, outpost, illager fort and illusioner tower Act 2; bastion royal vault Act 3; flame, forest and ice palaces and the illager labyrinth Act 4; distortion places Act 5.
- The 7 new bosses that drop loot give their act's gear on top of the mod's own drops. The Hypocritical Saint drops nothing, because it turns into the Corrupted Heroic Soul, which gives the Act 6 loot, 3 netherite ingots and the Inanition Heart (the mod gave neither boss any loot).
- Big creatures that are not act bosses (Earthloong, Regalhart, Hydra, Lich, Solscarab Maximus) give a small chance of Act 2 gear because they roam. The Invoker gives Act 4 treasure.
- Weapons lowered, in damage per second: Ebonlord Blade 32 to 19, Beetle Great Sword 16 to 11.5, Earthpunch 16.5 to 11, Platinum Infused Hatchet 14.7 to 11. Also Harbringer from Gears of Valor, 18 to 11, because it is crafted from iron, gold and one Noble Gem.
- Armor lowered, armor/toughness for the set: Ebonlord 45/16 to 32/16 (Ignitium's armor), Desert 22/10 to 20/8 (netherite armor's armor/toughness is 20/12). These sit in `weapons.json` beside the weapons.
- Tested on a server with 0.5.0, the missing-mods part, the 0.6.0 world packs and the monster mix: every list rolled 400 times with nothing above its act, 15 creatures killed, new numbers read back from the running server. The Moon Staff ball has a base damage of 6 in the mod code. Not tested in play: that damage, the Wood Horn Staff, and the labyrinth's location rule for its woodland mansion chests.

## Matched to the Act 5 and 6 quests
- The True Azazel (`netherman:azazel_human`) now gives the biggest loot and the act reward. Ignis is a normal Act 6 boss with an upgrade crystal as quest reward.
- Four bosses only live in places of a later act than `acts.json` says, checked in the mod files: the Prowler (Act 5), Kobolediator, Clawdian and Bell Guardian (Act 6). `LATER` in `gen_loot.py` gives them that act's loot, less than a full boss because several stand in one place. Quest reward: one netherite ingot each. `acts.json` lists all four in Act 5, which only sets their strength.
- Every list rolled 400 times again and these six bosses killed on a server: nothing above its act.

## Early chests that borrowed later loot
- Some Dungeons Arise chests contain another chest list, which brought its own act's gear. The three jungle tree house lists (Act 1) borrowed the woodland mansion and the jungle temple, and the Plague Asylum potion list (Act 2) borrowed the Nether fortress. All four now borrow the mineshaft list and still give their own act's gear. No other list in Acts 1 to 5 borrows from a later act.
- Foliaath and Grottol (Mowzie's Mobs) roam from Act 1 on and dropped diamond-level class gear. They now drop iron-level gear.
- The earlier roll test did not check for Act 2 gear in Act 1, so it missed these. It does now, and `gen_loot.py` stops if a list borrows from a later act.
- Left as it is: village chest lists give gem jewelry or a medium relic in about 1 of 100 chests or fewer. That comes from another mod's own village loot, not from this part.
