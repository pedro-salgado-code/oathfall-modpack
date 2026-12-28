"""Our own water shapes (blocky 3D models and pixel textures) used by the new spell looks. Called by make.py."""
import json, math, random
from PIL import Image

NS = "oathfall_looks"
AQUA, DEEP, FOAM = (64, 190, 255), (30, 90, 235), (215, 248, 255)


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def texture(fn, w, h):
    im = Image.new("RGBA", (w, h))
    for y in range(h):
        for x in range(w):
            im.putpixel((x, y), fn(x, y))
    return im


def water(x, y):
    r = random.Random(x * 31 + y * 7).random()
    wave = (math.sin((x + 2 * math.sin(y / 2.5)) / 1.6) + 1) / 2
    c = mix(DEEP, AQUA, wave) if r < .9 else FOAM
    return (*c, 120 if r < .9 else 220)


def streak(x, y):   # a jet of water: thin bright lines, fading at the top
    r = random.Random(x * 13).random()
    if r < .45 or random.Random(x * 17 + y // 3).random() < .25:
        return (0, 0, 0, 0)
    return (*mix(AQUA, FOAM, r), round(235 * min(1, y / 20)))


def round_shape(size, fn):
    c = (size - 1) / 2
    return texture(lambda x, y: fn(math.hypot(x - c, y - c) / c, math.atan2(y - c, x - c)), size, size)


def ring(d, a):   # a wave front: foam edge, blue wake
    if d > 1 or d < .72:
        return (0, 0, 0, 0)
    t = (d - .72) / .28 + .08 * math.sin(a * 11)
    return (*mix(DEEP, FOAM, min(1, t)), round(min(1, max(0, t)) * 235))


def circle(d, a):   # magic circle: two rings, eight spokes, small runes
    on = .93 < d <= 1 or .74 < d < .78 or (.3 < d < .34) or (.34 <= d <= .74 and abs(math.sin(a * 4)) < .07)
    rune = .8 < d < .9 and math.sin(a * 24) > .2 and random.Random(int(a * 40) * 9 + int(d * 40)).random() < .6
    if on or rune:
        return (*(FOAM if d > .9 or rune else AQUA), 230)
    return (0, 0, 0, 0)


def box(a, b, faces=("north", "east", "south", "west", "up", "down")):
    return {"from": [round(v, 2) for v in a], "to": [round(v, 2) for v in b], "faces": {f: {"uv": [0, 0, 16, 16], "texture": "#0"} for f in faces}}


def small_uv(e, rnd):   # each block face shows its own small piece of water
    for f in e["faces"].values():
        u, v = rnd.randrange(0, 12), rnd.randrange(0, 12)
        f["uv"] = [u, v, u + 4, v + 4]
    return e


def dome():
    rnd, out = random.Random(1), []
    step, radius = 3.0, 15.0
    for i in range(-6, 6):
        for j in range(0, 6):
            for k in range(-6, 6):
                x, y, z = (i + .5) * step, (j + .5) * step, (k + .5) * step
                if radius - step / 2 < math.sqrt(x * x + y * y + z * z) <= radius + step / 2:
                    out.append(small_uv(box((8 + x - step / 2, 8 + y - step / 2, 8 + z - step / 2), (8 + x + step / 2, 8 + y + step / 2, 8 + z + step / 2)), rnd))
    return out


def crown(count, radius, width, low, high, seed):
    """a circle of standing water columns around the middle"""
    rnd, out = random.Random(seed), []
    for i in range(count):
        a = 2 * math.pi * i / count
        x, z = 8 + radius * math.cos(a), 8 + radius * math.sin(a)
        h = low + (high - low) * (rnd.random() if i % 2 else 1)
        out.append(box((x - width / 2, 8, z - width / 2), (x + width / 2, 8 + h, z + width / 2), ("north", "east", "south", "west")))
        out.append(small_uv(box((x - width / 4, 8 + h + 1, z - width / 4), (x + width / 4, 8 + h + 1 + width / 2, z + width / 4)), rnd))
    return out


def orbit():
    rnd = random.Random(3)
    out = []
    for i in range(10):
        a = 2 * math.pi * i / 10
        x, y, s = 8 + 9 * math.cos(a), 8 + 9 * math.sin(a), 1 + 2.2 * i / 10
        out.append(small_uv(box((x - s / 2, y - s / 2, 8 - s / 2), (x + s / 2, y + s / 2, 8 + s / 2)), rnd))
    return out


def lash():
    """a thin wavy rope of water from the middle forward; thin because it is shown about six times as large"""
    rnd, out, n = random.Random(9), [], 70
    for i in range(n):
        t = i / (n - 1)
        x = 8 - 1.7 * (1 - t) + 2.6 * math.sin(t * 2.5 * math.pi) * min(1, 2 * t) * (1 - .5 * t)
        y = 8 + 1.6 * math.sin(t * 2 * math.pi) * t
        z, r = 10 + 21.5 * t, .15 + .22 * math.sin(math.pi * min(1, t * 1.15))
        out.append(small_uv(box((x - r, y - r, z - r), (x + r, y + r, z + r)), rnd))
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-.7, -.7), (.7, .7)):   # the crack at the tip
        out.append(small_uv(box((x + dx - .25, y + dy - .25, 31.5), (x + dx + .25, y + dy + .25, 32)), rnd))
    return out


def strike():
    """a whip coming up from one side and down onto the middle"""
    rnd, out, n = random.Random(4), [], 40
    for i in range(n):
        t = i / (n - 1)
        a = math.pi * t
        x, y, r = 8 + 9 + 9 * math.cos(a), 8 + 20 * math.sin(a), 1.9 - 1.3 * t
        out.append(small_uv(box((x - r, y - r, 8 - r), (x + r, y + r, 8 + r)), rnd))
    return out


def flat():
    return [box((-16, 8, -16), (32, 8, 32), ("up", "down"))]


def write(out):
    random.seed(0)
    tex = {"water": texture(water, 16, 16), "streak": texture(streak, 16, 48).resize((48, 48), 0),
           "ring": round_shape(64, ring), "circle": round_shape(96, circle)}
    models = {"dome": (dome(), "water"), "ring": (flat(), "ring"), "circle": (flat(), "circle"), "orbit": (orbit(), "water"),
              "geysers": (crown(14, 18, 2.4, 3, 8, 5), "streak"), "crown": (crown(12, 9, 3.5, 5, 13, 6), "streak"),
              "lash": (lash(), "water"), "strike": (strike(), "water")}
    root = out / "assets" / NS
    for name, im in tex.items():
        p = root / "textures/spell_effect" / f"{name}.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        im.save(p)
    for name, (elements, t) in models.items():
        p = root / "models/spell_effect" / f"{name}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"textures": {"0": f"{NS}:spell_effect/{t}", "particle": f"{NS}:spell_effect/{t}"}, "elements": elements}))
    (out / "pack.mcmeta").write_text(json.dumps({"pack": {"pack_format": 15, "description": "Oathfall spell looks"}}))
