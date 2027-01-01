#!/usr/bin/env python3
"""tree_icons.py <spmovesets jar> <folder>: draws the pictures of the upgrades in the trees, in the style of the mod's own move icons.

Every picture is 32 by 32 and made of shapes in the colors of its fruit. A shape gets its light and shade from pen.shape(), and an outline.
The two steps below a move show that move with one and two arrows. build.sh puts the pictures into the jar."""
import io, math, os, sys, zipfile
from PIL import Image, ImageDraw

SIZE = 32
# a fruit's colors from dark to light: background, glow, then deep, mid, bright, pale
COLORS = {"lectro": ("0a0902", "4a4208", "9a6408", "e8a810", "ffe600", "fff6b0")}
RED = ("7a0c18", "c81e2c", "ff4a4a", "ffc0b8")
STEEL = ("3a3e4a", "70788a", "a8b2c4", "eef2fa")
WOOD = ("3a2410", "6e4620", "a06c34", "d8a868")

def rgb(text): return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4)) + (255,)

class Pen:
    def __init__(self, fruit):
        ground, glow, *self.tones = COLORS[fruit]
        self.ground, self.glow = rgb(ground), rgb(glow)
        self.art = Image.new("RGBA", (SIZE, SIZE))

    def shape(self, draw, level=2, tones=None, flat=False, cut=None):
        """draw(d) fills a mask. level: 0 deep to 3 pale. Edges to the upper left get a lighter tone, those to the lower right a darker one.
        cut: a dark line parts it from the shapes behind it. Flat shapes are light on another shape, so they have none."""
        mask = Image.new("L", (SIZE, SIZE)); draw(ImageDraw.Draw(mask)); on = mask.load(); px = self.art.load()
        ramp = [rgb(t) for t in (tones or self.tones)] + [(255, 255, 255, 255)]
        inside = lambda x, y: 0 <= x < SIZE and 0 <= y < SIZE and on[x, y] > 127
        for x in range(SIZE):
            for y in range(SIZE):
                if not inside(x, y):
                    if (not flat if cut is None else cut) and px[x, y][3] and any(inside(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): px[x, y] = (12, 10, 8, 255)
                    continue
                tone = level
                if not flat:
                    if not inside(x - 1, y) or not inside(x, y - 1): tone += 1
                    elif not inside(x + 1, y) or not inside(x, y + 1): tone -= 1
                px[x, y] = ramp[max(0, min(4, tone))]

    def poly(self, points, level=2, **more): self.shape(lambda d: d.polygon(points, fill=255), level, **more)
    def ball(self, x, y, r, level=2, **more): self.shape(lambda d: d.ellipse((x - r, y - r, x + r, y + r), fill=255), level, **more)
    def line(self, points, level=3, width=1, **more): self.shape(lambda d: d.line(points, fill=255, width=width), level, flat=True, **more)
    def ring(self, x, y, rx, ry, level=2, width=1, start=0, end=360, **more):
        self.shape(lambda d: d.arc((x - rx, y - ry, x + rx, y + ry), start, end, fill=255, width=width), level, flat=True, **more)

    def spark(self, x, y, r=1):
        """A small star of light."""
        self.line([(x - r, y), (x + r, y)], 2); self.line([(x, y - r), (x, y + r)], 2); self.line([(x, y), (x, y)], 4)

    def bolt(self, x, y, s=1.0, level=2, lean=0, **more):
        """A bolt of lightning of 10 by 20, with its middle at x, y."""
        points = [(3, -10), (-5, 1), (-1, 1), (-4, 10), (5, -2), (1, -2), (5, -10)]
        self.poly([(round(x + a * s - b * lean), round(y + b * s)) for a, b in points], level, **more)

    def burst(self, x, y, inner, outer, rays, level=2, turn=0.0):
        points = [(x + math.cos(math.pi * i / rays + turn) * (inner if i % 2 else outer), y + math.sin(math.pi * i / rays + turn) * (inner if i % 2 else outer)) for i in range(2 * rays)]
        self.poly(points, level)

    def cloud(self, x, y, level=1, **more):
        def draw(d):
            for a, b, r in ((-6, 1, 4), (-1, -2, 5), (5, 0, 4)): d.ellipse((x + a - r, y + b - r, x + a + r, y + b + r), fill=255)
            d.rectangle((x - 7, y + 1, x + 7, y + 5), fill=255)
        self.shape(draw, level, **more)

    def comet(self, x, y, r, length, level=2):
        """A ball that falls to the lower right."""
        k = .7 * r
        self.poly([(x - length, y - length), (x + k, y - k), (x - k, y + k)], level - 1)
        self.poly([(x - length * .6, y - length * .6), (x + k * .4, y - k * .4), (x - k * .4, y + k * .4)], level + 1, flat=True)
        self.ball(x, y, r, level); self.ball(x, y, max(1, r // 2), 4, flat=True)

    def finish(self):
        """Puts the glowing ground, the outline and the thin frame behind the shapes."""
        out = Image.new("RGBA", (SIZE, SIZE)); px, art = out.load(), self.art.load()
        for x in range(SIZE):
            for y in range(SIZE):
                far = math.hypot(x - 15.5, y - 15.5) / 15
                light = max(0, round((1 - far) * 5)) / 5   # in steps, like the mod's
                px[x, y] = tuple(round(a + (b - a) * light * .8) for a, b in zip(self.ground, self.glow))
                if min(x, y, 31 - x, 31 - y) == 0: px[x, y] = (34, 32, 28, 255)
                if art[x, y][3]: px[x, y] = art[x, y]
                elif any(0 <= x + a < SIZE and 0 <= y + b < SIZE and art[x + a, y + b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): px[x, y] = (8, 7, 5, 255)
        for x, y in ((0, 0), (31, 0), (0, 31), (31, 31)): px[x, y] = rgb(self.tones[1])
        return out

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

ART = {}
def art(fruit, id):
    def add(draw): ART[fruit, id] = draw; return draw
    return add

@art("lectro", "double")
def _(p): p.bolt(11, 16, 1.15, 1); p.bolt(20, 16, 1.25, 2); p.spark(5, 7); p.spark(27, 25)

@art("lectro", "chain")
def _(p):
    way = [(5, 23), (8, 15), (11, 19), (15, 8), (20, 16), (22, 12), (27, 22)]
    p.line(way, 1, 4); p.line(way, 4, 2)
    for x, y in ((6, 24), (15, 9), (26, 22)): p.ball(x, y, 3, 2); p.ball(x, y, 1, 4, flat=True)

@art("lectro", "meteor")
def _(p):
    p.ring(18, 25, 13, 5, 1); p.ring(18, 25, 9, 3, 2)
    p.comet(18, 18, 6, 14)
    for a, b, c, d in ((25, 21, 28, 17), (11, 24, 7, 21), (26, 25, 30, 24)): p.line([(a, b), (c, d)], 3)

@art("lectro", "overrun")
def _(p):
    for y, x in ((9, 4), (14, 2), (19, 4), (24, 2)): p.line([(x, y), (x + 6, y)], 1 if y % 2 else 2)
    p.poly([(12, 6), (20, 6), (20, 16), (28, 19), (28, 24), (11, 24), (12, 16)], 1)
    p.poly([(10, 24), (29, 24), (29, 26), (10, 26)], 3, flat=True)
    p.poly([(11, 6), (21, 6), (21, 9), (11, 9)], 3); p.bolt(16, 16, .5, 4, flat=True)

@art("lectro", "eternal")
def _(p):
    p.poly([(9, 7), (22, 7), (17, 15), (17, 17), (22, 25), (9, 25), (14, 17), (14, 15)], 0)
    p.poly([(11, 9), (20, 9), (16, 15), (15, 15)], 2, flat=True); p.poly([(15, 19), (16, 19), (20, 24), (11, 24)], 3, flat=True); p.line([(15, 15), (15, 20)], 4)
    for y in (5, 25): p.poly([(7, y), (24, y), (24, y + 2), (7, y + 2)], 2)
    p.spark(4, 15); p.spark(27, 11); p.spark(27, 21)

@art("lectro", "blinks")
def _(p):
    for i, level in enumerate((0, 1, 1, 2, 3)):
        x = 2 + i * 5; p.poly([(x, 7), (x + 3, 7), (x + 8, 16), (x + 3, 25), (x, 25), (x + 5, 16)], level)

@art("lectro", "fourth")
def _(p):
    for i, (x, y) in enumerate(((4, 8), (9, 13), (4, 18), (9, 23))):
        p.line([(x - 1, y), (x + 9, y)], 1, 2); p.poly([(x + 9, y - 3), (x + 18, y), (x + 9, y + 3)], 3 if i == 3 else 2)
    p.spark(28, 27)

@art("lectro", "rings")
def _(p):
    for r, level in ((13, 0), (9, 1), (5, 2)): p.ring(16, 18, r, r * .62, level, 2)
    for a, b in ((4, 9), (27, 8), (3, 26), (28, 27)): p.spark(a, b)
    p.bolt(16, 13, .9, 3)

@art("lectro", "blood")
def _(p):
    def heart(d): d.ellipse((5, 7, 16, 18), fill=255); d.ellipse((15, 7, 26, 18), fill=255); d.polygon([(6, 15), (25, 15), (16, 27), (15, 27)], fill=255)
    p.shape(heart, 1, tones=RED); p.bolt(16, 16, .95, 3)

@art("lectro", "shell")
def _(p):
    p.poly([(16, 4), (26, 8), (25, 18), (16, 28), (6, 18), (5, 8)], 1); p.poly([(16, 8), (22, 10), (22, 17), (16, 23), (9, 17), (9, 10)], 0, flat=True)
    p.bolt(16, 15, .8, 3)

@art("lectro", "critical")
def _(p):
    p.burst(16, 16, 8, 15, 9, 1, .2); p.ball(16, 16, 8, 2); p.ball(14, 14, 3, 4, flat=True)
    p.line([(18, 8), (16, 12), (20, 15), (17, 19), (21, 23)], 0); p.line([(20, 15), (24, 14)], 0)

@art("lectro", "arcs")
def _(p):
    ends = ((5, 6), (27, 7), (4, 23), (28, 24), (16, 29))
    for x, y in ends:
        mx, my = (x + 16) / 2, (y + 15) / 2
        p.line([(16, 15), (mx + 2, my - 2), (mx - 2, my + 1), (x, y)], 2, 2); p.spark(x, y)
    p.ball(16, 15, 6, 2); p.ball(15, 14, 2, 4, flat=True)

@art("lectro", "flash")
def _(p):
    for tip, root, level in (((28, 4), (8, 12), 2), ((27, 10), (8, 16), 2), ((24, 16), (8, 20), 1), ((19, 22), (8, 23), 1), ((13, 27), (7, 24), 0)):
        (a, b), (c, d) = tip, root; p.poly([(c, d - 3), ((a + c) / 2, (b + d) / 2 - 4), (a, b), ((a + c) / 2 + 1, (b + d) / 2 + 2), (c, d + 3)], level)
    p.poly([(4, 10), (8, 7), (11, 11), (10, 22), (7, 27), (4, 20)], 3)

@art("lectro", "storm")
def _(p):
    p.bolt(9, 21, .7, 2); p.bolt(23, 21, .7, 2); p.bolt(16, 22, .9, 3); p.cloud(16, 9, 1)

@art("lectro", "twin")
def _(p): p.comet(25, 15, 4, 12, 1); p.comet(14, 24, 5, 12, 2); p.line([(20, 27), (27, 27)], 2); p.line([(22, 24), (28, 22)], 2)

@art("lectro", "overload")
def _(p):
    p.burst(16, 19, 6, 11, 8, 1); p.bolt(16, 19, 1.0, 3)
    for i in range(5):
        a = math.pi * (1.1 + .2 * i); p.ball(round(16 + 13 * math.cos(a)), round(18 + 13 * math.sin(a)), 2, 3)

def draw(jar, folder):
    import fruit_trees
    mod = zipfile.ZipFile(jar)
    for fruit in COLORS:
        os.makedirs(f"{folder}/{fruit}", exist_ok=True)
        for group in fruit_trees.TREES[fruit]["groups"]:
            for id in [group["id"], group["last"][0], *(t[0] for m in group["moves"].values() for t in m[2])]:
                pen = Pen(fruit); ART[fruit, id](pen); pen.finish().save(f"{folder}/{fruit}/{id}.png")
            for number, (_, icon, _) in group["moves"].items():
                move = Image.open(io.BytesIO(mod.read(f"assets/spmovesets/textures/ui/abilities/{icon}.png")))
                for arrows in (1, 2): step(move, fruit, arrows).save(f"{folder}/{fruit}/{number}_power_{arrows}.png")

if __name__ == "__main__": draw(sys.argv[1], sys.argv[2])
