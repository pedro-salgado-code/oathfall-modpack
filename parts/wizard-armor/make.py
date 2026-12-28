"""Writes the extra magic power for late armor. Usage: make.py <folder that holds config/>
Its own data pack: it only adds to the bonuses from balance.py and missing-mods, so those stay as they are."""
import json, pathlib, sys
pack = pathlib.Path(sys.argv[1]) / "config/openloader/data/wizard_armor"
ALL = dict(helmet="head", chestplate="chest", leggings="legs", boots="feet")
# item prefix -> (pieces, percent for each piece). Four pieces of a final class robe give 105%, a netherite robe 90%.
SETS = {
 "epicpaladins:cryorium": (ALL, dict(water=20)),
 "monsterexpansion:leivekilth": (ALL, dict(water=21.25)),
 "cataclysm:cursium": (ALL, dict(water=23.75)),
 "epicpaladins:angel": (ALL, dict(air=23.75, nature=23.75)),
 "cataclysm:bone_reptile": (dict(helmet="head", chestplate="chest"), dict(earth=20, nature=20)),
 "legendary_monsters:mossy": (dict(chestplate="chest"), dict(nature=15)),
}
def put(name, content):
    (pack / name).parent.mkdir(parents=True, exist_ok=True)
    (pack / name).write_text(json.dumps(content, indent=1) + "\n")
put("pack.mcmeta", {"pack": {"pack_format": 15, "description": "More armor choices for water, air, earth and nature magic"}})
put("data/rpgpack_wizard_armor/item_attributes/armor.json", {
    f"{name}_{piece}": {"equipment_slots": {slot: [{"attribute": f"spell_power:{school}", "operation": "multiply_base", "action": "add", "amount": round(percent / 100, 4)} for school, percent in power.items()]}}
    for name, (pieces, power) in SETS.items() for piece, slot in pieces.items()})
