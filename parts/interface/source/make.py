"""Names and danger levels for the places in acts.json.
usage: make.py <acts.json> <config folder>
Writes the text pack (config/openloader), the health bar settings (neat-client.toml) and updates config/dungeon_difficulty/difficulty_v2.json if it is there."""
import json, pathlib, sys

LEVELS = {1: ("a", "Easy"), 2: ("e", "Moderate"), 3: ("6", "Hard"), 4: ("c", "Very hard"), 5: ("4", "Deadly"), 6: ("5", "Nightmare")}
SKULL = {1: "\U0001CEE1", 2: "\U0001CEE1", 3: "\U0001CEE2", 4: "\U0001CEE2", 5: "\U0001CEE3", 6: "\U0001CEE3"}  # pictures from Dungeon Difficulty

# places in acts.json where a boss lives
BOSS = """mowziesmobs:umvuthana_grove mowziesmobs:frostmaw_spawn cataclysm:amethyst_nest legendary_monsters:mossy_temple
mowziesmobs:wrought_chamber mowziesmobs:monastery legendary_monsters:ruined_pyramid legendary_monsters:frostbitten_temple legendary_monsters:cloudy_temple
block_factorys_bosses:yeti_hideout block_factorys_bosses:sandworm_nest block_factorys_bosses:dragon_tower monsterexpansion:ignathos_structure
legendary_monsters:lava_eater_spawn legendary_monsters:skeletosaurus_nest legendary_monsters:warped_fungussus_nest legendary_monsters:soul_fortress_remains
block_factorys_bosses:underworld_arena netherman:mansion_nether netherman:gast_chamber aether:bronze_dungeon aether:silver_dungeon aether:gold_dungeon
cataclysm:desert_site legendary_monsters:collapsed_kingdom legendary_monsters:ancient_stronghold block_factorys_bosses:kraken_ship
monsterexpansion:skrythe_structure monsterexpansion:rakoth_structure eeeabsmobs:coreforge_ruins minecraft:ancient_city deeperdarker:ancient_temple
legendary_monsters:shulker_tower legendary_monsters:ancient_tower_remains legendary_monsters:space_station monsterexpansion:rhyza_structure
monsterexpansion:leivekilth_structure cataclysm:ruined_citadel cataclysm:ancient_factory cataclysm:soul_black_smith
cataclysm:cursed_pyramid cataclysm:frosted_prison cataclysm:sunken_city cataclysm:acropolis cataclysm:burning_arena netherman:maze
threateningly_mobs:flamepalace threateningly_mobs:icepalace threateningly_mobs:forestpalace threateningly_mobs:saintpalace
threateningly_mobs:titan_summon_altar threateningly_mobs:underwater_altar""".split()

# names that match the quest book, or that read badly when made from the id
NAMES = {
 "saintsdragons:ivy_house": "Ivy's House", "mowziesmobs:frostmaw_spawn": "Frostmaw's Lair", "netherman:believer_house": "The Preacher's House",
 "dungeons_arise:greenwood_pub": "The Greenwood Pub", "terralith:underground/oak_cabin": "Underground Cabin", "terralith:underground/mining_outpost": "Mining Outpost",
 "terralith:witch_hut": "Witch's Hut", "terralith:underground/witch_hut": "Underground Witch's Hut", "mowziesmobs:monastery": "The Sculptor's Monastery",
 "block_factorys_bosses:yeti_hideout": "The Yeti's Hideout", "monsterexpansion:ignathos_structure": "Hunting Ground of Ignathos",
 "aquamirae:pirate_ship": "Frozen Pirate Ship", "aquamirae:pirate_outpost": "Frozen Pirate Outpost", "aquamirae:shipwreck": "Wreck in the Ice Maze",
 "dungeons_arise:mining_system": "The Great Mining System", "dungeons_arise:monastery": "Mountain Monastery", "dungeons_arise:typhon": "The Typhon",
 "dungeons_arise:ceryneian_hind": "The Ceryneian Hind", "terralith:spire": "The Frozen Spire", "saintsdragons:hakuguma_roost": "Hakuguma Nest",
 "saintsdragons:varasuchus_roost": "Varasuchus Nest", "saintsdragons:ignivorus_roost": "Ignivorus Nest", "netherman:head_altar": "Altar of Azazel", "netherman:pipes": "The Strange Pipes",
 "betterdungeons:skeleton_dungeon": "Skeleton Crypt", "betterdungeons:zombie_dungeon": "Zombie Crypt", "minecraft:jungle_pyramid": "Jungle Temple",
 "minecraft:mansion": "Woodland Mansion", "minecraft:monument": "Ocean Monument", "minecraft:fortress": "Nether Fortress", "betterfortresses:fortress": "Nether Fortress",
 "minecraft:bastion_remnant": "Bastion", "legendary_monsters:lava_eater_spawn": "Lava Eater's Lair", "netherman:mansion_nether": "Mansion in the Nether",
 "netherman:gast_chamber": "Ghast Chamber", "netherman:eye_columns": "Columns of Eyes", "netherman:monument": "Monument of Azazel", "netherman:trap": "Nether Trap",
 "netherman:maze": "Azazel's Maze", "cataclysm:desert_site": "Buried Desert Ruins", "cataclysm:desert_occupied_village": "Occupied Desert Village",
 "monsterexpansion:skrythe_structure": "Hunting Ground of Skrythe", "monsterexpansion:rakoth_structure": "Hunting Ground of Rakoth",
 "monsterexpansion:rhyza_structure": "Hunting Ground of Rhyza", "monsterexpansion:leivekilth_structure": "Hunting Ground of Leivekilth",
 "cataclysm:soul_black_smith": "Soul Blacksmith", "dungeons_arise:keep_kayra": "Keep Kayra", "block_factorys_bosses:kraken_ship": "The Kraken's Ship",
 "threateningly_mobs:forestdrake_nest": "Forest Drake Nest", "threateningly_mobs:zombiewarrior_outpost": "Zombie Warrior Outpost",
 "threateningly_mobs:flamepalace": "Flame Palace", "threateningly_mobs:icepalace": "Ice Palace", "threateningly_mobs:forestpalace": "Forest Palace", "threateningly_mobs:saintpalace": "Saint Palace",
}
VANILLA = {1: ["minecraft:pillager_outpost", "minecraft:mineshaft", "minecraft:mineshaft_mesa"], 2: ["minecraft:desert_pyramid", "minecraft:jungle_pyramid", "minecraft:mansion", "minecraft:monument"], 4: ["minecraft:stronghold"]}

# no bar above the head: bosses that already show a bar at the top of the screen
TOP_BAR = """minecraft:ender_dragon minecraft:wither block_factorys_bosses:infernal_dragon block_factorys_bosses:underworld_knight block_factorys_bosses:kraken
block_factorys_bosses:cinematic_kraken block_factorys_bosses:sandworm block_factorys_bosses:yeti illagerinvasion:invoker aether:slider aether:sun_spirit aether:valkyrie_queen
netherman:azazel netherman:azazel_human legendary_monsters:cloud_golem legendary_monsters:posessed_paladin legendary_monsters:the_obliterator deeperdarker:stalker
aquamirae:captain_cornelia mowziesmobs:umvuthi mowziesmobs:frostmaw mowziesmobs:sculptor mowziesmobs:ferrous_wroughtnaut cataclysm:ender_guardian cataclysm:ignis
cataclysm:the_harbinger cataclysm:the_leviathan cataclysm:ancient_remnant cataclysm:maledictus cataclysm:netherite_monstrosity cataclysm:scylla ydtwo:twisted_warden""".split()
# and harmless animals and objects; Jade shows an animal's health when you look at it
QUIET = """minecraft:armor_stand allay axolotl bat bee camel cat chicken cod cow donkey fox frog glow_squid goat horse llama mooshroom mule ocelot panda parrot pig pufferfish rabbit
salmon sheep sniffer squid strider tadpole trader_llama tropical_fish turtle wandering_trader dolphin shulker
aether:phyg aether:flying_cow aether:sheepuff aether:moa aether:aerbunny aether:aerwhale
naturalist:anglerfish naturalist:ant naturalist:bass naturalist:bird naturalist:blobfish naturalist:butterfly naturalist:capybara naturalist:caterpillar naturalist:catfish naturalist:clam
naturalist:crab naturalist:deer naturalist:dragonfly naturalist:duck naturalist:elephant naturalist:firefly naturalist:giant_isopod naturalist:giraffe naturalist:hedgehog naturalist:jellyfish
naturalist:lizard naturalist:lizard_tail naturalist:mammoth naturalist:mole naturalist:ostrich naturalist:rat naturalist:ray naturalist:snail naturalist:starfish naturalist:tortoise
naturalist:turkey naturalist:vulture naturalist:whale naturalist:zebra threateningly_mobs:shadowmoon_butterfly aquamirae:golden_moth mowziesmobs:lantern paladins:lightwell
simplyswords:battlestandard simplyswords:battlestandarddark simplyswords:creeper_head netherman:laser monsterexpansion:skrythe_part monsterexpansion:rhyza_part
monsterexpansion:leivekilth_part monsterexpansion:rakoth_part monsterexpansion:ignathos_part""".split()

# villagers, guards, traders, helpers and tame-only creatures
FRIENDS = """minecraft:villager minecraft:iron_golem minecraft:snow_golem minecraft:wolf minecraft:skeleton_horse minecraft:zombie_horse guardvillagers:guard saintsdragons:ivy_oleander saintsdragons:moop
elementary_races:human_villager elementary_races:human_merchant elementary_races:human_guard elementary_races:human_golem elementary_races:human_king elementary_races:human_queen
elementary_races:dwarf_villager elementary_races:dwarf_merchant elementary_races:dwarf_guard elementary_races:dwarf_champion elementary_races:dwarf_king elementary_races:dwarf_queen
elementary_races:giant_villager elementary_races:giant_merchant elementary_races:giant_guard elementary_races:giant_champion elementary_races:giant_chief elementary_races:giant_chieftess
kobolds:kobold kobolds:kobold_warrior kobolds:kobold_enchanter kobolds:kobold_rascal kobolds:kobold_engineer kobolds:kobold_captain kobolds:kobold_child
dwarfs_tyranny:dwarf_villager dwarfs_tyranny:dwarf_guard dwarfs_tyranny:dwarf_blacksmith dwarfs_tyranny:dwarf_innkeeper dwarfs_tyranny:dwarf_king dwarfs_tyranny:dwarf_jeweler dwarfs_tyranny:training_mannequin
goblins_tyranny:merchant goblins_tyranny:wanderer_goblin goblins_tyranny:glitteron
netherman:trader netherman:doctor netherman:blacksmith netherman:villager_prisoner netherman:piglin_prisoner netherman:azazel_guide_book
wizards:frost_elemental wizards:arcane_emitter wizards:fire_hydra elemental_wizards_rpg:earth_golem archers:spirit_wolf archers_expansion:alter_ego archers_expansion:spell_polar_bear
simplyswords:simplybeeentity simplyswords:watcher_bat simplyswords:wolf_minion simplyswords:goat_stampede simplyswords:falling_sniffer simplyswords:simplyaxolotlentity simplyswords:soulstalker_stride
simplyswords:riftmane_charger simplyswords:skeleton_minion endermanoverhaul:pet_enderman endermanoverhaul:hammerhead_pet_enderman endermanoverhaul:axolotl_pet_enderman
cataclysm:netherite_ministrosity cataclysm:the_baby_leviathan cataclysm:modern_remnant threateningly_mobs:forest_drake_tamed threateningly_mobs:skeleton_minion""".split()

# plate_size, heights and only_health_bar_for_target belong to our edited Neat (neat-edit/)
NEAT = dict(only_health_bar_for_target=True, health_bar_height=8, background_height=9, plate_size=30, disable_name_tag=True, max_distance=32, max_distance_without_line_of_sight=0, show_attributes=False, show_armor=False, show_hp_percentage=False,
            show_debug_with_f3=False, decimal_format="#", blacklist=TOP_BAR + [i if ":" in i else "minecraft:" + i for i in QUIET] + FRIENDS)

def name(i):
    if i in NAMES: return NAMES[i]
    n = i.split(":")[1]
    if n.startswith("mineshaft"): return "Mineshaft"
    if n.startswith("mage_tower"): return "Mage Tower"
    return n.split("/")[-1].replace("_", " ").title()

def places(acts):
    return {i: int(t) for t, ids in acts["structures"].items() for i in ids + VANILLA.get(int(t), [])}

def texts(acts):
    d = {"structure." + i.replace(":", "."): name(i) for i in places(acts)}
    for n, (c, w) in LEVELS.items():
        d[f"difficulty.type.danger_{n}"] = f"{SKULL[n]} §{c}{w}§r - Danger"
        d[f"difficulty.type.boss_place_{n}"] = f"{SKULL[n]} §cBoss place§r - §{c}{w}§r - Danger"
    d["difficulty.type.adventure"] = "Open land - Danger"
    return d

def difficulty(d, acts):
    """Gives every danger level its own title. The monster numbers stay those of the type "dungeon"."""
    d["announcement"] = {"enabled": True, "check_interval_seconds": 2, "history_size": 2}
    new = [f"{k}_{n}" for k in ("danger", "boss_place") for n in LEVELS]
    d["difficulty_types"] = [t for t in d["difficulty_types"] if t["name"] not in new] + [{"name": n, "parent": "dungeon", "allow_loot_scaling": True, "entities": []} for n in new]
    for w in d["dimensions"]:
        for z in w.get("zones", []):
            if z["difficulty"]["name"] == "dungeon": z["difficulty"]["name"] = f"danger_{z['difficulty']['level']}"
        w["zone_specifiers"] = [{"zone_matches": {"structure": f"#rpgpack_interface:boss_places_{n}"}, "difficulty_name": f"boss_place_{n}"} for n in LEVELS]
    return d

if __name__ == "__main__":
    acts, out = json.load(open(sys.argv[1])), pathlib.Path(sys.argv[2])
    def put(p, x):
        p = out / p; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(x, indent=1, ensure_ascii=False), encoding="utf-8")
    P = places(acts); T = texts(acts)
    for k in ("resources", "data"): put(f"openloader/{k}/interface/pack.mcmeta", {"pack": {"pack_format": 15, "description": "Names and danger levels"}})
    put("openloader/resources/interface/assets/rpgpack_interface/lang/en_us.json", T)
    put("openloader/data/interface/data/rpgpack_interface/lang/en_us.json", T)
    for n in LEVELS:
        put(f"openloader/data/interface/data/rpgpack_interface/tags/worldgen/structure/boss_places_{n}.json", {"values": [{"id": i, "required": False} for i in BOSS if P.get(i) == n]})
    (out / "neat-client.toml").write_text("[general]\n" + "".join(f"\t{k} = {json.dumps(v)}\n" for k, v in NEAT.items()))
    f = out / "dungeon_difficulty/difficulty_v2.json"
    if f.exists(): f.write_text(json.dumps(difficulty(json.load(open(f)), acts), indent=2))
    print(len(P), "places,", sum(i in P for i in BOSS), "boss places; not in acts.json yet:", [i for i in BOSS if i not in P])
