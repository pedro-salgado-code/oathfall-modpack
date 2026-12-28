"""Prints the results table of the README. Drops fights another boss joined."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).parent
def load(files):
    rows = {}
    for f in files:
        for line in open(HERE / (f + ".jsonl")):
            x = json.loads(line)
            if not x.get("ann"): continue
            others = {h[1] for h in x["ann_hits"]} - {x["boss"]}
            strangers = [o for o in others if o.split(":")[0] in ("cataclysm", "netherman", "block_factorys_bosses", "mowziesmobs", "legendary_monsters", "monsterexpansion") and o.split(":")[0] != x["boss"].split(":")[0]]
            total = sum(x[n]["dealt"] for n in ("ann", "ben") if x.get(n))
            if strangers or not x["hp"] or total < 0.5 * (x["hp"] - x["left"]) or (total == 0): print("dropped", f, x["boss"], x["kit"], x["mode"], strangers, file=sys.stderr); continue
            rows[x["boss"], x["act"], x["kit"], x.get("cls", "heavy"), x["mode"], x.get("players", 1)] = x
    return rows
def cell(x):
    if not x: return "-"
    full = x["ann"]["maxHealth"]
    if x["boss"] == "legendary_monsters:posessed_paladin": full = 24 if x["kit"] == "ench" else 20   # its curse lowers the value at the end of the fight
    big = max([h[4] / full for h in x["ann_hits"] if h[1] == x["boss"]], default=0)
    return f"{x['ann']['downs']} / {x['ann']['seconds']:.0f} s / {big:.0%}" + ("" if x["left"] < 6 else f" (not finished, {x['left']:.0f} left)")
old, new = load("r1a r1b r2 r3 r4 r5 r6".split()), load("n1 n2 m1 m2 pal".split())
def pick(rows, b, a, kit): return rows.get((b, a, kit, "heavy", "dodge", 1)) or rows.get((b, a, kit, "heavy", "trade", 1))
print("| Act | Boss | Enchanted, before | Enchanted, after | Plain, before | Plain, after |\n|---|---|---|---|---|---|")
for a, b in sorted({(k[1], k[0]) for k in old | new}):
    changed = any(k[0] == b for k in new)
    print(f"| {a} | {b} | {cell(pick(old, b, a, 'ench'))} | {cell(pick(new, b, a, 'ench')) if changed else 'not refought'} | {cell(pick(old, b, a, 'plain'))} | {cell(pick(new, b, a, 'plain')) if changed else 'not refought'} |")
