"""Mission medallions, table background and panel colours for the quest book.

Usage: book.py ORIGINAL_SHAPES_DIR PACK_DIR
ORIGINAL_SHAPES_DIR is assets/ftbquests/textures/shapes from the FTB Quests jar (only the outlines of the shapes are used).
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd

src, pack = Path(sys.argv[1]), Path(sys.argv[2])
rng = np.random.default_rng(2)
S = 256
for shape in sorted(p.name for p in src.iterdir() if p.name != "none"):
    m = Image.open(src / shape / "shape.png").convert("RGBA").getchannel("A").resize((S, S), Image.LANCZOS)
    m = np.asarray(m, "f4") / 255; solid = np.pad(m > .5, 2)
    d = nd.distance_transform_edt(solid)[2:-2, 2:-2].astype("f4")
    rim = np.clip(np.minimum(d, 23 - d) / 1.2, 0, 1) * (d > 0)
    z = nd.gaussian_filter(np.where(d < 23, np.sin(np.clip(d / 23, 0, 1) * np.pi) * 9, 0), 1); gy, gx = np.gradient(z)
    lit = np.clip((gx * .5 + gy * .85 + .75) / np.sqrt(gx**2 + gy**2 + 1), 0, 1.2)
    v = np.clip(70 + 165 * lit + nd.gaussian_filter(rng.standard_normal((S, S)), 1.2) * 22, 0, 255)
    v = np.where((d < 3.5) | ((d > 19.5) & (d < 24)), 26, v)
    ring = (d > 0) & (d < 24)
    out = pack / f"assets/ftbquests/textures/shapes/{shape}"; out.mkdir(parents=True, exist_ok=True)
    save = lambda a, rgb, n: Image.fromarray(np.dstack([np.broadcast_to(np.asarray(rgb, "f4").reshape(np.shape(rgb)), (S, S, 3)) if np.ndim(rgb) == 1 else rgb, a * 255]).clip(0, 255).astype("uint8"), "RGBA").resize((128, 128), Image.LANCZOS).save(out / n)
    save(ring * m, np.repeat(v[..., None], 3, -1), "outline.png")
    glow = np.clip(d / max(d.max(), 1), 0, 1)[..., None]
    save(m * (d > 14), np.array([30, 20, 26]) + glow * np.array([64, 46, 40]), "background.png")
    save(m, np.array([255., 255., 255.]), "shape.png")

W = 512; n = lambda sx, sy: (lambda a: a / a.std())(nd.gaussian_filter(rng.standard_normal((W, W)), (sy, sx), mode="wrap"))
t = np.array([44, 28, 21]) + (n(60, 1.2) * 4 + n(120, 5) * 4 + n(1, 1) * 1.5)[..., None] * np.array([1, .75, .6])
for y in range(0, W, 128): t[y:y + 3] *= .35; t[y + 3:y + 6] *= 1.25
out = pack / "assets/rpgpack_quests/textures"; out.mkdir(parents=True, exist_ok=True)
Image.fromarray(t.clip(0, 255).astype("uint8")).save(out / "table.png")
(pack / "assets/ftbquests").mkdir(parents=True, exist_ok=True)
(pack / "assets/ftbquests/ftb_quests_theme.txt").write_text("""[*]
background: rpgpack_quests:textures/table.png; tile_size=256
widget_border: #FF9A6A34
widget_background: #C80E0A0E
selected_chapter_highlight_1: #C07A2A1C
selected_chapter_highlight_2: #604A1810
text_color: #F0DCB4
hover_text_color: #FFFFFF
disabled_text_color: #A89880
context_menu: hollow_rectangle:#FF9A6A34 + color:#F0140E12; padding=1
quest_view_background: hollow_rectangle:#FF9A6A34 + color:#F4171015
quest_view_border: #FF9A6A34
quest_view_title: #FFD48A
tasks_text_color: #E8A860
rewards_text_color: #FFC850
quest_completed_color: #FF6CE070
quest_started_color: #FF6CC8FF
quest_not_started_color: #FFFFC45C
quest_locked_color: #FFB08A62
dependency_line_uncompleted_color: #E65A2A1C
dependency_line_completed_color: #E62E7A34
dependency_line_requires_color: #E62878B4
dependency_line_required_for_color: #E6C88A14
dependency_line_thickness: 0.2
""")
(pack / "pack.mcmeta").write_text('{"pack": {"pack_format": 15, "description": "Oathfall quest book"}}\n')
