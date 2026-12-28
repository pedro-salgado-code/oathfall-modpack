"""Renders the market cabinet behind the shop as a 3D scene (Blender's Python module, Cycles).
Usage: python board.py [scale]      scale 1 = final picture (minutes), 0.4 = quick look in /tmp/market-look.png
Needs Python 3.13 and: pip install bpy fonttools
Run it after build_shop.py when goods, prices or positions change, then run build_shop.py once more (it reads image.json).
One Blender unit is one quest book unit. The camera looks along +y; the front of the cabinet is the plane y = 0, where the missions sit."""
import json, math, pathlib, random, sys, tempfile
import bpy
from mathutils import Vector
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

here = pathlib.Path(__file__).resolve().parent
shelves = json.loads((here.parent / "layout.json").read_text())
CINZEL = pathlib.Path("/mnt/project-files/modpack/parts/quest-look/source/Cinzel.ttf")
OUT = here.parent / "config/openloader/resources/shop"
SCALE = float(sys.argv[1]) if len(sys.argv) > 1 else 1
U, GAP = 80, 7 / 6     # GAP: FTB Quests spaces missions 7/6 apart per unit but sizes pictures without that gap
LAST = shelves[-1]["y"]
L, R, T, B = -7.0, 25.4, -3.75, LAST + 2.65     # just fills a 1920x1080 quest view when zoomed out
CX, CZ = (L + R) / 2, -(T + B) / 2
LEFT, RIGHT = -5.0, 23.4                        # outer edges of the cabinet
rnd = random.Random(5)
ROMAN = "I II III IV V VI".split()
# velvet behind the goods and enamel of the act plate, one colour per act
ACT = [(.035, .085, .035), (.075, .083, .1), (.16, .058, .01), (.015, .05, .15), (.085, .024, .14), (.13, .008, .014)]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


# ---------- materials ----------
def material(name, color, rough=.5, metal=0.0, noise=None, bump=0.0, stretch=(1, 1, 1), spread=.35, glow=0.0, dirt=False, **extra):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, k = m.node_tree.nodes, m.node_tree.links; p = n["Principled BSDF"]
    p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    p.inputs["Base Color"].default_value = (*color, 1)
    if glow: p.inputs["Emission Color"].default_value = (*color, 1); p.inputs["Emission Strength"].default_value = glow
    for key, v in extra.items(): p.inputs[key.replace("_", " ")].default_value = v
    if noise:
        geo, mp, tx, ramp = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeValToRGB")
        mp.inputs["Scale"].default_value = stretch; tx.inputs["Scale"].default_value = noise; tx.inputs["Detail"].default_value = 7; tx.inputs["Distortion"].default_value = .6
        k.new(geo.outputs["Position"], mp.inputs["Vector"]); k.new(mp.outputs["Vector"], tx.inputs["Vector"]); k.new(tx.outputs[0], ramp.inputs[0])
        lo, hi = ramp.color_ramp.elements; lo.position, hi.position = .32, .7
        lo.color = (*[c * (1 - spread) for c in color], 1); hi.color = (*[min(1, c * (1 + spread)) for c in color], 1)
        out = ramp.outputs[0]
        if dirt:                                  # dark patina in the corners of the metal
            ao, mix = n.new("ShaderNodeAmbientOcclusion"), n.new("ShaderNodeMix"); mix.data_type = "RGBA"
            ao.inputs["Distance"].default_value = .16; ao.samples = 4
            mix.inputs[6].default_value = (*[c * .16 for c in color], 1)
            k.new(ao.outputs["AO"], mix.inputs[0]); k.new(out, mix.inputs[7]); out = mix.outputs[2]
        k.new(out, p.inputs["Base Color"])
        if bump:
            b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .05
            k.new(tx.outputs[0], b.inputs["Height"]); k.new(b.outputs["Normal"], p.inputs["Normal"])
    return m

WALNUT = material("walnut", (.062, .026, .013), .36, noise=1.5, stretch=(.35, 1, 5), spread=.62, bump=.16, Coat_Weight=.35, Coat_Roughness=.22)
WALNUT_UP = material("walnut upright", (.052, .021, .011), .36, noise=1.5, stretch=(5, 1, .35), spread=.62, bump=.16, Coat_Weight=.35, Coat_Roughness=.22)
EBONY = material("ebony", (.017, .012, .013), .3, noise=2, stretch=(.4, 1, 5), spread=.5, bump=.08, Coat_Weight=.4, Coat_Roughness=.2)
GOLD = material("gold", (.78, .43, .13), .27, 1, noise=3, spread=.22, bump=.06, dirt=True)
BRIGHT = material("bright gold", (.95, .55, .15), .28, .92, noise=5, spread=.12, bump=.03, glow=.07, Emission_Color=(1, .36, .03, 1), dirt=True)
BRASS = material("brass", (.42, .23, .085), .36, 1, noise=4, spread=.35, bump=.08, dirt=True)
GILT = material("gilt lettering", (.98, .6, .19), .3, .85, noise=5, spread=.12, bump=.03, glow=.2, Emission_Color=(1, .36, .03, 1))      # gold that stays readable in the dark
LETTER = material("letter", (1, .82, .5), .4, .2, glow=.75)
WAX = material("wax", (.82, .66, .42), .5, glow=.12)
FLAME = material("flame", (1, .5, .13), .5, glow=12)
LAMP = material("lamp glass", (1, .47, .13), .3, glow=2.4)
PAPER = material("paper", (.62, .45, .25), .8, noise=4, spread=.2, bump=.1)
def velvet(name, c): return material(name, c, .85, noise=3.2, spread=.4, bump=.12, Sheen_Weight=.7, Sheen_Tint=(*[min(1, v * 5) for v in c], 1))
VELVET = [velvet(f"velvet {i}", c) for i, c in enumerate(ACT)]
ENAMEL = [material(f"enamel {i}", tuple(v * .7 for v in c), .2, noise=3, spread=.4, Coat_Weight=1.0) for i, c in enumerate(ACT)]
BOSS, CURTAIN = velvet("boss velvet", (.085, .008, .01)), velvet("curtain", (.13, .011, .014))
WALL = material("wall", (.03, .022, .02), .8, noise=2, spread=.5, bump=.3)
def glass(name, c): return material(name, c, .04, Transmission_Weight=.85, IOR=1.4, Emission_Color=(*c, 1), Emission_Strength=.12)
POTIONS = [glass("ruby", (.75, .03, .05)), glass("sapphire", (.05, .2, .8)), glass("emerald", (.04, .6, .2)), glass("violet", (.42, .08, .75))]


# ---------- shapes ----------
def put(obj, mat): obj.data.materials.append(mat); scene.collection.objects.link(obj); return obj

def curve(name, loops, mat, y=0.0, extrude=0.0, bevel=0.0, closed=True, fill=True, res=3):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "2D" if fill else "3D"
    if fill: c.fill_mode = "BOTH"
    c.extrude, c.bevel_depth, c.bevel_resolution = extrude, bevel, res
    for pts in loops:
        s = c.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = closed
        for q, (a, b) in zip(s.points, pts): q.co = (a, b, 0, 1)
    o = put(bpy.data.objects.new(name, c), mat); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, y, 0); return o

def rect(a, b, c, d): return [(a, b), (c, b), (c, d), (a, d)]
def cut(a, b, c, d, k):      # clipped corners, like the buttons of the main menu
    return [(a + k, b), (c - k, b), (c, b + k), (c, d - k), (c - k, d), (a + k, d), (a, d - k), (a, b + k)]
def arch(x, w, low, high, rise):
    return [(x - w, low), (x + w, low)] + [(x + w * math.cos(t), high - rise + rise * math.sin(t)) for t in [i * math.pi / 22 for i in range(23)]]
def slab(a, b, c, d, y0, y1, mat, bevel=.03):          # block from y0 (front) to y1 (back)
    return curve("slab", [rect(a + bevel, b + bevel, c - bevel, d - bevel)], mat, (y0 + y1) / 2, max(.001, (y1 - y0) / 2 - bevel), bevel)
def plate(loop, y, mat, thick=.05, bevel=.025): return curve("plate", [loop], mat, y, thick, bevel)
def wire(pts, y, mat, r=.03, closed=True): return curve("wire", [pts], mat, y, 0, r, closed, fill=False)

def mesh(name, verts, faces, mat):
    m = bpy.data.meshes.new(name); m.from_pydata(verts, [], faces)
    for f in m.polygons: f.use_smooth = True
    return put(bpy.data.objects.new(name, m), mat)
def turned(profile, x, y, z, mat, seg=40, flutes=0):   # shape turned on a lathe; profile = (radius, height)
    verts, faces = [], []
    for r, h in profile:
        for i in range(seg):
            a = i * 2 * math.pi / seg; q = r * (1 - .085 * max(0, math.cos(a * flutes))) if flutes else r
            verts.append((q * math.cos(a), q * math.sin(a), h))
    for j in range(len(profile) - 1):
        for i in range(seg): n = (i + 1) % seg; faces.append((j * seg + i, j * seg + n, (j + 1) * seg + n, (j + 1) * seg + i))
    o = mesh("turned", verts, faces, mat); o.location = (x, y, z); return o

fonts = {}
def width(o): bpy.context.view_layer.update(); return o.dimensions.x
def text(s, x, z, size, y, mat, weight=700, extrude=.012, bevel=.004, limit=None, space=1.0):
    if weight not in fonts:
        f = instantiateVariableFont(TTFont(CINZEL), {"wght": weight}); p = pathlib.Path(tempfile.gettempdir()) / f"cinzel-{weight}.ttf"; f.save(p); fonts[weight] = bpy.data.fonts.load(str(p))
    c = bpy.data.curves.new("text", "FONT"); c.body, c.font, c.size, c.extrude, c.bevel_depth, c.space_character = s, fonts[weight], size, extrude, bevel, space
    c.align_x, c.align_y = "CENTER", "BOTTOM_BASELINE"
    o = put(bpy.data.objects.new("text", c), mat); o.rotation_euler = (math.pi / 2, 0, 0)
    if limit and width(o) > limit: c.size *= limit / o.dimensions.x
    o.location = (x, y, z - c.size * .35); return o

crown = [(-.52, -.34), (.52, -.34), (.62, .3), (.28, -.02), (0, .5), (-.28, -.02), (-.62, .3)]
struck = turned([(.001, -.07), (.95, -.07), (1, -.04), (1, .04), (.95, .08), (.84, .08), (.79, .035), (.001, .035)], 0, 0, 0, BRIGHT)
COIN = struck.data; bpy.data.objects.remove(struck)
def coin(x, y, z, r, rot=(math.pi / 2, 0, 0), emblem=False):
    o = bpy.data.objects.new("coin", COIN); scene.collection.objects.link(o); o.location, o.scale, o.rotation_euler = (x, y, z), (r, r, r), rot
    if emblem: curve("crown", [[(a * r * .78, b * r * .78) for a, b in crown]], GILT, 0, .03 * r, .035 * r).location = (x, y - .06 * r, z)

def lamp(x, y, z, watts, size=.1, color=(1, .56, .24)):
    d = bpy.data.lights.new("lamp", "POINT"); d.energy, d.shadow_soft_size, d.color = watts, size, color
    o = bpy.data.objects.new("lamp", d); o.location = (x, y, z); scene.collection.objects.link(o)
def area(x, y, z, w, h, watts, color, aim):
    d = bpy.data.lights.new("area", "AREA"); d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", w, h, watts, color
    o = bpy.data.objects.new("area", d); o.location = (x, y, z); o.rotation_euler = (Vector(aim) - Vector((x, y, z))).to_track_quat("-Z", "Y").to_euler(); scene.collection.objects.link(o)


# ---------- cabinet ----------
TOP, FOOT = 1.42, -LAST - 1.62
IN_L, IN_R = -1.24, 22.84                # field with the niches
slab(L - 2, -B - 2, R + 2, -T + 2, 2.6, 2.8, WALL)

for s in shelves:
    a, z0 = s["act"] - 1, -s["y"]; hi = z0 + (TOP if a == 0 else 1.275); lo = FOOT if s is shelves[-1] else z0 - 1.275
    holes = []
    for g in s["goods"]:
        x, big, boss = g["x"], g["size"] > 1.2, g["size"] >= 1.5
        holes.append(arch(x, 1.0, z0 - .8, z0 + 1.0, .34))
        slab(x - 1.08, z0 - .95, x + 1.08, z0 + 1.08, .95, 1.05, BOSS if boss else VELVET[a], .01)
        wire(holes[-1], -.07, GOLD if big else BRASS, .042 if big else .03)
        if boss: wire(arch(x, .9, z0 - .7, z0 + .9, .3), .9, GOLD, .022)
        lamp(x, .28, z0 + .78, 7, .12)
        # price plate on the shelf edge
        t = text(str(g["price"]), 0, z0 - 1.05, .46, -.235, LETTER, 800); n = width(t); left = x - (n + .47) / 2; t.location.x = left + .47 + n / 2
        shape = cut(left - .17, z0 - 1.262, left + n + .64, z0 - .838, .09)
        plate(shape, -.13, EBONY, .05, .02); wire(shape, -.2, GOLD, .022); coin(left + .17, -.215, z0 - 1.05, .155, emblem=True)
    curve("front", [rect(IN_L, lo, IN_R, hi)] + holes, WALNUT, .5, .48, .02)
    # act plate
    x, w = -2.94, 1.36
    slab(-4.42, lo, -1.46, hi, .05, .6, WALNUT)
    plate(cut(x - w, z0 - .98, x + w, z0 + .98, .2), -.06, BRASS, .05, .035)
    plate(cut(x - w + .1, z0 - .88, x + w - .1, z0 + .88, .17), -.13, ENAMEL[a], .03, .02)
    wire(cut(x - w + .19, z0 - .79, x + w - .19, z0 + .79, .14), -.17, GOLD, .014)
    words = s["name"].upper().split()
    lines = min(([" ".join(words[:k]), " ".join(words[k:])] for k in range(1, len(words))), key=lambda q: max(map(len, q)))
    text("ACT " + ROMAN[a], x, z0 + .38, .56, -.2, GILT, 800, .03, .012)
    for q in (-1, 1): wire([(x + q * .16, z0 + .02), (x + q * .95, z0 + .02)], -.17, GOLD, .012, False)
    plate([(x - .09, z0 + .02), (x, z0 - .07), (x + .09, z0 + .02), (x, z0 + .11)], -.17, GOLD, .01, .01)
    for k, q in enumerate(lines): text(q, x, z0 - .26 - k * .32, .31, -.18, LETTER, 700, .008, .003, limit=2.24)
    if s is not shelves[-1]:
        for p, q in ((IN_L - .05, IN_R + .05), (-4.42, -1.4)): slab(p, lo - .055, q, lo + .055, -.1, .1, WALNUT, .035)

def column(x, r):
    z0, h = FOOT + .02, TOP - .06 - FOOT
    base = [(r * 1.5, 0), (r * 1.5, .12), (r * 1.35, .16), (r * 1.42, .24), (r * 1.25, .32), (r * 1.08, .36), (r * 1.12, .42), (r, .47)]
    turned([(.001, 0)] + base, x, .02, z0, GOLD); turned([(r, .4), (r * .98, h / 2), (r * .94, h - .4)], x, .02, z0, WALNUT_UP, 96, 12)
    turned([(p * .97, h - q) for p, q in base[::-1]] + [(.001, h)], x, .02, z0, GOLD)
    for s in shelves[:-1]:
        q = -s["y"] - 1.275 - z0; turned([(r * .97, q - .12), (r * 1.13, q - .07), (r * 1.06, q - .03), (r * 1.2, q), (r * 1.06, q + .03), (r * 1.13, q + .07), (r * .97, q + .12)], x, .02, z0, GOLD)
column(-4.7, .25); column(-1.35, .16); column(23.1, .25)
for a, b in ((LEFT, -4.4), (22.8, RIGHT), (-1.5, -1.2)): slab(a, FOOT, b, TOP, .2, 1.6, WALNUT_UP)

for a, b, out, m in ((0, -.13, .30, WALNUT), (-.13, -.2, .36, GOLD), (-.2, -1.4, .2, WALNUT)):      # plinth
    slab(LEFT - out, FOOT + b, RIGHT + out, FOOT + a, -out, 1.6, m)

def moulding(z, steps):
    for h, out, m in steps: slab(LEFT - out, z, RIGHT + out, z + h, -out, 1.6, m, min(.03, h / 3)); z += h
    return z
z = moulding(TOP, ((.07, .2, GOLD), (.16, .16, WALNUT)))
for i in range(74): a = LEFT - .1 + (RIGHT - LEFT + .2) * (i + .5) / 74; slab(a - .1, z - .13, a + .1, z + .02, -.3, .1, BRASS, .02)
z = moulding(z, ((.1, .4, WALNUT), (.06, .5, GOLD)))

# ---------- title board, crest, carving ----------
mid, half, top = (LEFT + RIGHT) / 2, 6.7, 3.4
outline = [(mid - half, z), (mid + half, z), (mid + half, z + .75)]
outline += [(mid + (half - .5) * math.cos(t), z + .75 + (top - z - .75) * math.sin(t) ** .8) for t in [i * math.pi / 40 for i in range(1, 40)]] + [(mid - half, z + .75)]
curve("board", [outline], EBONY, .35, .4, .04); wire(outline, -.12, GOLD, .065)
wire([(mid + (p - mid) * .972, z + .11 + (q - z) * .87) for p, q in outline], -.11, BRASS, .022)
text("THE OATH MARKET", mid, z + .56, 1.1, -.24, GILT, 800, .07, .022, space=1.05)
cz = z + 1.29
coin(mid, -.3, cz, .4, emblem=True); turned([(.5 * .8, -.1), (.6 * .8, -.08), (.64 * .8, 0), (.6 * .8, .08), (.5 * .8, .1)], mid, -.24, cz, GOLD, 60).rotation_euler = (math.pi / 2, 0, 0)
for q in (-1, 1):
    for i in range(9):                    # laurel beside the crest
        t = i / 8; x0, z1, r = mid + q * (.7 + 2.5 * t), cz + .02 - .2 * t ** 1.6 - .02, .25 * (1 - .4 * t)
        for up in (-1, 1):
            c, k = q * math.cos(up * .7), math.sin(up * .7)
            plate([(x0 + r * (p * c - w * k), z1 + r * (p * k + w * c)) for p, w in ((0, 0), (.35, .16), (.7, .15), (1, 0), (.7, -.15), (.35, -.16))], -.13, GOLD, .008, .014)
    pts = [(mid + q * (half + .1 + 6.6 * t), z + .16 + .95 * (1 - t) ** 2.2) for t in [i / 50 for i in range(51)]]     # carved scrolls
    wire(pts, .05, GOLD, .07, False)
    for t, r in ((.0, .36), (.2, .27), (.4, .2), (.62, .15)):
        a, b = pts[int(t * 50)]
        wire([(a + q * r * .9 + q * r * (1 - u) ** .8 * math.cos(u * 10.7), b + r * .25 + r * (1 - u) ** .8 * math.sin(u * 10.7)) for u in [i / 60 for i in range(58)]], 0, GOLD, .042 * (r / .3) ** .5, False)
    turned([(.001, 0), (.24, 0), (.24, .1), (.12, .16), (.1, .24), (.27, .42), (.31, .56), (.25, .72), (.1, .86), (.05, .95), (.09, 1.02), (.05, 1.1), (.001, 1.13)], LEFT + .3 if q < 0 else RIGHT - .3, -.1, z, GOLD)

# ---------- curtains and lanterns ----------
TIE = -8.3
def cloth(outer, side, wide, folds):       # hangs from the outer edge and is gathered at TIE
    nx, nz = 150, 90; verts, faces = [], []
    for j in range(nz + 1):
        zz = -B - .6 + (B - T + 1.2) * j / nz; pinch = .5 * math.exp(-((zz - TIE) / (2.6 if zz < TIE else 4.4)) ** 2)
        for i in range(nx + 1):
            q = i / nx; f = math.sin(q * folds * 2 * math.pi + .5 * math.sin(zz * .35 + q * 5)) + .3 * math.sin(q * folds * 4.6 * math.pi + 1.7 + zz * .12)
            verts.append((outer - side * q * wide * (1 - pinch), .55 + .34 * f * (1 - .35 * pinch), zz))
    for j in range(nz):
        for i in range(nx): p = j * (nx + 1) + i; faces.append((p, p + 1, p + nx + 2, p + nx + 1))
    mesh("cloth", verts, faces, CURTAIN)
def lantern(x, z, s=1.0, y=-.9):
    w, h = .42 * s, 1.05 * s
    turned([(.001, 0), (w * 1.25, 0), (w * 1.25, .07 * s), (w * 1.1, .12 * s), (w * 1.05, .16 * s)], x, y, z, BRASS, 6)
    turned([(w * 1.2, 0), (w * 1.28, .06 * s), (w * .95, .22 * s), (w * .45, .42 * s), (w * .3, .48 * s), (w * .36, .55 * s), (.001, .62 * s)], x, y, z + h + .12 * s, BRASS, 6)
    for i in range(6): a = i * math.pi / 3; turned([(.032 * s, 0), (.032 * s, h)], x + math.cos(a) * w, y + math.sin(a) * w, z + .13 * s, BRASS, 8)
    turned([(.001, 0), (w * .74, 0), (w * .74, h), (.001, h)], x, y, z + .13 * s, LAMP, 6); turned([(.03, 0), (.03, 9)], x, y, z + h + .7 * s, BRASS, 8)
    lamp(x, y - .75 * s, z + .6 * s, 95 * s, .3)
for side, edge in ((-1, L - .5), (1, R + .5)):
    cloth(edge, side, 3.0, 5.5)
    pts = [(edge - side * 1.55 * t, TIE - .1 + 1.1 * (t - .5) ** 2 + .2 * t) for t in [i / 20 for i in range(21)]]
    for o in (-.07, .07): wire([(a, b + o) for a, b in pts], -.12, GOLD, .065, False)
    turned([(.001, 0), (.2, 0), (.17, .5), (.1, .78), (.14, .86), (.12, .98), (.04, 1.05), (.001, 1.3)], edge - side * 1.05, -.25, TIE - 1.35, GOLD, 48, 12)
for x in (-6.15, 24.55): lantern(x, -4.2)

# ---------- things on the ledge ----------
FLOOR, FRONT = FOOT - .6, -.62
slab(LEFT - .75, FLOOR - .14, RIGHT + .75, FLOOR, -1.0, .1, WALNUT, .04); slab(LEFT - .72, FLOOR - .2, RIGHT + .72, FLOOR - .14, -.94, .1, GOLD, .02)
def heap(x):
    for k in range(rnd.randint(3, 5)):
        sx, sy, r = x + (k - 1.6) * .4 + rnd.uniform(-.03, .03), FRONT + rnd.uniform(-.12, .3), .185
        for i in range(rnd.randint(3, 14)): coin(sx + rnd.uniform(-.022, .022), sy + rnd.uniform(-.02, .02), FLOOR + (i + .5) * r * .15, r, (0, 0, rnd.random() * 6))
    coin(x + rnd.uniform(-.7, .7), FRONT - .32, FLOOR + .165, .185, (math.pi / 2 - .35, 0, rnd.uniform(-.25, .25)))
def candle(x, h, r=.09):
    turned([(.001, 0), (.24, 0), (.26, .04), (.12, .06), (.12, .1)], x, FRONT, FLOOR, BRASS); turned([(r, .05), (r, h), (r * .8, h + .02), (.001, h - .01)], x, FRONT, FLOOR, WAX, 24)
    turned([(.001, 0), (.035, .05), (.028, .12), (.001, .24)], x, FRONT, FLOOR + h + .03, FLAME, 16); lamp(x, FRONT - .15, FLOOR + h + .2, 9, .05)
def bottle(x, s, m):
    turned([(q * s, h * s) for q, h in ((.001, 0), (.2, 0), (.24, .06), (.24, .2), (.18, .32), (.07, .4), (.07, .52), (.1, .54))], x, FRONT, FLOOR, m); turned([(.06 * s, .5 * s), (.07 * s, .62 * s), (.001, .63 * s)], x, FRONT, FLOOR, PAPER)
def paper_roll(x, w=.45, r=.085):
    o = turned([(.001, -w), (r, -w), (r, w), (.001, w)], x, FRONT, FLOOR + r, PAPER, 24); b = turned([(r * 1.1, -.05), (r * 1.1, .05)], x, FRONT, FLOOR + r, CURTAIN, 24)
    o.rotation_euler = b.rotation_euler = (0, math.pi / 2, rnd.uniform(-.1, .1))
for x in (-5.2, 5.98, 13.2, 20.4, 23.5): candle(x, rnd.uniform(.25, .4))
for i, x in enumerate((-3.9, -3.35, 8.4, 8.95, 17.95, 22.85)): bottle(x, 1.05, POTIONS[i % 4])
for x in (-2.3, 10.9, 16.4): paper_roll(x)
for x in (-.55, 1.5, 3.9, 7.1, 12.1, 14.5, 19.2, 21.6): heap(x)

# ---------- light, camera, picture ----------
scene.world = world = bpy.data.worlds.new("w"); world.use_nodes = True
sky = world.node_tree.nodes["Background"].inputs; sky["Color"].default_value = (.5, .36, .27, 1); sky["Strength"].default_value = .22
area(-4, -16, 9, 16, 8, 1500, (1, .72, .46), (6, 0, -5)); area(24, -18, 4, 9, 14, 800, (1, .66, .42), (12, 0, -7)); area(9, -7, -9, 26, 1.5, 130, (1, .66, .36), (9, -.6, -15)); area(9, -10, 12, 22, 3, 700, (1, .8, .56), (9, 0, 0))
DIST = 46; cam = bpy.data.cameras.new("cam"); eye = scene.camera = bpy.data.objects.new("cam", cam); scene.collection.objects.link(eye)
eye.location = (CX, -DIST, CZ); eye.rotation_euler = (math.pi / 2, 0, 0)
cam.sensor_width, cam.sensor_fit, cam.lens, cam.clip_end = 36, "HORIZONTAL", 36 * DIST / (R - L), 200
r, c = scene.render, scene.cycles; r.engine = "CYCLES"
r.resolution_x, r.resolution_y, r.resolution_percentage = round((R - L) * U), round((B - T) * U), round(SCALE * 100)
c.samples, c.use_denoising, c.max_bounces, c.adaptive_threshold, c.sample_clamp_indirect = 56 if SCALE == 1 else 32, True, 6, .03, 4
v = scene.view_settings; v.view_transform, v.look, v.exposure = "AgX", "AgX - Medium High Contrast", .8
p = OUT / "assets/rpgpack_shop/textures/market_2.png" if SCALE == 1 else pathlib.Path("/tmp/market-look.png")
p.parent.mkdir(parents=True, exist_ok=True); i = r.image_settings; i.file_format, i.color_mode, i.compression = "PNG", "RGB", 90; r.filepath = str(p)
bpy.ops.render.render(write_still=True)
if SCALE == 1:
    (p.parent / "market_2.png.mcmeta").write_text('{"texture": {"blur": true, "clamp": true}}')      # smooth at every zoom step
    (OUT / "pack.mcmeta").write_text(json.dumps({"pack": {"pack_format": 15, "description": "The market in the quest book"}}))
    (here / "image.json").write_text(json.dumps([{"image": "rpgpack_shop:textures/market_2.png", "x": round(CX, 3), "y": round((T + B) / 2, 3), "width": round((R - L) * GAP, 3), "height": round((B - T) * GAP, 3)}]))
