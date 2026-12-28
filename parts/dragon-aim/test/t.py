from scan import *
import sys
def one(tag,target,summon=True,nbt=",Rotation:[90f,0f]",kind="saintsdragons:cindervane",z=16):
    if summon:
        do('zz','kill @e[type=item]'); time.sleep(1)
        do(f'summon {kind} 8 200 {z} {{NoAI:1b,Silent:1b,PersistenceRequired:1b{nbt}}}'); time.sleep(3)
    do("gamemode survival Ann","effect give Ann minecraft:resistance 600 4","item replace entity Ann weapon.mainhand with elemental_wizards_rpg:staff_wind","item replace entity Ann hotbar.8 with more_rpg_classes:storm_stone 64")
    x("key","1"); a=hp(kind)
    do(f'tp Ann 8 200 2 facing {target}'); time.sleep(2); pic(tag+'-aim')
    x("mousedown",3); time.sleep(2.5); x("mouseup",3); time.sleep(.3); pic(tag+'-release'); time.sleep(2.5)
    n=do('data get entity Ann Inventory[{id:"more_rpg_classes:storm_stone"}].Count')
    print(f"{tag}: aim {target}: health {a} -> {hp(kind)}, stones {n.split()[-1]}", flush=True)
def all(p):
    one(p+'-head','1.1 200.7 16.4')
    one(p+'-body','8.4 199.7 16.4')
    one(p+'-husk','8 199.4 9',nbt="",kind="minecraft:husk",z=9)
