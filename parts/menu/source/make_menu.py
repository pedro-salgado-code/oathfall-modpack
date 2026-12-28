"""Builds the Oathfall main menu (config/) from the pictures and settings below.

Usage: make_menu.py            writes ../config
Needs Pillow, numpy, scipy and the Cinzel font (see logo.py).
"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageEnhance

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "config"
ART = OUT / "fancymenu/assets/oathfall"
SCENE = HERE / "scene-g1.jpg"
LEFT = 16

for d in (ART, OUT / "fancymenu/customization", OUT / "obscuria", OUT / "defaultoptions"):
    d.mkdir(parents=True, exist_ok=True)

subprocess.run([sys.executable, HERE / "logo.py", ART / "logo.png"], check=True)
subprocess.run([sys.executable, HERE / "buttons.py", ART], check=True)
scene = Image.open(SCENE).convert("RGB")
ImageEnhance.Color(ImageEnhance.Contrast(scene).enhance(1.06)).enhance(1.12).save(ART / "background.png")
shade = Image.new("RGBA", (256, 1))
shade.putdata([(8, 5, 12, int(205 * (1 - x / 255) ** 1.5)) for x in range(256)])
shade.resize((256, 16)).save(ART / "shade.png")

GW, GH = '{"placeholder":"guiwidth"}', '{"placeholder":"guiheight"}'
calc = lambda e: '{"placeholder":"calc","values":{"decimal":"false","expression":"%s"}}' % e
big = lambda a, b: f"(({a}+{b}+abs({a}-{b}))/2)"
art = lambda n: f"[source:local]/config/fancymenu/assets/oathfall/{n}.png"
blocks = []

def block(kind, **p):
    blocks.append(kind + " {\n" + "".join(f"  {k} = {v}\n" for k, v in p.items()) + "}\n")

def image(name, layer, **p):
    block("element", element_type="image", instance_identifier=f"oathfall_{name}", source=art(name),
          custom_element_layer_name=layer, stay_on_screen="false", **p)

def button(ident, tex, x, y, w, h, **p):
    block("vanilla_button", element_type="vanilla_button", instance_identifier=ident, anchor_point="mid-left",
          x=x, y=y, width=w, height=h, is_hidden="false", stay_on_screen="false",
          backgroundnormal=art(tex + "_normal"), backgroundhovered=art(tex + "_hover"),
          label_base_color="#FFF0DCB4", label_hover_color="#FFFFFFFF", **p)

block("layout-meta", identifier="title_screen", is_enabled="true", layout_index=0, randommode="false", randomgroup=1,
      randomonlyfirsttime="false", render_custom_elements_behind_vanilla="true", widget_identifier_revision=2)
block("menu_background", background_type="image", instance_identifier="oathfall_back", image_path=art("background"), show_background="true")
block("customization", action="backgroundoptions", keepaspectratio="true")

image("background", "Scene", anchor_point="top-left", x=0, y=0, width=640, height=360,
      advanced_posy=calc(f"0-{big(GH, f'({GW}*9/16)')}*0.04"),
      advanced_width=calc(big(GW, f"({GH}*16/9)") + "*1.1"), advanced_height=calc(big(GH, f"({GW}*9/16)") + "*1.1"))
image("shade", "Shade", anchor_point="top-left", x=0, y=0, width=320, height=360,
      advanced_width=calc(big(f"({GW}*0.55)", "230")), advanced_height=calc(GH))
logo_w = big(f"({GW}*0.37)", "150")
image("logo", "Logo", anchor_point="top-left", x=LEFT - 8, y=20, width=180, height=63,
      advanced_width=calc(logo_w), advanced_height=calc(f"{logo_w}*760/2160"),
      advanced_posy=calc(f"{GH}/2-26-{logo_w}*760/2160"))

button("mc_titlescreen_singleplayer_button", "wide", LEFT, -14, 132, 20)
button("mc_titlescreen_multiplayer_button", "wide", LEFT, 10, 132, 20)
button("mc_titlescreen_options_button", "half", LEFT, 34, 64, 20)
button("titlescreen_mods_button", "half", LEFT + 68, 34, 64, 20)
button("mc_titlescreen_quit_button", "wide", LEFT, 58, 132, 20)
# Language and Accessibility stay reachable through Options.
for ident in ("mc_titlescreen_language_button", "mc_titlescreen_accessibility_button", "mc_titlescreen_realms_button", "minecraft_logo_widget", "minecraft_splash_widget",
              "minecraft_branding_widget", "minecraft_realms_notification_icons_widget"):
    block("vanilla_button", element_type="vanilla_button", instance_identifier=ident, is_hidden="true")

(OUT / "fancymenu/customization/oathfall_title.txt").write_text("type = fancymenu_layout\n\n" + "\n".join(blocks))
(OUT / "fancymenu/customizablemenus.txt").write_text("type = customizablemenus\n\nnet.minecraft.client.gui.screens.TitleScreen {\n}\n")
(OUT / "fancymenu/options.txt").write_text("""##[customization]

B:modpack_mode = 'true';
B:show_customization_overlay = 'false';


##[window]

S:custom_window_title = 'Oathfall';


##[tutorial]

B:show_welcome_screen = 'false';
""")
(OUT / "obscuria/aquamirae-early.json").write_text('{\n  "themed_main_menu": false\n}\n')
(OUT / "defaultoptions/options.txt").write_text("onboardAccessibility:false\n")
(OUT / "aether-client.toml").write_text("""[Gui]
	"Enables Aether menu button" = false
	"Enables toggle world button" = false
	"Enables quick load button" = false
""")
(OUT / "fml.toml").write_text("versionCheck = false\n")  # no update marker on the Mods button
