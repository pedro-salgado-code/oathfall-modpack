"""Writes the pack's balance into a config folder. Usage: balance.py <default configs> <output config dir>
Edit acts.json (boss tiers, structures) or the numbers below, then run again."""
import json, re, sys, pathlib
src, out = map(pathlib.Path, sys.argv[1:3])
here = pathlib.Path(__file__).parent
A = json.load(open(here / "acts.json"))
# Light class armor (12 armor points or less) blocks so little that one clean late boss hit would knock out a full-health player.
# Extra max health per piece lets top light sets survive one hit, not two.
LIGHT_HP = dict(netherite=1.0, final=1.5)
FINAL = {"hurricane_robe", "mountain_robe", "ocean_robe", "storyteller_garb", "billporon", "warlord", "bounty_hunter", "polar_stalker"}
CLASS = 0.75             # class armor keeps this share of its percentage bonuses
def put(p, d):
    p = out / p; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(d if isinstance(d, str) else json.dumps(d, indent=2))

# 1. class armor
FILES = ["rogues/equipment_v3", "paladins/equipment_v2", "wizards/equipment_v2", "archers/equipment", "berserker_rpg/equipment_v1", "elemental_wizards_rpg/equipment_v1", "armory_rpgs/equipment_v3", "druids/equipment", "bards_rpg/equipment", "forcemaster_rpg/equipment_v2", "archers_expansion/equipment_v4"]
for f in FILES:
    d = json.load(open(src / (f + ".json")))
    for name, s in d["armor_sets"].items():
        pieces = [s[x] for x in ("head", "chest", "legs", "feet") if s.get(x)]
        hp = LIGHT_HP["final"] if name in FINAL or f.startswith("armory") else LIGHT_HP["netherite"] if name.startswith("netherite_") else 0
        light = sum(p.get("armor", 0) for p in pieces) <= 12
        for piece in pieces:
            for a in piece.get("attributes", []) + (piece.get("conditional_attributes") or {}).get("attributes", []):
                if a["operation"] == "MULTIPLY_BASE": a["value"] = round(a["value"] * CLASS, 4)
            # with Critical Strike installed the conditional list replaces the normal one, so both need it
            for lst in ([piece.setdefault("attributes", [])] + [c["attributes"] for c in [piece.get("conditional_attributes")] if c]) if light and hp else []: lst.append({"attribute": "minecraft:generic.max_health", "value": hp, "operation": "ADDITION"})
    if f == "archers/equipment": d["schema_version"] = 1   # an older number makes the mod reset the file
    put(f + ".json", d)

# 2. class bonuses for other armor: percentages for a full set
S = {"melee": "minecraft:generic.attack_damage", "speed": "minecraft:generic.attack_speed", "ranged": "ranged_weapon:damage",
     **{k: "spell_power:" + k for k in "arcane fire frost healing lightning soul air water earth nature".split()}}
STD = ("helmet", "chestplate", "leggings", "boots")
SETS = {
 "minecraft:diamond": (STD, dict(melee=8, ranged=12)), "minecraft:netherite": (STD, dict(melee=11, ranged=16)),
 "aether:zanite": (STD, dict(melee=6)), "aether:gravitite": (STD, dict(melee=10, air=50)), "aether:valkyrie": (STD, dict(melee=11, healing=60)),
 "aether:phoenix": (STD, dict(melee=9, fire=65)), "aether:neptune": (STD, dict(melee=9, water=65)), "aether:obsidian": (STD, dict(melee=9, earth=60)),
 "aquamirae:terrible": (STD, dict(melee=11, water=50)), "aquamirae:abyssal": (("tiara", "heaume", "brigandine", "leggings", "boots"), dict(frost=65, water=65)),
 "block_factorys_bosses:knight": (STD, dict(melee=12, soul=60)), "block_factorys_bosses:dragon_bones": (("chestplate", "leggings", "boots"), dict(melee=11, fire=60)),
 "deeperdarker:resonarium": (STD, dict(ranged=20, earth=70)), "deeperdarker:warden": (STD, dict(melee=15, soul=85, arcane=70)),
 "eeeabsmobs:ghost_warrior": (STD, dict(melee=13, speed=8)), "netherman:azazel": (STD, dict(melee=16, fire=90)),
 "legendary_monsters:annihilator": (STD, dict(melee=16, arcane=90)),
 "monsterexpansion:ignathos": (STD, dict(melee=10, nature=65)), "monsterexpansion:skrythe": (STD, dict(ranged=24, air=80)),
 "monsterexpansion:rakoth": (STD, dict(melee=13, earth=80)), "monsterexpansion:rhyza": (STD, dict(speed=12, arcane=85)), "monsterexpansion:leivekilth": (STD, dict(melee=14, frost=85)),
 "saintsdragons:draconian": (STD, dict(melee=12, earth=80, nature=80)), "saintsdragons:dragonlord": (STD, dict(melee=16, fire=95, healing=80)), "saintsdragons:blood_tempest": (STD, dict(melee=12, lightning=90, air=90)),
 "mowziesmobs:geomancer": (("beads", "robe", "belt", "sandals"), dict(earth=75)),
 "cataclysm:ignitium": (STD + ("elytra_chestplate",), dict(melee=17, fire=95)), "cataclysm:cursium": (STD, dict(melee=12, ranged=26, frost=95, soul=95)),
 "cataclysm:bone_reptile": (("helmet", "chestplate"), dict(melee=9, ranged=13)),
}
SLOT = dict(helmet="head", tiara="head", beads="head", chestplate="chest", elytra_chestplate="chest", brigandine="chest", heaume="head", robe="chest", leggings="legs", belt="legs", boots="feet", sandals="feet")
items = {}
for name, (pieces, bonus) in SETS.items():
    n = len({SLOT[p] for p in pieces})
    for p in pieces:
        items[f"{name}_{p}"] = {"equipment_slots": {SLOT[p]: [{"attribute": S[k], "operation": "multiply_base", "action": "add", "amount": round(v / 100 / n, 4)} for k, v in bonus.items()]}}
pack = "openloader/data/rpgpack/data/"
put(pack + "rpgpack/item_attributes/armor.json", items)

# 3. structures by act
# No danger label on places with no enemies of their own (Pedro, 2026-12-26). They stay in acts.json for quests and names.
PEACEFUL = set("""druids:druid_camp saintsdragons:ivy_house netherman:believer_house goblins_tyranny:goblins_caravan
dungeons_arise:lighthouse dungeons_arise:merchant_campsite dungeons_arise:wishing_well dungeons_arise:small_prairie_house
dungeons_arise:monastery dungeons_arise:ceryneian_hind dungeons_arise:typhon terralith:valley_lodge terralith:glacial_hut
terralith:underground/oak_cabin terralith:underground_cabin terralith:underground/mining_outpost""".split())
for t, ids in A["structures"].items():
    put(pack + f"dungeon_difficulty/tags/worldgen/structure/level_{t}.json", {"replace": True, "values": [{"id": i, "required": False} for i in ids if i not in PEACEFUL]})
put(pack + "dungeon_difficulty/tags/worldgen/structure/level_2.json", {"replace": True, "values": [{"id": i, "required": False} for i in A["structures"]["2"] + ["minecraft:desert_pyramid", "minecraft:jungle_pyramid", "minecraft:mansion", "minecraft:monument"] if i not in PEACEFUL]})
put(pack + "dungeon_difficulty/tags/worldgen/structure/level_1.json", {"replace": True, "values": [{"id": i, "required": False} for i in A["structures"]["1"] + ["minecraft:abandoned_mineshaft", "minecraft:pillager_outpost", "minecraft:mineshaft"] if i not in PEACEFUL]})
put(pack + "dungeon_difficulty/tags/worldgen/structure/level_4.json", {"replace": True, "values": [{"id": i, "required": False} for i in A["structures"]["4"] + ["minecraft:stronghold"] if i not in PEACEFUL]})

# 4. difficulty
d = json.load(open(src / "dungeon_difficulty/difficulty_v2.json"))
at = lambda a, v, op="MULTIPLY_BASE": {"attribute": a, "operation": op, "randomness": 0.0, "value": v, "offset": 0.0}
DMG, HP = "minecraft:generic.attack_damage", "minecraft:generic.max_health"
anyone = {"attitude": "ANY", "type": ""}
d["per_player_difficulty"]["entities"][0]["attributes"] = [at(DMG, 0.05), at(HP, 0.35)]
types = d["difficulty_types"]
types[0]["entities"][0]["attributes"] = [at(DMG, 0.25), at("minecraft:generic.armor", 1.0, "ADDITION"), at(HP, 0.25)]
ls = d["loot_scaling"]
ls["armor"][0]["attributes"] = [at("minecraft:generic.armor", 0.03), at(HP, 0.25, "ADDITION")]
ls["weapons"][0]["attributes"] = [at("damage", 0.06), at("power", 0.06)]
ents, table = [], []
for t, bosses in A["bosses"].items():
    T = A["tiers"][t]; t = int(t)
    for b, (hp, dmg) in bosses.items():
        md = min(2.2, max(1.0, T["hit"] / dmg)) if dmg else 1.0
        mh = min(2.5, max(1.0, A["health"].get(b, T["health"]) / hp))
        name = "boss_" + b.replace(":", "_")
        types.append({"name": name, "translation_code": "heroic", "allow_loot_scaling": True, "entities": [{"entity_matches": anyone, "attributes": [at(DMG, round((md - 1) / t, 4)), at(HP, round((mh - 1) / t, 4))], "experience_multiplier": 0.3}]})
        ents.append({"entity_type": b, "loot_table": b.replace(":", ":entities/"), "difficulty": {"name": name, "level": 50 + t, "entity_level": t, "reward_level": t}})
        table.append((t, b, hp, round(hp * mh), dmg, round(dmg * md, 1)))
for dr in "ignivorus raevyx cindervane hakuguma varasuchus volitans nulljaw stegonaut atroxiia sylvestria mossback moop".split():
    ents.append({"entity_type": "saintsdragons:" + dr, "difficulty": {"name": "adventure", "level": 90, "entity_level": 0, "reward_level": 0}})
zones = [{"zone_matches": {"structure": f"#dungeon_difficulty:level_{i}"}, "difficulty": {"name": "dungeon", "level": i}} for i in range(6, 0, -1)]
def dim(i, base): 
    x = {"world_matches": {"dimension": i}, "zones": zones, "zone_specifiers": [], "entities": ents}
    if base: x["difficulty"] = {"name": "adventure", "level": base}
    return x
d["dimensions"] = [dim("minecraft:overworld", 0), dim("minecraft:the_nether", 3), dim("aether:the_aether", 3), dim("deeperdarker:otherside", 4), dim("minecraft:the_end", 5), dim("dimdungeons:dungeon_dimension", 3), dim("aquamirae:the_maelstrom", 2)]
put("dungeon_difficulty/difficulty_v2.json", d)

# 5. Cataclysm fixed-damage attacks follow the boss tier
KEY = {"harbinger": "the_harbinger", "leviathan": "the_leviathan"}
mult = {b.split(":")[1]: n / o if o else 1 for _, b, _, _, o, n in table if b.startswith("cataclysm")}
sec, res = None, []
for l in (src / "cataclysm-common.toml").read_text().splitlines():
    m = re.match(r"\s*\[mobs\.([a-z_]+)", l)
    if l.strip().startswith("["): sec = m and m[1]
    k = re.match(r"(\s*)([a-z_]*damage) = ([\d.]+)$", l)
    x = sec and mult.get(KEY.get(sec, sec))
    if k and x and "hp_damage" not in k[2]: l = f"{k[1]}{k[2]} = {round(float(k[3]) * min(x, 1.6), 1)}"
    res.append(l)
put("cataclysm-common.toml", "\n".join(res) + "\n")

# 6. Protection halved, armor alone never blocks more than 68% (normally 80%)
put("armorcurve-common.toml", '''"first damage reduction formula" = "damage*(1-MIN(17,MAX(armor/5,armor-damage/(2+toughness/4)))/25)"
"second damage reduction formula" = "damage"
"enchantment damage reduction formula" = "damage*(1-MIN(enchant,20)/50)"
"armor degradation formula" = "1"
"universal armor degradation" = false
''')
# 7. revival
h = (src / "hardcorerevival-common.toml").read_text()
for k, v in dict(rescueActionTicks=80, ticksUntilDeath=1200, rescueRespawnHealth=6).items(): h, n = re.subn(rf"(?m)^{k} = .*$", f"{k} = {v}", h); assert n == 1, k
put("hardcorerevival-common.toml", h)
# 8. dragons in the wild: more frequent tries, all weather, on open ground too
# Pedro, 26 December 2026: fewer of the dragons that fight. Sylvestria runs from players, so it stays at the old pace.
RARER = dict(spawnIntervalSeconds=45)
DRAGONS = dict(cindervane=dict(RARER, populationCap=3), hakuguma=dict(RARER, populationCap=1), atroxiia=dict(RARER, populationCap=1), sylvestria={}, volitans=dict(populationCap=1, spawnChance=20, spawnIntervalSeconds=300, attemptsPerPlayer=1, minimumSpawnDistance=64, maximumSpawnDistance=112), raevyx=dict(RARER, stormsOnly="false"), stegonaut=dict(RARER, spawnChance=15, cavesOnly="false", maxGroupSize=2, populationCap=2))
sec, res = None, []
for l in (src / "saintsdragons/server/spawning.toml").read_text().splitlines():
    if l.startswith("["): sec = l.strip("[]")
    k = l.split(" = ")[0].strip()
    v = {"spawnIntervalSeconds": 30, "homeProtectionRadius": 64, **DRAGONS.get(sec, {})}.get(k) if sec in DRAGONS else None
    res.append(f"\t{k} = {v}" if v is not None and " = " in l else l)
put("saintsdragons/server/spawning.toml", "\n".join(res) + "\n")

# hide a chat warning about Java's memory cleaner that a pack cannot change
put("DistantHorizons.toml", "_version = 6\n\n[common.logging.warning]\n\tshowGarbageCollectorWarning = false\n")

# 9. dragon species for biomes that had none
for d, ids in {"cindervane": "arid_highlands basalt_cliffs granite_cliffs yosemite_cliffs blooming_plateau windswept_spires", "raevyx": "shield_clearing valley_clearing windswept_spires yosemite_cliffs", "stegonaut": "brushland hot_shrubland shrubland steppe desert_oasis", "sylvestria": "birch_taiga alpha_islands"}.items():
    put(pack + f"saintsdragons/tags/worldgen/biome/has_{d}.json", {"values": [{"id": "terralith:" + i, "required": False} for i in ids.split()] + {"stegonaut": ["minecraft:savanna", "minecraft:windswept_savanna"], "sylvestria": ["minecraft:old_growth_spruce_taiga"]}.get(d, [])})

# two unfinished swords without a name or texture, hidden from the item search
put("jei/blacklist.cfg", "monsterexpansion:test_sword\nmonsterexpansion:great_sword\n")

# 10. starting wings, once per player, and a second back slot so wings and a backpack fit together
put(pack + "rpgpack/advancements/starting_wings.json", {"criteria": {"joined": {"trigger": "minecraft:tick"}}, "rewards": {"function": "rpgpack:starting_wings"}})
put(pack + "rpgpack/functions/starting_wings.mcfunction", 'give @s icarus:white_feathered_wings\ntellraw @s {"text":"You found a pair of wings. Put them in a back slot of your accessories screen, jump, and press jump again to fly.","color":"gold"}\n')
put(pack + "rpgpack/curios/slots/back.json", {"operation": "SET", "size": 2})

# 11. the small blimp always hangs above its ladder
pool = "dungeons_arise:small_blimp/small_blimp_"
put(pack + "dungeons_arise/worldgen/template_pool/enigmatic/small_blimp/small_blimp_main.json", {"name": "dungeons_arise:enigmatic/small_blimp/small_blimp_main", "fallback": "minecraft:empty", "elements": [
    {"weight": w, "element": {"location": pool + n, "processors": "minecraft:empty", "projection": "rigid", "element_type": "minecraft:single_pool_element"}} for n, w in (("part_0", 100), ("part_1", 100), ("ladders_0", 1))]})
json.dump(table, open(out.parent / "bosses-final.json", "w"))
print(len(items), "armor pieces,", len(table), "bosses,", sum(map(len, A["structures"].values())), "structures")

# 12. raw boss damage to players, read by our own mod (mod/): fixed-damage attacks are scaled up, and no single hit passes the act's hit by more than a quarter.
# Scales come from 60 recorded fights on 24 December 2026; bosses without a scale already reached their act's hit.
CAP = 1.25
put("rpgpack/boss_damage.json", {b: {"scale": A["damage_scale"].get(b, 1), "max": A["damage_max"].get(b, round(A["tiers"][t]["hit"] * CAP, 1))} for t, bs in A["bosses"].items() for b in bs})

# 13. The Immortal learned to ignore 90% of the damage from the weapon you keep using, while each of its hits heals it. Half is still a reason to switch.
immortal = (src / "eeeabsmobs-common.toml").read_text()
immortal, n = re.subn(r'("Same Damage Max Adaptation Factor" = )[\d.]+', r"\g<1>0.5", immortal); assert n == 1
put("eeeabsmobs-common.toml", immortal)
