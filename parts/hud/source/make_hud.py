#!/usr/bin/env python3
"""Draws the Oathfall HUD. Usage: make_hud.py CLIENT_JAR MODS_FOLDER OUT_PACK_FOLDER
Every picture keeps the original size and positions, so mods that borrow pieces of it keep working."""
import glob, io, json, pathlib, sys, zipfile
from PIL import Image

CLIENT, MODS, OUT = map(pathlib.Path, sys.argv[1:4])
BLACK = (10, 8, 11, 255)
GOLD = [(74, 47, 24), (116, 76, 36), (165, 116, 54), (208, 156, 82), (247, 211, 136)]   # dark to light
NIGHT = [(11, 11, 17), (17, 17, 24), (24, 24, 33), (33, 32, 43)]
RUBY = [(58, 6, 14), (110, 10, 20), (165, 18, 26), (212, 34, 34), (242, 84, 66), (255, 190, 160)]
VENOM = [(28, 34, 8), (54, 66, 12), (86, 104, 20), (122, 144, 34), (166, 186, 66), (222, 232, 146)]
WITHER = [(12, 10, 14), (26, 22, 28), (44, 38, 46), (64, 57, 66), (98, 88, 98), (160, 148, 156)]
SUN = [(110, 56, 6), (168, 96, 10), (222, 146, 20), (250, 190, 46), (255, 224, 104), (255, 250, 206)]
FROST = [(16, 56, 92), (34, 104, 152), (62, 154, 204), (112, 200, 236), (172, 232, 250), (240, 254, 255)]
AMBER = [(62, 24, 6), (112, 48, 10), (168, 80, 18), (214, 118, 36), (240, 164, 78), (255, 224, 170)]
EMERALD = [(8, 40, 18), (16, 82, 30), (30, 130, 44), (62, 178, 62), (128, 224, 98), (214, 255, 176)]
SAPPHIRE = [(12, 24, 64), (22, 50, 122), (36, 86, 180), (66, 130, 224), (124, 182, 250), (212, 236, 255)]
AMETHYST = [(34, 10, 60), (64, 22, 112), (102, 40, 170), (142, 70, 214), (188, 122, 246), (236, 208, 255)]
ROSE = [(62, 8, 40), (116, 16, 74), (176, 30, 112), (222, 62, 150), (248, 124, 192), (255, 212, 236)]
PEARL = [(52, 48, 46), (98, 92, 88), (148, 140, 132), (196, 188, 176), (228, 222, 210), (255, 252, 244)]

HEART = [".........", ".343.332.", ".4543332.", ".3433322.", ".3333221.", "..33221..", "...221...", "....1....", "........."]
RIM = [".###.###.", "#...#...#", "#.......#", "#.......#", "#.......#", ".#.....#.", "..#...#..", "...#.#...", "....#...."]
HELM = ["...#6#...", "..#####..", ".#54432#.", ".#54432#.", ".#00100#.", ".#54#32#.", ".#44#32#.", "..#4#2#..", "...###..."]
STEEL = [(24, 24, 32), (70, 72, 86), (112, 114, 128), (152, 156, 168), (198, 202, 210), (246, 248, 250)]


def solid(c):
    return c + (255,) if len(c) == 3 else c


def lum(p):
    return (p[0] * 30 + p[1] * 59 + p[2] * 11) // 100


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a[:3], b[:3]))


def clear(im, x, y, w, h):
    im.paste((0, 0, 0, 0), (x, y, x + w, y + h))


def sprite(im, x, y, rows, colour):
    """colour(letter, column, row) -> pixel or None"""
    clear(im, x, y, 9, 9)
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            p = None if ch == "." else colour(ch, c, r)
            if p:
                im.putpixel((x + c, y + r), solid(p))


def rim_gold(r, bright=False):
    return ((GOLD[4],) if bright else (GOLD[3], GOLD[2], GOLD[2], GOLD[2], GOLD[1], GOLD[1], GOLD[1], GOLD[0], GOLD[0]))[0 if bright else r]


def container(im, x, y, blink, well=(30, 10, 16)):
    inside = [[HEART[r][c] != "." for c in range(9)] for r in range(9)]
    sprite(im, x, y, RIM, lambda ch, c, r: (255, 246, 220) if blink else rim_gold(r))
    for r in range(9):
        for c in range(9):
            if inside[r][c]:
                im.putpixel((x + c, y + r), solid((74, 40, 34) if blink else well))


def heart(im, x, y, ramp, half=False, blink=False, hardcore=False):
    def colour(ch, c, r):
        if half and c > 4:
            return None
        p = ramp[int(ch)]
        if hardcore and (r, c) in {(3, 2), (3, 3), (3, 5), (3, 6), (4, 3), (4, 5)}:
            p = ramp[0]
        return mix(p, (255, 255, 255), .42) if blink else p
    sprite(im, x, y, HEART, colour)


def recolour(im, box, f):
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            p = im.getpixel((x, y))
            if p[3]:
                im.putpixel((x, y), f(p))


def bar(im, y, ramp, full, ticks=0):
    """182x5: gold rails with pointed ends, a dark well or a cut gem inside."""
    clear(im, 0, y, 182, 5)
    for x in range(182):
        end = x in (0, 181)
        for r in range(5):
            if end:
                p = GOLD[3] if r == 2 else GOLD[1] if r in (1, 3) else None
            elif r in (0, 4):
                p = GOLD[2] if r == 0 else GOLD[0]
                if x in (1, 180):
                    p = GOLD[1]
            else:
                p = ramp[{1: 4, 2: 3, 3: 2}[r]] if full else mix(NIGHT[r - 1], ramp[0], .45)
                if full and r == 1 and x % 13 in (4, 5):
                    p = ramp[5]
                if ticks and x % ticks == 0 and 4 < x < 178:
                    p = ramp[1] if full else mix(GOLD[0], NIGHT[1], .35)
            if p:
                im.putpixel((x, y + r), solid(p))


def slot_fill(r, height=20):
    return mix(NIGHT[3], NIGHT[0], min(1, max(0, r / height))) + (150,)


def frame(im, x, y, w, h, light=False, fill=None):
    """Black line, gold line, cut corners, like the buttons of the main menu."""
    clear(im, x, y, w, h)
    for r in range(h):
        for c in range(w):
            e = min(c, r, w - 1 - c, h - 1 - r)
            corner = min(c, w - 1 - c) + min(r, h - 1 - r)
            if corner < 2:
                continue
            if e == 0 or corner == 2:
                p = BLACK
            elif e == 1 or corner == 3:
                p = solid(mix(GOLD[4], GOLD[3], r / h) if light else mix(GOLD[3], GOLD[1], r / h))
            else:
                p = fill(c, r) if fill else None
            if p:
                im.putpixel((x + c, y + r), p)


def hotbar(im):
    frame(im, 0, 0, 182, 22, fill=lambda c, r: slot_fill(r))
    for i in range(1, 9):
        x = 20 * i
        for r in range(2, 20):
            im.putpixel((x, r), solid(mix(GOLD[1], GOLD[0], r / 22)))
            im.putpixel((x + 1, r), BLACK[:3] + (230,))
        for y, d in ((2, 1), (19, -1)):   # a small gold point where the divider meets the frame
            for dx in (-1, 0, 1, 2):
                im.putpixel((x + dx, y), solid(GOLD[2] if d > 0 else GOLD[1]))
            for dx in (0, 1):
                im.putpixel((x + dx, y + d), solid(GOLD[3] if d > 0 else GOLD[2]))


def selected(im):
    """The game draws only 22 of these rows, so the frame ends there."""
    clear(im, 0, 22, 24, 24)
    def ember(c, r):
        t = max(0, (r - 6) / 15)
        return mix((66, 24, 16), (176, 74, 20), t) + (150,)
    frame(im, 0, 22, 24, 22, light=True, fill=ember)
    for c in range(3, 21):
        for r in (24, 41):
            im.putpixel((c, r), solid(GOLD[2] if r == 24 else GOLD[1]))
    for r in range(24, 42):
        for c in (2, 21):
            im.putpixel((c, r), solid(GOLD[1]))
    for x, y in ((11, 22), (12, 22), (11, 43), (12, 43)):
        im.putpixel((x, y), solid(GOLD[4]))


def widgets(im):
    hotbar(im)
    selected(im)
    for u in (24, 53):
        box = im.crop((u, 22, u + 29, 46)).getbbox()
        frame(im, u + box[0], 22 + box[1], box[2] - box[0], box[3] - box[1], fill=lambda c, r: slot_fill(r))


def icons(im):
    for v, hard in ((0, False), (45, True)):
        for u, blink in ((16, False), (25, True), (34, False), (43, True)):
            container(im, u, v, blink)
        for u, ramp in ((52, RUBY), (88, VENOM), (124, WITHER)):
            for k in range(4):
                heart(im, u + 9 * k, v, ramp, half=k % 2, blink=k > 1, hardcore=hard)
        for u, ramp in ((160, SUN), (178, FROST)):
            for k in range(2):
                heart(im, u + 9 * k, v, ramp, half=k, hardcore=hard)
    for u, blink in ((52, False), (61, True), (70, False), (79, True)):    # hearts of what you ride
        container(im, u, 9, blink, well=(28, 18, 14))
    for k in range(4):
        heart(im, 88 + 9 * k, 9, AMBER, half=k % 2, blink=k > 1)
    for u, filled in ((16, 0), (25, 5), (34, 9), (43, 9)):
        sprite(im, u, 9, HELM, lambda ch, c, r: rim_gold(r) if ch == "#" else ((190, 24, 26) if c < filled else (70, 20, 22)) if ch == "6" else STEEL[int(ch)] if c < filled else (26, 25, 34))
    for u in (16, 133, 124):                                               # empty food: bronze line, dark inside
        recolour(im, (u, 27, u + 9, 36), lambda p: solid(GOLD[1]) if lum(p) < 12 else p)
    for u in (52, 61, 88, 97):
        recolour(im, (u, 27, u + 9, 36), lambda p: tuple(min(255, int(a * b)) for a, b in zip(p, (1.06, .98, .86))) + (255,))
    bar(im, 64, EMERALD, False, ticks=18)
    bar(im, 69, EMERALD, True, ticks=18)
    bar(im, 84, SAPPHIRE, False)
    bar(im, 89, SAPPHIRE, True)
    recolour(im, (0, 94, 36, 112), lambda p: solid(GOLD[min(4, lum(p) // 45)]) if lum(p) > 20 else p)


def bars(im):
    for i, ramp in enumerate((ROSE, SAPPHIRE, RUBY, EMERALD, SUN, AMETHYST, PEARL)):
        bar(im, i * 10, ramp, False)
        bar(im, i * 10 + 5, ramp, True)


def gilded(im):
    """Grey metal becomes dark metal with gold edges."""
    def f(p):
        if p[3] < 255 or max(p[:3]) - min(p[:3]) > 40:
            return p
        l = lum(p)
        return solid(BLACK if l < 30 else mix(NIGHT[0], NIGHT[3], (l - 30) / 95) if l < 125 else mix(GOLD[1], GOLD[4], (l - 125) / 130))
    recolour(im, (0, 0, *im.size), f)


def minimap(im):
    recolour(im, (0, 0, *im.size), lambda p: p if p[3] < 255 or lum(p) < 42 else solid(mix(GOLD[1], GOLD[4], (lum(p) - 42) / 160)))


GUI = "assets/minecraft/textures/gui/"
JOBS = [("minecraft", GUI + "icons.png", icons), ("minecraft", GUI + "widgets.png", widgets), ("minecraft", GUI + "bars.png", bars),
        ("xaerominimap", "assets/xaerobetterpvp/gui/minimap_frame.png", minimap),
        ("spell_engine", "assets/spell_engine/textures/hud/widgets.png", gilded),
        ("combatroll", "assets/combatroll/textures/hud/widgets.png", gilded)]


def main():
    for mod, path, draw in JOBS:
        jar = CLIENT if mod == "minecraft" else glob.glob(f"{MODS}/{mod}-*.jar")[0]
        with zipfile.ZipFile(jar) as z:
            im = Image.open(io.BytesIO(z.read(path))).convert("RGBA")
        draw(im)
        (OUT / path).parent.mkdir(parents=True, exist_ok=True)
        im.save(OUT / path)
    (OUT / "pack.mcmeta").write_text(json.dumps({"pack": {"pack_format": 15, "description": "Oathfall HUD"}}) + "\n")


main()
