# Fruit classes: full version for testing (not for the live world yet)

Your fruit (SPMovesets) is your class. Built on 0.9.3.

## Files
- `source/oathfall-fruits/`: our add-on. `build.sh <libraries> <spell_engine jar in the pack's mods folder> <spmovesets jar> <out.jar>` finds the other jars beside the first
- A player starts with 5 altar keys (`oathfall_fruits.js`, once) and gets the first fruit at the altar. The start village always has a shrine (`safe_start.js`, our copy of the pack's script), or a bare altar beside the start if none is found in time; its place is in `start_altar`, and a line above the hotbar points there until a fruit is eaten.
- Flying players are not pulled back after a server hang: `wings_keep_speed.js` sets `disableElytraMovementCheck` to true, once per world, so an operator can turn it off again. It also reaches worlds that exist.
- Altars (mod shrines): every village the land allows, also ChoiceTheorem's (`Altar.withShrine`, `VillageShrineMixin`, `EveryVillageMixin`). A key always gives a fruit, all equally likely, never your own or one you carry (`Altar.draw`). Eating one plays the mod's own awakening, 8 seconds in which the player stands still, a different scene for each fruit. At its end the fruit is yours (`SwapOnEatingMixin`, `GiveFruitMixin`), also after a K.O. or a logout in the middle. That uses the fruit up and keeps the earned moves. The other fruits you carry stay, to change again later. The altar cannot be broken except with a diamond pickaxe (`AltarStaysMixin`).
- Fruit of Rebirth: 30 coins in the shop, and the player chooses the exact fruit (`rebirth()` in `make_files.py`). It is a choice reward, not an item of ours, so the server alone can add it.
  The cabinet has no free niche. A second copy of the Act 1 niche with the same price hangs on the curtain, cut out of `market_3.png` (`u0` to `v1` in the chapter's images).
  So its price must be one that an Act 1 plate shows. FTB Quests forgets which part of a picture it was when it sends it to players, and `PartOfPictureMixin` on the server fixes that.
- Keys: 5 for 12 coins in the shop (`make_files.py`, `market_3.png`), shrine chests, 1.5% of other chests (`altarKeyChance`).
- `kubejs/server_scripts/oathfall_fruits.js`: remembers the beaten bosses and gives moves and runes; `/fruit choose` is for operators.
  What the bosses are worth is in `Growth.java`.
- The mod's rule book is ours (`FruitBook`, given once on the first join): it keeps the mod's pages that are true here and replaces the rest. Texts of the mod are changed in
  `config/openloader/resources/fruit_classes/`, because the mod's own file wins over one inside our jar.
- Energy level: only meditation raises it, and it stays on a fruit change. Bowls 1 to 4 come from "Choose your fruit", the Sunbird, Frostmaw and Ashlord, or from crafting.
  A failed trial does not wear the bowl (`MeditationMixin`).
- No orbs: the mod's "use moves, then an orb" rule is off (`BossProgressMixin`), so moves come only from different bosses. Fruit weapons are repaired with diamonds.
- One dodge: Combat Roll cannot be removed (oathfall-enchants needs it), so it is switched off and its key R is free. Its gear and enchantments give the fruit's dodge
  extra charges and faster recharge (`Dodges`). Longfooted is off, because the dodge always goes the same distance.
- The mod starts every single player world in its Survival mode (keys, its old book, orbs, a peddler). `ServerModeMixin` keeps it in Server mode.
- Race powers: `RaceColumn` draws them like the fruit's moves, with the brushes of the mod's own move column (`FruitColumn`). It replaces the race mod's
  icon and messages, which were drawn behind the move column (`RaceHudMixin`), and F9 opens the settings that move and resize both (`RaceHudSettingsMixin`).
  `accesstransformer.cfg` opens the race mod's talent pictures; without it the game crashes for a race with a final talent. The race mod's version is fixed in `mods.toml`,
  so check the column again when that mod is updated.
- `gen.py`: fruit boss list, their quest source, their empty loot tables in our jar (class gear is only added to tables in a jar) and their numbers
  (`config/spmovesets_balance.json`). They drop their act's gear, coins and enchanted books (`gear_files.py`), and their arenas follow `parts/act-distances`.
- `make_files.py <server folder of the release> <parts folder with the zips> <our jar> <out folder> [more jars]`: makes the overlay on a release
  (quest changes, datapack, jar). The server folder needs `spmovesets-2.1.jar` in `mods/`. The parts folder is `/mnt/project-files/modpack/parts`.
  Its output zipped is `fruit-full.zip`
- `waiting.py`: the finished 0.9.x parts that go in the overlay, one function or line each. Left out because they only served mages:
  endgame-staffs, typhoon-fix, spell-looks, and the staff and robe recipes of druid-camp.
- `gear_files.py` and `gear/texts.json`: texts of relics, two relic powers made for fruits, armor set bonuses, and loot tier lists without mage gear
- Settings: `config/oathfall_fruits.json` (written on first start)
- SPMovesets 2.1 is not ours and not stored: CurseForge project 1761617, file 9975065
- Tars Endgame Armor 1.2.2 is not ours and not stored: CurseForge file 9371902. Our jar needs it on both sides, so pass it to `make_files.py` as one of the more jars. Its sets are the fruits' armor, see `gear/README.md`

## What it does
- 13 fruits. 2 moves at the start, 1 more for every 2 different act or fruit bosses: at most 4 in Act 1, all but the last in
  Act 2, and the last needs an Act 3 boss. A complete fruit gives its weapon (+6 damage).
- Awakenings: every different fruit boss from Act 3 on awakens one move, in order, twice around. An awakened move comes back sooner
  (`awakenedWait`) and each awakening makes all moves hit a bit harder (`awakenedPower`). Gold gems in the move column count them.
- The first win over each fruit boss gives a rune the player never had, first those that suit the fruit. There are 28.
- One party: friends are the FTB Teams party that shares missions (`MissionParty`). The mod's own party cannot be made.
- All class spells of Spell Engine are off (`Spells.java` says which powers stay: relics, legendary weapons, armor sets, enchantments), the class skill tree and spell scroll loot are removed, rune rewards are now experience bottles, fruit gems, altar keys or supplies.
- 22 fruit bosses (four behind portals that open without keys), one tab in the quest book, by act. Health and hardest hit follow `balance/acts.json`. Their arenas are built
  while the world stays in SPMovesets' Server mode (mixins), closer together and in more biomes than the mod's own.
- The skill screen (K) has two trees. The first is the player's fruit's own: a seed, two groups of three or four moves, for each move two
  upgrades and a choice between two talents, and below each group a last upgrade, of which only one can be had.
  - `fruit_trees.py` says all of it: the places, the texts, and what every upgrade does. `build.sh` puts that into the jar.
  - Every upgrade has a picture of its own, no Minecraft items. `tree_art.py` says what it shows and `tree_pen.py` draws the shapes, each in the colors of its fruit.
    `build.sh` runs `tree_icons.py`, which needs Pillow and stops if an upgrade has no picture.
  - `FruitTree.java` carries out the effects (harder hits, shorter waits, charges, energy, healing, and so on). `MoveHit` tells which move a
    hit comes from. The end of a move is told apart by the name of the mod's method that hits (`within`).
  - `Tuning.java` is for the numbers inside a move, such as how far it reaches. `number(...)` in `fruit_trees.py` names the class, the
    method, the number and the variable that holds the player. The game does not start if one is missing, so a new version of
    SPMovesets shows at once what has moved.
- It is the only tree of a fruit. The mod's own ability screen only showed which moves are unlocked, so U > Abilities opens ours too
  (`OneTreeMixin`). `FruitTree.showMoves` unlocks the passive and the earned moves in it, without points. `TreeScreen` adds the bosses
  until the next move and the button to the element reactions, which were on that screen. The names and texts of the passives are in
  `move_keys.json`, and those of the moves come from `move_texts.py`.
- The second is "Weapon and Body" (`mastery.py`), in place of the weapon skill tree, which was nearly all spells. Its talents are attributes that
  `Mastery.java` reads.
- `FruitTree.share` shares the points out: the first goes to the fruit, the next to Weapon and Body, and so on. On top of that, every two different bosses
  give the fruits one more, up to 5 (`Growth.points`). A fruit takes 20 points and Weapon and Body 15, and no tree can be filled. Every fruit's tree
  gets the same points and keeps what was bought, so a change of fruit costs nothing. An Orb of Oblivion resets all trees.
  `python3 mastery.py` and `python3 fruit_trees.py` print the trees. After a change of their shape, raise `MASTERY_SHAPE` in
  `oathfall_fruits.js`, so everyone gets their points back. The druids' own tree is gone.
- Moves spare tamed animals and villagers, including the burning and frost they leave.
- Shoulder Surfing camera (coupled to the player, dynamic crosshair).
- Moves do not hit other players (`friendlyFire`), with or without a party. Fruit bosses have no extra health of their own per
  player: the pack's Dungeon Difficulty already adds 35% each, like for every boss.
- Every move is explained in `move_texts.py` (what it does, how to use it, what it is good for). It writes the line above the hotbar, the fruit
  menu and Handbook texts (`python3 move_texts.py <spmovesets jar>`), and a new move is announced in chat with its line. Written from the
  mod's code, so check it when SPMovesets is updated. Change the table, never the two `en_us.json` files.
- Energy does not leak while a last move starts (`UltimateEnergyMixin`). Before, last moves that cost 90 always failed at energy level 1.
- Keys: `balance/keybindings.py` holds them all, with when each one works (`KeyWhen.java`), so one press does one thing. `FruitKeys.java`
  applies that and moves the old keys of an existing game folder once; raise `LAYOUT` there when a key moves again. A number key is a
  hotbar key until its move is earned, and while the fruit is off. The fruit is always on after joining (the mod left the server and
  the game disagreeing about that, and then no number key worked).
- Fruit damage x (1 + 0.12 per point of gear power above 6, plus 0.1 for any weapon in the main hand, at most 4).
  Gear power is the best of weapon damage x 1.4, best school spell power x 1.4, and bow or crossbow damage.
  A weapon is anything that hits or shoots except pickaxes, shovels and hoes. Each says its share on its tooltip.
- Accessories are a choice (`FruitGear.java`). Attack, ranged, draw speed and other general ones are unchanged. The ones for a school of
  magic give fruit power instead: topaz Pyro, Sonna, Nita, Ope; citrine Lectro, Goddy; tanzanite Nowy, Darky; aquamarine Nebu, Fryda;
  peridot Vita, Atsu, Zyra. Gem 10%, netherite 20%, legendary 25%.
- Fruit power (`FruitPower.java`): attributes `oathfall_fruits:fruit_power` and `oathfall_fruits:<fruit>_power`, base 1. Both multiply fruit damage.
- A relic with a use is used with C. Powers that start on a spell hit start on a fruit hit, and the ones that start on a roll start on the fruit's dodge.
- Energy leaks half as fast at levels 1 to 3 (`EnergyLeakMixin`). Cult of Azazel's Preachers and Believers give no Bad Omen when killed (`NoOmenMixin`).
- Any weapon works with Zyra's punches and passive (SPMovesets alone stops them with a sword, axe, bow or trident).
- Spell lines are hidden from tooltips, and runes, rune pouches, spell books and the spell binding table cannot be crafted. Spell scrolls are in no
  chest (`loot_scrolls_v2.json`: its lists and its fallback for all other chests are empty), and the accessories screen has no spell book slot.
  The table still stands in villages as decoration: it does not open and drops nothing (`oathfall_no_spell_items.js`). Owned scrolls and books stay.
- Mage gear is gone (`gen_removed.py` writes the list): staffs, wands, lutes, lyres, mage, healer and druid robes, bard
  outfits, and runes. So are 54 weak copies of better weapons, two villager outfits and four crystals that made nothing.
  Not craftable, not in loot, trades, shop rewards or the item list. Owned pieces stay.
- Every armor and weapon has a place (`places/`): an act, a main weapon and fruits, with bonuses to match and no magic stats that do
  nothing. Edit `places/armor.txt` or `places/weapons.txt`, run `python3 places/gen.py`, rebuild the jar (`GearPlaces.java` reads the table).
  A full armor set gives 5, 8, 10, 16, 20 or 25% fruit power (Act 1 to 6), a weapon 5 to 15%, a fruit's own weapon 25%.
  `ClassGearMixin` does the same for RPG Series gear, which never fires Forge's attribute event.
  Looted gear carries its numbers with it (Dungeon Difficulty writes them), so pieces found before a change keep the old ones.
- `place_files.py`: where those pieces come from. The 13 armor sets of the Races mod drop in the act they belong to and can be recut into
  another piece of the same set at a stonecutter. The Dragonlord, Blood Tempest and Angel recipes need late boss parts.
- The Races mod's armor shows its own models (`OwnArmorLookMixin`: Reforged Armors drew it as plain iron).

Later the same day: a portal opened and led to the Nebula Leviathan (1000 health); every move of all 13 fruits cast with no
errors or crashes; the crosshair lands where the move goes. No full boss fight.
Two players on one server: both joined and chose fruits, a shared Glacial Stag kill counted for both (each got an artifact and
quest progress), both went through one portal to the same Nebula Leviathan.

## Next
1. Pedro plays it; tune damage, boss strength, unlock pace.
2. Drop some of the old act bosses (none removed yet).
3. More acts.

## Tested
One test server and one client, shaders not checked. Server starts with 14/14 scripts and no mixin failures. Choosing a fruit,
the hint line, the moved keys, the arenas being found by `/locate` (about 950 to 3600 blocks in the test world), the Glacial
Stag appearing in its arena with 350 health, its death counting toward the next move, the weapon on the last move, and the
new quest tab showing. The boss takes at most about 50 damage from one hit (the mod's own cap). Damage numbers measured in
the first test still apply.

## Not tested
Fights against most fruit bosses, shaders, Apex, updating a world with progress, Mac.

## Weapons measured in game (factor on fruit damage, no armor unless said)
Measured before `places/` changed weapon damage, so many are different now. The weapon's tooltip shows today's number.

| In hand | Factor | In hand | Factor |
|---|---|---|---|
| nothing | 1.00 | iron pickaxe | 1.00 |
| iron sai | 1.10 | iron chakram | 1.22 |
| iron sword, frost wand | 1.39 | crossbow | 1.46 |
| netherite lyre, netherite knuckle | 1.47 | netherite sword, netherite frost staff, holy staff | 1.72 |
| netherite longbow | 1.82 | trident, arsenal unique staff | 1.89 |
| netherite claymore, netherite axe | 2.06 | netherite heavy crossbow | 2.18 |
| Ceraunus | 3.07 | fruit weapon (Shock Bracelets) | 2.23 |
| frost robes + frost wand | 2.30 | frost robes + frost staff | 2.93 |
| frost robes + netherite sword | 1.72 | vanilla bow | 1.10 |

The test character had a race picked, which can add a little. Not measured: melee class armor, skill points.
