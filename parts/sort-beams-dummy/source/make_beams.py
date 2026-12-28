"""Writes config/lootbeams/light_config.toml: beams only on the rarest drops, legendary weapons in gold.
legendary-items.json = the items in the tags rpgpack:legendary/*, rpgpack:upgrade_crystals and rpg_series:loot_tier/tier_5_*.
The mod ignored these tags in its own tag whitelist (tested with 3.4.7), so every item is named. Update the list when the tags change."""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parent.parent
SWORDS = """arcanethyst awakened_lichblade bloodwake bramblethorn brimstone_claymore caelestis chompolotl dawnquiver dreadtide dreadwhisper emberblade emberlash
enigma flamewind frostfall gloampiercer harbinger hearthflame hiveheart icewhisper ionbound_stormscale livyatan magiblade magiscythe magispear mjolnir molten_edge
ribboncleaver riftmane shadowsting slumbering_lichblade soulkeeper soulpyre soulrender soulstalker soulstealer stars_edge stormbringer storms_edge stormscale
sunfire tempest the_devourer thunderbrand toxic_longsword twisted_blade waking_lichblade watcher_claymore watching_warglaive waxweaver
whisperwind wickpiercer wraithfang wraithmaw""".split()
names = ["minecraft:totem_of_undying", "minecraft:nether_star", "armory_rpgs:epic_armor_upgrade", "cataclysm:ignitium_ingot", "cataclysm:cursium_ingot"] + [f"simplyswords:{s}" for s in SWORDS]
names += [i for i in json.loads((HERE / "source/legendary-items.json").read_text()) if i not in names]
GOLD = '{ r = 255, g = 180, b = 40, a = 255 }'
listed = lambda x: "[\n" + ",\n".join(f'    "{i}"' for i in x) + "\n]"
gold = lambda x: "{ " + ", ".join(f'"{i}" = {GOLD}' for i in x) + " }"
(HERE / "config/lootbeams/light_config.toml").write_text(f"""version = 0

[beam]
enable_beam = true
beam_fade_in_time = 10
beam_fade_in_distance = 15.0
beam_radius = 0.55
beam_height = 1.5
beam_y_offset = 0.5
beam_alpha = 0.75
common_shorter_beam = true
solid_beam = true
require_on_ground = true
allow_use_name_color_as_beam_color = true

[glow]
enable_glow = true
glow_effect_radius = 0.5

[customColorSetting]
enable_custom_color = true
color_override_by_name = {gold(names[2:])}
color_override_by_tag = {{  }}
color_override_by_modid = {{  }}

[lightEffectFilter]
all_item = false
only_rare = true
only_equipment = false
whitelist_by_name = {listed(names)}
whitelist_by_tag = [  ]
whitelist_by_modid = [  ]
blacklist_by_name = [  ]
blacklist_by_tag = [  ]
blacklist_by_modid = [  ]
""")
