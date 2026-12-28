#!/usr/bin/env python3
"""Builds the loot part: which gear, spells and materials each act gives.

usage: gen_loot.py <acts.json> <tag_cache.json> <item dump json> <extracted mod data dir> <out dir>
Every row of PLAN lists category shares. The game weighs each item of a tag separately,
so shares are divided by the number of items in the tag.
"""
import collections, glob, json, os, re, sys, zipfile

acts, cache, items, data, out = sys.argv[1:6]
ACTS = json.load(open(acts))
CACHE = json.load(open(cache))
TAGS = CACHE["cache"]
ITEMS = json.load(open(items))
TIER = "rpg_series:loot_tier/tier_%s"
ARCH = "rpg_series:archetype/%s_weapon"

CATEGORY = {**{f"w{n}": TIER % f"{n}_weapons" for n in (0, 1, 2, 3)}, **{f"m{n}": TIER % f"{n}_armors" for n in (1, 2, 3)},
            **{f"a{n}": TIER % f"{n}_accessories" for n in range(5)}, **{f"r{n}": TIER % f"{n}_relics" for n in (1, 2, 3, 4)},
            "aether": "rpg_series:loot_theme/aether"}
LEGENDARY = {"melee_damage": ("melee", 9), "ranged_damage": ("ranged", 3), "magic_damage": ("spell", 3), "healing": ("heal", 1.5), "defense": ("shield", 1)}
ENCHANT = {1: (1, 12), 2: (5, 18), 3: (8, 22), 4: (12, 26), 5: (16, 30), 6: (20, 36)}

# act -> kind of place -> (rolls, {category: share}). "crystal" and "legend" are the Armory and Arsenal upgrades.
PLAN = {
 1: {"supply": (.15, dict(w0=3, a0=2)), "common": (.35, dict(w0=2, w1=2, a0=2)), "treasure": (1, dict(w1=4, m1=4, a1=3, r1=1)),
     "boss": (2, dict(w1=3, m1=3, a1=2, r1=2)), "gate": (3, dict(w1=1, m1=1, w2=1, m2=1, r1=2))},
 2: {"supply": (.15, dict(w1=3, a1=2)), "common": (.35, dict(w1=3, m1=2, a1=2)), "treasure": (1, dict(w1=2, w2=3, m1=2, m2=3, a2=2, r1=1)),
     "boss": (2, dict(w2=4, m2=4, a2=2, r1=2)), "gate": (3, dict(w2=4, m2=4, a2=2, r1=1, r2=1))},
 3: {"supply": (.15, dict(w1=2, a2=2)), "common": (.35, dict(w2=2, m2=2, a2=2)), "treasure": (1, dict(w2=3, m2=3, a2=2, r2=1)),
     "boss": (2, dict(w2=3, m2=3, a3=2, r2=2)), "gate": (3, dict(w2=2, m2=2, w3=1, m3=1, a3=2, r2=2)),
     "aether_silver": (1, dict(w2=3, m2=3, r2=2)), "aether_gold": (2, dict(aether=5, m2=2, r2=2))},
 4: {"supply": (.15, dict(w2=2, a2=2)), "common": (.35, dict(w2=2, m2=2, a2=2)), "treasure": (1, dict(w3=3, m3=3, a3=2, r2=1, r3=.5)),
     "boss": (2, dict(w3=4, m3=4, a3=2, r3=2)), "gate": (3, dict(w3=4, m3=4, a3=2, r3=2))},
 5: {"supply": (.15, dict(w2=2, a3=2)), "common": (.4, dict(w3=2, m3=2, a3=2)), "treasure": (1, dict(w3=3, m3=3, a4=2, r3=1, crystal=1)),
     "boss": (2, dict(w3=2, m3=2, a4=2, r3=2, crystal=3, legend=1)), "gate": (3, dict(w3=1, crystal=4, a4=2, r4=1, legend=2))},
 6: {"supply": (.2, dict(w3=2, a3=2)), "common": (.5, dict(w3=1, m3=2, a4=1)), "treasure": (1, dict(w3=2, a4=2, r4=1, crystal=4, legend=2)),
     "boss": (3, dict(a4=2, r4=2, crystal=5, legend=5)), "gate": (4, dict(a4=2, r4=2, crystal=5, legend=6))},
}
GATE = {1: "mowziesmobs:frostmaw", 2: "block_factorys_bosses:infernal_dragon", 3: "block_factorys_bosses:underworld_knight",
        4: "minecraft:warden", 5: "cataclysm:ender_guardian", 6: "netherman:azazel_human"}
SCROLL_TIER = {1: (1, 2), 2: (1, 2), 3: (2, 3), 4: (3, 4), 5: (3, 4), 6: (4, 4)}
SCROLL_ROLLS = {"supply": 0, "common": .12, "treasure": .35, "boss": .35, "gate": 1, "aether_silver": .35, "aether_gold": .6}
# Chance in percent for a Simply Swords unique; 0 everywhere else.
UNIQUES = {4: dict(boss=4, gate=8, treasure=1.5), 5: dict(common=.5, treasure=3, boss=8, gate=12), 6: dict(common=1, treasure=6, boss=12, gate=20)}

MC, DA, LM, CAT, BS, BF = "minecraft:chests/", "dungeons_arise:chests/", "legendary_monsters:chests/", "cataclysm:chests/", "betterstrongholds:chests/", "betterfortresses:chests/"
TM, II = "threateningly_mobs:chests/", "illagerinvasion:chests/"
TABLES = {
 (1, "common"): [MC + x for x in "abandoned_mineshaft igloo_chest shipwreck_supply underwater_ruin_small spawn_bonus_chest ruined_portal".split()]
     + ["betterdungeons:small_dungeon/chests/loot_piles", "terralith:underground/chest", "terralith:desert_outpost", "terralith:ruin/glacial/junk",
        "terralith:witch_hut", "saintsdragons:chests/ivy_house_barrel", "netherman:chests/believer_loot", II + "sorcerer_hut", TM + "drake_nest_loot", "aquamirae:chests/camp_barrel"],
 (1, "treasure"): [MC + x for x in "simple_dungeon buried_treasure pillager_outpost underwater_ruin_big".split()]
     + [CAT + "amethyst_nest_chest", "mowziesmobs:chests/umvuthana_grove_chest", "saintsdragons:chests/ivy_house_chest",
        "betterdungeons:spider_dungeon/chests/egg_room", "terralith:ruin/glacial/main_cs"],
 (2, "common"): [TM + "sand_dungeon_loot", TM + "zombiewarrior_outpost_loot", II + "illager_fort_ground", II + "illusioner_tower_entrance",
        II + "illager_fort_tower", II + "illusioner_tower_stairs", "betterdungeons:skeleton_dungeon/chests/common", "betterdungeons:zombie_dungeon/chests/common", "terralith:mage/barracks", "terralith:mage/extras",
        "terralith:spire/common", "terralith:spire/junk", "block_factorys_bosses:chests/dragon_tower_common", "aquamirae:chests/ship_1", "aquamirae:chests/ship_2",
        "netherman:chests/hospital_loot"],
 (2, "treasure"): [MC + x for x in "desert_pyramid jungle_temple woodland_mansion shipwreck_treasure".split()]
     + ["betterdungeons:skeleton_dungeon/chests/middle", "betterdungeons:zombie_dungeon/chests/special", "betterdungeons:zombie_dungeon/chests/tombstone",
        "terralith:mage/treasure", "terralith:spire/rare", "terralith:spire/treasure", LM + "cloudy_temple_loot_table", "aquamirae:chests/frozen_chest",
        "aquamirae:chests/maze_camp_chest", "mowziesmobs:chests/monastery_chest", "block_factorys_bosses:chests/dragon_tower"],
 (3, "common"): [MC + x for x in "nether_bridge bastion_bridge bastion_other bastion_hoglin_stable".split()]
     + [BF + x for x in "beacon extra hall quarters storage worship".split()]
     + ["betterdungeons:small_nether_dungeon/chests/common", "aether:chests/dungeon/bronze/bronze_dungeon", "aether:chests/dungeon/silver/silver_dungeon",
        "netherman:chests/mansion_ordinary_loot", "netherman:chests/blacksmith_loot", "block_factorys_bosses:chests/underworld_arena_common"],
 (3, "treasure"): [MC + "bastion_treasure", "grand_bastions:chests/royal_vault", "betteroceanmonuments:chests/upper_side_chamber", BF + "keep", BF + "obsidian", BF + "puzzle", "aether:chests/dungeon/bronze/bronze_dungeon_reward",
        "netherman:chests/mansion_rare_loot", CAT + "desert_treasure", "block_factorys_bosses:chests/underworld_arena_rare", "block_factorys_bosses:chests/underworld_arena_vault"],
 (3, "aether_silver"): ["aether:chests/dungeon/silver/silver_dungeon_reward"],
 (3, "aether_gold"): ["aether:chests/dungeon/gold/gold_dungeon_reward"],
 (4, "supply"): [TM + x + "_dungeon_normal_loot" for x in ("flame", "forest", "ice")] + [II + "labyrinth_map"],
 (4, "common"): [TM + x for x in "flame_dungeon_rare_loot forest_dungeon_rare_loot ice_dungeon_rare_loot forest_dungeon_great_loot".split()] + [MC + "stronghold_corridor", MC + "stronghold_crossing", BS + "common", BS + "mess", BS + "prison_lg", BS + "trap", CAT + "abandoned",
        LM + "collapsed_kingdom_basic_loot_table", LM + "ancient_stronghold_loot_table", "deeperdarker:chests/ancient_temple_basement", "deeperdarker:chests/ancient_temple_storage",
        "eeeabsmobs:chests/coreforge_ruins_factory"],
 (4, "treasure"): [TM + x + "_dungeon_boss_loot" for x in ("flame", "forest", "ice")] + [II + "labyrinth", MC + "stronghold_library", BS + "armoury", BS + "cmd_yung", BS + "crypt", BS + "grand_library", BS + "treasure", CAT + "abandoned_treasure",
        LM + "collapsed_kingdom_luxury_loot_table", LM + "ancient_stronghold_luxury_loot_table", LM + "abandoned_crypt_loot_table", "deeperdarker:chests/ancient_temple_apex",
        "deeperdarker:chests/ancient_temple_secret", "deeperdarker:chests/ancient_temple_fountain", "eeeabsmobs:chests/coreforge_ruins_treasure"],
 (5, "common"): [TM + "distortion_loot", TM + "distortion_tower_loot", LM + "space_station_loot_table_basic"],
 (5, "treasure"): [TM + "distortion_tower_boss_loot", MC + "end_city_treasure", LM + "space_station_loot_table_luxury"],
 (6, "common"): ["netherman:chests/azazel_barrel", "netherman:chests/azazel_human_barrel"],
 (6, "treasure"): [CAT + "acropolis_treasure", CAT + "frosted_prison_treasure", "netherman:chests/maze_loot"],
}
# Later places that reuse a vanilla chest list get their act's extra loot by location.
SHARED = [
 (3, "treasure", ["cataclysm:desert_site"], ["desert_pyramid"]),
 (4, "common", ["legendary_monsters:ancient_stronghold", "legendary_monsters:collapsed_kingdom"], ["simple_dungeon"]),
 (4, "treasure", ["illagerinvasion:labyrinth"], ["woodland_mansion"]),
 (5, "treasure", ["cataclysm:ruined_citadel", "legendary_monsters:ancient_tower_remains"], ["simple_dungeon"]),
 (6, "treasure", ["cataclysm:cursed_pyramid", "cataclysm:frosted_prison", "cataclysm:sunken_city"],
  ["desert_pyramid", "end_city_treasure", "simple_dungeon", "shipwreck_treasure", "shipwreck_supply", "shipwreck_map"]),
]
# Act 1 and 2 chests that handed out netherite or enchanted golden apples, or borrowed the list of a later act: item or list -> what they give instead.
SOFTEN_TABLES = [(2, "treasure", DA + "foundry/foundry_treasure"), (2, "common", DA + "foundry/foundry_lava_pit"), (2, "common", DA + "foundry/foundry_normal"),
 (2, "common", DA + "foundry/foundry_passage_normal"), (2, "common", DA + "foundry/foundry_chains"), (2, "treasure", DA + "scorched_mines/scorched_mines_treasure"),
 (1, "common", DA + "jungle_tree_house/jungle_tree_house_normal"), (1, "supply", DA + "jungle_tree_house/jungle_tree_house_barrels"),
 (1, "treasure", DA + "jungle_tree_house/jungle_tree_house_treasure"), (2, "supply", DA + "plague_asylum/plague_asylum_potions"),
 (2, "treasure", "aquamirae:chests/frozen_chest"), (2, "common", "betterdungeons:skeleton_dungeon/chests/common")]
SOFTEN = {**{"minecraft:chests/" + x: "minecraft:chests/abandoned_mineshaft" for x in ("woodland_mansion", "jungle_temple", "nether_bridge")},
 "minecraft:ancient_debris": "minecraft:raw_gold", "minecraft:netherite_scrap": "minecraft:gold_ingot", "minecraft:netherite_ingot": "minecraft:diamond",
 "minecraft:netherite_upgrade_smithing_template": "minecraft:diamond", "minecraft:enchanted_golden_apple": "minecraft:golden_apple",
 **{f"minecraft:chests/bastion_{x}": "minecraft:chests/village/village_weaponsmith" for x in ("treasure", "other", "bridge", "hoglin_stable")}}
# Tables that a data pack adds or replaces (Incendium, Ancient City Overhaul). RPG Series skips those, so their class loot is added by loot modifier.
INC = "incendium:"
DATAPACK_TABLES = {
 (3, "supply"): [INC + x for x in "cvill/butcher cvill/farmer cvill/low cvill/lumberjack lab/basalt lab/junk pipeline/common pipeline/junk quartz_flats/kitchen_junk reactor/junk reactor/waste reactor/office".split()],
 (3, "common"): [INC + x for x in "cvill/blacksmith cvill/medium lab/piglin_loot pipeline/uncommon quartz_flats/kitchen_basic quartz_flats/kitchen_treasure".split()],
 (3, "treasure"): [INC + x for x in "lab/rare lab/treasure pipeline/rare pipeline/treasure quartz_flats/kitchen_extra_treasure reactor/office_treasure reactor/treasure".split()],
 (3, "boss"): ["minecraft:entities/wither"],
 (4, "supply"): [INC + "castle/barrel/" + x for x in "alchemist food food_low generic library_low lumber random".split()] + [INC + "castle/tower_barrel", INC + "sanctum/common_loot", INC + "sanctum/brewery"],
 (4, "common"): [INC + "castle/barrel/" + x for x in "barracks blacksmith generic_big greenhouse_secret ice library monument".split()]
     + [INC + "castle/treasure/quartz", INC + "sanctum/lower_loot", MC + "ancient_city", MC + "ancient_city_ice_box"],
 (4, "treasure"): [INC + "castle/king_statue", INC + "sanctum/coffin", INC + "sanctum/tax_collector", MC + "ancient_city_center", MC + "illager_mansion/ancient_city_raid_chest"],
}
# Weapons that exist in a mod but had no source: table -> [(item, chance, count)]
EXTRAS = {
 "threateningly_mobs:entities/corrupted_heroicsoul": [("threateningly_mobs:inanition_heart", 1, 1), ("minecraft:netherite_ingot", 1, 3)],
 "eeeabsmobs:entities/immortal": [("eeeabsmobs:ghost_steel_ingot", 1, 1), ("eeeabsmobs:netherworld_katana", .2, 1), ("eeeabsmobs:skyfall_hammer", .2, 1)],
 "eeeabsmobs:entities/nameless_guardian": [("eeeabsmobs:ghost_steel_ingot", .5, 1)],
 "eeeabsmobs:entities/realm_warden": [("eeeabsmobs:ghost_steel_ingot", 1, 2), ("eeeabsmobs:netherworld_katana", .25, 1), ("eeeabsmobs:skyfall_hammer", .25, 1)],
 "netherman:entities/bell_guardian": [("minecraft:netherite_scrap", 1, 2)],
 "netherman:entities/azazel": [("netherman:azazel_scythe", .35, 1), ("minecraft:netherite_ingot", 1, 2)],
 "netherman:entities/azazel_human": [("netherman:azazel_scythe", 1, 1), ("minecraft:netherite_ingot", 1, 3)],
 "block_factorys_bosses:entities/kraken": [("block_factorys_bosses:pirate_saber", .5, 1)],
 "cataclysm:entities/clawdian": [("aquamirae:tidepiercer", .35, 1)],
 "cataclysm:entities/coralssus": [("aquamirae:jawbreaker", .35, 1)],
 "cataclysm:entities/the_leviathan": [("aquamirae:tempest_trident", .5, 1)],
 "legendary_monsters:entities/annihilation_pursuer": [("legendary_monsters:enderitium_sickle", .35, 1)],
 "legendary_monsters:entities/ancient_guardian": [("legendary_monsters:sharp_battle_axe", .3, 1), ("legendary_monsters:sharp_sai", .3, 1)],
}
# item: damage per second it should have, so a mod weapon does not beat its act. aether_weapons.py handles the Aether set.
WEAPON_DPS = {"terrible_blade": 11.5, "dagger_of_greed": 12, "axe_of_lightning": 11.5, "wand_of_clouds": 11, "soul_great_sword": 14.5, "pirate_saber": 13.5,
 "netherworld_katana": 14.5, "skyfall_hammer": 14.5, "chainsword": 14.5, "duskrend": 16, "blood_tempest_katana": 16.5, "dragonlord_sword": 17,
 "gauntlet_of_guard": 16, "tidepiercer": 13.5, "jawbreaker": 11.5,
 "ebonlord_blade": 19, "bettle_great_sword": 11.5, "earthpunch": 11, "platinum_infused_hatchet": 11, "harbringer": 11}

# Armor whose full set beats its act: item -> (slot, points off armor, points off toughness).
TMO, ILL = "threateningly_mobs:", "illagerinvasion:"
ARMOR_CUT = {TMO + "ebonlord_armor_helmet": ("head", 4, 0), TMO + "ebonlord_armor_chestplate": ("chest", 5, 0), TMO + "ebonlord_armor_leggings": ("legs", 3, 0),
 TMO + "ebonlord_armor_boots": ("feet", 1, 0), TMO + "desert_armor_helmet": ("head", 1, .5), TMO + "desert_armor_chestplate": ("chest", 0, .5),
 TMO + "desert_armor_leggings": ("legs", 0, .5), TMO + "desert_armor_boots": ("feet", 1, .5)}
# Strong creatures that are not act bosses. Most of them also roam the world, so they give little.
MINIBOSSES = {(2, "common"): [TMO + x for x in "the_earthloong the_regalhart hydra lich_re solscarab_maximus".split()], (4, "treasure"): [ILL + "invoker"]}
# Bosses that acts.json puts in an earlier act but that only live in places of a later one: boss -> (act, kind).
# Many Clawdians and Bell Guardians stand in one place, so they give little.
LATER = {"cataclysm:the_prowler": (5, "treasure"), "cataclysm:kobolediator": (6, "treasure"), "cataclysm:clawdian": (6, "common"), "netherman:bell_guardian": (6, "common")}
LATER_REWARD = [("minecraft:netherite_ingot", 1)]
# Bosses that change into another boss instead of dying: the loot comes from the second form.
FIRST_FORMS = {TMO + "hypocritical_saint"}

def write(path, obj):
    path = os.path.join(out, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=1) if not isinstance(obj, str) else f.write(obj)

PACK = "config/openloader/data/loot/data/"
JAR = {}  # RPG Series only adds loot to tables that come from a mod file, so new tables ship in a small mod.
def entries(act, shares):
    lo, hi = ENCHANT[act]
    ench = {"min_power": lo, "max_power": hi, "allow_treasure": True}
    res = []
    def add(id, share, size, **more):
        res.append({"id": id, "weight": max(1, round(1000 * share / size)), **more})
    for c, share in shares.items():
        if c == "crystal":
            add("#" + TIER % "5_armors", share * .7, len(TAGS[TIER % "5_armors"]))
            add("armory_rpgs:epic_armor_upgrade", share * .3, 1)
        elif c == "legend":
            t5 = set(TAGS[TIER % "5_weapons"])
            total = sum(w for _, w in LEGENDARY.values()) + 1.5
            for a, (pool, w) in LEGENDARY.items():
                add("#" + TIER % "5_weapons", share * w / total, len(t5 & set(TAGS[ARCH % a])), filters=["#" + ARCH % a],
                    spell_bind={"pool": "#arsenal:" + pool, "count_min": 0, "count_max": 1})
            for i in sorted(t5 - {x for a in LEGENDARY for x in TAGS[ARCH % a]}):
                add(i, share * 1.5 / total, len(t5 - {x for a in LEGENDARY for x in TAGS[ARCH % a]}))
        else:
            tag = CATEGORY[c]
            assert TAGS[tag], tag
            add("#" + tag, share, len(TAGS[tag]), **({"enchant": ench} if re.match(r"w[1-9]|m|aether", c) else {}))
    return res

table_kind = {}
for key, ids in TABLES.items():
    for t in ids:
        assert t not in table_kind, t
        table_kind[t] = key
da_act = {s.split(":")[1]: int(a) for a, v in ACTS["structures"].items() for s in v if s.startswith("dungeons_arise:")}
files = {}
for f in glob.glob(data + "/*/data/*/loot_tables/**/*.json", recursive=True):
    ns, rest = f.rsplit("/data/", 1)[1].split("/loot_tables/")
    files[ns + ":" + rest[:-5]] = f
unmapped = []
for t in files:
    if t.startswith(DA):
        folder, _, leaf = t[len(DA):].partition("/")
        if folder not in da_act:
            unmapped.append(t); continue
        kind = "treasure" if re.search("treasure|elite|_top$", leaf) else "supply" if re.search("barrel|supply|map|storage|chains|coal|potions|ores|tools|bookshelf", leaf) else "common"
        table_kind[t] = (da_act[folder], kind)
if unmapped: print("Dungeons Arise lists with no act:", sorted(unmapped))
# RPG Series reports missing tables itself; vanilla ones are not in the extracted mod data.
missing = [t for t in table_kind if not t.startswith("minecraft:") and t not in files]
assert not missing, missing
boss_table = {b: b.replace(":", ":entities/") for v in ACTS["bosses"].values() for b in v if b not in FIRST_FORMS}
boss_table["minecraft:ender_dragon"] = "rpgpack:bosses/ender_dragon"
for a, v in ACTS["bosses"].items():
    for b in v:
        if b in FIRST_FORMS: continue
        table_kind[boss_table[b]] = LATER.get(b) or (int(a), "gate" if GATE[int(a)] == b else "boss")
for key, ids in MINIBOSSES.items():
    for b in ids:
        t = b.replace(":", ":entities/")
        assert t in files and t not in table_kind, t
        table_kind[t] = key
datapack = {t: key for key, ids in DATAPACK_TABLES.items() for t in ids}
gone = [t for t in datapack if t not in files]
assert not gone, gone
for t, key in datapack.items():
    assert table_kind.get(t, key) == key, t
    table_kind[t] = key
for a, kind in [x[:2] for x in SHARED] + [x[:2] for x in SOFTEN_TABLES] + list(DATAPACK_TABLES):
    table_kind[f"rpgpack:chests/act_{a}_{kind}"] = (a, kind)

old = json.load(open(os.path.join(os.path.dirname(cache), "loot_equipment_v2.json")))
old_scroll = json.load(open(os.path.join(os.path.dirname(cache), "loot_scrolls_v2.json")))
keep = lambda d, extra: {k: v for k, v in d.items() if re.search(extra, k)}
VILLAGE = r"village|shop|barracks|archery|pub$|evoker|illusioner|foliaath|grottol"
equip = dict(keep(old["injectors"], VILLAGE))
# These two creatures roam from Act 1 on and dropped Act 2 gear.
for t in ("mowziesmobs:entities/foliaath", "mowziesmobs:entities/grottol"):
    equip[t] = json.loads(json.dumps(equip[t]).replace("loot_tier/tier_2", "loot_tier/tier_1"))
above = [t for t, x in equip.items() if t not in table_kind and re.search(r"loot_tier/tier_[2-9]", json.dumps(x))]
assert not above, above
scrolls = dict(keep(old_scroll["injectors"], VILLAGE))
for t, (a, kind) in sorted(table_kind.items(), key=lambda x: (x[1], x[0])):
    if t in datapack: continue
    rolls, shares = PLAN[a][kind]
    equip[t] = {"rolls": float(rolls), "bonus_rolls": 0.0, "entries": entries(a, shares)}
    if SCROLL_ROLLS[kind]:
        lo, hi = SCROLL_TIER[a]
        scrolls[t] = {"rolls": SCROLL_ROLLS[kind], "bonus_rolls": 0.0, "entries": [{"id": "spell_engine:spell_scroll", "weight": 1,
            "spell_bind": {"pool": "spell_engine:treasure", "tier_min": lo, "tier_max": hi, "count_min": 1, "count_max": 1}}]}
write("config/rpg_series/loot_equipment_v2.json", {**old, "injectors": equip, "regex_injectors": {}})
write("config/rpg_series/loot_scrolls_v2.json", {**old_scroll, "injectors": scrolls, "regex_injectors": {}})
write("config/rpg_series/tag_cache.json", CACHE)

toml = open(os.path.join(os.path.dirname(cache), "../simplyswords/loot.toml")).read()
def setting(name, value):
    global toml
    toml, n = re.subn(rf"(?m)^(\s*{name}\s*=\s*).*$", rf"\g<1>{value}", toml)
    assert n == 1, name
for n, v in dict(uniqueLootTableWeight=0.0, uniqueSoftPityStart=12, uniqueSoftPityIncrement=1.0, uniqueHardPity=30).items(): setting(n, v)
rows = "".join(f'\t"{t}" = {float(UNIQUES[a][k])}\n' for t, (a, k) in sorted(table_kind.items()) if a in UNIQUES and k in UNIQUES[a] and t != "rpgpack:bosses/ender_dragon")
toml, n = re.subn(r"(?m)^(\s*)\[uniqueLootTableOptions\]\n", lambda m: m[0] + rows, toml); assert n == 1
toml = re.sub(r'(?m)^\s*"minecraft:entities/ender_dragon" = 5.0\n', "", toml)
toml = toml.replace(rows, rows) if "minecraft:entities/ender_dragon" in toml else toml.replace(rows, rows + '\t"minecraft:entities/ender_dragon" = 12.0\n')
write("config/simplyswords/loot.toml", toml)

write("config/openloader/data/loot/pack.mcmeta", {"pack": {"pack_format": 15, "description": "Loot by act"}})
def pool(item, chance, count):
    assert item in ITEMS, item
    p = {"rolls": 1, "entries": [{"type": "minecraft:item", "name": item}], "conditions": [{"condition": "minecraft:killed_by_player"}]}
    if chance < 1: p["conditions"].append({"condition": "minecraft:random_chance", "chance": chance})
    if count > 1: p["entries"][0]["functions"] = [{"function": "minecraft:set_count", "count": count}]
    return p
modifiers = []
def inject(name, table, target, conditions=()):
    modifiers.append("rpgpack:" + name)
    write(f"{PACK}rpgpack/loot_modifiers/{name}.json", {"type": "sophisticatedbackpacks:inject_loot",
        "conditions": [*conditions, {"condition": "forge:loot_table_id", "loot_table_id": target}], "loot_table": table, "loot_table_to_inject_into": target})
for t, xs in EXTRAS.items():
    ns, p = t.split(":")
    table = {"type": "minecraft:entity", "pools": [pool(*x) for x in xs]}
    if t in files:
        name = "extra_" + p.split("/")[-1]
        write(f"{PACK}rpgpack/loot_tables/{name}.json", table)
        inject(name, "rpgpack:" + name, t)
    else:
        JAR[f"data/{ns}/loot_tables/{p}.json"] = table
no_table = [t for t in boss_table.values() if not t.startswith(("minecraft:", "rpgpack:")) and t not in files and t not in EXTRAS]
assert not no_table, no_table
for a, kind, structures, tables in SHARED:
    JAR[f"data/rpgpack/loot_tables/chests/act_{a}_{kind}.json"] = {"type": "minecraft:chest", "pools": []}
    for t in tables:
        inject(f"act_{a}_{kind}_{t}", f"rpgpack:chests/act_{a}_{kind}", MC + t,
               [{"condition": "minecraft:any_of", "terms": [{"condition": "minecraft:location_check", "predicate": {"structure": x}} for x in structures]}])
def soften(x):
    if isinstance(x, dict): return {k: soften(v) for k, v in x.items()}
    if isinstance(x, list): return [soften(v) for v in x]
    return SOFTEN.get(x, x) if isinstance(x, str) else x
for a, kind, t in SOFTEN_TABLES:
    ns, p = t.split(":")
    write(f"{PACK}{ns}/loot_tables/{p}.json", soften(json.load(open(files[t]))))
    JAR[f"data/rpgpack/loot_tables/chests/act_{a}_{kind}.json"] = {"type": "minecraft:chest", "pools": []}
    inject("soft_" + p.split("/")[-1] + ("_skeleton" if "skeleton" in p else ""), f"rpgpack:chests/act_{a}_{kind}", t)
# A chest list may contain other lists, and those bring their own act's gear.
def borrowed(x):
    if isinstance(x, list): return {n for v in x for n in borrowed(v)}
    if not isinstance(x, dict): return set()
    own = {x["name"] if ":" in x["name"] else "minecraft:" + x["name"]} if str(x.get("type")).endswith("loot_table") and "name" in x else set()
    return own.union(*(borrowed(v) for v in x.values()))
def reachable(t, seen):
    if t in seen: return seen
    seen.add(t)
    if t in files:
        x = json.load(open(files[t]))
        for n in borrowed(soften(x) if t in {y[2] for y in SOFTEN_TABLES} else x): reachable(n, seen)
    return seen
late = [(t, n) for t, (a, _) in table_kind.items() for n in reachable(t, set()) if n in table_kind and table_kind[n][0] > a]
assert not late, late
for (a, kind), ids in DATAPACK_TABLES.items():
    JAR[f"data/rpgpack/loot_tables/chests/act_{a}_{kind}.json"] = {"type": "minecraft:chest", "pools": []}
    for t in ids:
        inject("pack_" + re.sub("[:/]", "_", t), f"rpgpack:chests/act_{a}_{kind}", t, [{"condition": "minecraft:killed_by_player"}] if ":entities/" in t else ())
# Listed last so Dungeon Difficulty also scales the items added above.
write(PACK + "forge/loot_modifiers/global_loot_modifiers.json", {"replace": False, "entries": [*modifiers, "dungeon_difficulty:local_scaling"]})

# The dragon dies in the air over the void, so its loot goes straight to everyone who is in the End fight.
JAR["data/rpgpack/loot_tables/bosses/ender_dragon.json"] = {"type": "minecraft:chest", "pools": []}
write(PACK + "rpgpack/advancements/ender_dragon_loot.json", {"criteria": {"killed": {"trigger": "minecraft:player_killed_entity",
    "conditions": {"entity": {"type": "minecraft:ender_dragon"}}}}, "rewards": {"function": "rpgpack:ender_dragon_loot"}})
write(PACK + "rpgpack/functions/ender_dragon_loot.mcfunction", "advancement revoke @s only rpgpack:ender_dragon_loot\nexecute at @s as @a[distance=..256] run loot give @s loot rpgpack:bosses/ender_dragon\n")

# Two unwanted legendaries plus a netherite class weapon make a legendary of that weapon's type; a stonecutter swaps variants.
TYPES = ("heavy_crossbow", "longbow", "claymore", "spear", "dagger", "sickle", "double_axe", "glaive", "hammer", "mace", "shield", "rapier", "lute", "lyre",
         "harp_crossbow", "berserker_axe", "knuckle", "staff_heal", "staff_damage")
legends = collections.defaultdict(list)
for i in TAGS[TIER % "5_weapons"]:
    for ty in TYPES:
        if "unique_" + ty in i: legends[ty].append(i)
legends["staff_damage"].append("elemental_wizards_rpg:unique_staff_1")
def base_weapon(ty):
    t3 = [i for i in TAGS[TIER % "3_weapons"]]
    if ty == "staff_heal": return [i for i in t3 if "holy_staff" in i]
    if ty == "staff_damage": return [i for i in t3 if "staff" in i and "holy" not in i]
    return [i for i in t3 if ty in i and not (ty == "mace" and "hammer" in i)]
report = {}
for ty, ls in legends.items():
    write(f"{PACK}rpgpack/tags/items/legendary/{ty}.json", {"replace": False, "values": ls})
    base = base_weapon(ty); report[ty] = base
    if base:
        write(f"{PACK}rpgpack/recipes/reforge/{ty}.json", {"type": "minecraft:crafting_shapeless", "category": "equipment",
            "ingredients": [{"tag": TIER % "5_weapons"}, {"tag": TIER % "5_weapons"}, [{"item": b} for b in base]], "result": {"item": ls[0]}})
    for i in ls:
        write(f"{PACK}rpgpack/recipes/swap/{i.replace(':', '_')}.json", {"type": "minecraft:stonecutting", "ingredient": {"tag": f"rpgpack:legendary/{ty}"}, "result": i, "count": 1})
crystals = [i for i in TAGS[TIER % "5_armors"] if i.endswith("crystal")]
write(PACK + "rpgpack/tags/items/upgrade_crystals.json", {"replace": False, "values": crystals})
for i in crystals:
    write(f"{PACK}rpgpack/recipes/swap/{i.replace(':', '_')}.json", {"type": "minecraft:stonecutting", "ingredient": {"tag": "rpgpack:upgrade_crystals"}, "result": i, "count": 1})
print("reforge bases", {k: v for k, v in report.items()})

attrs = {}
for name, dps in WEAPON_DPS.items():
    ids = [i for i in ITEMS if i == name or i.split(":")[1] == name]
    assert len(ids) == 1, (name, ids)
    a = ITEMS[ids[0]]
    get = lambda n: sum(v for k, v in a.items() if k.startswith("MAINHAND|minecraft:generic." + n + "|ADD"))
    dmg, spd = get("attack_damage"), get("attack_speed")
    if not dmg or any("spell_power" in k and "MAINHAND" in k for k in a): continue
    now = (1 + dmg) * (4 + spd)
    if now <= dps: continue
    attrs[ids[0]] = {"equipment_slots": {"mainhand": [{"attribute": "minecraft:generic.attack_damage", "operation": "addition", "action": "add", "amount": round((dps - now) / (4 + spd), 1)}]}}
for i, (slot, armor, tough) in ARMOR_CUT.items():
    assert i in ITEMS, i
    attrs[i] = {"equipment_slots": {slot: [{"attribute": "minecraft:generic." + n, "operation": "addition", "action": "add", "amount": -v}
        for n, v in (("armor", armor), ("armor_toughness", tough)) if v]}}
write(PACK + "rpgpack/item_attributes/weapons.json", attrs)
print("weapon changes", {k: v["equipment_slots"]["mainhand"][0]["amount"] for k, v in attrs.items() if "mainhand" in v["equipment_slots"]})
print(collections.Counter(table_kind.values()))
JAR["pack.mcmeta"] = {"pack": {"pack_format": 15, "description": "RPG pack loot tables"}}
JAR["META-INF/mods.toml"] = """modLoader="lowcodefml"
loaderVersion="[47,)"
license="All rights reserved"
[[mods]]
modId="rpgpack_loot"
version="1.0.0"
displayName="RPG pack loot"
description="Loot tables for bosses that had none, for the Ender Dragon and for later-act places."
"""
os.makedirs(os.path.join(out, "mods"), exist_ok=True)
with zipfile.ZipFile(os.path.join(out, "mods/rpgpack-loot-1.0.0.jar"), "w", zipfile.ZIP_DEFLATED) as z:
    for name, body in sorted(JAR.items()):
        z.writestr(zipfile.ZipInfo(name), body if isinstance(body, str) else json.dumps(body, indent=1))
# Small quest rewards, in step with the acts: never a finished weapon or armor piece above the act.
RUNES = ["runes:arcane_stone", "runes:fire_stone", "runes:frost_stone", "runes:healing_stone", "runes:lightning_stone", "runes:soul_stone"]
GEMS = ["jewelry:" + g for g in ("ruby", "topaz", "citrine", "jade", "sapphire", "tanzanite")]
QUEST = {  # act: (runes, gems, other dungeon rewards, each boss, finishing the act)
 1: (16, 1, [("minecraft:iron_ingot", 8), ("minecraft:gold_ingot", 6), ("minecraft:lapis_lazuli", 16), ("jewelry:gold_ring", 1)],
     [("minecraft:diamond", 2)], [("minecraft:diamond", 6), ("jewelry:diamond_ring", 1), ("runes:small_rune_pouch", 1)]),
 2: (24, 2, [("minecraft:diamond", 1), ("minecraft:lapis_lazuli", 24), ("minecraft:gold_ingot", 10)],
     [("minecraft:diamond", 3)], [("minecraft:diamond", 8), ("jewelry:ruby_necklace", 1), ("runes:medium_rune_pouch", 1)]),
 3: (32, 2, [("minecraft:diamond", 3), ("minecraft:quartz", 24), ("minecraft:netherite_scrap", 1)],
     [("minecraft:netherite_scrap", 2)], [("minecraft:netherite_ingot", 2), ("minecraft:netherite_upgrade_smithing_template", 1), ("runes:large_rune_pouch", 1)]),
 4: (48, 3, [("minecraft:diamond", 4), ("minecraft:netherite_scrap", 1), ("minecraft:experience_bottle", 16)],
     [("minecraft:netherite_scrap", 4)], [("minecraft:netherite_ingot", 4), ("jewelry:netherite_ruby_necklace", 1)]),
 5: (64, 4, [("minecraft:netherite_scrap", 2), ("minecraft:experience_bottle", 32)],
     [("minecraft:netherite_ingot", 1)], [("armory_rpgs:epic_armor_upgrade", 1), ("armory_rpgs:champion_upgrade_crystal", 1)]),
 6: (64, 6, [("minecraft:netherite_ingot", 1), ("minecraft:experience_bottle", 48)],
     [("armory_rpgs:champion_upgrade_crystal", 1)], [("armory_rpgs:epic_armor_upgrade", 2), ("minecraft:netherite_block", 1)]),
}
def stacks(xs):
    for i, _ in xs: assert i in ITEMS, i
    return [{"item": i, "count": n} for i, n in xs]
write("quest-rewards.json", {str(a): {"bosses": {**{b: stacks(boss) for b in ACTS["bosses"][str(a)] if b != GATE[a] and b not in LATER},
        **{b: stacks(LATER_REWARD) for b, (act, _) in LATER.items() if act == a}},
    "dungeon": stacks([(x, runes) for x in RUNES] + [(x, gems) for x in GEMS] + other), "gate": stacks(gate)}
    for a, (runes, gems, other, boss, gate) in QUEST.items()})
write("table-acts.json", {t: {"act": a, "kind": k} for t, (a, k) in sorted(table_kind.items(), key=lambda x: (x[1], x[0]))})
