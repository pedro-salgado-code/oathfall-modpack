from t2 import *
def bosses():
    do('effect give Ann minecraft:instant_health 1 9')
    for k,z,y in [('block_factorys_bosses:infernal_dragon',12,200),('threateningly_mobs:terra_dragon_re',12,200),('block_factorys_bosses:sandworm',12,200),('legendary_monsters:withered_abomination',12,200),('eeeabsmobs:nameless_guardian',12,200),('cataclysm:netherite_monstrosity',14,200),('block_factorys_bosses:kraken',16,200)]:
        try: one(k.split(':')[1],f'8 {y} {z}',nbt='',kind=k,z=z)
        except Exception as e: print(k,e,flush=True)
    do('kill @e[type=!minecraft:player]'); time.sleep(8)
    do('summon minecraft:ender_dragon 8 200 18'); time.sleep(3)
    for y in (200.5,201.5,199.5):
        one(f'ender{int(y*10)}',f'8 {y} 18',summon=False,kind='minecraft:ender_dragon')
