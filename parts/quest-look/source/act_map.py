"""Draws the parchment map of a quest tab. Usage: act_map.py act1.toml QUESTS_DIR PICTURES_DIR
Reads mission positions from QUESTS_DIR/layout.json and prints the entry for QUESTS_DIR/source/images.json."""
import sys, math, tomllib, random, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd

HERE = Path(__file__).resolve().parent
cfg = tomllib.load(open(sys.argv[1], "rb"))
TAB = json.loads((Path(sys.argv[2]) / "layout.json").read_text())[cfg["chapter"]]
missions = [q | {"at": (q["x"], q["y"])} for q in TAB["missions"] + [dict(id="door" + d["to"], x=d["x"], y=d["y"], size=1, needs=[]) for d in TAB["doors"]]]
U = 80
L, T, R, B = cfg["area"]
W, H = int((R - L) * U), int((B - T) * U)
rnd, rng = random.Random(4), np.random.default_rng(4)
px = lambda x, y: ((x - L) * U, (y - T) * U)
INK = (62, 36, 20)
TINT = dict(sea=(104, 146, 156), mine=(146, 128, 112), forest=(122, 142, 82), birch=(158, 166, 92), meadow=(178, 176, 104), home=(196, 172, 104), moss=(108, 142, 88),
            savanna=(214, 160, 78), crystal=(166, 128, 178), valley=(148, 164, 104), desert=(226, 188, 112), swamp=(120, 130, 92), snow=(214, 222, 226),
            crimson=(176, 88, 72), warped=(92, 150, 138), soul=(136, 118, 104), basalt=(130, 122, 126), ash=(140, 118, 106), lava=(222, 122, 54), cloud=(182, 210, 226), golden=(226, 202, 118),
            jungle=(112, 150, 78), ice=(176, 206, 218), castle=(172, 160, 138), camp=(196, 168, 104), mage=(152, 144, 172), mushroom=(178, 164, 110), sculk=(84, 124, 130), deep=(126, 126, 136),
            void=(116, 98, 140), end=(224, 218, 164), storm=(134, 146, 166))
LIQUID = {"sea", "ice", "lava", "cloud", "void"}

def noise(s, w=W, h=H):
    k = max(1, int(s / 3))
    n = nd.gaussian_filter(rng.standard_normal((h // k + 2, w // k + 2)).astype("f4"), s / k)
    n = np.asarray(Image.fromarray(n / n.std()).resize((w, h), Image.BICUBIC)); return n

# Paper with a soft wash of colour for each region
base = np.array([214, 184, 134], "f4") + (noise(90) * 7 + noise(12) * 4 + noise(1.4) * 3)[..., None]
gy, gx = np.mgrid[0:H:8, 0:W:8].astype("f4")
gx += np.asarray(Image.fromarray(noise(70)).resize((gx.shape[1], gx.shape[0]))) * 55; gy += np.asarray(Image.fromarray(noise(70)).resize((gx.shape[1], gx.shape[0]))) * 55
pts = np.array([px(x, y) for _, x, y in cfg["regions"]], "f4")
d = np.stack([(gx - x) ** 2 + (gy - y) ** 2 for x, y in pts]); w = np.exp(-(d - d.min(0)) / (2 * (1.0 * U) ** 2)); w /= w.sum(0)
wash = np.einsum("nhw,nc->hwc", w, np.array([TINT[k] for k, *_ in cfg["regions"]], "f4"))
wash = np.stack([np.asarray(Image.fromarray(wash[..., i]).resize((W, H), Image.BICUBIC)) for i in range(3)], -1)
paper = base * .42 + wash * .58 + (noise(5) * 2.5)[..., None]
seamask = np.asarray(Image.fromarray(sum(w[i] for i, r in enumerate(cfg["regions"]) if r[0] in LIQUID) + np.zeros_like(w[0])).resize((W, H), Image.BICUBIC))
coast = np.abs(seamask - .5) < .035
paper[coast] = paper[coast] * .45 + np.array(INK) * .55
for off in (.68, .8): 
    c = np.abs(seamask - off) < .012; paper[c] = paper[c] * .72 + np.array([52, 78, 88]) * .28

# Torn, burnt edge
yy, xx = np.mgrid[0:H, 0:W].astype("f4")
edge = np.minimum.reduce([xx, W - xx, yy, H - yy]) - 26 + noise(34) * 11 + noise(7) * 4 + noise(2) * 1.5
paper *= (1 - .75 * np.exp(-np.clip(edge, 0, None) / 13) - .22 * np.exp(-np.clip(edge, 0, None) / 90))[..., None]
alpha = np.clip(edge, 0, 1.5) / 1.5
img = Image.fromarray(paper.clip(0, 255).astype("uint8")).convert("RGBA")

def stroke(d, p, w=3, fill=INK + (225,)):
    p = [(x + rnd.uniform(-1, 1), y + rnd.uniform(-1, 1)) for x, y in p]; d.line(p, fill=fill, width=w, joint="curve")
def blob(d, p, fill, w=3): d.polygon(p, fill=fill); stroke(d, p + [p[0]], w)
def mountain(d, x, y, s, light, dark, cap=None):
    w, h = s * rnd.uniform(.85, 1.1), s * rnd.uniform(.95, 1.25); tip = (x + rnd.uniform(-.1, .1) * s, y - h)
    a = [(x - w * .62, y), (x - w * .3, y - h * .5 + rnd.uniform(-4, 4)), tip]; b = [tip, (x + w * .28, y - h * .52 + rnd.uniform(-4, 4)), (x + w * .62, y)]
    ridge = [tip, (x + .06 * s, y - h * .6), (x - .06 * s, y - h * .3), (x + .04 * s, y)]
    d.polygon(a + ridge[1:], fill=light); d.polygon(ridge + b[::-1][:-1], fill=dark)
    if cap: d.polygon([a[1], tip, b[1], (x + .12 * s, y - h * .42), (x + .02 * s, y - h * .6), (x - .12 * s, y - h * .4)], fill=cap)
    for k in range(5):
        t = .25 + k * .15; stroke(d, [(x + w * .5 * t + 2, y - h * (1 - t) + 4), (x + w * .5 * t - s * .08, y - h * (1 - t) + s * .16)], 2, INK + (120,))
    stroke(d, a, 4); stroke(d, b, 4); stroke(d, ridge, 2, INK + (150,))
def tree(d, x, y, s, c, dark):
    stroke(d, [(x, y), (x, y - s * .4)], 5); r = s * .3
    for ox, oy, k in ((-.2, -.5, .8), (.2, -.5, .8), (0, -.72, 1)):
        d.ellipse([x + ox * s - r * k, y + oy * s - r * k, x + ox * s + r * k, y + oy * s + r * k], fill=c, outline=INK + (225,), width=3)
    d.ellipse([x + .02 * s, y - .62 * s, x + .26 * s, y - .4 * s], fill=dark)
def pine(d, x, y, s, c, snow=None):
    stroke(d, [(x, y), (x, y - s * .2)], 5)
    for k in range(3):
        w, t = s * (.32 - k * .07), y - s * (.15 + k * .24); blob(d, [(x - w, t), (x, t - s * .4), (x + w, t)], c)
        if snow: d.polygon([(x - w * .45, t - s * .22), (x, t - s * .4), (x + w * .45, t - s * .22)], fill=snow)
def grass(d, x, y, s):
    for k in (-.14, 0, .14): stroke(d, [(x + k * s, y), (x + k * s * 1.8, y - s * .26)], 3, INK + (140,))
def house(d, x, y, s):
    blob(d, [(x - .3 * s, y), (x - .3 * s, y - .32 * s), (x + .3 * s, y - .32 * s), (x + .3 * s, y)], (226, 200, 150, 255))
    blob(d, [(x - .4 * s, y - .3 * s), (x - .2 * s, y - .68 * s), (x + .24 * s, y - .68 * s), (x + .4 * s, y - .3 * s)], (158, 72, 48, 255))
    d.rectangle([x - .08 * s, y - .22 * s, x + .08 * s, y], fill=INK)
def field(d, x, y, s):
    blob(d, [(x - .5 * s, y), (x - .34 * s, y - .38 * s), (x + .5 * s, y - .38 * s), (x + .36 * s, y)], (212, 176, 82, 255), 2)
    for k in range(1, 6): stroke(d, [(x - .5 * s + k * .145 * s, y), (x - .34 * s + k * .14 * s, y - .38 * s)], 2, INK + (120,))
def cave(d, x, y, s):
    blob(d, [(x - .6 * s, y), (x - .42 * s, y - .5 * s), (x - .1 * s, y - .78 * s), (x + .3 * s, y - .62 * s), (x + .6 * s, y)], (150, 134, 118, 255), 4)
    d.pieslice([x - .24 * s, y - .44 * s, x + .24 * s, y + .44 * s], 180, 360, fill=(36, 22, 18, 255))
    for p in ([(-.24, 0), (-.24, -.4)], [(.24, 0), (.24, -.4)], [(-.3, -.4), (.3, -.4)]): stroke(d, [(x + a * s, y + b * s) for a, b in p], 6, (108, 66, 34, 255))
def crystal(d, x, y, s):
    for ox, h, w, c in ((-.24, .5, .12, (150, 98, 178, 255)), (.24, .42, .12, (138, 88, 168, 255)), (0, .82, .15, (190, 142, 214, 255))):
        blob(d, [(x + (ox - w) * s, y), (x + (ox * 1.5 - w) * s, y - h * .75 * s), (x + ox * 1.7 * s, y - h * s), (x + (ox * 1.5 + w) * s, y - h * .7 * s), (x + (ox + w) * s, y)], c)
def ruin(d, x, y, s):
    for ox, h in ((-.36, .62), (-.08, .8), (.2, .44)): blob(d, [(x + ox * s, y), (x + ox * s, y - h * s), (x + (ox + .15) * s, y - (h - .07) * s), (x + (ox + .15) * s, y)], (150, 158, 122, 255))
    stroke(d, [(x - .5 * s, y), (x + .5 * s, y)], 5)
def dune(d, x, y, s):
    d.pieslice([x - .5 * s, y - .26 * s, x + .5 * s, y + .26 * s], 180, 360, fill=(230, 194, 118, 255)); stroke(d, [(x + math.cos(t) * -.5 * s, y - math.sin(t) * .26 * s) for t in np.linspace(0, math.pi, 12)], 3)
    stroke(d, [(x - .05 * s, y - .25 * s), (x + .1 * s, y - .12 * s), (x + .04 * s, y)], 2, INK + (130,))
def cactus(d, x, y, s):
    for p, w in (([(0, 0), (0, -.7)], 13), ([(0, -.3), (-.2, -.3), (-.2, -.5)], 9), ([(0, -.2), (.2, -.2), (.2, -.44)], 9)):
        q = [(x + a * s, y + b * s) for a, b in p]; stroke(d, q, w + 5); stroke(d, q, w, (112, 136, 74, 255))
def wave(d, x, y, s):
    for k in (0, 1): stroke(d, [(x + (t - .5) * s * .9 + k * 10, y + k * 14 + math.sin(t * math.pi * 3) * 5) for t in np.linspace(0, 1, 14)], 3, (48, 76, 88, 190))
def ship(d, x, y, s):
    blob(d, [(x - .5 * s, y - .18 * s), (x + .5 * s, y - .2 * s), (x + .34 * s, y), (x - .34 * s, y)], (124, 76, 42, 255)); stroke(d, [(x, y - .18 * s), (x, y - .95 * s)], 5)
    blob(d, [(x - .3 * s, y - .85 * s), (x + .26 * s, y - .85 * s), (x + .36 * s, y - .32 * s), (x - .24 * s, y - .32 * s)], (236, 220, 184, 255))
def acacia(d, x, y, s):
    stroke(d, [(x, y), (x + .04 * s, y - .4 * s), (x + .2 * s, y - .58 * s)], 5); stroke(d, [(x + .04 * s, y - .4 * s), (x - .2 * s, y - .6 * s)], 4)
    d.ellipse([x - .5 * s, y - .8 * s, x + .5 * s, y - .52 * s], fill=(168, 146, 62, 255), outline=INK + (225,), width=3)
def swamp(d, x, y, s): 
    d.ellipse([x - .45 * s, y - .16 * s, x + .45 * s, y + .06 * s], fill=(84, 104, 84, 255), outline=INK + (190,), width=3); grass(d, x - .2 * s, y - .06 * s, s); grass(d, x + .26 * s, y - .02 * s, s)

def fungus(d, x, y, s, cap, dot):
    blob(d, [(x - .07 * s, y), (x - .05 * s, y - .6 * s), (x + .05 * s, y - .6 * s), (x + .07 * s, y)], (222, 196, 160, 255))
    blob(d, [(x - .4 * s, y - .42 * s), (x - .3 * s, y - .72 * s), (x, y - .9 * s), (x + .3 * s, y - .72 * s), (x + .4 * s, y - .42 * s)], cap)
    for a, b in ((-.18, .58), (.04, .74), (.2, .56)): d.ellipse([x + a * s - 5, y - b * s - 5, x + a * s + 5, y - b * s + 5], fill=dot)
def flame(d, x, y, s):
    for k, c in ((1, (204, 84, 34, 255)), (.55, (244, 188, 76, 255))):
        blob(d, [(x - .26 * s * k, y - .1 * s * k), (x - .3 * s * k, y - .36 * s * k), (x - .12 * s * k, y - .5 * s * k), (x - .04 * s * k, y - .86 * s * k), (x + .16 * s * k, y - .5 * s * k), (x + .3 * s * k, y - .3 * s * k), (x + .2 * s * k, y)], c, 2)
def lava(d, x, y, s):
    for k in (0, 1): stroke(d, [(x + (t - .5) * s * .9 + k * 10, y + k * 14 + math.sin(t * math.pi * 3) * 5) for t in np.linspace(0, 1, 14)], 4, (150, 48, 20, 220))
def columns(d, x, y, s, c=(112, 104, 110, 255)):
    for ox, h in ((-.4, .4), (.24, .5), (-.2, .74), (.04, .95)): blob(d, [(x + ox * s, y), (x + ox * s, y - h * s), (x + (ox + .1) * s, y - (h + .06) * s), (x + (ox + .2) * s, y - h * s), (x + (ox + .2) * s, y)], c)
def bones(d, x, y, s):
    stroke(d, [(x - .5 * s, y - .5 * s), (x, y - .62 * s), (x + .5 * s, y - .5 * s)], 8, (236, 226, 200, 255))
    for k in (-.36, -.12, .12, .36):
        q = [(x + k * s, y - .56 * s), (x + (k + .1) * s, y - .3 * s), (x + k * s, y)]; stroke(d, q, 11); stroke(d, q, 6, (236, 226, 200, 255))
def cloud(d, x, y, s):
    for col, g in ((INK + (190,), 3), ((246, 248, 250, 255), 0)):
        for ox, oy, r in ((-.3, .16, .17), (-.06, .3, .24), (.24, .2, .2)): d.ellipse([x + (ox - r) * s - g, y - (oy + r) * s - g, x + (ox + r) * s + g, y - (oy - r) * s + g], fill=col)
def island(d, x, y, s, top, rock, tr=None):
    blob(d, [(x - .55 * s, y - .4 * s), (x - .28 * s, y - .16 * s), (x - .06 * s, y + .06 * s), (x + .2 * s, y - .14 * s), (x + .55 * s, y - .4 * s)], rock)
    d.ellipse([x - .56 * s, y - .5 * s, x + .56 * s, y - .28 * s], fill=top, outline=INK + (225,), width=3)
    if tr: tree(d, x, y - .38 * s, s * .7, *tr)
def sculk(d, x, y, s):
    blob(d, [(x + math.cos(a) * s * (.5 + .1 * math.sin(3 * a)), y - .16 * s + math.sin(a) * s * .24) for a in np.linspace(0, 2 * math.pi, 14)[:-1]], (22, 48, 58, 255))
    for a, b in ((-.26, .2), (-.06, .08), (.12, .24), (.3, .14)): d.ellipse([x + a * s - 4, y - b * s - 4, x + a * s + 4, y - b * s + 4], fill=(64, 206, 208, 255))
    for a in (-.12, .12): stroke(d, [(x + a * s, y - .2 * s), (x + a * 2.2 * s, y - .62 * s)], 5, (52, 146, 152, 255))
def chorus(d, x, y, s):
    for q in ([(0, 0), (0, -.8)], [(0, -.3), (-.24, -.36), (-.24, -.66)], [(0, -.46), (.24, -.5), (.24, -.84)]):
        q = [(x + a * s, y + b * s) for a, b in q]; stroke(d, q, 13); stroke(d, q, 8, (142, 102, 148, 255))
    for a, b in ((0, .84), (-.24, .7), (.24, .88)): d.ellipse([x + a * s - 9, y - b * s - 9, x + a * s + 9, y - b * s + 9], fill=(206, 168, 208, 255), outline=INK + (225,), width=2)
def tower(d, x, y, s, wall=(196, 186, 170, 255), roof=(96, 78, 138, 255)):
    blob(d, [(x - .17 * s, y), (x - .14 * s, y - .72 * s), (x + .14 * s, y - .72 * s), (x + .17 * s, y)], wall)
    blob(d, [(x - .24 * s, y - .7 * s), (x, y - 1.15 * s), (x + .24 * s, y - .7 * s)], roof)
    for h in (.26, .5): d.ellipse([x - .05 * s, y - (h + .08) * s, x + .05 * s, y - (h - .06) * s], fill=INK)
def castle(d, x, y, s, wall=(190, 180, 160, 255), roof=(130, 52, 42, 255)):
    tower(d, x, y - .12 * s, s * 1.02, wall, roof)
    blob(d, [(x - .5 * s, y)] + [(x + (-.5 + k * .1) * s, y - (.42 if (k // 1) % 2 else .5) * s) for k in range(11)] + [(x + .5 * s, y)], wall)
    for o in (-.52, .52): tower(d, x + o * s, y, s * .78, wall, roof)
    d.pieslice([x - .11 * s, y - .26 * s, x + .11 * s, y + .26 * s], 180, 360, fill=INK)
def tent(d, x, y, s):
    blob(d, [(x - .46 * s, y), (x, y - .62 * s), (x + .46 * s, y)], (176, 92, 60, 255)); d.polygon([(x - .13 * s, y), (x, y - .5 * s), (x + .13 * s, y)], fill=INK)
    stroke(d, [(x, y - .62 * s), (x, y - .86 * s), (x + .2 * s, y - .78 * s), (x, y - .7 * s)], 3)
def berg(d, x, y, s): blob(d, [(x - .45 * s, y), (x - .26 * s, y - .44 * s), (x - .04 * s, y - .7 * s), (x + .16 * s, y - .38 * s), (x + .44 * s, y)], (236, 244, 248, 255)); stroke(d, [(x - .04 * s, y - .7 * s), (x + .02 * s, y - .3 * s), (x - .06 * s, y)], 2, INK + (120,))
def pyramid(d, x, y, s):
    d.polygon([(x - .6 * s, y), (x, y - .8 * s), (x + .14 * s, y)], fill=(236, 204, 132, 255)); d.polygon([(x + .14 * s, y), (x, y - .8 * s), (x + .6 * s, y)], fill=(188, 146, 82, 255))
    for h in (.25, .5): stroke(d, [(x - .6 * s * (1 - h / .8), y - h * s), (x + .14 * s * (1 - h / .8), y - h * s), (x + .6 * s * (1 - h / .8), y - h * s)], 2, INK + (130,))
    stroke(d, [(x - .6 * s, y), (x, y - .8 * s), (x + .6 * s, y), (x - .6 * s, y)], 4)
def volcano(d, x, y, s):
    blob(d, [(x - .7 * s, y), (x - .16 * s, y - .8 * s), (x + .16 * s, y - .8 * s), (x + .7 * s, y)], (112, 92, 86, 255), 4)
    blob(d, [(x - .16 * s, y - .8 * s), (x + .16 * s, y - .8 * s), (x + .2 * s, y - .44 * s), (x + .08 * s, y - .56 * s), (x + .02 * s, y - .24 * s), (x - .06 * s, y - .56 * s), (x - .16 * s, y - .5 * s)], (226, 112, 44, 255))
    for k in range(3): d.ellipse([x + (k * .13 - .16) * s, y - (1.02 + k * .1) * s, x + (k * .15 + .1) * s, y - (.84 + k * .09) * s], fill=(120, 104, 98, 235), outline=INK + (160,), width=2)
def tentacles(d, x, y, s):
    for ox, h, bend in ((-.45, .7, -.2), (-.1, 1.05, .24), (.34, .8, .26)):
        q = [(x + (ox + bend * math.sin(t * math.pi * 1.3)) * s, y - h * t * s) for t in np.linspace(0, 1, 16)]
        for g, c in ((5, INK + (255,)), (0, (120, 60, 72, 255))):
            for i, (a, b) in enumerate(q): r = s * .1 * (1 - i / 20) + g; d.ellipse([a - r, b - r, a + r, b + r], fill=c)
        for a, b in q[2:-3:2]: d.ellipse([a - 5, b - 5, a + 3, b + 3], fill=(214, 164, 158, 255))
        wave(d, x + ox * s, y + 4, s * .5)
def portal(d, x, y, s):
    blob(d, [(x - .4 * s, y), (x - .4 * s, y - 1.05 * s), (x + .4 * s, y - 1.05 * s), (x + .4 * s, y)], (48, 36, 62, 255), 4); d.rectangle([x - .24 * s, y - .9 * s, x + .24 * s, y - .13 * s], fill=(150, 78, 186, 255))
    stroke(d, [(x + math.cos(t) * t * .028 * s, y - .5 * s + math.sin(t) * t * .05 * s) for t in np.linspace(0, 6.5, 24)], 3, (222, 178, 240, 220))
def endcity(d, x, y, s):
    for ox, h in ((-.34, .7), (.32, .56), (0, 1.0)):
        blob(d, [(x + (ox - .1) * s, y), (x + (ox - .1) * s, y - h * s), (x + (ox + .1) * s, y - h * s), (x + (ox + .1) * s, y)], (196, 162, 198, 255))
        blob(d, [(x + (ox - .2) * s, y - h * s), (x + (ox - .2) * s, y - (h + .2) * s), (x + (ox + .2) * s, y - (h + .2) * s), (x + (ox + .2) * s, y - h * s)], (232, 226, 172, 255))
def bolt(d, x, y, s): cloud(d, x, y - .4 * s, s); blob(d, [(x, y - .42 * s), (x - .16 * s, y - .16 * s), (x - .02 * s, y - .18 * s), (x - .1 * s, y + .06 * s), (x + .16 * s, y - .24 * s), (x + .02 * s, y - .24 * s), (x + .1 * s, y - .42 * s)], (242, 204, 92, 255), 2)
MARK = dict(castle=castle, tower=tower, tentacles=tentacles, volcano=volcano, pyramid=pyramid, portal=portal, endcity=endcity, ship=ship, bones=bones,
            blackcastle=lambda d, x, y, s: castle(d, x, y, s, (92, 62, 62, 255), (48, 26, 30, 255)), island=lambda d, x, y, s: island(d, x, y, s, (178, 192, 104, 255), (150, 146, 138, 255), ((232, 198, 92, 255), (196, 156, 60, 255))))

KIND = dict(
    sea=[(wave, 5), (ship, .5)],
    mine=[(lambda *a: mountain(*a, (178, 160, 140, 255), (134, 116, 100, 255)), 4), (cave, 1.6), (grass, 1)],
    forest=[(lambda *a: tree(*a, (116, 140, 70, 255), (82, 106, 54, 255)), 5), (lambda *a: pine(*a, (84, 116, 68, 255)), 3)],
    birch=[(lambda *a: tree(*a, (168, 178, 84, 255), (134, 146, 64, 255)), 4), (grass, 2)],
    meadow=[(grass, 4), (lambda *a: tree(*a, (150, 160, 78, 255), (112, 126, 58, 255)), 1.4)],
    home=[(house, 1.6), (field, 2), (grass, 1.5), (lambda *a: tree(*a, (150, 158, 76, 255), (112, 124, 56, 255)), 1.3)],
    moss=[(ruin, 1.4), (lambda *a: tree(*a, (96, 132, 74, 255), (68, 100, 56, 255)), 3)],
    savanna=[(acacia, 3), (grass, 2)], crystal=[(crystal, 3), (lambda *a: mountain(*a, (172, 148, 172, 255), (128, 104, 136, 255)), 1)],
    valley=[(lambda *a: mountain(*a, (166, 174, 122, 255), (124, 134, 90, 255)), 2), (lambda *a: pine(*a, (98, 126, 76, 255)), 2)],
    desert=[(dune, 3), (cactus, 2)], swamp=[(swamp, 3), (lambda *a: tree(*a, (104, 116, 74, 255), (76, 88, 56, 255)), 2)],
    snow=[(lambda *a: mountain(*a, (206, 210, 214, 255), (142, 152, 166, 255), (250, 252, 254, 255)), 4), (lambda *a: pine(*a, (104, 128, 122, 255), (244, 248, 250, 255)), 2)],
    crimson=[(lambda *a: fungus(*a, (150, 36, 38, 255), (238, 168, 84, 255)), 4), (flame, 1), (lambda *a: mountain(*a, (158, 84, 72, 255), (110, 48, 46, 255)), 1)],
    warped=[(lambda *a: fungus(*a, (34, 124, 118, 255), (238, 168, 84, 255)), 4), (grass, 1)], soul=[(bones, 1.6), (columns, 1), (grass, 1)],
    basalt=[(columns, 3), (flame, .6)], ash=[(lambda *a: mountain(*a, (142, 118, 108, 255), (98, 78, 74, 255)), 3), (flame, .8)], lava=[(lava, 5), (flame, .7)],
    cloud=[(cloud, 3), (MARK["island"], 1.2)], golden=[(lambda *a: tree(*a, (232, 198, 92, 255), (196, 156, 60, 255)), 4), (grass, 1)],
    jungle=[(lambda *a: tree(*a, (92, 140, 60, 255), (62, 104, 44, 255)), 5), (grass, 1)], ice=[(berg, 2), (wave, 3), (ship, .4)], castle=[(ruin, 1.5), (lambda *a: tower(*a, (186, 176, 158, 255), (128, 56, 44, 255)), 1), (grass, 2)],
    camp=[(tent, 2), (grass, 2), (acacia, 1)], mage=[(tower, 1), (lambda *a: pine(*a, (98, 118, 112, 255)), 3)],
    mushroom=[(lambda *a: fungus(*a, (186, 58, 46, 255), (246, 236, 214, 255)), 3), (grass, 1)], sculk=[(sculk, 3), (lambda *a: columns(*a, (72, 92, 104, 255)), 1)],
    deep=[(lambda *a: mountain(*a, (138, 140, 150, 255), (92, 94, 106, 255)), 3), (cave, 1)], void=[(lambda d, x, y, s: [d.ellipse([x + a * s - r, y - b * s - r, x + a * s + r, y - b * s + r], fill=(236, 220, 246, 230)) for a, b, r in ((-.3, .2, 3), (.1, .5, 4), (.3, .1, 2))], 3), (lambda *a: island(*a, (232, 226, 172, 255), (178, 170, 124, 255)), 1)],
    end=[(chorus, 3), (lambda *a: columns(*a, (70, 58, 86, 255)), .7), (grass, 1)], storm=[(bolt, 1.5), (lambda *a: mountain(*a, (150, 158, 172, 255), (104, 112, 130, 255)), 2)])

by_id = {q["id"]: q for q in missions}
keep = [(q["at"][0], q["at"][1], 1.55 if q["size"] >= 2.4 else 1.15 if q["size"] >= 1.7 else .95 if q["size"] >= 1.4 else .72) for q in missions]
for q in missions:
    for n in q.get("needs", []):
        if n in by_id:
            (x1, y1), (x2, y2) = q["at"], by_id[n]["at"]; k = max(2, int(math.hypot(x2 - x1, y2 - y1) / .3))
            keep += [(x1 + (x2 - x1) * i / k, y1 + (y2 - y1) * i / k, .3) for i in range(k + 1)]
hx, hy = cfg["heading"]
def font(s, w=700): f = ImageFont.truetype(str(HERE / "Cinzel.ttf"), s); f.set_variation_by_axes([w]); return f
half = max(4.75, font(64, 800).getlength(cfg["title"].upper()) / 2 / U + .75)
marks = cfg.get("marks", [])
start = by_id[TAB["start"]]["at"]
if cfg.get("nudge"):   # move labels, compass, dragon and landmarks to the nearest free spot
    ban = [(hx + k * .5, hy, 1.0) for k in range(-int(half * 2) - 2, int(half * 2) + 3)]
    def place(name, x, y, shape, near=.25):
        best = None
        for ox in np.arange(-4, 4.01, .2):
            for oy in np.arange(-3, 3.01, .2):
                pts_ = [(x + ox + a, y + oy + b, r) for a, b, r in shape]
                out = sum(max(0, L + .7 + r - a, a + r - R + .7, T + .7 + r - b, b + r - B + .7) for a, b, r in pts_)
                if name == "Start here" and any(math.hypot(x + ox - m["at"][0], y + oy - m["at"][1]) < math.hypot(x + ox - start[0], y + oy - start[1]) + .5 for m in missions if m["id"] != TAB["start"]): continue
                hit = sum(max(0, r + q * .9 - math.hypot(a - c, b - e)) for a, b, r in pts_ for c, e, q in keep + ban + taken)
                cost = out * 20 + hit * (40 if name == "Start here" else 6) + math.hypot(ox, oy) * near
                if best is None or cost < best[0]: best = (cost, ox, oy, hit + out)
        _, ox, oy, bad = best; taken.extend((x + ox + a, y + oy + b, r) for a, b, r in shape)
        if bad > .25: print("  tight:", name, round(bad, 2))
        return round(x + ox, 2), round(y + oy, 2)
    rows = [[l["text"], -3.6, l["y"]] for l in TAB.get("labels", [])]   # names of the rows, left of their first mission
    taken = [(x + (k - len(t) / 2 + .5) * .3, y, .3) for t, x, y in rows for k in range(len(t))]
    cfg["compass"] = place("compass", *cfg["compass"], [(0, 0, 1.4), (0, -1.6, .3)])
    if "dragon" in cfg: a = cfg["dragon"]; cfg["dragon"] = [*place("dragon", a[0], a[1], [(k * a[2] / 6, 0, .6) for k in range(-3, 4)]), a[2]]
    marks = [[k, *place(k, x, y, [(0, -.45 * s, .62 * s)]), s] for k, x, y, s in marks]
    cfg["labels"] = ([["Start here", *place("Start here", start[0] - 1.1, start[1] + 1.3, [((k - 4.5) * .26, 0, .2) for k in range(10)], 1.2)]] if not rows or cfg["chapter"] == "getting_started" else []) + [[t, *place(t, x, y, [((k - len(t) / 2 + .5) * .3, 0, .22) for k in range(len(t))])] for t, x, y in cfg["labels"]] + rows
    keep += [(x, y - .45 * s, .62 * s) for _, x, y, s in marks]
keep += [(hx + k * .7, hy, 1.0) for k in range(-int((half + .5) / .7 + .01) + 1, int((half + .5) / .7 + .01))] if half > 4.75 else [(hx + k * .7, hy, 1.0) for k in range(-6, 7)]
keep += [(x + (k - len(t) / 2 + .5) * .24, y, .42) for t, x, y in cfg["labels"] for k in range(len(t))]
cx, cy = cfg["compass"]; keep.append((cx, cy, 1.7)); dx, dy, dw = cfg.get("dragon", (0, 0, 0)); keep += [] if not dw else [(dx + k * dw / 6, dy, .85) for k in range(-3, 4)]
layer = Image.new("RGBA", (W, H)); draw = ImageDraw.Draw(layer)
spots, tries = [], 0
while tries < 9000:
    tries += 1; x, y = rnd.uniform(L + .9, R - .9), rnd.uniform(T + 1.2, B - .7); s = rnd.uniform(.62, 1.0)
    if any(math.hypot(x - a, (y - .3 * s) - b) < r + .36 * s for a, b, r in keep) or any(math.hypot(x - a, (y - b) * 1.25) < .46 * (s + c) for a, b, c in spots): continue
    spots.append((x, y, s))
for k, x, y, s in marks: MARK[k](draw, *px(x, y), s * U)
for x, y, s in sorted(spots, key=lambda p: p[1]):
    X, Y = px(x, y); inside = seamask[min(H - 1, int(Y)), min(W - 1, int(X))]
    near = sorted((math.hypot(x - a, y - b), k) for k, a, b in cfg["regions"]); kind = next(k for _, k in near if (k in LIQUID) == (inside > .55))
    if .3 < inside <= .55: continue
    fn = rnd.choices([f for f, _ in KIND[kind]], [c for _, c in KIND[kind]])[0]; fn(draw, X, Y, s * U)

# Dragon, compass and lettering
if dw:
  m = Image.open(HERE / "dragon-mask.png"); m = m.resize((int(dw * U), int(dw * U * m.height / m.width)), Image.LANCZOS)
  X, Y = px(dx, dy); layer.paste(Image.new("RGBA", m.size, (74, 30, 22, 255)), (int(X - m.width / 2), int(Y - m.height / 2)), m.point(lambda v: int(v * .86)))
X, Y = px(cx, cy)
for r, w in ((1.12, 4), (1.0, 2)): draw.ellipse([X - r * U, Y - r * U, X + r * U, Y + r * U], outline=INK + (210,), width=w)
for k in range(8):
    a = k * math.pi / 4; r = (1.32 if k % 2 == 0 else .74) * U; q = .2 * U
    tip = (X + math.sin(a) * r, Y - math.cos(a) * r)
    for sgn, c in ((1, (120, 48, 32, 255)), (-1, (232, 206, 156, 255))):
        e = a + sgn * math.pi / 8; blob(draw, [(X, Y), tip, (X + math.sin(e) * q, Y - math.cos(e) * q)], c, 2)
draw.text((X, Y - 1.62 * U), "N", font=font(38), fill=INK, anchor="mm")
shadow = layer.getchannel("A").filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * .28))
soft = Image.new("L", (W, H)); sd = ImageDraw.Draw(soft)
for t, x, y in cfg["labels"]: sd.text(px(x, y), t, font=font(33), fill=255, anchor="mm", stroke_width=9, stroke_fill=255)
halo = Image.new("RGBA", (W, H), (226, 200, 150, 0)); halo.putalpha(soft.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .7)))
layer = Image.alpha_composite(halo, layer)
draw = ImageDraw.Draw(layer)
for t, x, y in cfg["labels"]: draw.text(px(x, y), t, font=font(33), fill=(150, 34, 26) if t == "Start here" else INK, anchor="mm")
X, Y = px(hx, hy); hw, hh = half * U, .82 * U
for s in (-1, 1):
    blob(draw, [(X + s * (hw - 40), Y - hh + 30), (X + s * (hw + 84), Y - hh + 30), (X + s * (hw + 48), Y + 18), (X + s * (hw + 84), Y + hh + 16), (X + s * (hw - 40), Y + hh + 16)], (104, 30, 24, 255), 4)
blob(draw, [(X - hw, Y - hh), (X + hw, Y - hh), (X + hw, Y + hh), (X - hw, Y + hh)], (142, 42, 32, 255), 5)
draw.rectangle([X - hw + 10, Y - hh + 10, X + hw - 10, Y + hh - 10], outline=(226, 176, 92, 255), width=3)
for t, oy, s, c in ((cfg["number"].upper(), -34, 34, (240, 200, 122)), (cfg["title"].upper(), 20, 64, (255, 236, 196))):
    draw.text((X + 3, Y + oy + 3), t, font=font(s, 800), fill=(50, 12, 10, 255), anchor="mm"); draw.text((X, Y + oy), t, font=font(s, 800), fill=c, anchor="mm")

img.paste(Image.new("RGBA", (W, H), INK + (255,)), (3, 4), shadow); img = Image.alpha_composite(img, layer)
img.putalpha(Image.fromarray((alpha * 255).astype("uint8")))
name = cfg["chapter"]
GAP = 7 / 6   # FTB Quests spaces missions 7/6 apart per unit (quest_spacing 1.0) but sizes pictures without that gap
img.quantize(256, dither=Image.Dither.FLOYDSTEINBERG).save(Path(sys.argv[3]) / f"{name}.png") if cfg.get("small") else img.save(Path(sys.argv[3]) / f"{name}.png")
print(json.dumps({name: [{"image": f"rpgpack_quests:textures/{name}.png", "x": round((L + R) / 2, 3), "y": round((T + B) / 2, 3), "width": round((R - L) * GAP, 3), "height": round((B - T) * GAP, 3)}]}))
