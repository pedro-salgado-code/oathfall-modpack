"""Packs the market picture as a small mod for players who only add jars: python3 pack_jar.py <version>
Give the picture a new file name (board.py, image.json) whenever it changes: players keep the old one in their config folder, and it could win over the jar."""
import pathlib, sys, zipfile
here = pathlib.Path(__file__).resolve().parent
version = sys.argv[1]
TOML = f'''modLoader="lowcodefml"
loaderVersion="[47,)"
license="All rights reserved"
[[mods]]
modId="oathfall_market"
version="{version}"
displayName="Oathfall Market"
description="The picture behind the coin shop in the quest book."
displayTest="IGNORE_ALL_VERSION"
'''
out = here / f"mods/oathfall-market-{version}.jar"
out.parent.mkdir(exist_ok=True)
pack = here / "config/openloader/resources/shop"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("META-INF/mods.toml", TOML)
    z.writestr("pack.mcmeta", '{"pack": {"pack_format": 15, "description": "The market in the quest book"}}')
    for f in sorted((pack / "assets/rpgpack_shop").rglob("*")):
        if f.is_file(): z.write(f, f.relative_to(pack))
print(out)
