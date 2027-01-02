# No more spell enchantments (Pedro, 2027-01-02: "Does it even make sense to have these enchantments in the game")
Fruit moves never use them, yet about one in five enchantments on a book from the table was one of these:
Spell Power, Sunfire, Soulfrost, Energize, Spell Haste, Spell Volatility, Amplify Spell, Typhoon, Stonebloom, Spell Infinity.

`oathfall-no-spell-enchants-1.0.0.jar`, server only (players need nothing; also works in single player). The enchanting table, the infuser,
chests and villagers no longer offer them, and an anvil no longer puts them on.
- Gear and books that have one keep it. The enchantments stay in the game on purpose: one that is unregistered vanishes from gear.
- Magic Protection stays, because it protects from magic damage. So do Critical Hit, Critical Impact, Acrobat and Multi-Roll.
- Villagers that already offer such a book keep that offer. Without the jar on the player's side, the item list still shows the books.
- What is lost: seven of them could slightly raise the small extra hits and heals of some relics and legendary weapons. Read from the code, not measured.

How: each has an `enabled` setting, which the jar turns off in memory. Typhoon and Stonebloom have no settings file, and Spell Infinity
ignores the setting for chests and villagers (`NotOfferedMixin`), so settings files alone were not enough.

Merge: nothing to do, `fruit-classes/waiting.py` takes it into the next build.

## Tested on a real server, 0.9.3 with fruits 0.7.2, 2027-01-02
| | Without | With |
|---|---|---|
| 2,000 books from the table | 710 | 0 |
| 15,040 rolls of 376 chest lists | 728 | 0 |
| 4,000 enchanted books of librarians | 667 | 0 |
- Each of the ten at level V on weapon and armor: gear power and the damage of a move hit stay the same with a claymore, a bow and a fruit weapon.
  Sharpness and Power do change them.
- A claymore with all ten: saved, loaded, repaired, and given more enchantments in the anvil and the infuser. All ten stay.
- A real player without the jar joins, sees an owned Spell Power V, and gets an infuser list without the ten.
- Not tested: Apex, two players, an existing world.

Build: `source/oathfall-no-spell-enchants/build.sh <Forge libraries> <out.jar> <mods folder of the pack>`.
`test/` is never shipped: a test mod (`ep state|sources|gear|owned|on|off`), `start.py`, `ask.py` and `join.py` (real client). They use `/tmp/w` paths and `parts/verify` in `/tmp/verify`.

Trap: an error in a KubeJS startup script, also one that is only logged with `console.error`, keeps the server from starting.
