"""Adds the coin reward to every mission. Run once: python3 coins-in-quests.patch.py <build_quests.py>
Handed to the quest thread, which owns that file. Running it again changes nothing."""
import pathlib, sys
p = pathlib.Path(sys.argv[1]); s = p.read_text()
if "COINS" in s: raise SystemExit("already there")
loot = next(l for l in s.split("\n") if l.startswith("LOOT = "))
levels = next(l for l in s.split("\n") if l.startswith('    if n := q.get("levels"'))
s = s.replace(loot, loot + '''
SHOP = ROOT / "parts/shop"   # the coin shop: coins.json says what a mission pays
COINS = json.loads((SHOP / "coins.json").read_text()) if (SHOP / "coins.json").exists() else None''', 1)
s = s.replace(levels, levels + '''
    if COINS:   # "coins" is its own kind, so no other reward's id moves
        kind = "gate" if q.get("gate") else "boss" if "boss" in q else "mission"
        rewards.append({"id": own("coins", "item"), "type": "item"} | item([COINS["item"], COINS["acts"][act][kind]]))''', 1)
p.write_text(s)
