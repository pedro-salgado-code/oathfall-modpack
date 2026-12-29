"""Draws every picture of the fruit gear. python3 -I draw.py <out folder>
Weapons and bows: 32x32, u runs along the weapon (0 bottom left, about 40 top right), v across it (plus is the upper left side).
Rings, necklaces and the heart: 16x16."""
import math, os, sys
from PIL import Image

R = math.sqrt(.5)
def ramp(s): return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for c in s.split()]

def outline(im, dark=.26):
    px = {(x, y): im.getpixel((x, y)) for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3]}
    for (x, y), c in px.items():
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = x + dx, y + dy
            if 0 <= n[0] < im.width and 0 <= n[1] < im.height and n not in px:
                im.putpixel(n, tuple(int(k * dark) for k in c[:3]) + (255,))
    return im

def paint(layers):
    im = Image.new("RGBA", (32, 32))
    for y in range(32):
        for x in range(32):
            X, Y = x + .5 - 1.8, 30.2 - y - .5
            u, v = (X + Y) * R, (Y - X) * R
            for f, cols in layers:
                t = f(u, v)
                if t is not None: im.putpixel((x, y), cols[min(len(cols) - 1, max(0, int(t * len(cols))))])
    return outline(im)

# Shapes: return a shade from 0 (dark) to 1 (light), or None outside
def rod(a, b, w=1.0, wave=0, band=5):
    def f(u, v):
        off = wave * math.sin(u * .8)
        if a <= u <= b and abs(v - off) <= w: return .45 + (v - off) / (2 * w) * .6 + (.25 if int(u / band) % 2 else -.1)
    return f
def disc(cu, cv, r): return lambda u, v: 1 - math.hypot(u - cu - r * .3, v - cv - r * .35) / (r * 1.6) if math.hypot(u - cu, v - cv) <= r else None
def diamond(cu, cv, lu, lv): return lambda u, v: .5 + (v - cv) / lv * .45 + (u - cu) / lu * .2 if abs(u - cu) / lu + abs(v - cv) / lv <= 1 else None
def ring(cu, cv, r, w, a0=-180, a1=180, taper=0):
    def f(u, v):
        d, a = math.hypot(u - cu, v - cv), math.degrees(math.atan2(v - cv, u - cu))
        for aa in (a, a + 360, a - 360):
            if a0 <= aa <= a1:
                ww = w * (1 - taper * (aa - a0) / (a1 - a0))
                if abs(d - r) <= ww: return .7 + (d - r) / (2 * ww) * .7
    return f
def seg(p, q, w0, w1=None):
    w1 = w0 if w1 is None else w1
    def f(u, v):
        du, dv = q[0] - p[0], q[1] - p[1]
        t = max(0, min(1, ((u - p[0]) * du + (v - p[1]) * dv) / (du * du + dv * dv)))
        if math.hypot(u - p[0] - t * du, v - p[1] - t * dv) <= w0 + (w1 - w0) * t: return .25 + .7 * t
    return f
def blade(a, b, half, bend=0, tip=5, split=True, teeth=0):
    """A blade from a to b: half its width along the way, bend moves it sideways toward the tip."""
    def f(u, v):
        if not a <= u <= b: return None
        t = (u - a) / (b - a)
        w = half(t) if callable(half) else half
        if b - u < tip: w *= (b - u) / tip
        if teeth and int(u / 1.4) % 2: w += teeth
        c = bend * t * t
        if abs(v - c) > w + .25: return None
        s = (v - c) / (w + .25)
        return (.78 if s > 0 else .3) + s * .2 if split else .55 + s * .45
    return f
def two(f): return [f(1), f(-1)]
def crescent(cu, cv, r, w, side):
    """An axe head: thick in the middle, sharp at both ends, edge away from the shaft."""
    def f(u, v):
        d = math.hypot(u - cu, (v - cv) * side)
        a = math.degrees(math.atan2((v - cv) * side, u - cu))
        if 18 <= a <= 162:
            ww = w * math.sin(math.radians((a - 18) / 144 * 180)) ** .6
            if r - ww <= d <= r: return 1 - (r - d) / max(ww, .1) * .9
    return f

STEEL = ramp("3b4252 6b7689 a7b2c4 e6edf7"); DARK = ramp("1c1b2a 33324a 53516f 7d7a9c"); GOLD = ramp("6b4510 b07a1c e6b53a ffe890"); WOOD = ramp("2f1d10 543519 7c5429 a47a42")
LEATHER = ramp("33201a 57362a 7a5140 a07560")

FLAME = ramp("9c1b08 e2490d ff8c1a ffd24a fff6c0"); ICE = ramp("1f5fa8 3f97d8 7fd0f5 c9f4ff ffffff"); BOLT = ramp("8a6a00 e0b400 ffe23a fff9b0 ffffff")
MIST = ramp("5c6f80 8ba2b3 b9ccd8 e4f0f5 ffffff"); FIST = ramp("7a1424 b8283a e4505a ff9a90 ffe0d0"); GRAV = ramp("23104a 48219a 7b45e0 b08cff e9dcff")
SURG = ramp("0c5a6b 1597a8 3fd6d8 a5fff4 ffffff"); FEST = ramp("a01468 e02a8c ff63b4 ffb0dc fff0fa"); STAR = ramp("202a78 3a4fc8 6f8cff b9c8ff ffffff")
LEAF = ramp("1c5426 2f8736 5cbf45 a9ea70 eaffc0"); FILM = ramp("222226 4a4a52 85858f c9c9d2 ffffff"); HOLY = ramp("b9861c eac04a ffe88c fff8d2 ffffff"); NIGHT = ramp("120a1c 2c1540 55246e 8f3da8 d98af0")
COLORS = dict(pyro=FLAME, nowy=ICE, lectro=BOLT, nebu=MIST, zyra=FIST, atsu=GRAV, ope=SURG, sonna=FEST, nita=STAR, vita=LEAF, fryda=FILM, goddy=HOLY, darky=NIGHT)

def wavy(half, k=.9, amp=.5): return lambda t: half + amp * math.sin(t * 22 * k)
WEAPONS = dict(
    # Emberheart: a flamberge whose core burns
    pyro=[(rod(0, 10, 1.1), LEATHER), (disc(1.2, 0, 1.9), GOLD), (blade(11, 41, wavy(3.4)), ramp("4a1408 8f2a0c d9520f ff9a2a")), (blade(12, 38, .9, split=False), FLAME)]
        + two(lambda s: (seg((11, 0), (13.5, 6 * s), 1.4, .6), GOLD)) + [(disc(11.5, 0, 2.2), FLAME)],
    # Winter's Verdict: a glaive of clear ice
    nowy=[(rod(0, 24, .95), ramp("1b2c4a 2f4d78 4e78a8 8db6d8")), (diamond(1.5, 0, 2.6, 1.7), ICE), (blade(23, 41, lambda t: 3.6 - 1.2 * t, bend=2.2, tip=7), ICE),
          (seg((24, -1), (29, -6), 1.3, .3), ICE), (seg((24, 1), (21, 5.5), 1.1, .3), ICE), (diamond(23.5, 0, 2.4, 2.2), ramp("2a69c0 63b8ff e8faff"))],
    # Stormspike: a spear with a jagged bolt for a head
    lectro=[(rod(0, 26, .95, band=3), DARK), (disc(1.4, 0, 1.7), BOLT), (diamond(25.5, 0, 1.8, 4.4), GOLD), (seg((25, 0), (31, 2.4), 1.7, 1.5), BOLT), (seg((31, 2.4), (32, -2.2), 1.5, 1.4), BOLT), (seg((32, -2.2), (41, 1), 1.6, .3), BOLT)],
    # Mistwalker: a long thin curved blade
    nebu=[(rod(0, 12, 1.0, band=2), ramp("26323c 43545f 6c808c 9db0ba")), (blade(12, 42, 2.0, bend=4.2, tip=7), MIST), (blade(14, 36, .5, bend=2.4, split=False), ramp("4f6f86 7fa6bd")), (diamond(12.5, 0, 1.4, 4.2), ramp("35506a 5f86a5 a0c8e0"))],
    # Worldbreaker: a great axe like two fists
    zyra=[(rod(0, 34, 1.1), ramp("2a1a1a 4b2c2a 70443c 9a6a58")), (disc(1.4, 0, 1.8), FIST), (crescent(28, 0, 9.5, 6.2, 1), ramp("54101c 9a2230 d8505a ffc0b0 ffffff")), (crescent(28, 0, 9.5, 6.2, -1), ramp("400c18 7c1a28 b83a48 f09088 ffe0d8")),
          (diamond(28, 0, 6.5, 3.2), DARK), (disc(28, 0, 1.8), FIST), (diamond(36.5, 0, 3.6, 1.6), STEEL)],
    # Collapsar: a maul with a black hole in its head
    atsu=[(rod(0, 26, 1.1), DARK), (disc(1.4, 0, 1.8), GRAV), (ring(31, 0, 6, 1.4, -165, 165), ramp("241648 4326a0 7b45e0 b08cff")), (disc(31, 0, 3.9), ramp("05030c 0b0618 160c30 2c1760")), (ring(31, 0, 4, .6, 20, 200), ramp("ff9cf0 ffe4ff")), (diamond(24, 0, 2.6, 3.2), GRAV)]
        + two(lambda s: (diamond(30.5, 7 * s, 2.6, 1.6), GRAV)),
    # Meridian: a surgeon's blade that opens space
    ope=[(rod(0, 12, 1.05, band=3), ramp("0e2a33 1c4a56 357682 6fb0b8")), (blade(12, 42, lambda t: 1.6 + 1.6 * t, bend=1.0, tip=9), ramp("5f7f90 9bbccb d2ebf2 ffffff")), (blade(16, 40, .6, bend=.4, split=False), SURG), (ring(13, 0, 3.2, .9), SURG), (disc(1.3, 0, 1.6), SURG)],
    # Crescendo: a festival axe shaped by sound
    sonna=[(rod(0, 34, 1.0, band=2.5), ramp("5a1a4a 962c74 d05aa0 ffe08a")), (crescent(27, 0, 10, 4.6, 1), FEST), (ring(27, 0, 6, .8, 30, 150), GOLD), (crescent(27, 0, 7.2, 3.4, -1), ramp("a87010 e8b030 ffe070 fffbd0")), (disc(27, 0, 2.6), GOLD), (disc(27, 0, 1.3), FEST), (disc(1.4, 0, 1.8), GOLD), (diamond(36, 0, 3, 1.5), FEST)],
    # Starfall: a claymore of night sky, stars along the blade
    nita=[(rod(0, 10, 1.1), DARK), (diamond(1.4, 0, 2.4, 2.2), STAR), (blade(11, 41.5, lambda t: 3.7 - .8 * t, tip=8), ramp("141a4c 26327c 3f55b8 7f9cff"))]
        + [(diamond(u, v, 1.7, 1.7), ramp("b9c8ff ffffff")) for u, v in ((17, 1), (23, -1.2), (28.5, .8), (34, -.4))] + two(lambda s: (seg((11, 0), (14.5, 6.2 * s), 1.3, .4), GOLD)) + [(diamond(11.5, 0, 2.6, 2.6), ramp("ffd76a fff6c8 ffffff"))],
    # Thornmother: a living glaive
    vita=[(rod(0, 25, 1.0, .5), WOOD), (diamond(1.6, 0, 2.3, 1.8), LEAF), (blade(24, 41, lambda t: 3.8 - t, bend=3, tip=8, teeth=.7), LEAF), (blade(26, 38, .5, bend=2, split=False), ramp("d8f7a0 f4ffd8")), (diamond(12, 2.6, 2.8, 1.4), LEAF), (diamond(18, -2.6, 2.8, 1.4), LEAF)]
        + [(disc(24 + 2.2 * math.cos(k * 1.2566), 2.2 * math.sin(k * 1.2566), 1.5), ramp("a5245c e0498a ff8fbc ffe0ee")) for k in range(5)] + [(disc(24, 0, 1.2), GOLD)],
    # Final Cut: a rapier, its guard a film reel
    fryda=[(rod(0, 10, 1.0, band=2), ramp("141416 2c2c32 54545e 8a8a96")), (blade(12, 42, lambda t: 1.5 - .5 * t, tip=5), STEEL), (disc(11.5, 0, 4.6), FILM[:3])] + [(disc(11.5 + 2.7 * math.cos(k * 1.2566), 2.7 * math.sin(k * 1.2566), .95), ramp("f4f4ff ffffff")) for k in range(5)]
        + [(disc(11.5, 0, 1.1), ramp("d02020 ff6a50")), (disc(1.3, 0, 1.6), ramp("8a1414 d02020 ff6a50"))],
    # Dawnpiercer: a winged spear of light
    goddy=[(rod(0, 26, .95), ramp("8a7a5a b8a880 e4d8b4 fffbe8")), (disc(1.4, 0, 1.7), GOLD), (blade(26, 42, lambda t: 2.9 - .9 * t, tip=9), ramp("e0a83a ffe08a fff6d0 ffffff")), (ring(27, 0, 4.4, .7, 60, 300), GOLD)]
        + [(seg((25, s), (31 - 3 * k, (8 - k) * s), 1.0, .3), ramp("cfd6e8 eef2ff ffffff")) for s in (1, -1) for k in range(3)] + [(disc(26, 0, 1.7), HOLY)],
    # Nightreaper: a scythe with one eye
    darky=[(rod(0, 30, 1.0, .35), ramp("120e18 2a2036 473558 6e5688")), (diamond(1.6, 0, 2.6, 1.6), NIGHT), (ring(20, 1, 10.6, 2.6, 5, 112, .88), ramp("2c1540 55246e a04cc0 e8b0ff")), (diamond(30, .3, 3.2, 2.8), DARK), (disc(30, .3, 1.6), ramp("c01030 ff4a5a ffd0d0"))],
)

def bow(limb, string, orn, pull):
    a, b, d = (3, 3), (38, 3), {None: 0, 0: 2.5, 1: 5, 2: 8}[pull]
    L = []
    if pull is not None:
        tail = 3 - d
        L += [(seg((20.5, tail), (20.5, tail + 12), .55), WOOD), (diamond(20.5, tail + 12, 1.7, 2.6), STEEL), (seg((20.5, tail), (20.5, tail + 2), 1.1, .6), ramp("c8c8d0 ffffff"))]
    L += [(seg(a, (20.5, 3 - d), .42), string), (seg((20.5, 3 - d), b, .42), string)]
    def arc(u, v):
        if not 2 <= u <= 39: return None
        t = (u - 2) / 37; c = 2 + 6.4 * math.sin(math.pi * t) ** .8; w = 1.0 + 1.1 * math.sin(math.pi * t) + (.5 if int(u / 3) % 2 else 0)
        if abs(v - c) <= w: return .5 + (v - c) / (2 * w) * .8
    return L + [(arc, limb)] + [(lambda u, v, f=f: f(u, v + 2.2), cols) for f, cols in orn]

BOWS = dict(
    skyfire=(ramp("7c1c08 c8480e ff9420 ffe070"), ramp("fff0a0 ffffff"), [(seg((10, 9), (5, 14), 1.5, .3), FLAME), (seg((31, 9), (36, 14), 1.5, .3), FLAME), (disc(20.5, 11, 2.3), BOLT), (seg((20.5, 12), (20.5, 16.5), 1.4, .3), FEST)]),
    hoarfern=(ramp("24583a 3f8f58 7fcf9a dcfff0"), ramp("bfe8ff ffffff"), [(diamond(9, 11, 2, 3.6), ICE), (diamond(32, 11, 2, 3.6), ICE), (diamond(14, 14, 1.7, 2.4), LEAF), (diamond(27, 14, 1.7, 2.4), LEAF), (disc(20.5, 11, 2.2), MIST)]),
    event_horizon=(ramp("151040 2c2380 5a4ad0 a49cff"), ramp("a5fff4 ffffff"), [(ring(20.5, 11, 3.8, .9), GRAV), (disc(20.5, 11, 2.3), ramp("04020a 0c0820 1c1040")), (diamond(8, 8, 1.8, 1.8), ramp("b9c8ff ffffff")), (diamond(33, 8, 1.8, 1.8), ramp("b9c8ff ffffff")), (disc(20.5, 15.4, 1.1), SURG)]),
    duskdawn=(ramp("b07a1c e6b53a ffe890 ffffff"), ramp("ffd0d0 ffffff"), [(disc(20.5, 11, 2.4), FIST), (diamond(20.5, 11, 1.2, 1.6), ramp("ffffff ffffff"))] + [(seg((30, 10), (35 - 2 * k, 14 + k), 1.1, .3), NIGHT) for k in range(2)] + [(seg((11, 10), (6 + 2 * k, 14 + k), 1.1, .3), ramp("e4e8f8 ffffff")) for k in range(2)]),
)
def half_night(im):   # Dusk and Dawn: the upper limb is night
    out = im.copy()
    for x in range(32):
        for y in range(32):
            r, g, b, a = im.getpixel((x, y))
            u = ((x - 1.3) + (29.7 - y)) * R; v = ((29.7 - y) - (x - 1.3)) * R
            if a and u > 23 and v > 4 and r > 120 and g > 80 and b < 200:
                k = (r + g) / 510; out.putpixel((x, y), (int(150 * k), int(70 * k), int(200 * k), a))
    return out

# 16x16: letters pick a shade, 1 dark to 5 light
MOTIF = dict(
    pyro="..3...|.343..|.3443.|345443|345542|.2443.", nowy="..5...|.454..|34543.|24443.|.343..|..2...", lectro="..443.|.443..|44554.|..443.|.443..|.3....", nebu=".344..|34553.|455543|344455|.23344|..223.",
    zyra=".4444.|455443|444443|434343|.33333|..222.", atsu=".4444.|42..14|4.11.4|4.11.4|41..24|.4444.", ope="444444|4....4|4.55.4|4.55.4|4....4|444444", sonna="..4455|..4..5|..4..4|.44.44|444.44|.3....",
    nita="..5...|..5...|455554|.4554.|.4.44.|4....4", vita="...445|.44554|445544|45544.|.5444.|3.....", fryda="414141|444444|455554|455554|444444|141414", goddy=".5555.|5....5|.5555.|4.44.4|44..44|4....4", darky=".3333.|344443|45..54|45..54|344443|.3333.")
def blit(im, art, cols, x0, y0):
    for y, row in enumerate(art.split("|")):
        for x, c in enumerate(row):
            if c != "." and 0 <= x0 + x < 16 and 0 <= y0 + y < 16: im.putpixel((x0 + x, y0 + y), cols[int(c) - 1])
def band(im, cx, cy, r, cols, w=.75):
    for y in range(16):
        for x in range(16):
            d = math.hypot(x + .5 - cx, y + .5 - cy)
            if abs(d - r) <= w: im.putpixel((x, y), cols[min(3, max(0, int((.5 - (x + y - cx - cy) / (3.2 * r)) * 4)))])
METAL = dict(pyro=DARK, nowy=STEEL, lectro=DARK, nebu=STEEL, zyra=GOLD, atsu=DARK, ope=STEEL, sonna=GOLD, nita=GOLD, vita=WOOD, fryda=STEEL, goddy=GOLD, darky=DARK)
def finger_ring(f):
    im = Image.new("RGBA", (16, 16)); band(im, 9.5, 10, 4.3, METAL[f]); im = outline(im)
    gem = Image.new("RGBA", (16, 16)); blit(gem, MOTIF[f], COLORS[f], 2, 2); outline(gem, .3)
    im.alpha_composite(gem); return im
NECK = dict(skyfire=("pyro", "sonna", "lectro"), hoarfern=("nowy", "vita", "nebu"), event_horizon=("atsu", "nita", "ope"), duskdawn=("goddy", "zyra", "fryda", "darky"))
CHAIN = dict(skyfire=GOLD, hoarfern=STEEL, event_horizon=DARK, duskdawn=GOLD)
def necklace(g):
    im = Image.new("RGBA", (16, 16))
    for i in range(200):
        a = math.radians(-215 + 250 * i / 199); x, y = 8 + 6.2 * math.cos(a), 6.2 + 5.2 * math.sin(a)
        im.putpixel((min(15, int(x)), min(15, max(0, int(y)))), CHAIN[g][1 + (i // 9) % 3])
    im = outline(im)
    gem, fruits = Image.new("RGBA", (16, 16)), NECK[g]
    spots = {3: [(2, 7), (6, 9), (10, 7)], 4: [(1, 6), (4, 10), (9, 10), (12, 6)]}[len(fruits)]
    big = "..4..|.454.|34543|.343.|..2.."; small = ".4.|454|343|.2."
    for f, (x, y) in zip(fruits, spots): blit(gem, big if len(fruits) == 3 and x == 6 else small, COLORS[f], x, y)
    im.alpha_composite(outline(gem, .3)); return im
def heart():
    im = Image.new("RGBA", (16, 16)); cols = ramp("5a1030 a01c50 e8407c ff9ab0 fff2d8")
    blit(im, "..33..33..|.34433443.|345544443.|3455444433|3444444432|.34444432.|..344432..|...3432...|....32....", cols, 3, 5)
    blit(im, "...44.|..434.|3.33..|.33...", LEAF, 7, 1)
    for x, y, f in ((7, 9, "pyro"), (9, 8, "nowy"), (8, 11, "lectro"), (10, 10, "nita")): im.putpixel((x, y), COLORS[f][3])
    return outline(im)

def pictures():
    for f, layers in WEAPONS.items(): yield f"blade_{f}", paint(layers)
    for g, (limb, string, orn) in BOWS.items():
        for pull in (None, 0, 1, 2):
            im = paint(bow(limb, string, orn, pull))
            yield f"bow_{g}" + ("" if pull is None else f"_pulling_{pull}"), half_night(im) if g == "duskdawn" else im
    for f in COLORS: yield f"ring_{f}", finger_ring(f)
    for g in NECK: yield f"necklace_{g}", necklace(g)
    yield "fruit_heart", heart()

if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for name, im in pictures(): im.save(f"{sys.argv[1]}/{name}.png")
