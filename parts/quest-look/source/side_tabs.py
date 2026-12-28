"""Writes the toml of every tab with named rows (side quests, Getting Started) from ../../quests/layout.json, so new rows only need a rerun."""
import json
from pathlib import Path
here = Path(__file__).resolve().parent
L = json.loads((here / "../../quests/layout.json").read_text())
# tab: small line, title, landscape per row, landscape on the right from top to bottom, big drawings, names, dragon. y counts rows, not units.
TABS = {
    "getting_started": ("The road begins", "Getting Started", ["home", "meadow", "home", "birch"], ["forest", "meadow", "forest", "home"], [["castle", 12.6, 2.7, 2.2], ["tower", 17.6, 2.2, 1.6]], [["The First Village", 9.4, 2.4]], None),
    "act_1_side": ("Act I", "Side Quests", ["home", "home", "mine", "forest", "birch", "savanna"], ["sea", "meadow", "forest", "valley", "snow"], [["ship", 11.6, -.6, 1.9], ["castle", 12, 2, 2.2]], [["The Greenwood", 11.4, 3.4]], None),
    "act_2_side": ("Act II", "Side Quests", ["home", "mage", "ash", "meadow", "jungle"], ["ice", "castle", "ash", "desert"], [["castle", 13, 1, 2.2], ["pyramid", 10.4, 4.2, 1.9]], [["Castle Road", 13, 1.4]], [13.4, 2.2, 3.4]),
    "act_3_side": ("Act III", "Side Quests", ["home", "basalt", "crimson", "golden", "warped"], ["cloud", "lava", "crimson", "soul"], [["island", 12.6, .4, 2.0], ["volcano", 12.6, 1.8, 2.2]], [["The Burning Shore", 11.8, 2.2]], None),
    "act_4_side": ("Act IV", "Side Quests", ["home", "castle", "snow", "meadow", "storm"], ["sea", "deep", "sculk", "sculk"], [["tentacles", 12.4, .2, 1.9], ["castle", 7.2, 2.4, 2.0]], [["The Quiet Deep", 13.4, 2.1]], None),
    "act_5_side": ("Act V", "Side Quests", ["home", "crystal", "end", "golden", "void"], ["void", "end", "void", "end"], [["endcity", 12.6, 1, 2.2], ["portal", 9.4, 1.8, 1.4]], [["The Far Shore", 12.4, 1.6]], [8.4, 2.1, 3.6]),
    "act_6_side": ("Act VI", "Side Quests", ["castle", "meadow", "home"], ["ash", "crimson", "sea"], [["blackcastle", 12.6, .4, 2.2], ["ship", 11.4, 2.4, 1.8]], [["The Long Road", 9.4, 1.5]], None)}
for tab, (small, title, left, right, marks, labels, dragon) in TABS.items():
    ys = [l["y"] for l in L[tab]["labels"]]; step = 2.5; last = max(q["x"] for q in L[tab]["missions"])
    assert len(left) == len(ys), f"{tab}: give one landscape per row"
    l, t, r, b = -7.4, -4.8, max(last + 5.4, 14.6), max(ys) + 2.8
    regions = [[left[0], -3, -3.6], [left[0], 4, -3.4], [right[0], r - 3.6, -3.4]]
    for i, y in enumerate(ys):
        k = right[min(i * len(right) // len(ys), len(right) - 1)]
        regions += [[left[i], x, round(y + d, 1)] for x, d in ((-4.6, 0), (1 + .8 * (i % 2), .2), (5.4 - .8 * (i % 2), -.1))] + [[k, round(r - 5 + .9 * (i % 2), 1), y], [k, round(r - 1.2, 1), y + .3]]
        if r > 16: regions.append([left[i], 10.5, y])
    out = dict(number=small, title=title, chapter=tab, nudge=True, area=[l, t, r, b], heading=[round((l + r) / 2, 1), t + 1.7], compass=[round(r - 2.2, 1), b - 2],
               labels=[[n, x, y * step] for n, x, y in labels], marks=[[k, x, y * step, s] for k, x, y, s in marks], regions=regions)
    if dragon: out["dragon"] = [dragon[0], dragon[1] * step, dragon[2]]
    (here / f"{tab}.toml").write_text(f"# Written by side_tabs.py. Change it there.\n" + "".join(f"{k} = {json.dumps(v)}\n" for k, v in out.items()))
