# How to add missions (Acts 3 to 6)

Everything is written in `source/*.toml`. `python3 build_quests.py` turns it into the quest book, the compass script, the structure groups and a list Pedro can read (`missions.md`). Never edit the generated folders `config/` and `kubejs/` by hand.

## Add an act
1. Copy the head of `source/02_act2.toml` into `source/03_act3.toml`. The number in the file name sets the order in the sidebar. Its head holds only `act`. Add a `[[group]]` for the act and a `[[tab]]` with `map = <act>`, `group`, `file`, `title`, `goal` and `icon` to `source/layout.toml`.
2. Let the first mission need the gate boss of the act before it. Act 3 starts with `needs = ["infernal_dragon"]`. Act 2 ended with a clue: follow the dragon's fire into the Nether. Azazel (preacher, altar, pipes) is set up in Acts 1 and 2 for Act 6.
3. Run the build with a list of all ids, so it stops on a wrong one: `python3 build_quests.py registry.json`. The build then prints which places and bosses of `acts.json` still have no mission.

Two threads can work at the same time when each one only edits its own act file. Agree who runs the final build.

`LAST_ACT=1 python3 build_quests.py` leaves out later acts, for a release while those are still being written.

## Tabs
`source/layout.toml` lists the tabs and explains itself at the top. An act tab is one map: its missions have `at` and `needs` in the act file. A Side Quests tab lists its missions in rows, each row with a label for the art, and those missions have no `at` or `needs` of their own. To move a mission to the Side Quests tab, name it in a row there and delete its `at` and `needs`. Never change its `id`.

Background pictures go in `source/images.json`: `{"act_1": [{"image": "...", "x": 0, "y": 0, "width": 10, "height": 6}]}`.

## Fields of a mission
| Field | Meaning |
|---|---|
| `id` | Short name, used once in the whole book. Do not change it later: saved progress hangs on it. For the same reason, add new `rewards`, `items` and `kill` entries at the end of their list. |
| `title`, `subtitle`, `icon`, `text` | What the player sees. `&6` to `&f` color the text and `&r` ends the color. |
| `at` | Position `[x, y]`. Neighbors sit 2 apart. Only for missions on an act map. The main path runs along y = 0. |
| `needs` | Missions that come before this one. Only for missions on an act map. |
| `optional` | Marks a side mission. |
| `place`, `place_name` | A structure id, or a list of ids. Adds the visit task and the two compass lines. |
| `visit = false` | Keeps the compass lines of a `place` but adds no visit task, so another task decides. |
| `underground` | `true` for a place under the ground: adds "(underground)" to the visit task and a line that says to dig. A text instead of `true` replaces the digging advice, for a place with an entrance. `own_directions = true` leaves the line out when the mission text explains it. |
| | An `underground` place must also be in the list of `../oathfall-visits` (run its `source/make_tag.py`, then build), or standing on the ground above it can finish the visit. |
| `dim` | Dimension of the place. Overworld when left out, for example `minecraft:the_nether` or `aether:the_aether`. |
| `boss`, `boss_name` | Adds the kill task, the big hexagon and the boss reward. |
| `gate = true` | The act's last boss. Adds the gear shape and the "choose one" reward. |
| `kill` | `[["minecraft:zombie", 10, "zombies"]]` |
| `items` | Items to own. They are not taken away. |
| `stat` | `["lootr:looted_stat", 25, "Open 25 dungeon chests"]` |
| `advancement` | `["mod:id", "What to do"]` |
| `read` | A box the player ticks, for tips. |
| `rewards`, `levels` | Extra items and experience levels. Places give 2 levels and bosses 5 when left out. |
| `rewards` specials | `{ book = "minecraft:mending", level = 1 }` is an enchanted book, `{ potion = "minecraft:strong_healing" }` a potion. |
| `pick` | Same list as `rewards`, but the player chooses one. |
| `skill_point` | `"class"` or `"weapon"`. Use it rarely. |
| `pool = true` | Adds the act's random find (the loot box). For big counting goals. |
| `shape` | `diamond` for challenges. Home and gear missions get a rounded square on their own. |

## Rewards
Loot boxes: `pool` missions, `gate` bosses and bosses without their own `rewards` or `pick` get a random find. A place alone gets none, so always give it something that fits.

The build reads `../loot/quest-rewards.json`. Run it again whenever that list changes. While an act is missing there, `source/rewards.fallback` is used.

## Good to know
- Before you place a crafting mission, look up its recipe. Quartz and glowstone (comparators, Tom's Storage) mean Act 3, netherite Act 4, shulker shells Act 5.
- For small steps use `advancement` or `stat`: the game remembers them, so they count for players who did them before the mission existed. `items` only looks at what is in the inventory now.
- Coins come from `../shop/coins.json`. The build adds them and copies the shop tab in.
- Progress is flexible: a kill or a visit counts even when the mission is still locked, so nobody has to beat a boss twice.
- Some places never generate, so do not write missions for them: `dungeons_arise:giant_mushroom`, `dungeons_arise:small_prairie_house`, `terralith:underground/witch_hut`, `terralith:underground_cabin`. `saintsdragons:ivy_house` only appears through Ivy's map.
- `cataclysm:coralssus` only lives in the sunken city, so it fits Act 6 better than Act 2.
- A boss that is summoned or has a second form needs a look at its code: the kill task counts the entity that dies.
- Test with the real client, see `../tools/`. `/quest_compass <mission id>` is the command behind the blue line.
- FTB Quests misses bosses that finish their own death animation. `source/quest_boss_credit.js` credits everyone within 64 blocks for every mission with a count of 1, in all acts. The Yeti sends no death event at all, so it is in `SILENT_BOSSES` in `build_quests.py`. Test the other Bosses'Rise bosses (Underworld Knight, Kraken) and add them there if their kill does not count.
- Terralith fills the underground with its own cave biomes, so some buried dungeons never appeared. `source/biomes.toml` adds those biomes for the ones in Acts 1 and 2. If the compass can't find a buried place of a later act, add it there. This only affects land nobody has explored yet.
