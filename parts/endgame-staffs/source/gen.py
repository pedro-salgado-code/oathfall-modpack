"""Writes the data and pictures of the mod. python3 -I gen.py <resources> <pictures> <folder with the server mods>"""
import json, os, sys, glob, zipfile, shutil
R, PICS, MODS = sys.argv[1:4]
def w(p, d):
    p = os.path.join(R, p); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(d if isinstance(d, str) else json.dumps(d, indent=1))
def read(jar, p): return json.loads(zipfile.ZipFile(glob.glob(f"{MODS}/{jar}")[0]).read(p))
EW, AR = "elemental_wizards*.jar", "arsenal-*.jar"
avatar = lambda n: read(EW, f"data/elemental_wizards_rpg/spell/avatar_passives/{n}.json")
frost = read(AR, "data/arsenal/spell/frost_cloud_spell.json")

def passive(spell, chance, cooldown, triggers=("DAMAGE",)):
    spell["type"], spell["tier"] = "PASSIVE", 8
    spell["passive"] = {"triggers": [{"type": "SPELL_IMPACT_SPECIFIC", "chance": chance, "spell": {"type": "ACTIVE"}, "impact": {"impact_type": t}} for t in triggers]}
    spell["target"] = {"type": "FROM_TRIGGER"}
    spell["cost"] = {"cooldown": {"duration": cooldown, "hosting_item": False}}
    return spell
def coeff(spell, **c):
    for i in spell["impacts"]:
        t = i["action"]["type"].lower()
        if t in c: i["action"][t]["spell_power_coefficient"] = c[t]
    return spell

# Leviathan Crest: a whirlpool where the spell hits. It hurts enemies and heals friends.
levi = coeff(passive(avatar("water_undercurrent"), 0.2, 12.0, ("DAMAGE", "HEAL")), damage=0.15, heal=0.15)
# Abyssal Trident: a second wave of water bursts around the target.
abyss = coeff(passive(avatar("water_undercurrent"), 0.25, 6.0), damage=0.5)
abyss["impacts"] = [i for i in abyss["impacts"] if i["action"]["type"] == "DAMAGE"]
abyss["impacts"][0]["action"]["damage"]["knockback"] = 2.5
ring = abyss.pop("deliver")["clouds"][0]["client_data"]["interval_particles"]
splash = abyss["impacts"][0]["visuals"]["particles"]
burst = json.loads(json.dumps(splash[0])); burst["batch"].update(count=120.0, shape="SPHERE", min_speed=0.3, max_speed=0.9)
abyss["area_impact"] = {"radius": 3.0, "visuals": {"particles": [burst] + ring}, "sound": {"id": "more_rpg_classes:water_magic_impact1"}}
# Stormwing and Worldroot: the Avatar's wind and earth powers, set off by a hit instead of the Avatar form.
storm = passive(avatar("air_draft"), 0.2, 10.0)
white = json.loads(json.dumps(ring[0])); white["appearance"]["color"] = 3372220415
storm["area_impact"]["visuals"]["particles"].append(white)
root = passive(avatar("earth_stoning"), 0.2, 12.0)
root["deliver"]["meteor"]["launch_properties"]["extra_launch_count"] = 6
root = coeff(root, damage=0.4)
# Heartbloom: a ring of blossoms that heals friends and pricks enemies.
bloom = coeff(passive(avatar("water_undercurrent"), 0.2, 12.0, ("DAMAGE", "HEAL")), damage=0.15, heal=0.25)
bloom["school"] = "spell_power:nature"
s = json.dumps(bloom).replace("more_rpg_classes:splash", "minecraft:cherry_leaves").replace("more_rpg_classes:water_magic_impact1", "minecraft:block.azalea_leaves.place").replace("1250688959", "1337933823").replace("1250689023", "1337934079")
bloom = json.loads(s)

POWERS = {
 "leviathan_crest": (levi, "Whirlpool", "Spell hits can open a whirlpool that hurts enemies and heals friends."),
 "abyssal_trident": (abyss, "Deep Surge", "Spell hits can set off a burst of water that throws enemies back."),
 "stormwing": (storm, "Storm Draft", "Spell hits can raise a storm wind around the target."),
 "worldroot": (root, "Stone Rain", "Spell hits can bring down a rain of stones."),
 "heartbloom": (bloom, "Blossom Ring", "Spells can make a ring of blossoms that heals friends and hurts enemies."),
}
TITLES = dict(leviathan_crest="Leviathan Crest", abyssal_trident="Abyssal Trident", stormwing="Stormwing", worldroot="Worldroot", heartbloom="Heartbloom")
PIC = dict(leviathan_crest="leviathan", abyssal_trident="abyss", stormwing="stormwing", worldroot="worldroot", heartbloom="heartbloom")
lang = {"item_group.oathfall_staffs.general": "Oathfall Staffs"}
attrs = read(AR, "data/arsenal/weapon_attributes/unique_staff_damage_1.json")
for n, (spell, title, text) in POWERS.items():
    if os.environ.get("TEST"):
        spell["passive"]["triggers"][0]["chance"] = 1.0; spell["cost"]["cooldown"]["duration"] = 1.0
    w(f"data/oathfall_staffs/spell/{n}.json", spell)
    w(f"data/oathfall_staffs/weapon_attributes/{n}.json", attrs)
    w(f"assets/oathfall_staffs/models/item/{n}.json", {"parent": "arsenal:item/base/staff_28", "textures": {"layer0": f"oathfall_staffs:item/{n}"}})
    os.makedirs(f"{R}/assets/oathfall_staffs/textures/item", exist_ok=True)
    shutil.copy(f"{PICS}/{PIC[n]}.png", f"{R}/assets/oathfall_staffs/textures/item/{n}.png")
    lang[f"item.oathfall_staffs.{n}"] = TITLES[n]
    lang[f"spell.oathfall_staffs.{n}.name"] = title
    lang[f"spell.oathfall_staffs.{n}.description"] = text
w("assets/oathfall_staffs/lang/en_us.json", lang)

# How to get all eleven: smithing table, nether star + netherite staff of the element + a trophy of a late boss.
EWs = "elemental_wizards_rpg:staff_netherite_"
RECIPES = [
 ("lne_wizards:elder_guardian_staff_aqua", EWs + "aqua", "cataclysm:lacrima"),
 ("oathfall_staffs:leviathan_crest", EWs + "aqua", "cataclysm:tidal_claws"),
 ("oathfall_staffs:abyssal_trident", EWs + "aqua", "block_factorys_bosses:kraken_tooth"),
 ("lne_wizards:ender_dragon_staff_wind", EWs + "wind", "minecraft:dragon_breath"),
 ("oathfall_staffs:stormwing", EWs + "wind", "cataclysm:essence_of_the_storm"),
 ("lne_wizards:wither_staff_terra", EWs + "terra", "cataclysm:monstrous_horn"),
 ("oathfall_staffs:worldroot", EWs + "terra", "cataclysm:ancient_metal_ingot"),
 ("oathfall_staffs:heartbloom", "druids:staff_netherite_nature", "monsterexpansion:rhyza_gleam_core"),
 ("lne_wizards:wither_staff_fire", "wizards:staff_netherite_fire", "cataclysm:ignitium_ingot"),
 ("lne_wizards:glacial_staff_frost", "wizards:staff_netherite_frost", "monsterexpansion:hoarfrost_shard"),
 ("lne_wizards:ender_dragon_staff_arcane", "wizards:staff_netherite_arcane", "cataclysm:void_core"),
]
for out, base, add in RECIPES:
    w(f"data/oathfall_staffs/recipes/{out.split(':')[1]}.json", {"type": "minecraft:smithing_transform", "template": {"item": "minecraft:nether_star"}, "base": {"item": base}, "addition": {"item": add}, "result": {"item": out}})
w("data/rpg_series/tags/items/weapon_type/damage_staff.json", {"replace": False, "values": [f"oathfall_staffs:{n}" for n in POWERS]})
w("pack.mcmeta", {"pack": {"description": "Oathfall Staffs", "pack_format": 15}})
