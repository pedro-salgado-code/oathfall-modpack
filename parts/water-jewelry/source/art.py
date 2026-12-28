#!/usr/bin/env python3
"""art.py <jewelry jar extracted> <relics jar extracted>: draws the pictures of the elemental sets into oathfall-water/resources.
Rings, chains and the orb start from the pictures of those two mods, so the set matches the other gems. The gems, pendants and animals are drawn here."""
import colorsys, pathlib, sys
from PIL import Image
JEWELRY, RELICS = (pathlib.Path(p) / f"assets/{n}/textures" for p, n in zip(sys.argv[1:3], ("jewelry", "relics_rpgs")))
OUT = pathlib.Path(__file__).resolve().parent / "oathfall-water/resources/assets"
rgb = lambda h: tuple(bytes.fromhex(h)) + (255,)
SEA = {k: rgb(v) for k, v in dict(o="0c3558", d="15609a", b="1f8fc4", m="2fc0d2", l="7cecdc", w="f2fffb", s="082540").items()}
PEARL = {k: rgb(v) for k, v in dict(P="fff6ec", p="f3cfc4", q="c99aa0", r="7c5a72").items()}
COLORS = SEA | PEARL
shades = lambda *hexes: {k: rgb(v) for k, v in zip("odbmlws", hexes)}   # dark to light, and a shadow
LEAF = shades("2c3a0c", "55741a", "86a824", "b4d43a", "dcf07c", "fcffe4", "1c2608")
WIND = shades("4a5a70", "7f93a8", "a9bccb", "cfdee6", "ecf6f8", "ffffff", "37445a")
ROCK = shades("3a2417", "7a3d16", "b8641c", "e8962e", "ffc862", "fff3cc", "24160e")
BLOOM = shades("5c1f4a", "a83a7a", "e066a4", "f79ac4", "ffd0e2", "fff6c0", "3c1230")


def base(path):
    return Image.open(path).convert("RGBA")


def stamp(im, rows, x0=0, y0=0, colors=COLORS):
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                im.putpixel((x0 + x, y0 + y), colors[c])
    return im


def recolor(im, change):
    out = im.copy()
    for y in range(16):
        for x in range(16):
            p = im.getpixel((x, y))
            if p[3]:
                h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in p[:3]))
                new = change(x, y, h, l, s)
                if new:
                    out.putpixel((x, y), tuple(round(v * 255) for v in colorsys.hls_to_rgb(*new)) + (p[3],))
    return out


def erase(im, box):
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            im.putpixel((x, y), (0, 0, 0, 0))
    return im


def save(im, name):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    im.save(p)


silver = lambda x, y, h, l, s: (.5, min(.97, l * 1.25), .28)
fire_to_water = lambda h, l, s: ((.56 - .9 * min(h if h < .5 else 0, .16), l, min(s, .85)))
orb = lambda x, y, h, l, s: fire_to_water(h, l, s) if y < 12 or (y == 12 and s > .9 and l > .4) else None   # the stand stays wooden

GEM = ["......oo", ".....oloo", ".....olmo", "....ollmdo", "....owlmdo", "...owllmbdo", "...owlmmbdo", "..owllmmbbdo", "..olwlmmbbdo", "..ollmmbbddo", "..obmmbbdddo", "...obbbbddo", "...soddddos", ".....ssss"]
DROP = ["..oo", "..lo", ".olmo", ".wlbo", "owmmbo", "olmbdo", ".oddo"]
SHELL = ["...rrr...", ".rrPpPrr.", "rPqPpPqpr", "rPqPpPqpr", ".rPqPqpr.", "..rPpqr..", "..rrlrr.."]
STONE = ["..oo", ".olmo", "owlmbo", "olmbdo", ".oddo"]
PERIDOT = ["...oooooo...", "..olwllmmo..", ".olwllmmmbo.", "ollllmmmbbdo", "olmmmmbbbbdo", "ombbbbbbdddo", ".ombbbbdddo.", "..ombbdddo..", "...ombddo...", "....oddo....", ".....oo....."]
PENDANT = [".oooo.", "owllmo", "olmmbo", "ombbdo", ".obdo.", "..oo.."]
FROG = ["..ooo....ooo..", ".olwso..olwso.", ".olsso..olsso.", "ommmmoooommmbo", "omllllllmmmbbo", "olooooooooobbo", ".ollllllmmbbo.", ".owwwllllmbbo.", "oowwwwlllmbboo", "olmowwwllmobdo", "ombomllmmbombo", "oooooo..oooooo"]
SWIRL = [".ooo.", "owwlo", "ollwo", "omowo", ".ooo."]
FEATHER = ["......oo", ".....owo", "...oowlo", "..owlmo.", ".owlmbo.", ".olmbo..", ".osoo...", ".s......"]
CRYSTAL = ["..o..", ".owo.", "owlmo", "olmbo", ".odo."]
TABLET = ["ssssss.", "slmbdss", "sbwlbds", "sbllmds", "sdmbdss", ".sssss."]
FLOWER = [".oo.oo.", "omlolmo", "ollwlbo", ".owwwo.", "ombwlbo", "obdobdo", ".oo.oo."]
DOLPHIN = ["................", "......oo........", "......odo.......", "....oobbooo.....", "...olllmmbdoo...", "..owllmmmbbbdo..", ".ollsllmmbbbbdo.", "olwwwwllmmbbbdo.", ".ooowwwwlmmbbbdo", "....ooowwlmmbbdo", "...odboowwlmbbdo", "...oddo.oowlmbdo", "....oo....olmdo.", "........ooobbdo.", ".......obbdbddoo", "........oooooddo"]
J, R = "jewelry/textures/item/", "relics_rpgs/textures/"
new = lambda: Image.new("RGBA", (16, 16))
save(stamp(new(), GEM, 2, 1), J + "aquamarine.png")
save(stamp(recolor(base(JEWELRY / "item/sapphire_ring.png"), silver), STONE, 1, 1), J + "aquamarine_ring.png")
save(stamp(recolor(base(JEWELRY / "item/netherite_sapphire_ring.png"), lambda x, y, h, l, s: (.57, l * .5, .7) if x < 8 and s > .7 and .5 < h < .7 else None), STONE, 1, 1), J + "netherite_aquamarine_ring.png")
for kind in ("", "netherite_"):
    save(stamp(erase(base(JEWELRY / f"item/{kind}topaz_necklace.png"), (0, 10, 16, 16)), DROP, 4, 9), J + kind + "aquamarine_necklace.png")
save(recolor(base(JEWELRY / "item/unique_healing_ring.png"), lambda x, y, h, l, s: None if x < 8 and y < 7 else (.51 + .08 * (1 - l), l * .72, .75)), J + "unique_water_ring.png")
save(stamp(recolor(erase(base(JEWELRY / "item/netherite_topaz_necklace.png"), (0, 9, 16, 16)), lambda x, y, h, l, s: (.5 + .08 * (1 - l), l * .85, .7)), SHELL, 3, 9), J + "unique_water_necklace.png")
save(stamp(new(), DOLPHIN), R + "item/jewel_figurine_aquamarine.png")
save(recolor(base(RELICS / "item/medium_proc_fire_power.png"), orb), R + "item/medium_proc_water_power.png")
for f in ("spell/medium_use_{}_power.png", "mob_effect/medium_{}_power.png"):
    save(recolor(base(RELICS / f.format("fire")), orb), R + f.format("water"))

save(stamp(new(), PERIDOT, 2, 2, LEAF), J + "peridot.png")
bronze = lambda x, y, h, l, s: (.09, l * .85, .45)
save(stamp(recolor(base(JEWELRY / "item/sapphire_ring.png"), bronze), STONE, 1, 1, LEAF), J + "peridot_ring.png")
save(stamp(recolor(base(JEWELRY / "item/netherite_sapphire_ring.png"), lambda x, y, h, l, s: (.22, l * .5, .7) if x < 8 and s > .7 and .5 < h < .7 else None), STONE, 1, 1, LEAF), J + "netherite_peridot_ring.png")
for kind in ("", "netherite_"):
    save(stamp(erase(base(JEWELRY / f"item/{kind}topaz_necklace.png"), (0, 10, 16, 16)), PENDANT, 4, 9, LEAF), J + kind + "peridot_necklace.png")
save(stamp(new(), FROG, 1, 2, LEAF), R + "item/jewel_figurine_peridot.png")


def legendary(school, band, chain, stone, pendant, colors, at):
    """Each ring has its own band color and stone, each necklace its own chain and pendant."""
    save(stamp(recolor(base(JEWELRY / "item/sapphire_ring.png"), band), stone, 1, 1, colors), J + f"unique_{school}_ring.png")
    save(stamp(recolor(erase(base(JEWELRY / "item/topaz_necklace.png"), (0, 9, 16, 16)), chain), pendant, *at, colors), J + f"unique_{school}_necklace.png")


tint = lambda hue, light, strength: lambda x, y, h, l, s: (hue, min(.97, l * light), strength)
legendary("air", tint(.58, 1.35, .35), tint(.58, 1.1, .3), SWIRL, FEATHER, WIND, (4, 8))
legendary("earth", tint(.07, .75, .22), tint(.07, .7, .3), CRYSTAL, TABLET, ROCK, (4, 9))
legendary("nature", tint(.26, .8, .5), tint(.27, .7, .5), FLOWER, FLOWER, BLOOM, (5, 9))
for school, hue, strength in (("air", .55, .22), ("earth", .08, .62), ("nature", .34, .75)):
    ball = lambda x, y, h, l, s, hue=hue, strength=strength: (hue + .05 * (l - .5), min(.96, l * (1.35 if strength < .3 else 1)), strength) if y < 12 or (y == 12 and s > .9 and l > .4) else None
    source = "healing" if school == "earth" else "arcane"
    for f in ("item/medium_proc_{}_power.png", "spell/medium_use_{}_power.png", "mob_effect/medium_{}_power.png"):
        save(recolor(base(RELICS / f.format(source)), ball), R + f.format(school))
