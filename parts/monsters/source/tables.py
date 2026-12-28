"""The hand-tuned numbers. Weights assume an ordinary biome whose own monsters add up to about 400."""
TM, VV, IL = "threateningly_mobs:", "variantsandventures:", "illagerinvasion:"

# group: {tier: {monster: (weight, min group, max group)}}
SPAWNS = {
    "plains": {
        "everyday": {TM+"mega_aphid": (160, 1, 3), TM+"forest_drake": (150, 1, 3), TM+"flamelarva": (90, 1, 3)},
        "tough": {TM+"elite_zombie_warrior": (54, 1, 1), TM+"tall_mouse": (51, 1, 1), TM+"ore_drill": (12, 1, 1)},
        "deadly": {TM+"the_earthloong": (4, 1, 1), TM+"lich_re": (3, 1, 1), TM+"moon_priest": (3, 1, 1)},
    },
    "forest": {
        "everyday": {TM+"forest_drake": (180, 1, 3), TM+"mega_aphid": (160, 1, 3), TM+"flamelarva": (100, 1, 3)},
        "tough": {TM+"elite_zombie_warrior": (66, 1, 1), TM+"tall_mouse": (30, 1, 1), TM+"ore_drill": (12, 1, 1)},
        "deadly": {TM+"the_earthloong": (4, 1, 1), TM+"re_rock_snail": (4, 1, 1), TM+"moon_priest": (3, 1, 1)},
    },
    "wet": {
        "everyday": {TM+"mega_aphid": (120, 1, 3), TM+"cannon_crab": (80, 1, 3), TM+"beast_horsehoe_crab": (80, 1, 3)},
        "tough": {TM+"elite_zombie_warrior": (45, 1, 1), TM+"tall_mouse": (30, 1, 1), TM+"flower_of_dragon": (15, 1, 1)},
        "deadly": {TM+"re_rock_snail": (4, 1, 1), TM+"lich_re": (3, 1, 1), TM+"hydra": (3, 1, 1)},
    },
    "dry": {
        "everyday": {TM+"sandworm": (210, 1, 3), TM+"flamelarva": (140, 1, 3), TM+"nibbler": (110, 1, 3)},
        "tough": {TM+"dracoscorpius": (60, 1, 1), TM+"fire_lizard": (36, 1, 2), TM+"elite_zombie_warrior": (24, 1, 1), TM+"plague_bird": (9, 1, 1), TM+"flower_of_dragon": (9, 1, 1)},
        "deadly": {TM+"solscarab_maximus": (3, 1, 1), TM+"steelboar": (3, 1, 1), TM+"armor_desert": (3, 1, 1), TM+"basalt_wyvern": (2, 1, 1)},
    },
    "snow": {
        "everyday": {TM+"snow_servent": (300, 1, 3)},
        "tough": {TM+"frostbite": (66, 1, 1), TM+"elite_zombie_warrior": (45, 1, 1), TM+"ore_drill": (12, 1, 1)},
        "deadly": {TM+"lich_re": (6, 1, 1), TM+"moon_priest": (4, 1, 1)},
    },
    "water": {
        "everyday": {TM+"cannon_crab": (140, 1, 3), TM+"beast_horsehoe_crab": (140, 1, 3), VV+"murk": (50, 1, 2)},
        "tough": {TM+"elite_zombie_warrior": (36, 1, 1)},
        "deadly": {TM+"hydra": (6, 1, 1)},
    },
    "cave": {
        "everyday": {TM+"flamelarva": (170, 1, 3), TM+"nibbler": (140, 1, 3), TM+"mega_aphid": (130, 1, 3)},
        "tough": {TM+"elite_zombie_warrior": (76, 1, 1), TM+"ore_drill": (56, 1, 1)},
        "deadly": {TM+"lich_re": (4, 1, 1), TM+"moon_priest": (4, 1, 1)},
    },
    "nether": {
        "everyday": {TM+"flamelarva": (130, 1, 3), TM+"nibbler": (90, 1, 3)},
        "tough": {TM+"fire_lizard": (108, 1, 2), TM+"flower_of_dragon": (24, 1, 1)},
        "deadly": {TM+"scorch_golem": (6, 1, 1), TM+"basalt_wyvern": (4, 1, 1)},
    },
    "dark_forest": {"deadly": {TM+"executioner": (4, 1, 1)}},
}
DARK_FOREST = ["minecraft:dark_forest"]

# Who may take over a spawner that belongs to <key>: {monster: (weight, first act)}. Nothing here has 100 health or more.
MIX = {
    "minecraft:skeleton": {VV+"verdant": (4, 1), IL+"surrendered": (3, 1), "minecraft:stray": (2, 1), TM+"elite_zombie_warrior": (2, 2), IL+"necromancer": (1, 2)},
    "minecraft:zombie": {VV+"thicket": (4, 1), "minecraft:husk": (2, 1), IL+"surrendered": (2, 1), TM+"elite_zombie_warrior": (2, 2)},
    "minecraft:spider": {TM+"mega_aphid": (5, 1), "minecraft:cave_spider": (2, 1)},
    "minecraft:cave_spider": {TM+"mega_aphid": (5, 1), "minecraft:spider": (2, 1)},
    "minecraft:husk": {TM+"sandworm": (5, 1), TM+"flamelarva": (3, 1), TM+"dracoscorpius": (2, 2), TM+"elite_zombie_warrior": (1, 2)},
    "minecraft:stray": {VV+"gelid": (4, 1), TM+"snow_servent": (5, 1), TM+"frostbite": (1, 2)},
    "minecraft:drowned": {VV+"murk": (4, 1), TM+"cannon_crab": (3, 1), TM+"beast_horsehoe_crab": (3, 1)},
    "minecraft:wither_skeleton": {TM+"elite_zombie_warrior": (4, 1), IL+"necromancer": (2, 1), IL+"basher": (2, 1), TM+"nibbler": (2, 1)},
    "minecraft:piglin": {TM+"flamelarva": (4, 3), TM+"fire_lizard": (3, 3), TM+"forest_drake": (4, 1), TM+"mega_aphid": (3, 1)},
    "minecraft:piglin_brute": {TM+"fire_lizard": (4, 3), TM+"flamelarva": (3, 3), TM+"forest_drake": (4, 1), TM+"mega_aphid": (3, 1), VV+"thicket": (2, 1)},
    "minecraft:blaze": {TM+"flamelarva": (4, 1), TM+"fire_lizard": (3, 2)},
    "minecraft:magma_cube": {TM+"flamelarva": (4, 1), TM+"fire_lizard": (3, 2)},
    "minecraft:witch": {IL+"alchemist": (4, 1), IL+"archivist": (3, 1), IL+"sorcerer": (2, 2)},
    "minecraft:pillager": {IL+"marauder": (4, 1), IL+"provoker": (3, 1)},
    "minecraft:vindicator": {IL+"basher": (4, 1), IL+"marauder": (3, 1)},
}
OVERWORLD_ONLY = {TM+"forest_drake", TM+"mega_aphid", VV+"thicket"}  # never in Nether buildings
CHANCE = 0.45

# Places whose quest counts zombies or skeletons keep more of them.
CRYPT_CHANCE = 0.3
YUNG = {  # processor list: (monster the list puts in its spawner, act, chance)
    "small_dungeon/small_dungeon_zombie": ("minecraft:zombie", 1, CRYPT_CHANCE),
    "small_dungeon/small_dungeon_skeleton": ("minecraft:skeleton", 1, CHANCE),
    "small_dungeon/small_dungeon_spider": ("minecraft:spider", 1, CHANCE),
    "zombie_dungeon/zombie_dungeon": ("minecraft:zombie", 2, CRYPT_CHANCE),
    "zombie_dungeon/zombie_dungeon_cubby": ("minecraft:zombie", 2, CRYPT_CHANCE),
    "skeleton_dungeon/skeleton_dungeon": ("minecraft:skeleton", 2, CRYPT_CHANCE),
    "small_nether_dungeon/small_nether_dungeon_blaze": ("minecraft:blaze", 3, CHANCE),
    "small_nether_dungeon/small_nether_dungeon_skeleton": ("minecraft:wither_skeleton", 3, CHANCE),
    "small_nether_dungeon/small_nether_dungeon_wither_skeleton": ("minecraft:wither_skeleton", 3, CHANCE),
    "small_nether_dungeon/small_nether_dungeon_zombified_piglin": ("minecraft:piglin", 3, CHANCE),
}
# Other places: template prefix: act (Dungeons Arise takes its acts from acts.json).
PLACES = {
    "terralith:spire/": 2, "terralith:underground/dungeon1": 2,
    "betterstrongholds:rooms/": 4, "grand_bastions:": 3,
    "incendium:pipeline/": 3, "incendium:castle/": 3,
}
NETHER = ("grand_bastions:", "incendium:")

# Threateningly Mobs structure sets moved further apart (chunks: spacing, separation). The castylosaurus nest came every 8 chunks.
SPREAD = {"castylosaurus_nest": (36, 24), "forestdrake_nest": (36, 24), "dracoscorpius_nest": (40, 28), "worm_nest": (40, 28),
          "flamepalace": (44, 30), "icepalace": (44, 30), "forestpalace": (44, 30)}

# No spiders except Minecraft's own (Pedro's wish). These never spawn, and their places in the palaces go to other monsters.
BANNED = [TM+"cave_hunter", TM+"ice_brood_mother", TM+"shadow_spider", TM+"ice_weaver"]
ROOM_SWAPS = {
    "icepalace_bossroom1": (TM+"ice_brood_mother", TM+"ferox_iceworm"),
    **{f"icepalace_{r}": (TM+"ice_weaver", TM+"snow_servent") for r in ("middle_room1", "middle_room3", "sideroom4")},
    **{f"forestpalace_{r}": (TM+"shadow_spider", TM+"mega_aphid") for r in ("middle_room1", "sideroom1", "sideroom4", "sideroom5")},
}
