#!/usr/bin/env python3
"""tree_icons.py <spmovesets jar> <folder>: draws the pictures of the upgrades in the trees, in the style of the mod's own move icons.

tree_art.py says what each picture shows and tree_pen.py how it is drawn. The two steps below a move show that move with one and two arrows.
build.sh puts the pictures into the jar."""
import io, os, sys, zipfile
from PIL import Image
from tree_pen import Pen, SIZE
from tree_art import ART

def step(move, fruit, arrows):
    """The move itself, dimmed, with one or two arrows that point up."""
    pen = Pen(fruit); dim = move.convert("RGBA")
    px = dim.load()
    for x in range(SIZE):
        for y in range(SIZE): px[x, y] = tuple(round(v * .7) for v in px[x, y][:3]) + (255,)
    for i in range(arrows):
        y = 25 - 6 * i
        pen.poly([(23, y - 5), (29, y + 1), (29, y + 4), (23, y - 2), (17, y + 4), (17, y + 1)], 2)
    art = pen.art.load()
    for x in range(SIZE):
        for y in range(SIZE):
            if art[x, y][3]: px[x, y] = art[x, y]
            elif any(0 <= x + a < SIZE and 0 <= y + b < SIZE and art[x + a, y + b][3] for a in (-1, 0, 1) for b in (-1, 0, 1)): px[x, y] = (8, 7, 5, 255)
    return dim

def draw(jar, folder):
    import fruit_trees
    os.makedirs(f"{folder}/mastery", exist_ok=True)
    for (fruit, id), picture in ART.items():
        if fruit == "mastery": pen = Pen(fruit); picture(pen); pen.finish().save(f"{folder}/{fruit}/{id}.png")
    mod = zipfile.ZipFile(jar)
    for fruit in fruit_trees.TREES:
        os.makedirs(f"{folder}/{fruit}", exist_ok=True)
        for group in fruit_trees.TREES[fruit]["groups"]:
            for id in [group["id"], group["last"][0], *(t[0] for m in group["moves"].values() for t in m[2])]:
                pen = Pen(fruit); ART[fruit, id](pen); pen.finish().save(f"{folder}/{fruit}/{id}.png")
            for number, (_, icon, _) in group["moves"].items():
                move = Image.open(io.BytesIO(mod.read(f"assets/spmovesets/textures/ui/abilities/{icon}.png")))
                for arrows in (1, 2): step(move, fruit, arrows).save(f"{folder}/{fruit}/{number}_power_{arrows}.png")

if __name__ == "__main__": draw(sys.argv[1], sys.argv[2])
