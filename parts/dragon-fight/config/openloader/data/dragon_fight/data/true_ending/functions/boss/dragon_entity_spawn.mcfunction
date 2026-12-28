
particle dragon_breath ~ ~ ~ 0 0 0 1 140 force @a[distance=..256]
particle dragon_breath ~ ~ ~ 0 0 0 2 140 force @a[distance=..256]

item replace entity @s weapon.mainhand with totem_of_undying

# Health comes from the act levels (Dungeon Difficulty), so the fight reads it instead of setting its own.
execute store result score dragonhealth trueEnding_settings run attribute @s minecraft:generic.max_health get
execute store result entity @s Health float 1 run scoreboard players get dragonhealth trueEnding_settings

execute store result score @s refresh_maxhealth run scoreboard players get dragonhealth trueEnding_settings

attribute @s generic.knockback_resistance base set 300

kill @e[type=marker,tag=trueEnding_endspike]
kill @e[type=phantom,tag=trueEnding_guardphantom]

# YUNG's Better End Island gives each pillar a cage by a 20% chance, so some fights had none, and then no guards. Random crystals get one here until there are two.
execute positioned 0 80 0 as @e[type=end_crystal,distance=..128] at @s if block ~2 ~ ~1 iron_bars run tag @s add oathfall_caged
execute positioned 0 80 0 store result score oathfall_cages trueEnding_count if entity @e[type=end_crystal,tag=oathfall_caged,distance=..128]
execute if score oathfall_cages trueEnding_count matches 0 positioned 0 80 0 at @e[type=end_crystal,tag=!oathfall_caged,distance=..128,sort=random,limit=2] run function true_ending:boss/phantom/build_cage
execute if score oathfall_cages trueEnding_count matches 1 positioned 0 80 0 at @e[type=end_crystal,tag=!oathfall_caged,distance=..128,sort=random,limit=1] run function true_ending:boss/phantom/build_cage

# YUNG's Better End Island moves the pillars and builds other cages, so a guard is placed at every caged crystal instead of at fixed spots.
execute positioned 0 80 0 at @e[type=end_crystal,distance=..128] if block ~2 ~ ~1 iron_bars run function true_ending:boss/phantom/summon_guard

tag @s add trueEnding_dragon_particlechecked
