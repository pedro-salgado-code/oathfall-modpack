"""What each picture in the trees shows. ART[fruit, upgrade] draws with the pen of tree_pen.py."""
import math
from tree_pen import *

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

BLUE = ("1c3cb0", "2a6af0", "6ab4ff", "d0ecff")
SKY = ("2a6ab0", "5aa8e0", "9cd8f6", "e8f8ff")
TEAL = ("1c5a60", "378f96", "6ac4c8", "c8f4f0")

def fruit(name, **pictures):
    for id, picture in pictures.items(): ART[name, id] = picture

def cut(p, x, y, r, level=2, back=False, **more):
    """The trail of a blade: a thin moon, open to the lower left."""
    p.crescent(x, y, r, r * (.28 if back else -.28), r * .28, level, r, **more)

def soon(p): p.clock(25, 25, 5)
def healed(p): p.heart(25, 25, .45)

fruit("pyro",
    rush=lambda p: (p.wind((2, 9, 9), (2, 15, 6), (2, 21, 9)), p.at([(0, -11), (3, -5), (5, -8), (7, 0), (5, 7), (0, 10), (-5, 7), (-7, 0), (-3, -4)], 18, 15, 1.1, 1, 90), p.at([(0, -6), (4, 1), (2, 7), (-2, 7), (-4, 1)], 21, 15, 1, 3, 90, flat=True)),
    twice=lambda p: (p.flame(10, 17, 1, 1), p.flame(21, 16, 1.15, 2)),
    loyal=lambda p: (p.dragon(15, 14, .95, 1, tones=RED), soon(p)),
    roar=lambda p: (p.dragon(21, 16, .85, 1, tones=RED), [p.ring(11, 17, r, r, 3 - i, 2, 130, 230) for i, r in enumerate((3, 6, 9))]),
    backdraft=lambda p: (p.shield(21, 16, .85), p.arrow(20, 11, 4, 7, 3, 3), p.arrow(20, 20, 4, 25, 2, 3)),
    fuel=lambda p: (p.flame(16, 15, 1.25, 1), p.bolt(16, 18, .65, 4, cut=True)),
    waves=lambda p: (p.flame(7, 22, .6, 0), p.flame(14, 18, .85, 1), p.flame(23, 15, 1.15, 2)),
    again=lambda p: (p.sword(16, 16, 1.0, 42), p.sword(16, 16, 1.0, -42)),
    quake=lambda p: (p.ring(16, 23, 13, 5, 1, 2), p.ring(16, 23, 8, 3, 2, 2), p.fist(16, 13, .85, 2)),
    warmth=lambda p: (p.flame(16, 15, 1.35, 1), p.heart(16, 19, .6)),
    blowout=lambda p: (p.burst(16, 16, 8, 14, 10, 1), p.burst(16, 16, 5, 9, 8, 2, .3), p.ball(16, 16, 3, 4, flat=True)),
    rolling=lambda p: (p.ring(15, 15, 12, 12, 1, 3), p.ring(15, 15, 11, 11, 3), [p.line([(15, 15), (round(15 + 9 * math.cos(a)), round(15 + 9 * math.sin(a)))], 2, 2) for a in (.3, 1.35, 2.4, 3.45, 4.5, 5.55)], p.ball(15, 15, 3, 3), soon(p)),
    devour=lambda p: ([p.at([(x - 3, 4), (x + 3, 4), (x, 14)], 0, 0, 1, 2, tones=BONE) for x in (7, 13, 19, 25)], [p.at([(x - 3, 28), (x + 3, 28), (x, 18)], 0, 0, 1, 2, tones=BONE) for x in (10, 16, 22)], p.box(3, 3, 26, 3, 1, tones=RED), p.box(3, 26, 26, 3, 1, tones=RED), p.flame(16, 17, .4, 2)),
    phoenix=lambda p: (p.wing(18, 15, .85, 1, 2), p.wing(14, 15, .85, -1, 2), p.at([(-2, 0), (2, 0), (4, 10), (1, 7), (0, 12), (-1, 7), (-4, 10)], 16, 17, 1, 1), p.ball(16, 14, 4, 2), p.ball(16, 9, 3, 3), p.at([(0, -2), (4, 0), (0, 1)], 18, 9, 1, 1)),
    wildfire=lambda p: (p.boot(16, 13, .8, 1), p.flame(7, 23, .55, 1), p.flame(15, 25, .45, 2), p.flame(23, 24, .5, 1)),
    spread=lambda p: (p.flame(16, 11, .8, 2), p.flame(6, 22, .6, 1), p.flame(26, 22, .6, 1), p.arrow(13, 19, 10, 24, 3, 1, 3), p.arrow(19, 19, 22, 24, 3, 1, 3)),
    ember=lambda p: (p.ball(16, 20, 8, 0, tones=STONE), p.line([(10, 19), (14, 22), (17, 18), (21, 23)], 2), p.line([(14, 22), (14, 26)], 1), p.flame(16, 9, .6, 1), p.dot(6, 9, 2), p.dot(25, 7, 3), p.dot(24, 13, 1)),
    inferno=lambda p: (p.flame(8, 18, 1, 0), p.flame(24, 18, 1, 0), p.flame(16, 16, 1.35, 1), p.skull(16, 20, .5)))

fruit("nebu",
    cross=lambda p: (p.at([(0, -15), (3, 0), (0, 15), (-3, 0)], 16, 16, 1, 2, 45), p.at([(0, -15), (3, 0), (0, 15), (-3, 0)], 16, 16, 1, 3, -45), p.ball(16, 16, 2, 4, flat=True)),
    twice=lambda p: (p.cloud(12, 11, 0), p.cloud(18, 20, 2), cut(p, 20, 14, 7, 3)),
    wide=lambda p: (p.cloud(9, 9, 0), p.cloud(23, 9, 1), p.cloud(9, 22, 1), p.cloud(22, 22, 2), p.cloud(16, 15, 3)),
    breath=lambda p: (p.at([(-2, -9), (-4, -7), (-10, 2), (-9, 9), (-3, 7), (-2, 0)], 15, 16, 1.1, 2), p.at([(2, -9), (4, -7), (10, 2), (9, 9), (3, 7), (2, 0)], 15, 16, 1.1, 2), p.line([(15, 3), (15, 11)], 3, 2), healed(p)),
    steps=lambda p: (p.boot(12, 11, .6, 1), p.boot(19, 21, .6, 2), p.wind((2, 14, 4), (4, 26, 6))),
    rhythm=lambda p: (cut(p, 10, 14, 9, 0), cut(p, 16, 13, 9, 1), cut(p, 22, 12, 8, 3), soon(p)),
    flurry=lambda p: ([p.line([(a, b), (a + 12, b - 9)], 1) for a, b in ((3, 14), (2, 20), (6, 26), (14, 28))], p.at([(0, -16), (3, 2), (0, 16), (-3, 2)], 17, 15, 1, 3, 48), p.spark(26, 7, 2)),
    thirst=lambda p: (p.sword(13, 15, 1, 40), p.at([(0, -7), (4, 1), (3, 5), (0, 6), (-3, 5), (-4, 1)], 23, 21, 1, 1, tones=RED), p.dot(17, 25, 2, tones=RED)),
    more=lambda p: [p.at([(0, -12), (2, -8), (2, 10), (-2, 10), (-2, -8)], 5 + 5.5 * i, 16, 1, min(3, i), 18) for i in range(5)],
    burst=lambda p: (p.burst(16, 16, 7, 14, 8, 0), p.burst(16, 16, 5, 9, 8, 1, .4), cut(p, 17, 15, 7, 3)),
    execute=lambda p: (p.skull(16, 15, 1, 2), p.at([(0, -17), (2, 0), (0, 17), (-2, 0)], 16, 16, 1, 3, 50)),
    calm=lambda p: (p.ring(16, 23, 13, 4, 0), p.ring(16, 23, 8, 2, 1), [p.at([(0, -12), (4, -4), (0, 2), (-4, -4)], 16, 21, 1, 3 - abs(t) // 40, t) for t in (-75, 75, -38, 38, 0)]),
    blades=lambda p: (p.sword(16, 16, .95, 50), p.sword(16, 16, .95, -50), p.sword(16, 15, 1.05, 0, 3)),
    ghost=lambda p: (p.ghost(9, 17, .8, 0), p.ghost(19, 15, 1.1, 2, INK), p.wind((2, 27, 7), (22, 28, 7))),
    fog=lambda p: (p.ball(16, 11, 7, 3), p.cloud(9, 20, 1), p.cloud(22, 22, 2), p.wind((4, 28, 10), (18, 29, 9))),
    diffuse=lambda p: (p.person(13, 16, 1.25, 3), [p.box(x, y, 3, 3, v) for x, y, v in ((19, 9, 2), (22, 15, 2), (20, 21, 1), (25, 10, 1), (26, 19, 0), (23, 26, 0), (27, 5, 0))]))

fruit("nowy",
    cluster=lambda p: [p.crystal(x, 27, w, h, l, v) for x, w, h, l, v in ((6, 2, 10, -3, 1), (26, 2, 10, 3, 1), (10, 3, 16, -2, 2), (22, 3, 16, 2, 1), (16, 4, 23, 0, 3))],
    twice=lambda p: (p.crystal(10, 27, 4, 20, 0, 1), p.crystal(21, 27, 5, 24, 0, 3)),
    boulder=lambda p: (p.ball(17, 15, 11, 2, tones=("5aa8e0", "9cd8f6", "d8ecf8", "ffffff")), p.line([(12, 9), (15, 13), (12, 17)], 0), p.line([(20, 18), (23, 20), (21, 23)], 0), p.wind((2, 24, 6), (3, 28, 10))),
    sled=lambda p: (p.line([(5, 21), (23, 21), (27, 18), (26, 13), (23, 12)], 3, 2), [p.line([(x, 15), (x, 20)], 1, 2, tones=WOOD) for x in (9, 19)], p.box(5, 12, 18, 3, 2, tones=WOOD), p.at([(-14, 0), (14, 4), (14, 7), (-14, 7)], 16, 24, 1, 2), p.wind((2, 6, 9), (6, 9, 7)), soon(p)),
    shards=lambda p: ([p.at([(0, -7), (3, 1), (0, 5), (-3, 1)], x, y, 1, v, t) for x, y, t, v in ((8, 8, -45, 2), (24, 8, 45, 3), (6, 20, -110, 1), (26, 20, 110, 2), (16, 5, 0, 3), (16, 27, 180, 1))], p.burst(16, 16, 3, 7, 6, 3)),
    mason=lambda p: ([p.box(x, y, 9, 5, 1 + (x + y) % 2) for x, y in ((3, 22), (13, 22), (23, 22), (8, 16), (18, 16), (13, 10))], p.at([(-1, 2), (1, 2), (1, 12), (-1, 12)], 23, 8, .9, 2, 40, tones=WOOD), p.at([(-5, -3), (5, -3), (5, 2), (-5, 2)], 23, 8, .9, 2, 40, tones=STEEL)),
    crown=lambda p: (p.ring(16, 24, 13, 5, 1, 2), p.crown(16, 15, 1.15, SKY)),
    coat=lambda p: (p.shield(16, 16, 1.15, 1), p.flake(16, 14, 6, 4)),
    hail=lambda p: (p.cloud(10, 7, 2), p.cloud(21, 7, 3), [p.at([(-2, -4), (2, -4), (0, 5)], x, y, 1, 2 + i % 2) for i, (x, y) in enumerate(((5, 18), (11, 21), (17, 18), (23, 21), (28, 17), (8, 28), (20, 28)))]),
    giant=lambda p: (p.at([(-7, -12), (7, -12), (4, 2), (0, 14), (-4, 2)], 16, 15, 1, 2), p.at([(0, -10), (5, -10), (1, 9)], 16, 15, 1, 1, flat=True), p.box(5, 3, 22, 3, 3)),
    island=lambda p: (p.at([(-12, -3), (12, -3), (7, 4), (2, 12), (-3, 8), (-8, 4)], 16, 17, 1, 1), p.crystal(11, 14, 2, 8, -1, 2), p.crystal(17, 14, 3, 12, 0, 3), p.crystal(23, 14, 2, 7, 1, 2)),
    frostbite=lambda p: (p.sword(15, 17, 1, 40), p.flake(22, 9, 7, 4), p.line([(8, 20), (14, 26)], 3)),
    forest=lambda p: [p.crystal(x, y, 2, h, l, v) for x, y, h, l, v in ((8, 15, 10, -1, 0), (16, 14, 11, 0, 1), (24, 15, 10, 1, 0), (5, 27, 11, -1, 2), (12, 28, 14, 0, 3), (20, 28, 14, 0, 2), (27, 27, 11, 1, 3))],
    hibernate=lambda p: (p.ball(15, 20, 9, 1), p.ball(9, 13, 2, 1), p.ball(21, 13, 2, 1), p.ball(15, 23, 4, 3, flat=True), p.line([(10, 19), (12, 19)], 0, tones=INK), p.line([(18, 19), (20, 19)], 0, tones=INK), p.box(14, 22, 2, 1, 0, flat=True, tones=INK), p.line([(24, 4), (28, 4), (24, 9), (28, 9)], 3), p.line([(19, 7), (21, 7), (19, 10), (21, 10)], 2)),
    avalanche=lambda p: (p.at([(-14, 12), (0, -12), (14, 12)], 16, 16, 1, 1), p.at([(-5, -3), (0, -12), (5, -3), (2, -1), (0, -4), (-3, 0)], 16, 16, 1, 3, flat=True), p.ball(9, 23, 4, 3), p.ball(16, 24, 5, 3), p.ball(24, 23, 4, 3)),
    winter=lambda p: (p.flake(16, 16, 13, 2, 2), p.ball(16, 16, 3, 4), [p.dot(x, y, 3) for x, y in ((4, 4), (27, 5), (4, 27), (26, 27))]),
    glacier=lambda p: (p.at([(-11, 0), (-5, -11), (1, -7), (6, -12), (11, 0)], 16, 15, 1, 2), p.at([(1, -7), (6, -12), (11, 0), (2, 0)], 16, 15, 1, 1, flat=True), p.at([(-13, 0), (13, 0), (6, 10), (0, 13), (-7, 9)], 16, 16, 1, 0), p.line([(2, 16), (30, 16)], 3)),
    zero=lambda p: (p.ring(16, 16, 13, 13, 1, 2), p.crystal(16, 26, 6, 21, 0, 2), p.person(16, 17, .6, 0), p.spark(6, 7), p.spark(26, 25)))

fruit("darky",
    court=lambda p: (p.skull(7, 18, .6, 1), p.skull(25, 18, .6, 1), p.skull(16, 20, .9, 2), p.crown(16, 8, .6)),
    veterans=lambda p: (p.sword(16, 16, 1.2, 50), p.sword(16, 16, 1.2, -50), p.skull(16, 17, .7, 2, eyes=RED)),
    grip=lambda p: (p.heart(16, 12, .85), p.hand(16, 22, .9, 1), p.line([(13, 7), (15, 11), (12, 14)], 0, tones=INK)),
    keepsake=lambda p: (p.box(7, 12, 18, 16, 0), p.box(9, 14, 14, 12, 1, flat=True), p.heart(16, 20, .6), p.box(5, 9, 22, 4, 2), p.ring(16, 7, 4, 4, 2, 2, 180, 360)),
    graveyard=lambda p: [(p.at([(-4, 6), (-4, -3), (-2, -6), (2, -6), (4, -3), (4, 6)], x, y, s, 1, tones=STONE), p.line([(x, y - 3), (x, y + 2)], 3), p.line([(x - 1, y - 1), (x + 1, y - 1)], 3)) for x, y, s in ((8, 10, .8), (23, 10, .8), (16, 14, 1), (7, 23, 1.1), (24, 23, 1.1))],
    grasp=lambda p: (p.ring(16, 26, 12, 3, 1, 2), p.hand(16, 16, 1.1, 1), p.ring(16, 20, 8, 2, 3, 2, 0, 360)),
    long=lambda p: (p.crescent(14, 15, 11, 6, -3, 3), p.ghost(19, 19, .75, 1, RED), p.spark(25, 6), p.spark(5, 27)),
    feast=lambda p: (p.ghost(14, 15, 1.15, 1, RED), p.at([(-4, 0), (4, 0), (2, 3), (-2, 3)], 14, 16, 1, 0, flat=True, tones=INK), healed(p)),
    vampires=lambda p: (p.bat(16, 10, 1.05, 2), p.fangs(16, 21, .8), p.at([(0, -3), (2, 1), (0, 3), (-2, 1)], 12, 28, 1, 1, tones=RED), p.at([(0, -3), (2, 1), (0, 3), (-2, 1)], 20, 27, 1, 1, tones=RED)),
    swarm=lambda p: (p.burst(16, 16, 4, 9, 8, 0), [p.bat(x, y, s, v) for x, y, s, v in ((9, 8, .5, 2), (23, 8, .5, 1), (16, 16, .7, 3), (8, 24, .5, 1), (24, 24, .5, 2))]),
    campaign=lambda p: (p.line([(7, 3), (7, 28)], 1, 2, tones=WOOD), p.at([(0, 0), (17, 0), (13, 7), (17, 14), (0, 14)], 9, 5, 1, 1), p.skull(15, 12, .5, 3), soon(p)),
    charge=lambda p: ([p.sword(x, y, .85, 62, 3) for x, y in ((12, 9), (18, 16), (12, 23))], p.wind((1, 15, 6), (1, 27, 4))),
    pact=lambda p: (p.at([(-9, -11), (9, -11), (9, 11), (-9, 11)], 15, 15, 1, 2, tones=BONE), [p.line([(9, y), (21, y)], 0, tones=WOOD) for y in (8, 11, 14)], p.line([(9, 17), (15, 17)], 0, tones=WOOD), p.ball(12, 22, 3, 1, tones=RED), soon(p)),
    wrath=lambda p: (p.at([(-3, -3), (-7, -6), (-8, -14), (-3, -10), (3, -10), (8, -14), (7, -6), (3, -3)], 16, 18, 1, 1), p.at([(-8, -6), (8, -6), (7, 3), (3, 10), (-3, 10), (-7, 3)], 16, 17, 1, 0), p.at([(-6, -3), (-1, 0), (-5, 1)], 16, 17, 1, 2, flat=True, tones=RED), p.at([(6, -3), (1, 0), (5, 1)], 16, 17, 1, 2, flat=True, tones=RED), p.line([(13, 23), (19, 23)], 2, tones=RED)),
    shade=lambda p: (p.person(20, 16, 1.25, 0), p.person(12, 16, 1.25, 2)),
    harvest=lambda p: (p.line([(9, 28), (19, 5)], 1, 2, tones=WOOD), p.crescent(15, 14, 11, 2, 5, 2, tones=STEEL), p.ghost(24, 23, .5, 3, INK)),
    crown=lambda p: (p.crown(16, 15, 1.25), p.wind((6, 26, 20), (9, 28, 14), level=1)),
    king=lambda p: (p.at([(-10, 12), (-10, -6), (-6, -14), (0, -9), (6, -14), (10, -6), (10, 12)], 16, 17, 1, 0), p.skull(16, 17, .95, 2, eyes=RED), p.crown(16, 7, .75)))

fruit("goddy",
    impact=lambda p: (p.ring(16, 24, 13, 5, 1, 2), p.ring(16, 24, 7, 2, 2), p.spear(16, 13, .95, 180), p.spark(6, 14), p.spark(26, 14)),
    twice=lambda p: (p.spear(11, 17, 1.05, 30, 1), p.spear(20, 16, 1.1, 30, 3)),
    fourth=lambda p: [p.arrow(x, 3 + d, x, 24 + d, 1 + i % 3, 2, 4) for i, (x, d) in enumerate(((5, 0), (12, 4), (19, 0), (26, 4)))],
    weight=lambda p: (p.at([(-7, -4), (7, -4), (11, 9), (-11, 9)], 16, 18, 1, 1), p.ring(16, 11, 4, 4, 2, 2), p.star(16, 21, 5, 4), p.line([(4, 29), (27, 29)], 2)),
    blast=lambda p: (p.burst(16, 20, 5, 11, 8, 1), p.burst(16, 20, 3, 6, 8, 3, .3), [p.spear(x, 9, .6, 180) for x in (6, 16, 26)]),
    tribute=lambda p: ([p.ring(x, 7, 4, 3, 2, 2) for x in (7, 16)], p.spear(8, 16, .7, 180), p.spear(16, 18, .8, 180), soon(p)),
    mark=lambda p: (p.target(16, 16, 11, 1), p.star(16, 16, 9, 3), p.ball(16, 16, 2, 4, flat=True)),
    aegis=lambda p: (p.ring(16, 15, 13, 13, 3), p.shield(16, 16, 1, 2), p.star(16, 14, 5, 4)),
    dashes=lambda p: (p.wing(13, 15, 1, 1, 2), p.wind((3, 9, 7), (2, 13, 8), (2, 17, 8), (2, 21, 8), (3, 25, 7))),
    plumes=lambda p: [p.feather(16 + 8 * math.sin(math.radians(t)), 16 - 8 * math.cos(math.radians(t)), .62, t, 2 + i % 2) for i, t in enumerate(range(0, 360, 60))],
    vigil=lambda p: (p.wing(17, 15, .7, 1, 2), p.wing(13, 15, .7, -1, 2), p.at([(-3, -3), (3, -3), (5, 11), (-5, 11)], 15, 15, 1, 2), p.ball(15, 9, 3, 3), p.ring(15, 4, 4, 1, 3), soon(p)),
    hymn=lambda p: (p.wing(19, 20, .7, 1, 1), p.wing(12, 20, .7, -1, 1), p.note(16, 15, 1.1, 2, True)),
    palm=lambda p: (p.ring(16, 26, 13, 3, 1, 2), p.hand(16, 14, 1.05, 2), p.star(16, 17, 4, 4)),
    awe=lambda p: (p.eye(16, 20, 1.1, 2), [p.star(x, y, 4, 3) for x, y in ((6, 8), (16, 5), (26, 8))]),
    wings=lambda p: (p.wing(17, 18, 1, 1, 2), p.wing(14, 18, 1, -1, 2)),
    ascension=lambda p: (p.at([(-3, 0), (3, 0), (11, 15), (-11, 15)], 16, 15, 1, 0), p.wing(18, 13, .65, 1, 2), p.wing(13, 13, .65, -1, 2), p.arrow(16, 27, 16, 3, 3, 3, 6)),
    throne=lambda p: (p.at([(-7, -12), (0, -15), (7, -12), (7, 4), (-7, 4)], 16, 17, 1, 1), p.box(11, 9, 10, 9, 1, flat=True, tones=RED), p.box(6, 18, 20, 4, 2), p.box(6, 22, 4, 7, 1), p.box(22, 22, 4, 7, 1), p.star(16, 5, 3, 4)),
    grace=lambda p: (p.burst(16, 17, 9, 14, 12, 0), p.heart(16, 18, 1, 1, GOLD), p.ring(16, 5, 7, 2, 3, 2)))

fruit("nita",
    charge=lambda p: (p.burst(15, 16, 7, 12, 8, 1, .2), p.ball(15, 16, 7, 1, tones=RED), p.ball(13, 14, 2, 3, flat=True, tones=RED), soon(p)),
    thrift=lambda p: (p.ring(16, 16, 12, 12, 0), p.ball(16, 16, 5, 1, tones=RED), p.ball(15, 15, 1, 4, flat=True), [p.arrow(x, y, 16 + (x - 16) * .55, 16 + (y - 16) * .55, 2, 1, 3) for x, y in ((3, 3), (29, 3), (3, 29), (29, 29))]),
    nova=lambda p: (p.ring(16, 16, 14, 14, 1, 2), p.burst(16, 16, 5, 13, 8, 2), p.star(16, 16, 9, 2, tones=GOLD), p.ball(16, 16, 3, 4, flat=True)),
    fist=lambda p: (p.spiral(16, 16, 14, 1, 2, 1.1, 0, 2), p.fist(16, 15, .95, 2)),
    timing=lambda p: (p.shield(14, 15, 1.05, 1, tones=GOLD), p.clock(22, 22, 7)),
    absorb=lambda p: (p.shield(16, 16, 1.15, 1), p.energy(16, 15, 5, 2), [p.spark(x, y) for x, y in ((3, 6), (28, 7), (4, 26), (28, 26))]),
    stars=lambda p: (p.line([(5, 22), (10, 10), (17, 15), (23, 5)], 1), p.line([(17, 15), (20, 23)], 1), [p.star(x, y, r, 2, tones=GOLD) for x, y, r in ((5, 22, 4), (10, 10, 4), (17, 15, 5), (22, 6, 4))], soon(p)),
    fate=lambda p: (p.ring(16, 16, 12, 12, 1, 3, tones=GOLD), [p.line([(16, 16), (round(16 + 11 * math.cos(a)), round(16 + 11 * math.sin(a)))], 1, tones=GOLD) for a in (.4, 1.45, 2.5, 3.54, 4.6, 5.6)], [p.leaf(16 + 4 * a, 16 + 4 * b, .45, t, 1, tones=GREEN) for a, b, t in ((0, -1, 0), (1, 0, 90), (0, 1, 180), (-1, 0, 270))]),
    pull=lambda p: (p.spiral(16, 16, 15, 1, 2, .8, 0, 4), p.ball(16, 16, 6, 1, tones=BLUE), p.ball(14, 14, 2, 4, flat=True)),
    crush=lambda p: (p.ball(16, 16, 7, 1, tones=BLUE), p.line([(13, 11), (16, 15), (14, 18), (18, 22)], 3), p.at([(-12, -2), (12, -2), (8, 3), (-8, 3)], 16, 5, 1, 2), p.at([(-8, -3), (8, -3), (12, 2), (-12, 2)], 16, 27, 1, 2)),
    crater=lambda p: (p.ring(16, 24, 13, 5, 1, 2), p.ring(16, 24, 8, 3, 0, 3), p.at([(0, 12), (4, 2), (2, -12), (-2, -12), (-4, 2)], 16, 12, 1, 3), p.spark(6, 13), p.spark(26, 13)),
    trail=lambda p: (p.line([(3, 20), (10, 16), (18, 8)], 1, 3), p.line([(5, 24), (13, 19), (20, 10)], 2), p.star(22, 8, 7, 3), p.spark(6, 12), p.spark(12, 8), soon(p)),
    final=lambda p: (p.ring(16, 16, 13, 6, 1, 2), p.star(16, 16, 13, 2, tones=GOLD), p.ball(16, 16, 5, 0, tones=INK), p.ring(16, 16, 5, 5, 4)),
    feast=lambda p: ([p.star(x, y, 5, 2, tones=GOLD) for x, y in ((6, 8), (16, 5), (26, 8))], [p.line([(a, b), (c, d)], 2) for a, b, c, d in ((8, 12, 12, 16), (16, 10, 16, 14), (24, 12, 20, 16))], p.heart(16, 22, .8)),
    comet=lambda p: (p.comet(20, 20, 6, 17, 2), p.spark(25, 7), p.spark(7, 25)),
    orbit=lambda p: (p.ring(16, 16, 14, 6, 1, 2), p.ring(16, 16, 6, 14, 1, 2), p.planet(16, 16, 5, 2, False, tones=GOLD), p.ball(28, 13, 2, 3), p.ball(11, 27, 2, 3)),
    gravity=lambda p: (p.spiral(16, 16, 14, 1, 3, 1, .5, 3), p.ball(16, 16, 4, 0, tones=INK), p.ring(16, 16, 4, 4, 3)),
    horizon=lambda p: (p.ball(16, 16, 9, 0, tones=INK), p.ring(16, 16, 10, 10, 2, 2, tones=GOLD), p.ring(16, 16, 15, 4, 2, 2, 0, 180, tones=GOLD), p.line([(10, 20), (22, 20)], 3), p.spark(5, 6), p.spark(26, 27)))

fruit("zyra",
    steady=lambda p: (p.ring(15, 15, 12, 12, 1, 2), p.at([(0, -10), (3, 0), (-3, 0)], 15, 15, 1, 1, 25, tones=RED), p.at([(0, 10), (3, 0), (-3, 0)], 15, 15, 1, 3, 25), soon(p)),
    spirit=lambda p: (p.ring(16, 14, 14, 12, 1, 2), p.fist(16, 14, .9, 2), p.heart(16, 26, .45)),
    last=lambda p: (p.burst(18, 16, 9, 14, 9, 0), p.fist(18, 15, 1.05, 3), p.wind((1, 11, 6), (1, 16, 5), (1, 21, 6))),
    tireless=lambda p: (p.fist(9, 9, .55, 1), p.fist(20, 11, .6, 2), p.fist(10, 22, .65, 3), soon(p)),
    reach=lambda p: (p.at([(-13, -3), (4, -3), (4, -8), (8, -8), (9, 5), (-13, 4)], 15, 14, 1, 2), p.arrow(4, 25, 28, 25, 3, 2, 4)),
    twice=lambda p: (p.boot(12, 11, .75, 1), p.boot(18, 20, .75, 2)),
    wide=lambda p: [p.ring(4, 16, r, r, 3 - i, 3, 300, 60) for i, r in enumerate((6, 12, 18, 24))],
    shaken=lambda p: (p.person(16, 16, 1.1, 3), [p.ring(16, 15, r, r, 2 - i, 2, a, a + 80) for i, r in enumerate((10, 14)) for a in (-40, 140)]),
    epicenter=lambda p: (p.ring(16, 21, 14, 7, 0, 2), p.ring(16, 21, 9, 4, 1, 2), p.ball(16, 21, 3, 3), p.arrow(16, 2, 16, 18, 3, 3, 5)),
    stone=lambda p: (p.shield(16, 16, 1.15, 1, tones=STONE), p.line([(9, 9), (13, 13), (11, 18), (16, 22)], 0, tones=INK), p.line([(22, 8), (18, 12), (21, 17)], 0, tones=INK), p.fist(16, 16, .5, 2)),
    crater=lambda p: (p.at([(-14, -3), (-8, -5), (-4, -2), (4, -2), (8, -5), (14, -3), (8, 8), (-8, 8)], 16, 20, 1, 0, tones=WOOD), p.line([(8, 21), (12, 25)], 2), p.line([(24, 21), (20, 25)], 2), p.at([(0, 11), (6, 0), (3, -10), (-3, -10), (-6, 0)], 16, 12, 1, 2), p.box(5, 9, 3, 3, 2, tones=WOOD), p.box(25, 7, 3, 3, 2, tones=WOOD)),
    rush=lambda p: (p.heart(16, 16, 1.15), p.line([(3, 16), (10, 16), (13, 9), (17, 22), (20, 16), (28, 16)], 4, 1)),
    charge=lambda p: (p.fist(20, 16, 1, 2), p.wind((1, 8, 9), (1, 13, 7), (1, 18, 7), (1, 23, 9), level=3)),
    adrenaline=lambda p: (p.at([(-3, -8), (3, -8), (3, 5), (-3, 5)], 16, 16, 1.1, 3, 45), p.at([(-2, -1), (2, -1), (2, 4), (-2, 4)], 16, 16, 1.1, 2, 45, flat=True), p.line([(12, 20), (5, 27)], 3), p.at([(-5, -9), (5, -9), (5, -8), (-5, -8)], 16, 16, 1.1, 2, 45), p.line([(23, 9), (26, 6)], 3, 2), p.bolt(8, 9, .6, 3), p.bolt(25, 23, .6, 3)),
    quake=lambda p: (p.at([(-14, -4), (-3, -4), (0, 1), (-3, 5), (0, 11), (-14, 11)], 16, 17, 1, 1, tones=WOOD), p.at([(14, -7), (1, -7), (4, -1), (1, 3), (4, 11), (14, 11)], 16, 17, 1, 1, tones=WOOD), p.line([(17, 10), (19, 16), (16, 20), (18, 27)], 3, 2), p.burst(17, 7, 2, 6, 6, 3)),
    knockout=lambda p: ([p.star(16 + 12 * math.cos(a), 9 + 5 * math.sin(a), 4, 2, 5, tones=GOLD) for a in (3.5, 4.7, 5.9, .9, 2.2)], p.skull(16, 20, .95, 2)))

fruit("atsu",
    walls=lambda p: ([p.box(x, y, 6, 4, 1, tones=STONE) for x, y in ((21, 3), (24, 8), (21, 13), (24, 18), (21, 23))], p.person(15, 16, .95, 3), p.burst(21, 15, 2, 6, 6, 3), p.arrow(2, 16, 9, 16, 2, 2, 4)),
    twice=lambda p: (p.arrow(16, 9, 29, 9, 3, 3, 6), p.arrow(16, 9, 3, 9, 3, 3, 6), p.arrow(3, 22, 14, 22, 1, 3, 6), p.arrow(29, 22, 18, 22, 1, 3, 6)),
    collapse=lambda p: (p.ring(16, 16, 13, 13, 1, 2), p.ball(16, 16, 4, 0, tones=INK), p.ring(16, 16, 4, 4, 3), [p.arrow(16 + 12 * a, 16 + 12 * b, 16 + 5 * a, 16 + 5 * b, 2, 2, 4) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]),
    feed=lambda p: (p.spiral(16, 16, 14, 1, 2, 1, .2, 2), p.star(16, 16, 9, 2, 5), p.bolt(16, 16, .45, 4, flat=True)),
    bubble=lambda p: (p.ring(16, 16, 12, 12, 2, 2), p.ring(16, 16, 14, 14, 0), p.person(16, 17, .75, 3), p.line([(8, 11), (11, 8)], 4, 2)),
    swap=lambda p: (p.person(8, 15, .8, 3), p.person(23, 15, .8, 1), p.arrow(10, 4, 23, 4, 2, 1, 3), p.arrow(18, 27, 7, 27, 2, 1, 3), soon(p)),
    dive=lambda p: (p.line([(16, 2), (16, 14)], 1, 7), p.line([(16, 2), (16, 14)], 3, 3), p.star(16, 18, 9, 3, 5), p.ring(16, 27, 12, 2, 1)),
    drift=lambda p: (p.feather(14, 14, 1.05, 35, 3), p.wind((3, 24, 9), (5, 28, 8)), soon(p)),
    supernova=lambda p: (p.ring(16, 16, 14, 14, 0, 2), p.burst(16, 16, 6, 14, 10, 1), p.burst(16, 16, 4, 9, 8, 3, .2), p.ball(16, 16, 3, 4, flat=True)),
    quarry=lambda p: (p.ball(10, 20, 6, 1, tones=STONE), p.ball(22, 17, 5, 1, tones=STONE), p.ball(15, 9, 4, 2, tones=STONE), p.feather(25, 7, .5, 35, 3), p.wind((5, 29, 9), (18, 25, 8))),
    shower=lambda p: (p.comet(12, 11, 3, 9, 1), p.comet(25, 14, 3, 10, 1), p.comet(16, 24, 5, 14, 2)),
    moon=lambda p: (p.ball(16, 16, 12, 3), [p.ball(x, y, r, 2, flat=True) for x, y, r in ((11, 12, 3), (20, 10, 2), (19, 20, 4), (10, 21, 2))]),
    weightless=lambda p: (p.person(16, 13, 1, 3), p.ring(16, 27, 11, 3, 1, 2), p.arrow(5, 23, 5, 9, 2, 1, 3), p.arrow(27, 23, 27, 9, 2, 1, 3)),
    float=lambda p: (p.wing(17, 14, .75, 1, 2), p.wing(14, 14, .75, -1, 2), p.person(16, 17, .9, 3)),
    mass=lambda p: (p.planet(16, 13, 9, 1), p.arrow(16, 20, 16, 30, 3, 2, 4)),
    pressure=lambda p: (p.person(16, 22, .75, 3), [p.arrow(x, 2, x, 13 - abs(x - 16) // 4, 2, 3, 5) for x in (6, 16, 26)], p.line([(3, 30), (28, 30)], 1)))

def goblin(p, x, y, s=1.0):
    p.leaf(x - 4 * s, y - 9 * s, .5 * s, -50, 2, tones=GREEN); p.leaf(x + 4 * s, y - 9 * s, .5 * s, 50, 2, tones=GREEN)
    p.at([(-13, -2), (-7, -4), (-5, -6), (5, -6), (7, -4), (13, -2), (7, 2), (4, 7), (-4, 7), (-7, 2)], x, y, s, 1, tones=TEAL)
    for a in (-3, 3): p.ball(x + a * s, y, max(1, 1.4 * s), 0, flat=True, tones=INK)

def titan(p, x, y, s=1.0):
    p.at([(-8, -6), (8, -6), (9, 6), (6, 9), (-6, 9), (-9, 6)], x, y, s, 1, tones=WOOD)
    for a in (-1, 1): p.at([(a * 5, -6), (a * 7, -11), (a * 10, -12), (a * 8, -9), (a * 8, -6)], x, y, s, 1, tones=WOOD); p.ball(x + a * 4 * s, y - 1 * s, 1.6 * s, 2, flat=True, tones=GOLD)
    p.line([(round(x - 4 * s), round(y + 5 * s)), (round(x + 4 * s), round(y + 5 * s))], 0, tones=INK); p.at([(-7, -9), (0, -11), (7, -9), (7, -6), (-7, -6)], x, y, s, 1, tones=GREEN)

fruit("vita",
    hunt=lambda p: (p.target(16, 16, 11, 1), goblin(p, 16, 17, .75)),
    stubborn=lambda p: (goblin(p, 14, 18, .9), p.arrow(26, 27, 26, 5, 3, 3, 5)),
    nectar=lambda p: (p.flower(13, 12, 10, 6), p.at([(0, -7), (4, 1), (3, 5), (0, 6), (-3, 5), (-4, 1)], 23, 22, 1, 2, tones=GOLD), p.cross(8, 25, .5, 2, tones=GREEN)),
    fangs=lambda p: ([p.at([(0, -12), (5, -4), (0, 1), (-5, -4)], 16, 11, .9, 1 + i % 2, t, tones=("8a2a5a", "d85a90", "ffa0c4", "ffe4ee")) for i, t in enumerate((-100, 100, -50, 50, 0))], p.at([(-9, 0), (9, 0), (6, 4), (-6, 4)], 16, 13, 1, 0, tones=RED), [p.at([(-2, 0), (2, 0), (0, 9)], x, 15, 1, 2, tones=BONE) for x in (10, 22)], [p.at([(-2, 0), (2, 0), (0, 5)], x, 16, 1, 2, tones=BONE) for x in (14, 18)]),
    spores=lambda p: (p.burst(16, 13, 8, 14, 9, 0), p.mushroom(16, 17, 1), [p.dot(x, y, 2) for x, y in ((4, 20), (27, 21), (6, 27), (24, 27))]),
    compost=lambda p: (p.cloud(16, 16, 1), p.cross(16, 16, .7, 3), p.mushroom(7, 25, .45), p.mushroom(25, 25, .45)),
    fist=lambda p: (p.fist(16, 14, 1.1, 1, tones=WOOD), p.line([(5, 29), (10, 24), (11, 28), (16, 25), (21, 28), (26, 24), (27, 29)], 1, 2), p.leaf(25, 7, .45, 40)),
    sap=lambda p: (p.at([(-5, -13), (5, -13), (5, 13), (8, 15), (-8, 15), (-5, 13)], 11, 15, 1, 1, tones=WOOD), p.ball(11, 12, 3, 0, tones=WOOD), p.at([(0, -8), (4, 1), (3, 5), (0, 6), (-3, 5), (-4, 1)], 20, 14, .9, 2, tones=GOLD), p.heart(24, 25, .5)),
    grove=lambda p: [(p.at([(-2, 0), (-2, -h), (1, -h - 4), (2, -h), (2, 0)], x, 28, 1, v), [p.line([(x - 2, y), (x + 1, y)], 0) for y in range(28 - 5, 28 - h, -5)]) for x, h, v in ((5, 10, 1), (11, 16, 2), (17, 21, 3), (23, 15, 2), (28, 9, 1))],
    rest=lambda p: (p.ring(16, 23, 13, 6, 1, 3), [(p.box(x, 7 if x in (6, 24) else 4, 3, 15, 2), p.line([(x, 12), (x + 2, 12)], 0)) for x in (6, 12, 18, 24)], p.cross(16, 23, .7, 3)),
    giant=lambda p: (titan(p, 16, 12, .8), p.fist(7, 23, .55, 1, tones=WOOD), p.fist(25, 23, .55, 1, tones=WOOD)),
    garden=lambda p: (titan(p, 16, 18, 1), p.flower(7, 7, 5, 5), p.flower(24, 7, 5, 5, tones=("8a2a5a", "d85a90", "ffa0c4", "ffe4ee")), p.flower(16, 5, 4, 5, tones=GOLD, middle=RED)),
    bloom=lambda p: (p.line([(16, 14), (16, 29)], 1, 2), p.leaf(10, 24, .55, -60), p.leaf(22, 24, .55, 60), p.flower(16, 11, 10, 7, tones=("8a2a5a", "d85a90", "ffa0c4", "ffe4ee"))),
    cycle=lambda p: ([p.leaf(16 + 9 * math.cos(a), 16 + 9 * math.sin(a), .75, math.degrees(a) + 180, 1 + i % 2) for i, a in enumerate((0, 2.09, 4.19))], p.heart(16, 17, .55)),
    thorn=lambda p: (p.ring(16, 16, 9, 9, 1, 3), [p.at([(-2.5, 2), (2.5, 2), (0, -6)], 16 + 10 * math.sin(math.radians(t)), 16 - 10 * math.cos(math.radians(t)), 1, 3, t) for t in range(0, 360, 60)], p.leaf(16, 16, .5, 30)),
    roots=lambda p: (p.box(13, 2, 6, 13, 1, tones=WOOD), [p.line([(16, 13), (a, 18), (b, 23), (c, 29)], 1 + i % 2, 2, tones=WOOD, cut=True) for i, (a, b, c) in enumerate(((8, 7, 3), (12, 11, 10), (19, 20, 21), (24, 25, 28)))], p.line([(2, 14), (12, 14)], 1, 2), p.line([(20, 14), (29, 14)], 1, 2), p.leaf(23, 8, .5, 50)))

fruit("sonna",
    chord=lambda p: (p.note(13, 16, 1.1, 2, True), [p.ring(20, 15, r, r, 2 - i, 2, -50, 50) for i, r in enumerate((6, 9))]),
    allegro=lambda p: (p.wind((2, 10, 6), (2, 15, 5), (2, 20, 4)), p.note(16, 15, 1.1, 2), soon(p)),
    quartet=lambda p: (p.burst(16, 16, 8, 15, 9, 0), p.burst(16, 16, 6, 11, 9, 1, .35), p.note(16, 16, .85, 3, True)),
    applause=lambda p: (p.hand(11, 18, .8, 2, tones=BONE), p.hand(20, 17, .8, 3, tones=BONE), p.bolt(6, 6, .5, 2), p.bolt(26, 6, .5, 2), p.bolt(16, 5, .5, 3)),
    hook=lambda p: ([p.ring(5 + 5 * i, 27 - 5 * i, 3, 3, 1 + i % 2, 2) for i in range(3)], p.at([(-2, 9), (2, 9), (2, -3), (7, -1), (6, 4), (10, -2), (5, -8), (-2, -7)], 17, 13, 1.1, 3, tones=STEEL)),
    twice=lambda p: [([p.ring(x + 4 * i, y - 4 * i, 2, 2, v, 1) for i in range(4)], p.at([(-2, 4), (2, 4), (3, -2), (0, -8), (-3, -2)], x + 17, y - 17, .9, 3, 45, tones=STEEL)) for x, y, v in ((3, 21, 1), (11, 28, 2))],
    crescendo=lambda p: ([p.box(3 + 5 * i, 21 - 3 * i, 4, 7 + 3 * i, min(3, i)) for i in range(5)], p.burst(24, 7, 2, 5, 6, 3)),
    march=lambda p: (p.shield(16, 16, 1.2, 0), p.drum(16, 17, .7), p.line([(5, 4), (13, 12)], 3, 2, tones=WOOD), p.line([(27, 4), (19, 12)], 3, 2, tones=WOOD)),
    encore=lambda p: (cut(p, 17, 15, 12, 3), p.cloud(11, 22, 1, tones=STONE), p.spark(5, 7)),
    curtain=lambda p: (p.box(3, 4, 26, 3, 2), [p.at([(0, 0), (4, 0), (4, 20 - i % 2), (0, 20 - i % 2)], x, 7, 1, 1 + i % 2, tones=RED) for i, x in enumerate((3, 7, 21, 25))], p.at([(0, -4), (0, 9), (-4, 9)], 13, 12, 1, 0, tones=RED), soon(p)),
    finale=lambda p: (p.ring(16, 25, 13, 4, 1, 2), p.crescent(16, 10, 9, 0, -5, 3), [p.line([(a, b), (c, d)], 2, tones=RED) for a, b, c, d in ((5, 22, 3, 16), (10, 23, 9, 20), (22, 23, 23, 20), (27, 22, 29, 16))], p.burst(16, 25, 2, 5, 6, 3)),
    festival=lambda p: ([(p.ring(x, y, 7, 7, 0, tones=t), [p.line([(round(x + 3 * math.cos(a)), round(y + 3 * math.sin(a))), (round(x + 6 * math.cos(a)), round(y + 6 * math.sin(a)))], 2, tones=t) for a in [i * math.pi / 4 for i in range(8)]], p.dot(x, y, 4)) for x, y, t in ((9, 10, RED), (22, 9, GOLD), (11, 23, BLUE))], soon(p)),
    magnet=lambda p: (p.spiral(16, 16, 14, 1, 2, 1, .4, 3), p.ball(16, 16, 5, 0, tones=STONE), p.line([(18, 12), (21, 9)], 2, 2), p.spark(22, 8)),
    ovation=lambda p: (p.at([(0, -4), (3, 0), (0, 4), (-3, 0)], 16, 29, 1, 1, tones=GREEN), p.line([(16, 17), (16, 29)], 1, 2, tones=GREEN), p.leaf(20, 24, .4, 50, tones=GREEN), p.ball(16, 11, 8, 1, tones=RED), p.spiral(16, 11, 6, 3, 1, 1.7, 0, 1, tones=RED), p.heart(26, 24, .4), p.heart(6, 24, .4)),
    tempo=lambda p: (p.at([(-4, -12), (4, -12), (9, 12), (-9, 12)], 16, 16, 1, 1, tones=WOOD), p.at([(-2, -9), (2, -9), (5, 6), (-5, 6)], 16, 16, 1, 0, flat=True, tones=WOOD), p.line([(16, 23), (23, 5)], 3, 2), p.ball(21, 11, 2, 2)),
    presto=lambda p: (p.wind((1, 8, 9), (1, 14, 8), (1, 20, 7), (1, 26, 8)), p.note(19, 16, 1.3, 2, True)),
    volume=lambda p: (p.at([(-13, -4), (-8, -4), (-1, -10), (-1, 10), (-8, 4), (-13, 4)], 16, 16, 1, 2), [p.ring(14, 16, r, r, 3 - i, 2, -45, 45) for i, r in enumerate((6, 10, 14))]),
    fortissimo=lambda p: (p.burst(16, 16, 10, 15, 11, 0, .2), [p.line([(x + 6, 9), (x + 4, 8), (x + 3, 10), (x, 24), (x - 2, 25)], 3, 2, cut=True) for x in (9, 17)], p.line([(8, 15), (26, 15)], 3, 2)))

def dome(p, x, y, r, level=1):
    p.ring(x, y, r, r, level, 2, 180, 360); p.ring(x, y, r - 4, r - 3, max(0, level - 1), 1, 180, 360); p.line([(x - r, y), (x + r, y)], level + 1, 2)

def block(p, x, y, s=1.0, level=2, **more):
    p.at([(0, -8), (8, -4), (0, 0), (-8, -4)], x, y, s, level + 1, flat=True, cut=True, **more); p.at([(-8, -3), (0, 1), (0, 9), (-8, 5)], x, y, s, level, flat=True, cut=True, **more); p.at([(8, -3), (1, 1), (1, 9), (8, 5)], x, y, s, level - 1, flat=True, **more)

fruit("ope",
    cheap=lambda p: (dome(p, 16, 22, 13, 2), p.feather(16, 16, .75, 30, 3)),
    shelter=lambda p: (dome(p, 16, 25, 14, 1), p.shield(16, 17, .8, 2)),
    islands=lambda p: [p.island(x, y, s) for x, y, s in ((9, 7, .5), (23, 7, .5), (6, 16, .45), (26, 16, .45), (10, 25, .55), (22, 25, .55))],
    weight=lambda p: (p.island(16, 11, 1.1), p.arrow(7, 20, 7, 29, 2, 2, 4), p.arrow(25, 20, 25, 29, 2, 2, 4), p.arrow(16, 22, 16, 30, 3, 2, 4)),
    twice=lambda p: (block(p, 9, 16, .7, 2), block(p, 23, 16, .7, 1), p.arrow(6, 6, 26, 6, 3, 2, 4), p.arrow(26, 27, 6, 27, 3, 2, 4)),
    dizzy=lambda p: (p.ball(16, 20, 8, 2), p.spiral(13, 19, 3, 0, 1, 1.3, tones=INK), p.spiral(19, 19, 3, 0, 1, 1.3, tones=INK), p.line([(14, 25), (18, 25)], 0, tones=INK), p.ring(16, 8, 11, 3, 2), [p.star(x, y, 3, 2, tones=GOLD) for x, y in ((6, 7), (16, 10), (26, 7))]),
    fourth=lambda p: [p.at([(0, -14), (2, 0), (0, 14), (-2, 0)], 6 + 6.5 * i, 16, 1, i, 24) for i in range(4)],
    clean=lambda p: (p.at([(-9, -9), (9, -9), (-9, 9)], 14, 14, 1, 1), p.at([(9, -6), (9, 9), (-6, 9)], 18, 18, 1, 2), p.line([(3, 29), (29, 3)], 4), p.energy(24, 24, 5, 2)),
    grab=lambda p: (p.hand(16, 17, .95, 2), [block(p, x, y, .3, 1) for x, y in ((4, 8), (12, 3), (21, 3), (28, 9), (28, 20), (4, 22))]),
    throw=lambda p: (p.hand(8, 18, .65, 2), p.wind((11, 8, 6), (13, 13, 5)), block(p, 22, 14, .8, 2), p.arrow(14, 26, 29, 26, 3, 2, 4)),
    still=lambda p: (p.ring(15, 15, 12, 12, 1, 2), p.box(10, 9, 4, 12, 3), p.box(17, 9, 4, 12, 3), soon(p)),
    echo=lambda p: ([p.ring(16, 16, r, r, v, 2) for r, v in ((14, 0), (10, 1), (6, 2))], p.star(16, 16, 6, 4)),
    finish=lambda p: (p.skull(16, 16, .95, 2), p.box(2, 15, 28, 1, 4, flat=True), p.at([(0, -3), (5, 0), (0, 3)], 25, 15, 1, 3)),
    recover=lambda p: (p.at([(-8, -8), (8, -8), (8, 9), (-8, 9)], 16, 18, 1.1, 2), p.at([(-4, -12), (4, -12), (4, -9), (-4, -9)], 16, 18, 1.1, 1), p.cross(16, 19, 1, 1, tones=RED)),
    calm=lambda p: (dome(p, 16, 24, 13, 2), p.at([(-6, 5), (-3, 0), (3, 0), (6, 5)], 16, 17, 1, 2), p.ball(16, 13, 3, 3), p.line([(4, 28), (27, 28)], 0)),
    presence=lambda p: (p.at([(-7, 11), (-7, 5), (-10, 2), (-8, -2), (-7, -9), (0, -13), (7, -11), (10, -4), (8, 3), (5, 6), (5, 11)], 16, 18, 1, 1), p.spiral(17, 12, 6, 3, 2, 1.3)),
    scalpel=lambda p: (p.at([(-2, 0), (2, 0), (2, 13), (-2, 13)], 16, 16, 1, 1, 40), p.at([(-2, 0), (2, 0), (2, -8), (-2, -15)], 16, 16, 1, 3, 40), p.line([(4, 12), (12, 4)], 2), p.spark(26, 25)),
    distance=lambda p: (p.person(6, 17, .7, 3), p.target(24, 16, 5, 1), p.arrow(10, 25, 21, 25, 3, 1, 3), [p.line([(x, 8), (x, 10)], 2) for x in range(5, 27, 3)], p.line([(5, 7), (26, 7)], 2)))

fruit("fryda",
    twice=lambda p: (p.film(4, 4, 15, 18, 1), p.film(13, 10, 15, 18, 2), p.person(20, 19, .55, 4)),
    kick=lambda p: (p.boot(17, 13, .95, 2), p.wind((1, 9, 8), (1, 14, 8), (1, 19, 8)), p.burst(26, 25, 2, 5, 6, 3)),
    final=lambda p: (p.film(5, 5, 22, 22, 1), p.fist(16, 16, .6, 3), p.spark(28, 4), p.spark(4, 28)),
    focus=lambda p: (p.eye(16, 16, 1, 3), [p.line(w, 2, 2) for w in ([(3, 9), (3, 3), (9, 3)], [(22, 3), (28, 3), (28, 9)], [(3, 22), (3, 28), (9, 28)], [(22, 28), (28, 28), (28, 22)])]),
    shatter=lambda p: (p.film(5, 3, 22, 26, 1), p.line([(8, 6), (14, 13), (12, 18), (19, 22), (17, 28)], 4), p.line([(14, 13), (21, 9), (26, 4)], 4), p.line([(19, 22), (25, 19)], 4)),
    weary=lambda p: (p.burst(16, 16, 9, 14, 12, 0), p.ball(16, 16, 9, 3), p.person(16, 17, .7, 1)),
    guard=lambda p: (p.shield(9, 15, .7, 0), p.shield(14, 15, .9, 1), p.shield(20, 15, 1.1, 2), soon(p)),
    replay=lambda p: (p.ring(15, 15, 11, 11, 2, 3, 300, 220), p.at([(0, -6), (0, 6), (-7, 0)], 11, 5, .9, 3), p.at([(-3, -5), (5, 0), (-3, 5)], 15, 15, 1, 3), soon(p)),
    punch=lambda p: (p.at([(13, -11), (13, 11), (-12, 0)], 14, 16, -1, 0), p.fist(19, 15, .95, 3), p.wind((1, 7, 10), (1, 25, 10))),
    boom=lambda p: ([p.ring(11, 16, r * .6, r, 3 - i, 2) for i, r in enumerate((5, 9, 13))], p.at([(-9, -3), (4, -3), (10, 0), (4, 3), (-9, 3)], 19, 16, 1, 3)),
    eclipse=lambda p: (p.burst(16, 16, 11, 15, 14, 2), p.ball(16, 16, 10, 0), p.crescent(16, 16, 10, 3, -2, 4, 10), p.line([(18, 10), (15, 15), (19, 18), (16, 24)], 3)),
    moonlight=lambda p: (p.crescent(14, 14, 11, 6, -3, 3), p.heart(21, 21, .7), p.spark(24, 6)),
    motion=lambda p: [p.person(6 + 6.5 * i, 16, 1.05, i) for i in range(4)],
    flicker=lambda p: [p.at([(-5, -10), (5, 0), (-5, 10)], x, 16, 1, v) for x, v in ((8, 1), (17, 2), (26, 3))],
    still=lambda p: (p.at([(-12, -4), (12, -4), (12, 11), (-12, 11)], 16, 17, 1, 1), p.at([(-12, -3), (12, -3), (12, 0), (-12, 0)], 16, 10, 1, 2, -12), [p.line([(x, 10 - (x - 16) // 5), (x + 3, 7 - (x - 16) // 5)], 0, 2, tones=INK) for x in (6, 12, 18, 24)], p.box(8, 18, 16, 2, 3, flat=True), p.box(8, 23, 9, 2, 2, flat=True)),
    frozen=lambda p: (p.box(4, 9, 24, 18, 1), p.box(8, 5, 8, 4, 2), p.ball(16, 18, 7, 2), p.ball(16, 18, 4, 0), p.ball(15, 17, 1, 4, flat=True), p.star(25, 7, 6, 4)))

fruit("mastery",
    seed=lambda p: (p.leaf(11, 10, .6, -45, 2, tones=GREEN), p.leaf(21, 9, .7, 40, 2, tones=GREEN), p.line([(16, 13), (16, 20)], 1, 2, tones=GREEN), p.at([(0, -8), (5, -2), (5, 4), (0, 8), (-5, 4), (-5, -2)], 16, 21, .9, 1, tones=WOOD)),
    weapon=lambda p: (p.sword(16, 16, 1.05, 42), p.sword(16, 16, 1.05, -42)),
    body=lambda p: (p.at([(-11, -10), (-4, -10), (0, -6), (4, -10), (11, -10), (12, -3), (7, -2), (7, 11), (-7, 11), (-7, -2), (-12, -3)], 16, 16, 1, 2), p.line([(16, 11), (16, 25)], 1), p.line([(10, 17), (21, 17)], 1)),
    blade=lambda p: (cut(p, 15, 15, 13, 1, tones=RED), p.sword(16, 16, 1.1, 45)),
    hunter=lambda p: bow(p),
    mountain=lambda p: (p.at([(-15, 12), (-5, -6), (-1, 0), (5, -12), (15, 12)], 16, 16, 1, 1, tones=STONE), p.at([(1, -4), (5, -12), (9, -3), (6, -1), (4, -4)], 16, 16, 1, 3, flat=True), p.at([(-8, -1), (-5, -6), (-2, -1), (-5, 1)], 16, 16, 1, 3, flat=True)),
    wind=lambda p: [(p.line([(3, y), (x, y)], v, 2, tones=TEAL), p.ring(x, y - 3, 4, 3, v, 2, 230, 90, tones=TEAL)) for x, y, v in ((20, 11, 3), (24, 19, 2), (15, 27, 2))],
    blade_attack=lambda p: (p.line([(9, 29), (19, 7)], 1, 3, tones=WOOD), p.at([(-2, -6), (7, -9), (10, 0), (6, 7), (-1, 3)], 18, 12, 1.1, 2)),
    blade_swing=lambda p: (cut(p, 11, 18, 9, 0), cut(p, 15, 16, 11, 1), cut(p, 19, 14, 11, 3)),
    hunter_aim=lambda p: (p.target(16, 16, 11, 1), p.ball(16, 16, 2, 1, tones=RED)),
    hunter_draw=lambda p: (p.line([(12, 3), (19, 8), (21, 16), (19, 24), (12, 29)], 2, 3, tones=WOOD), p.line([(12, 3), (4, 16), (12, 29)], 3), p.arrow(4, 16, 28, 16, 3, 1, 4)),
    mountain_health=lambda p: p.heart(16, 16, 1.25),
    mountain_armor=lambda p: p.shield(16, 16, 1.2, 2),
    wind_speed=lambda p: (p.boot(18, 15, .95, 1, tones=WOOD), p.wind((1, 9, 9), (1, 15, 8), (1, 21, 8), level=3)),
    wind_nimble=lambda p: (p.person(22, 15, 1, 3), p.person(13, 15, 1, 1), p.person(6, 15, 1, 0), p.arrow(4, 28, 27, 28, 2, 1, 3, tones=TEAL)),
    strike_energy=lambda p: (p.sword(13, 14, 1, 42), p.ghost(23, 21, .65, 3, RED), p.bolt(6, 8, .5, 2, tones=GOLD)),
    spellblade=lambda p: (p.sword(16, 16, 1.15, 0, 2, tones=VIOLET), [p.star(x, y, 4, 2, tones=VIOLET) for x, y in ((6, 9), (26, 13), (7, 23))]),
    blade_dance=lambda p: ([p.sword(16 + 7 * math.sin(math.radians(t)), 16 - 7 * math.cos(math.radians(t)), .6, t + 40, 3) for t in range(0, 360, 72)], p.ball(16, 16, 3, 1, tones=RED)),
    mark=lambda p: (p.target(18, 14, 9, 1), p.arrow(3, 29, 18, 14, 3, 2, 5, tones=GOLD)),
    shot_energy=lambda p: (p.arrow(5, 27, 27, 5, 3, 2, 7), p.bolt(8, 10, .75, 2, tones=GOLD), p.bolt(23, 23, .75, 2, tones=GOLD)),
    long_shot=lambda p: (p.eye(16, 18, 1.2, 3, iris=GOLD), p.at([(-14, -2), (-6, -8), (6, -8), (14, -2), (6, -5), (-6, -5)], 16, 12, 1, 1, tones=WOOD)),
    last_stand=lambda p: (p.heart(16, 16, 1.2, 0), p.line([(15, 9), (12, 14), (17, 17), (14, 23)], 0, tones=INK), p.shield(22, 22, .6, 2)),
    iron_will=lambda p: (p.at([(-13, -6), (11, -6), (11, -1), (4, 1), (4, 5), (8, 9), (-8, 9), (-4, 5), (-4, 1), (-9, -1)], 16, 19, 1, 1), p.bolt(16, 7, .7, 2, tones=GOLD)),
    undying=lambda p: (p.wing(18, 14, .75, 1, 2, tones=GOLD), p.wing(13, 14, .75, -1, 2, tones=GOLD), p.at([(-4, -2), (4, -2), (3, 12), (-3, 12)], 16, 16, 1, 2, tones=GOLD), p.ball(16, 10, 5, 2, tones=GOLD), p.box(13, 9, 2, 2, 1, flat=True, tones=GREEN), p.box(18, 9, 2, 2, 1, flat=True, tones=GREEN), p.heart(16, 21, .3)),
    slipstream=lambda p: (p.spiral(18, 14, 11, 2, 2, 1.2, 3, 1, tones=TEAL), p.wind((2, 24, 14), (4, 28, 14), level=3), p.bolt(18, 14, .7, 2, tones=GOLD)),
    riposte=lambda p: (p.ring(14, 18, 11, 11, 2, 2, 90, 300, tones=TEAL), p.sword(18, 14, 1.05, 55, 3), p.burst(26, 7, 1, 4, 5, 3)),
    ghost_step=lambda p: (p.ghost(16, 13, 1, 3, INK), p.boot(9, 25, .4, 1), p.boot(21, 26, .4, 2)))

def bow(p):
    p.line([(8, 4), (19, 5), (26, 12), (27, 23)], 2, 3, tones=WOOD); p.line([(8, 4), (27, 23)], 3); p.arrow(5, 26, 26, 5, 3, 1, 5)
