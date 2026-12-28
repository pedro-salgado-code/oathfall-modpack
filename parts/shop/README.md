# Coin shop: The Oath Market

One extra tab in the quest book. Players pay with Oath Coins. Six shelves with 60 goods, one shelf per act. Comes after 0.6.2.
Cisco's Dragonfyre works the same way: its shop, "Cisco's Wares", is a quest tab with repeatable quests that take a "champion coin". Pedro named that pack as the example.

## How it plays
- **Earning.** Every mission pays coins: 2, 3, 4, 5, 6 or 8 by act, three times that for a boss and eight times for the boss that ends an act. One in 20 common chests, one in 5 treasure chests and every boss of the act list drop a few too.
- **Buying.** Click the coins and pay, then click the reward to take it. Everything can be bought again.
- **Opening.** A shelf opens with the boss that ends the act before it. A boss seal opens once that boss has been beaten.
- **Seals** let you fight a boss again. They are spawn eggs inside. Players get the boss under its own name, and a seal does nothing on a monster spawner.
- In a party one person pays and one person gets the item. Mission coins are for each player.

## Rebalanced 2026-12-26
Pedro had 250 coins after the first mission of Act 1, mostly from chests, and asked for fewer coins and prices that fit how good an item is.
- Cause: the old rate looked small per chest, but one big place holds 50 to 120 chests, Lootr gives every player their own copy of each chest, and Act 4 places can be looted in Act 1. Keep Kayra alone paid about 200 coins per player.
- Chests: chance 25% to 5% (common, supply) and 60% to 20% (treasure), and half the amount from treasure. Rolled over 409 lists on a server: coins per chest are 5 to 7 times lower. Keep Kayra now pays about 32. Village house chests never gave coins.
- Missions, bosses and elites pay the same as before.
- Prices: basics in Act 1 stay. Gear, netherite, relics, jewelry, named and legendary weapons about double. A big purchase now costs about what all missions of its act pay; the legendary weapon of your choice costs about three times that.
- Two netherite scrap cost half an ingot, so buying scrap is no way around the ingot price. Keep it that way.

## Players who only add jars
On the Mac, replacing a folder can delete files, so players get jars, not config files. `mods/oathfall-market-<version>.jar` (from `python3 pack_jar.py <version>`) holds the picture alone; the prices come from the server. A changed picture needs a new file name in `source/board.py` and `source/image.json` (now `market_2.png`), because the old one in the player's config folder would win. Tested on 0.9.3: with the old folder and this jar, the new picture shows. Full versions already have the picture in `config/` and don't need the jar.

## Merge
1. Copy `config/` and `kubejs/` into client and server (`overrides/` in the profile). No new mod.
2. Take `parts/quests` from the same moment. Its build already pays the coins and holds a copy of this tab (`coins-in-quests.patch.py` was applied 2026-12-24; running it again changes nothing).
3. The quest build empties `config/ftbquests/quests`, so the shop files go in after it.
4. Never remove or rename `kubejs:oath_coin` or change a good's `id` once a player has the version. Coins or paid orders would vanish.

## Change something
Everything is in `source/shop.toml`; its head explains the fields. Then:

    python3 build_shop.py && python source/board.py && python3 build_shop.py

`source/board.py` renders the cabinet and the price plates as a 3D scene in Blender, so it must run after every price change. It needs Python 3.13 with `pip install bpy fonttools` (from PyPI). `python source/board.py 0.4` gives a quick look in a minute (/tmp/market-look.png), without a number it makes the final picture in about 8 minutes. The build prints what each act pays next to its prices. It reads the loot part's `table-acts.json` and tier lists, so run it again when those change.
Generated: `config/`, `coins.json`, `layout.json`, `source/image.json`. Written by hand: `source/shop.toml`, `kubejs/`.

## Traps
- Never set a shop reward to claim itself (`auto = "enabled"`). FTB Quests takes coins stack by stack, and an order that finishes by itself starts again with the next stack. With two stacks of coins one click bought twice.
- The shop missions are `progression_mode: linear`. The rest of the book is flexible, and there a locked mission still takes payment.
- Half a price can be paid in. It stays in the order until the rest follows.
- `kubejs/startup_scripts` must be on client and server, or players can't join.

## Tested
2026-12-24, on a real server and client with 0.6.1, the new quest book and this shop.
- Buying: all 60 goods take the exact price, give the item and can be bought again. Locked goods take nothing. (Done by a server script, `test/shop_probe.js`. It is a test tool, never ship it.)
- Opening: 8 of 60 goods open for a new player, 17 after Frostmaw, all 60 when every mission is done.
- By hand in the client: the Diamond class weapon took 70 coins, let me choose, and gave the Diamond Sickle.
- With the new art: 4 coins gave 8 iron ingots, twice, without a "Chapter completed" message.
- Coins in loot: 403 loot lists rolled 60 times each. Before the rebalance: common about 0.24 and treasure about 0.6 coin drops per chest. Every boss drops coins. `rpgpack:chests/act_1_common`, `act_1_supply`, `act_1_treasure` and `act_2_supply` were not found on the server and `act_3_boss` gives none by itself (its bosses do).
- Seals: all 13 spawn the right boss with its own name and the health of its act. On a spawner they do nothing.
- Mission coins: 288 missions get them, no other reward changed. Frostmaw shows 16 in the game.
- The whole cabinet fits a 1920x1080 screen when zoomed out, and every item sits in its niche (`oath-market.jpg`, new art of 18:57 on Pedro's wish for a more sophisticated look).

- 2026-12-26, new prices on 0.9.3 in an existing world: a real player bought all 60 goods, each at the listed price, and the new picture shows the same prices.

Not tested: two players in a party buying, a real fight against a boss from a seal, an update of an older world, a finished release with the shop in it. Prices are worked out from what the missions pay, nobody has played with them yet.
