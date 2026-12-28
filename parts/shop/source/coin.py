"""Draws the coin. Usage: python3 coin.py OUT.png"""
import sys
from PIL import Image
ROWS = """
.....######.....
...##yyyyyy##...
..#yywwwwyygo#..
.#yywgggggggoo#.
.#ywggggggggyo#.
#yywdggddggdgyo#
#ywgdggddggdgyo#
#ywgddgddgddgoo#
#ywgddddddddgoo#
#ywgddddddddgoo#
#yygggggggggooo#
.#ygddddddddoo#.
.#yygggggggooo#.
..#oygggggooo#..
...##oooooo##...
.....######.....
""".split()
INK = {"#": (74, 42, 12), "y": (255, 224, 110), "w": (255, 246, 190), "g": (232, 172, 52), "o": (176, 112, 28), "d": (122, 70, 18)}
im = Image.new("RGBA", (16, 16))
for y, r in enumerate(ROWS):
    for x, c in enumerate(r):
        if c in INK: im.putpixel((x, y), INK[c] + (255,))
im.save(sys.argv[1])
