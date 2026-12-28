#!/usr/bin/env python3
"""Draws the background behind hearts, food and hotbar. Usage: panel.py OUT_FOLDER
Two layers, so the game can fade them separately: back.png (dark panel) and front.png (thin gold edge).
204 x 152 screen pixels at 4x. x = 102 is the middle of the screen; y = TOP is the upper edge.
The game lets the screen edge cut the rest, so extra rows of hearts only reveal more panel."""
import sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

W, H, TOP, S, OUT = 204, 152, 4, 8, 4
EDGE = 4                        # left edge of the panel; the hotbar starts at 11
rng = np.random.default_rng(11)
Y, X = np.mgrid[0:H * S, 0:W * S].astype("f4") / S
layers = {k: (np.zeros((H * S, W * S, 3), "f4"), np.zeros((H * S, W * S), "f4")) for k in ("back", "front")}


def noise(s):
    n = nd.zoom(rng.standard_normal((H * S // 4, W * S // 4)).astype("f4"), 4, order=1)
    n = nd.gaussian_filter(n, s)
    return n / n.std()


GRAIN, WORN = noise(2), noise(16)
GOLD = ([0, .3, .6, .9, 1.2], [(38, 16, 8), (112, 62, 26), (186, 130, 62), (240, 196, 118), (255, 244, 208)])


def over(colour, a, layer="front"):
    rgb, alpha = layers[layer]
    a = a[..., None]
    total = a + alpha[..., None] * (1 - a)
    rgb = np.where(total > 0, (colour * a + rgb * alpha[..., None] * (1 - a)) / np.maximum(total, 1e-6), 0)
    layers[layer] = rgb, total[..., 0]


def shape(draw):
    im = Image.new("L", (W * S, H * S))
    draw(ImageDraw.Draw(im))
    m = np.asarray(im, "f4") / 255
    return np.maximum(m, m[:, ::-1])          # everything is mirrored


def pts(p):
    return [(x * S, y * S) for x, y in p]


def metal(m, ramp=GOLD, width=1.0, layer="front"):
    d = np.minimum(nd.distance_transform_edt(m > .5).astype("f4"), width * S) + .25 * GRAIN
    z = nd.gaussian_filter(d, 2)
    gy, gx = np.gradient(z)
    lit = np.clip((gx * .5 + gy * .85 + .5) / np.sqrt(gx ** 2 + gy ** 2 + .6), 0, 1.25) + .04 * WORN
    over(np.stack([np.interp(lit, ramp[0], [c[i] for c in ramp[1]]) for i in range(3)], -1), nd.gaussian_filter(m, .8), layer)


def outer(i, cut=2):
    """The panel, i pixels in from its edge."""
    l, t = EDGE + i, TOP + i
    return shape(lambda d: d.polygon(pts([(l, H), (l, t + cut), (l + cut, t), (W / 2 + 1, t), (W / 2 + 1, H)]), fill=255))


def panel():
    a, b, c = outer(0), outer(.7), outer(2.1)
    over(np.array([10, 7, 10], "f4"), a, "back")
    row = np.floor(Y / 5)
    u, low = (X + (row % 2) * 4) % 8 - 4, Y % 5          # dragon scales
    edge = np.abs(np.hypot(u, low * .95) - 4.3)
    deep = np.clip((Y - TOP) / 60, 0, 1)[..., None]
    fill = np.array([29, 26, 37]) * (1 - deep) + np.array([13, 12, 18]) * deep
    fill = fill + (6 * np.exp(-(edge / .45) ** 2) - 1.6 * low + 3)[..., None] * np.array([1.15, 1, .95]) + 1.5 * WORN[..., None]
    glow = np.exp(-((X - W / 2) / 75) ** 2 - ((Y - TOP) / 16) ** 2)[..., None]          # warm light along the upper edge
    fill = fill + np.array([34, 10, 4]) * glow
    inside = nd.distance_transform_edt(c > .5) / S
    fill = fill * (.45 + .55 * np.clip(inside / 5, 0, 1))[..., None]                      # the frame throws a shadow
    over(fill.clip(0, 255), c, "back")
    metal(np.clip(b - c, 0, 1), width=.9)
    thin = np.clip(outer(3.6, 6) - outer(4.1, 6), 0, 1)                                         # fine inner line
    over(np.array([128, 86, 44], "f4"), thin * .7)


panel()
for name, (rgb, alpha) in layers.items():
    big = Image.fromarray(np.dstack([rgb.clip(0, 255) * alpha[..., None], alpha * 255]).astype("uint8"))
    small = np.asarray(big.resize((W * OUT, H * OUT), Image.LANCZOS), "f4")
    a = small[..., 3:]
    Image.fromarray(np.dstack([(small[..., :3] * 255 / np.maximum(a, 1)).clip(0, 255), a]).astype("uint8"), "RGBA").save(f"{sys.argv[1]}/{name}.png")
