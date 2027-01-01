"""The pen that draws the pictures of the trees: shapes of 32 by 32 that get light, shade and an outline in the colors of a fruit."""
import math
from PIL import Image, ImageDraw

SIZE = 32
# a fruit's colors from dark to light: background, glow, then deep, mid, bright, pale
COLORS = {
    "lectro": ("0a0902", "4a4208", "9a6408", "e8a810", "ffe600", "fff6b0"),
    "pyro": ("140505", "5a1a0c", "8a1c10", "d8451a", "ff9a2a", "ffe89a"),
    "nebu": ("0a0c10", "3a404a", "4a5260", "8a929e", "c8d0da", "f2f6fa"),
    "nowy": ("050a14", "1c3c60", "2a6ab0", "5aa8e0", "9cd8f6", "e8f8ff"),
    "darky": ("0a0512", "341848", "4a2266", "8040a8", "b878e0", "ecd4fa"),
    "goddy": ("0e0c10", "4a3c20", "8a6a2c", "c89a48", "f1d38a", "fffbe8"),
    "nita": ("05040c", "1a2250", "24348c", "4468e0", "86b0ff", "e4eeff"),
    "zyra": ("03060e", "123058", "1a4ea0", "2a90e0", "5ad4ff", "d8fbff"),
    "atsu": ("0a0612", "2c1a4a", "4c2c80", "8452c4", "b48af0", "ecdcff"),
    "vita": ("0a1409", "1e3a18", "2c6a24", "4fae3a", "8fde5a", "e4fab8"),
    "sonna": ("0c0603", "44240a", "8a4a08", "d48a10", "ffc61a", "fff0b0"),
    "ope": ("050d19", "123058", "1a4a9a", "4a8ae0", "8ac4ff", "e8f6ff"),
    "fryda": ("020a0b", "083e48", "0c6c70", "18a89e", "48dec8", "dcfff8"),
    "mastery": ("0c0c12", "3a3e50", "3a3e4a", "70788a", "a8b2c4", "eef2fa")}
RED = ("7a0c18", "c81e2c", "ff4a4a", "ffc0b8")
STEEL = ("3a3e4a", "70788a", "a8b2c4", "eef2fa")
WOOD = ("3a2410", "6e4620", "a06c34", "d8a868")
GOLD = ("8a6a30", "c8a050", "f1d38a", "fff6d4")
GREEN = ("2c6a24", "4fae3a", "8fde5a", "e4fab8")
BONE = ("6a6050", "a89c84", "dcd2bc", "faf6ea")
STONE = ("2e2c34", "54525e", "84828e", "b8b6c0")
VIOLET = ("4c2c80", "8452c4", "b48af0", "ecdcff")
INK = ("0a080c", "0a080c", "1c1820", "1c1820")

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

    # Motifs. x, y is the middle; at size 1 most of them are about 20 high.
    def at(self, points, x, y, s=1.0, level=2, turn=0, **more):
        c, k = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        self.poly([(round(x + s * (a * c - b * k)), round(y + s * (a * k + b * c))) for a, b in points], level, **more)

    def box(self, x, y, w, h, level=2, **more): self.poly([(x, y), (x + w - 1, y), (x + w - 1, y + h - 1), (x, y + h - 1)], level, **more)
    def dot(self, x, y, level=4, **more): self.box(x, y, 2, 2, level, flat=True, **more)

    def flame(self, x, y, s=1.0, level=1, **more):
        self.at([(0, -11), (3, -5), (5, -8), (7, 0), (6, 6), (3, 9), (-3, 9), (-6, 6), (-7, 0), (-4, -5), (-3, -2)], x, y, s, level, **more)
        self.at([(0, -3), (3, 2), (3, 6), (1, 8), (-2, 8), (-3, 5), (-2, 2)], x, y, s, level + 2, flat=True, **more)

    def heart(self, x, y, s=1.0, level=1, tones=RED, **more):
        def draw(d):
            for a in (-5, 5): d.ellipse((x + (a - 5.5) * s, y - 9 * s, x + (a + 5.5) * s, y + 2 * s), fill=255)
            d.polygon([(x - 10 * s, y - 1 * s), (x + 10 * s, y - 1 * s), (x + .5, y + 10 * s), (x - .5, y + 10 * s)], fill=255)
        self.shape(draw, level, tones=tones, **more)
        self.at([(-7, -6), (-4, -7), (-4, -5), (-7, -3)], x, y, s, 3, flat=True, tones=tones)

    def cross(self, x, y, s=1.0, level=2, **more): self.at([(-2, -6), (2, -6), (2, -2), (6, -2), (6, 2), (2, 2), (2, 6), (-2, 6), (-2, 2), (-6, 2), (-6, -2), (-2, -2)], x, y, s, level, **more)

    def sword(self, x, y, s=1.0, turn=0, level=2, tones=None, grip=WOOD):
        self.at([(-1, 6), (1, 6), (1, 12), (-1, 12)], x, y, s, 1, turn, tones=grip)
        self.at([(0, -14), (2, -10), (2, 5), (-2, 5), (-2, -10)], x, y, s, level, turn, tones=tones)
        self.at([(-5, 4), (5, 4), (5, 6), (-5, 6)], x, y, s, 1, turn, tones=GOLD)

    def crescent(self, x, y, r, dx, dy, level=2, inner=None, **more):
        """A disc with another disc, dx, dy away, taken out of it: a moon or the trail of a blade."""
        q = inner or r
        def draw(d): d.ellipse((x - r, y - r, x + r, y + r), fill=255); d.ellipse((x + dx - q, y + dy - q, x + dx + q, y + dy + q), fill=0)
        self.shape(draw, level, **more)

    def clock(self, x, y, r=5, **more):
        """Comes back sooner or lasts longer."""
        self.ball(x, y, r, 1, **more); self.ball(x, y, r - 2, 3, flat=True, **more)
        self.line([(x, y - r + 2), (x, y), (x + r - 3, y)], 0, tones=INK)

    def energy(self, x, y, r=6, level=1):
        self.ball(x, y, r, level); self.bolt(x, y, r / 11, 4, flat=True)

    def glass(self, x, y, s=1.0, level=2):
        self.at([(-6, -9), (6, -9), (1, 0), (6, 9), (-6, 9), (-1, 0)], x, y, s, 0)
        self.at([(-4, -6), (4, -6), (0, 0)], x, y, s, level, flat=True); self.at([(0, 3), (4, 8), (-4, 8)], x, y, s, level + 1, flat=True)
        for b in (-10, 9): self.at([(-8, b - 1), (8, b - 1), (8, b + 1), (-8, b + 1)], x, y, s, level)

    def shield(self, x, y, s=1.0, level=1, **more):
        self.at([(0, -12), (10, -8), (9, 2), (0, 12), (-9, 2), (-10, -8)], x, y, s, level, **more)
        self.at([(0, -8), (6, -5), (6, 1), (0, 7), (-6, 1), (-6, -5)], x, y, s, level - 1, flat=True, **more)

    def fist(self, x, y, s=1.0, level=2, **more):
        self.at([(-5, 6), (6, 6), (6, 11), (-5, 11)], x, y, s, level - 1, **more); self.at([(-8, -2), (8, -2), (8, 5), (5, 8), (-5, 8), (-8, 5)], x, y, s, level, **more)
        for i in range(4): self.at([(-9 + 4.5 * i, -8), (-5.5 + 4.5 * i, -8), (-5.5 + 4.5 * i, 1), (-9 + 4.5 * i, 1)], x, y, s, level, **more)
        self.at([(-9, 1), (2, 1), (3, 4), (-8, 5)], x, y, s, level + 1, **more)

    def hand(self, x, y, s=1.0, level=2, **more):
        self.at([(-6, 0), (-10, -3), (-11, 0), (-6, 7)], x, y, s, level, **more)
        for i, top in enumerate((-8, -11, -10, -7)): self.at([(-6 + 3.4 * i, top), (-4 + 3.4 * i, top), (-4 + 3.4 * i, 3), (-6 + 3.4 * i, 3)], x, y, s, level, **more)
        self.at([(-6, 0), (7, 0), (6, 8), (3, 11), (-3, 11), (-6, 7)], x, y, s, level, cut=False, **more)

    def skull(self, x, y, s=1.0, level=2, tones=BONE, eyes=None):
        self.at([(-5, 4), (5, 4), (4, 10), (-4, 10)], x, y, s, level, tones=tones); self.ball(x, y - 1 * s, 8 * s, level, tones=tones, cut=False)
        for a in (-4, 4): self.ball(x + a * s, y + 1 * s, max(1, 2.2 * s), 2 if eyes else 0, flat=True, tones=eyes or INK)
        for a in (-2, 1): self.at([(a, 7), (a + .5, 7), (a + .5, 10), (a, 10)], x, y, s, 0, flat=True, tones=INK)

    def ghost(self, x, y, s=1.0, level=1, eyes=None):
        self.at([(-8, 10), (-8, -3), (-5, -9), (0, -11), (5, -9), (8, -3), (8, 10), (5, 7), (3, 11), (0, 7), (-3, 11), (-5, 7)], x, y, s, level)
        for a in (-3, 3): self.ball(x + a * s, y - 3 * s, max(1, 1.5 * s), 2 if eyes else 4, flat=True, tones=eyes)

    def bat(self, x, y, s=1.0, level=1):
        self.at([(0, 5), (-3, 3), (-5, 5), (-8, 2), (-13, 3), (-11, -4), (-7, -6), (-4, -2), (-3, -6), (-1, -3), (1, -3), (3, -6), (4, -2), (7, -6), (11, -4), (13, 3), (8, 2), (5, 5), (3, 3)], x, y, s, level)
        for a in (-1.5, 1.5): self.box(round(x + a * s), round(y - 1 * s), 1, 1, 2, flat=True, tones=RED)

    def crystal(self, x, y, w, h, lean=0, level=2, **more):
        """Grows up from x, y."""
        self.poly([(x - w, y), (x - w + lean * .7, y - h * .75), (x + lean, y - h), (x + w + lean * .7, y - h * .75), (x + w, y)], level, **more)
        self.poly([(x + 1, y - 1), (x + 1 + lean * .7, y - h * .7), (x + w - 1 + lean * .7, y - h * .7), (x + w - 1, y - 1)], level - 1, flat=True, **more)

    def flake(self, x, y, r, level=3, width=1):
        for i in range(6):
            a = math.pi * i / 3 + math.pi / 6; c, k = math.cos(a), math.sin(a)
            self.line([(x, y), (round(x + r * c), round(y + r * k))], level, width)
            if r > 5:
                for t in (-.9, .9): self.line([(round(x + .55 * r * c), round(y + .55 * r * k)), (round(x + .55 * r * c + .35 * r * math.cos(a + t)), round(y + .55 * r * k + .35 * r * math.sin(a + t)))], level)

    def note(self, x, y, s=1.0, level=2, beam=False):
        heads = ((-6, 7), (5, 5)) if beam else ((-2, 7),)
        for a, b in heads:
            self.at([(a + 1.5, b), (a + 3.5, b), (a + 3.5, b - 15), (a + 1.5, b - 15)], x, y, s, level)
            self.shape(lambda d: d.ellipse((x + (a - 4) * s, y + (b - 2.5) * s, x + (a + 3.5) * s, y + (b + 3) * s), fill=255), level)
        self.at([(-4.5, -8), (8.5, -10), (8.5, -6), (-4.5, -4)] if beam else [(0, -8), (7, -3), (7, 2), (5, -1), (0, -3)], x, y, s, level)

    def drum(self, x, y, s=1.0):
        self.at([(-10, -5), (10, -5), (9, 8), (-9, 8)], x, y, s, 1, tones=RED)
        way = [(-9, -3), (-5, 7), (-1, -3), (3, 7), (7, -3), (9, 5)]; self.line([(round(x + a * s), round(y + b * s)) for a, b in way], 2)
        self.at([(-10, 7), (10, 7), (10, 9), (-10, 9)], x, y, s, 1)
        self.shape(lambda d: d.ellipse((x - 10 * s, y - 9 * s, x + 10 * s, y - 1 * s), fill=255), 3)

    def leaf(self, x, y, s=1.0, turn=0, level=1, **more):
        self.at([(0, -10), (4, -5), (5, 0), (3, 6), (0, 9), (-3, 6), (-5, 0), (-4, -5)], x, y, s, level, turn, **more)
        c, k = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        self.line([(round(x + 7 * s * k), round(y - 7 * s * c)), (round(x - 11 * s * k), round(y + 11 * s * c))], level + 1, **more)

    def flower(self, x, y, r, petals=6, level=3, tones=BONE, middle=GOLD):
        for i in range(petals):
            a = 2 * math.pi * i / petals - math.pi / 2; self.ball(x + math.cos(a) * r * .65, y + math.sin(a) * r * .65, r * .42, level - 1 + i % 2, tones=tones)
        self.ball(x, y, max(1, r * .32), 1, tones=middle)

    def mushroom(self, x, y, s=1.0):
        self.at([(-3, 0), (3, 0), (4, 10), (-4, 10)], x, y, s, 2, tones=BONE)
        self.at([(-10, 2), (-9, -4), (-5, -8), (0, -10), (5, -8), (9, -4), (10, 2)], x, y, s, 1, tones=RED)
        for a, b in ((-6, -3), (0, -7), (4, -2)): self.ball(x + a * s, y + b * s, 1.4 * s, 3, flat=True, tones=BONE)

    def wing(self, x, y, s=1.0, side=1, level=2, **more):
        """Spreads from its root at x, y, to the right with side 1."""
        for (a, b), (c, d), less in (((13, -12), (0, -3), 0), ((15, -6), (0, 0), 0), ((13, 0), (0, 3), 1), ((9, 6), (0, 5), 1)):
            pts = [(c, d - 3), ((a + c) / 2, (b + d) / 2 - 3), (a, b), ((a + c) / 2 + 1, (b + d) / 2 + 2), (c, d + 3)]
            self.at([(side * u, v) for u, v in pts], x, y, s, level - less, **more)

    def feather(self, x, y, s=1.0, turn=0, level=2, **more):
        self.at([(0, -12), (4, -6), (4, 2), (2, 7), (-2, 7), (-4, 1), (-4, -5)], x, y, s, level, turn, **more)
        c, k = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        self.line([(round(x + 8 * s * k), round(y - 8 * s * c)), (round(x - 12 * s * k), round(y + 12 * s * c))], level - 2, **more)

    def spear(self, x, y, s=1.0, turn=0, level=3):
        self.at([(-.6, -4), (.6, -4), (.6, 14), (-.6, 14)], x, y, s, 1, turn); self.at([(0, -14), (4, -6), (0, 0), (-4, -6)], x, y, s, level, turn)

    def arrow(self, x1, y1, x2, y2, level=2, width=2, head=4, **more):
        far = math.hypot(x2 - x1, y2 - y1); c, k = (x2 - x1) / far, (y2 - y1) / far; bx, by = x2 - c * head, y2 - k * head; w = width / 2
        self.poly([(round(a), round(b)) for a, b in ((x1 - k * w, y1 + c * w), (bx - k * w, by + c * w), (bx - k * head, by + c * head), (x2, y2), (bx + k * head, by - c * head), (bx + k * w, by - c * w), (x1 + k * w, y1 - c * w))], level, **more)

    def star(self, x, y, r, level=3, points=4, **more):
        self.poly([(round(x + math.sin(math.pi * i / points) * (r * (.45 if points > 4 else .3) if i % 2 else r)), round(y - math.cos(math.pi * i / points) * (r * (.45 if points > 4 else .3) if i % 2 else r))) for i in range(2 * points)], level, **more)

    def planet(self, x, y, r, level=1, ring=True, **more):
        self.ball(x, y, r, level, **more)
        for a, b, q in ((-.4, -.3, .25), (.35, .1, .2), (-.1, .5, .18)): self.ball(x + a * r, y + b * r, max(.6, q * r), level - 1, flat=True, **more)
        if ring: self.ring(x, y, r * 1.7, r * .6, 3, 1, 0, 180)

    def eye(self, x, y, s=1.0, level=3, iris=None):
        self.at([(-12, 0), (-7, -5), (0, -7), (7, -5), (12, 0), (7, 5), (0, 7), (-7, 5)], x, y, s, level)
        self.ball(x, y, 4.5 * s, 1, tones=iris); self.ball(x, y, 2 * s, 0, flat=True, tones=INK); self.box(round(x - 2 * s), round(y - 2 * s), 1, 1, 4, flat=True)

    def boot(self, x, y, s=1.0, level=1, **more):
        self.at([(-5, -10), (3, -10), (3, 0), (11, 3), (11, 8), (-6, 8), (-5, 0)], x, y, s, level, **more)
        self.at([(-7, 8), (12, 8), (12, 10), (-7, 10)], x, y, s, 3, **more); self.at([(-6, -10), (4, -10), (4, -7), (-6, -7)], x, y, s, 3, **more)

    def wind(self, *lines, level=2):
        for i, (x, y, long) in enumerate(lines): self.line([(x, y), (x + long, y)], level - i % 2)

    def crown(self, x, y, s=1.0, tones=GOLD):
        self.at([(-9, 6), (-10, -5), (-5, 0), (0, -8), (5, 0), (10, -5), (9, 6)], x, y, s, 2, tones=tones); self.at([(-9, 4), (9, 4), (9, 7), (-9, 7)], x, y, s, 1, tones=tones)
        for a, b in ((-10, -6), (0, -9), (10, -6)): self.ball(x + a * s, y + b * s, 1.3 * s, 2, tones=RED)

    def target(self, x, y, r, level=2):
        self.ring(x, y, r, r, level, 2); self.ring(x, y, r * .5, r * .5, level + 1)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): self.line([(x + a * (r - 2), y + b * (r - 2)), (x + a * (r + 3), y + b * (r + 3))], level + 1)

    def spiral(self, x, y, r, level=2, width=2, turns=1.6, start=0.0, arms=1, **more):
        for arm in range(arms):
            way = []
            for i in range(25): a = start + 2 * math.pi * (arm / arms + turns * i / 24); way.append((round(x + r * i / 24 * math.cos(a)), round(y + r * i / 24 * math.sin(a))))
            self.line(way, level, width, **more)

    def dragon(self, x, y, s=1.0, level=1, **more):
        self.at([(-12, -1), (-6, -5), (-2, -6), (3, -12), (4, -7), (11, -10), (8, -4), (12, 1), (11, 11), (2, 11), (2, 6), (-8, 7), (-10, 4), (-3, 2), (-11, 2)], x, y, s, level, **more)
        self.at([(-2, -3), (1, -4), (1, -2)], x, y, s, 4, flat=True); self.line([(round(x - 9 * s), round(y + 3 * s)), (round(x - 9 * s), round(y + 4 * s))], 4)

    def film(self, x, y, w, h, level=1):
        """A frame of a film, with the holes at its sides."""
        self.box(x, y, w, h, level); self.box(x + 4, y + 2, w - 8, h - 4, level - 1, flat=True)
        for b in range(y + 2, y + h - 2, 4):
            for a in (x + 1, x + w - 3): self.box(a, b, 2, 2, 0, flat=True, tones=INK)

    def person(self, x, y, s=1.0, level=2, **more):
        self.at([(-5, -3), (5, -3), (6, 4), (4, 4), (3, 0), (3, 11), (1, 11), (0, 5), (-1, 11), (-3, 11), (-3, 0), (-4, 4), (-6, 4)], x, y, s, level, **more); self.ball(x, y - 7 * s, 3 * s, level, **more)

    def island(self, x, y, s=1.0):
        self.at([(-9, -3), (9, -3), (6, 3), (2, 9), (-1, 10), (-6, 4)], x, y, s, 1, tones=WOOD); self.at([(-9, -6), (-4, -8), (4, -8), (9, -6), (9, -2), (4, -1), (0, -3), (-4, -1), (-9, -2)], x, y, s, 1, tones=GREEN)

    def fangs(self, x, y, s=1.0):
        for a in (-5, 5): self.at([(a - 3, -6), (a + 3, -6), (a, 7)], x, y, s, 2, tones=BONE)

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
