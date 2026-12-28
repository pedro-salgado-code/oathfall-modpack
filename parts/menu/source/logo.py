"""Draws the OATHFALL logo: worn gold letters, the T is a sword. Usage: logo.py OUT.png"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
W, H = 2160, 760
F = str(__import__("pathlib").Path(__file__).with_name("Cinzel.ttf"))
def font(s):
    f = ImageFont.truetype(F, s); f.set_variation_by_axes([900]); return f
big, mid = font(400), font(300)
BASE = 500
letters = [("O", big), ("A", mid), ("T", None), ("H", mid), ("F", mid), ("A", mid), ("L", mid), ("L", big)]
gap, Tw = 14, 250
kern = {0: -6, 1: -52, 2: -30, 3: 0, 4: -44, 5: 0, 6: 0}
def lay(draw, x):
    sx = None
    for i, (c, f) in enumerate(letters):
        if f is None: sx = x + Tw / 2; x += Tw
        else:
            l, t, r, b = f.getbbox(c, anchor="ls")
            if draw: draw.text((x - l, BASE + (22 if f is big and c == "L" else 18 if f is big else 0)), c, font=f, fill=255, anchor="ls")
            x += r - l
        x += gap + kern.get(i, 0)
    return x - gap, sx
w, _ = lay(None, 0)
text = Image.new("L", (W, H)); x0 = (W - w) / 2
_, sx = lay(ImageDraw.Draw(text), x0)
top = BASE - 212
blade, hilt = Image.new("L", (W, H)), Image.new("L", (W, H))
b, h = ImageDraw.Draw(blade), ImageDraw.Draw(hilt)
b.polygon([(sx-27, top+20), (sx+27, top+20), (sx+21, 655), (sx, 720), (sx-21, 655)], fill=255)
g = 122
h.polygon([(sx-g, top-14), (sx-30, top-6), (sx, top-20), (sx+30, top-6), (sx+g, top-14), (sx+g+10, top+34),
           (sx+g-24, top+22), (sx+34, top+30), (sx, top+58), (sx-34, top+30), (sx-g+24, top+22), (sx-g-10, top+34)], fill=255)
h.rectangle([sx-14, top-120, sx+14, top], fill=255)
for k in range(5): h.ellipse([sx-18, top-118+k*21, sx+18, top-98+k*21], fill=255)
h.ellipse([sx-33, top-180, sx+33, top-114], fill=255)
rng = np.random.default_rng(6)
def noise(s): 
    n = nd.gaussian_filter(rng.standard_normal((H, W)).astype("f4"), s); return n / n.std()
grain, worn = noise(2.2), noise(14)
def metal(mask, ramp, width, chip=0.0):
    m = np.asarray(mask, "f4") / 255
    d = nd.distance_transform_edt(m > .5).astype("f4")
    if chip: m = m * (d > np.clip(grain * 1.5 + worn * 1.6 - 2.2, 0, 6) * chip); d = nd.distance_transform_edt(m > .5).astype("f4")
    z = np.minimum(d, width) + .2 * grain * (d > 2)
    z = nd.gaussian_filter(z, 1.1)
    gy, gx = np.gradient(z); n = 1 / np.sqrt(gx**2 + gy**2 + .55)
    lit = np.clip((-gx * -.45 + -gy * -.80 * -1 * -1 + .42) * n, 0, 1.4) if False else np.clip((gx * .45 + gy * .80 + .42) * n, 0, 1.4)
    yy = np.linspace(0, 1, H, dtype="f4")[:, None]
    lit = lit * (1.12 - .35 * np.clip((yy - .38) / .3, 0, 1)) + .035 * worn
    out = np.stack([np.interp(lit, ramp[0], [c[i] for c in ramp[1]]) for i in range(3)], -1)
    return out, nd.gaussian_filter(m, .7)
gold = ([0, .3, .6, .9, 1.2], [(38,16,8), (120,62,22), (206,140,58), (250,214,134), (255,248,218)])
steel = ([0, .3, .6, .9, 1.2], [(18,20,28), (74,82,98), (142,154,172), (214,224,236), (255,255,255)])
dark = ([0, .3, .6, .9, 1.2], [(22,8,6), (84,34,20), (160,92,40), (232,180,96), (255,240,200)])
out = np.zeros((H, W, 3), "f4"); A = np.zeros((H, W), "f4")
allm = Image.fromarray(np.maximum.reduce([np.asarray(m) for m in (text, blade, hilt)]))
def over(c, a):
    global out, A
    a = a[..., None]; na = a[..., 0] + A * (1 - a[..., 0])
    out = (c * a + out * A[..., None] * (1 - a)) / np.maximum(na, 1e-4)[..., None]; A = na
def blur(m, r):
    return np.asarray(m.resize((W//4, H//4)).filter(ImageFilter.GaussianBlur(r/4)).resize((W, H), Image.BICUBIC), "f4") / 255
over(np.full((H, W, 3), (8, 4, 6), "f4"), np.clip(blur(allm, 46) * 1.0, 0, .72))
over(np.full((H, W, 3), (255, 104, 28), "f4"), np.clip(blur(allm, 20) * .62, 0, .5))
edge = nd.grey_dilation(np.asarray(allm), footprint=np.hypot(*np.ogrid[-9:10, -9:10]) <= 9)
over(np.full((H, W, 3), (20, 9, 8), "f4"), nd.gaussian_filter(edge.astype("f4") / 255, .8))
c, a = metal(text, gold, 13, 1); over(c, a)
halo = nd.grey_dilation(np.maximum(np.asarray(blade), np.asarray(hilt)), footprint=np.hypot(*np.ogrid[-8:9, -8:9]) <= 8).astype("f4") / 255
over(np.full((H, W, 3), (20, 9, 8), "f4"), nd.gaussian_filter(halo, .8))
c, a = metal(blade, steel, 28); 
yy = np.arange(H, dtype="f4")[:, None, None]; c = c + np.array([90, 20, -40], "f4") * np.clip((yy - 520) / 200, 0, 1)
fx = np.abs(np.arange(W) - sx)[None, :]; c *= np.where((fx < 5) & (yy[..., 0] < 590), .55, 1)[..., None]
over(c, a)
c, a = metal(hilt, dark, 11); over(c, a)
gem = Image.new("L", (W, H)); ImageDraw.Draw(gem).ellipse([sx-15, top-162, sx+15, top-132], fill=255)
g2 = np.asarray(gem, "f4") / 255; rr = np.hypot(np.arange(W)[None] - (sx-5), np.arange(H)[:, None] - (top-152))
over(np.stack([255 - rr * 5, 70 - rr * 3, 40 - rr * 2], -1).clip(0, 255), nd.gaussian_filter(g2, .8))
im = Image.fromarray(np.dstack([out.clip(0, 255), A * 255]).astype("uint8"), "RGBA")
im = im.crop(im.getbbox()); im.save(sys.argv[1]); print(im.size)
