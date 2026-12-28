"""Button pictures at 8x. Usage: buttons.py OUTDIR"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
S = 8; rng = np.random.default_rng(3)
def make(w, h, state):
    W, H = w * S, h * S
    def shape(i):
        im = Image.new("L", (W, H)); c = 4 * S
        ImageDraw.Draw(im).polygon([(i+c, i), (W-1-i-c, i), (W-1-i, i+c), (W-1-i, H-1-i-c), (W-1-i-c, H-1-i), (i+c, H-1-i), (i, H-1-i-c), (i, i+c)], fill=255); return np.asarray(im, "f4") / 255
    n = nd.zoom(rng.standard_normal((H//4+1, W//4+1)), 4, order=1)[:H, :W] * .5 + nd.gaussian_filter(rng.standard_normal((H, W)), 10) * 9
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None]
    hot = state == "hover"
    base = np.array([58, 22, 16] if hot else [24, 24, 32], "f4"); deep = np.array([22, 8, 9] if hot else [11, 11, 17], "f4")
    img = base * (1 - y[..., None]) + deep * y[..., None] + (n * 2.4)[..., None]
    if hot: img += np.array([120, 44, 10]) * (np.exp(-x**2 * 2.2) * np.clip(y - .35, 0, 1))[..., None]
    gold = np.array([255, 206, 120] if hot else [176, 126, 62], "f4"); shade = np.array([150, 84, 30] if hot else [84, 54, 28], "f4")
    a = shape(0)
    ring = shape(0) - shape(3); img = img * (1 - ring[..., None]) + np.array([8, 5, 7]) * ring[..., None]
    ring = shape(3) - shape(11); img = img * (1 - ring[..., None]) + (gold * (1 - y[..., None]) + shade * y[..., None]) * ring[..., None]
    ring = shape(11) - shape(14); img = img * (1 - ring[..., None]) + np.array([8, 5, 7]) * ring[..., None]
    if w > 100:
        for cx in (0, 1):
            im = Image.new("L", (W, H)); c = 9 * S if not cx else W - 9 * S; r = int(2.6 * S)
            ImageDraw.Draw(im).polygon([(c, H/2-r), (c+r, H/2), (c, H/2+r), (c-r, H/2)], fill=255); m = np.asarray(im, "f4")[..., None] / 255
            img = img * (1 - m) + (np.array([255, 110, 40]) if hot else np.array([168, 118, 58])) * m
    al = a * (255 if hot else 236)
    return Image.fromarray(np.dstack([img.clip(0, 255), al]).astype("uint8"), "RGBA").resize((W//2, H//2), Image.LANCZOS)
for name, w, h in (("wide", 132, 20), ("half", 64, 20)):
    for s in ("normal", "hover"): make(w, h, s).save(f"{sys.argv[1]}/{name}_{s}.png")
