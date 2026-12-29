"""Writes the fruit boss list into the quest sources, the boss numbers and the script. Usage: python3 gen.py <default spmovesets_balance.json>"""
import json, re, sys
from pathlib import Path
here = Path(__file__).parent
TIER = {1: (250, 12), 2: (350, 18), 3: (450, 24), 4: (600, 26), 5: (750, 28), 6: (1000, 32)}   # health, hardest hit (balance/acts.json)
# Ophanim, Fallen Seraph, Nebula Leviathan and Star Weaver wait behind a portal: what you find in the world is the portal.
PORTAL = ("ofanim", "serafin_caido", "leviatan", "tejedora_estrellas")
BOSSES = {  # act: (arena and balance name, entity, title, icon)
    1: [("mimo", "mimo", "The Mime", "minecraft:white_wool"), ("bufon_pirotecnico", "bufon_pirotecnico", "Pyrotechnic Jester", "minecraft:firework_rocket"), ("ent_ancestral", "ent_ancestral", "Ancient Ent", "minecraft:oak_log")],
    2: [("ciervo_glacial", "ciervo_glacial", "Glacial Stag", "minecraft:blue_ice"), ("mantis_orquidea", "mantis_orquidea", "Orchid Mantis", "minecraft:pink_tulip"), ("pangolin_sismico", "pangolin_sismico", "Seismic Pangolin", "minecraft:pointed_dripstone")],
    3: [("coloso_magma", "coloso_magma", "Magma Colossus", "minecraft:magma_block"), ("salamandra_reina", "salamandra_reina", "Salamander Queen", "minecraft:blaze_powder"), ("wyvern_tormenta", "dragon_tormenta", "Storm Dragon", "minecraft:lightning_rod")],
    4: [("oni_taiko", "oni_taiko", "Taiko Oni", "minecraft:note_block"), ("ronin_bruma", "ronin_bruma", "Mist Ronin", "minecraft:iron_sword"), ("kitsune_niebla", "kitsune_niebla", "Mist Kitsune", "minecraft:sweet_berries")],
    5: [("rey_liche", "rey_liche", "Lich King", "minecraft:wither_skeleton_skull"), ("cubo_vacio", "cubo_vacio", "Void Cube", "minecraft:obsidian"), ("custodio_inmovil", "custodio_inmovil", "Still Custodian", "minecraft:lodestone"), ("monje_vacio", "monje_vacio", "Void Monk", "minecraft:ender_pearl")],
    6: [("asura_choque", "asura_choque", "Shock Asura", "minecraft:copper_block"), ("dama_ventisca", "dama_ventisca", "Lady of the Blizzard", "minecraft:snow_block"), ("ofanim", "ofanim", "Ophanim", "minecraft:glowstone"),
        ("serafin_caido", "serafin_caido", "Fallen Seraph", "minecraft:feather"), ("leviatan", "leviatan", "Nebula Leviathan", "minecraft:nautilus_shell"), ("tejedora_estrellas", "tejedora_estrellas", "Star Weaver", "minecraft:nether_star")]}

# What Growth.java knows: every boss that counts for the fruit, and its act
counted = {boss: int(act) for act, bosses in json.loads((here.parent.parent / "balance/acts.json").read_text())["bosses"].items() for boss in bosses}
counted |= {f"spmovesets:{entity}": act for act, list_ in BOSSES.items() for _, entity, *_ in list_}
(here / "source/oathfall-fruits/resources/oathfall_fruits/bosses.json").write_text(json.dumps(counted, indent=1) + "\n")

# The mod's bosses have no loot table, and class gear is only added to tables that ship in a mod jar, so ours has empty ones
tables = here / "source/oathfall-fruits/resources/data/spmovesets/loot_tables/entities"
tables.mkdir(parents=True, exist_ok=True)
for boss in counted:
    if boss.startswith("spmovesets:"): (tables / f"{boss.split(':')[1]}.json").write_text('{"type": "minecraft:entity", "pools": []}\n')

REWARD = {False: "It counts for your next move, and the first win gives you a rune.", True: "The first win awakens one of your moves and gives you a rune."}
toml = ["# Written by parts/fruit-classes/gen.py"]
for act, list_ in BOSSES.items():
    for name, entity, title, icon in list_:
        toml += ["", "[[quest]]", f'id = "fruit_{name}"', f"act = {act}", f'title = "{title}"', f'icon = "{icon}"', f'place = "spmovesets:{"portal" if name in PORTAL else "arena"}_{name}"',
                 f'place_name = "the {"portal to" if name in PORTAL else "arena of"} the {title.removeprefix("The ")}"', f'boss = "spmovesets:{entity}"', *(['dim = "minecraft:the_nether"'] if name == "salamandra_reina" else []), f'boss_name = "{title}"', 'skill_point = "weapon"',
                 'text = """', *(["The compass leads to a portal. Right click its lock, step through, and the boss is waiting on the other side."] if name in PORTAL else []), f"A fruit boss with its own arena, about as hard as the other bosses of Act {act}. {REWARD[act >= 3]}", '"""']
(here.parent / "quests/source/07_fruit_bosses.toml").write_text("\n".join(toml) + "\n")

balance = json.loads(Path(sys.argv[1]).read_text()); b = balance["bosses"]
# the changes below multiply, so they must start from the file the mod writes by itself
if balance.get("gachaFragmentChance") == 0: sys.exit("gen.py needs the mod's default spmovesets_balance.json, not one it wrote")
# The mod's moves wait 30 to 150 seconds, too long for the class a player is built on: fruit moves wait half that.
# The input is the mod's default file, so this is applied once.
COOLDOWN = 0.5
for section, moves in balance.items():
    if section.endswith("Cooldwn") and section != "armasCooldwn":
        balance[section] = {k: round(v * COOLDOWN) if v >= 200 else v for k, v in moves.items()}
for act, list_ in BOSSES.items():
    health, hit = TIER[act]
    for name, *_ in list_:
        # the pack already gives every boss 35% more health per extra player; the mod's own extra would come on top
        b[name + ".healthPerPlayer"] = 0
        b[name + ".maxHealth"] = health
        hits = [k for k in b if k.startswith(name + ".") and k.endswith(".damage")]
        up = max(1, hit * 0.75 / max(b[k] for k in hits))
        for k in hits: b[k] = round(b[k] * up, 1)
(here / "config").mkdir(exist_ok=True)
# The altar never fails and every fruit is as likely (Altar.draw decides; these numbers are what the mod shows)
balance["gacha"] = {fruit: 7.69 for fruit in balance["gacha"]}
balance["gachaFragmentChance"] = 0.0
# Moves come from beating bosses, so the mod's orbs have no use
for boss, items in balance["bossRewards"].items(): balance["bossRewards"][boss] = [i for i in items if not i["item"].startswith("spmovesets:orbe_")]
(here / "config/spmovesets_balance.json").write_text(json.dumps(balance, indent=2) + "\n")
