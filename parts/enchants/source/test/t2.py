from r import *
import re
def q(c): return R.send(2,c).strip()
def num(s): return float(re.findall(r'(-?[\d.]+)[fdLs]?$',s)[0])
def pos(t): return [round(float(v),1) for v in re.findall(r'(-?[\d.]+)d',q(f"data get entity @e[tag={t},limit=1] Pos"))]
def set_up(item,power,places,**kw):
    R.send(2,"revive Ann"); do("effect clear Ann","tp Ann 8 201 8 0 0"); give(item,power); foes(places,**kw); time.sleep(.7)
S="minecraft:diamond_sword"
do("gamerule naturalRegeneration false"); R.send(2,"revive Ann"); do("effect give Ann minecraft:instant_health 1 9"); print("health",q("data get entity Ann Health"), do("item replace entity Ann hotbar.1 with minecraft:air")); from client import Client; import client; c=Client.__new__(Client); from game import RUN; import os; c.dir=RUN/"ann"; c.env={**os.environ,"DISPLAY":":91"}; c.picture("t2")
# calm creatures near a struck zombie
set_up(S,'chain_lightning',[(8,11)])
for i,k in enumerate(["cow","villager","iron_golem","wolf","enderman","zombified_piglin","skeleton"]): do(f'summon minecraft:{k} {6+i*.7:.1f} 201 13 {{NoAI:1b,Tags:["e_{k}"],PersistenceRequired:1b}}')
print("## calm:", " | ".join(watch(40,"ep attack e_0 1 1")))
set_up(S,'maelstrom',[(8,11),(12,13),(4,13),(9,15),(12,9)],ai=1,health=100)
for i in range(1,5): do(f"attribute @e[tag=e_{i},limit=1] minecraft:generic.movement_speed base set 0")
b=[pos(f"e_{i}") for i in range(5)]
log=watch(80,"ep attack e_0 5 13"); a=[pos(f"e_{i}") for i in range(5)]
print("## maelstrom", b, "->", a, " | ".join(log)[-200:])
# freeze: a zombie walking at the player
do("effect give Ann minecraft:resistance 30 4")
set_up(S,'frostbite',[(8,16)],ai=1,health=100); do("ep attack e_0 4 13")
track=[]
t0=time.time()
while time.time()-t0<5.5: track.append((round(time.time()-t0,1),pos("e_0")[2],num(q("data get entity @e[tag=e_0,limit=1] Health")))); time.sleep(.2)
print("## freeze (time, z, health)",track)
do("effect clear Ann")
set_up(S,'battle_rhythm',[(8,11)])
sp=lambda:[q(f"attribute Ann {a} get").split()[-1] for a in("minecraft:generic.attack_speed","spell_power:haste","ranged_weapon:haste")]
b=sp(); do("ep attack e_0 6 13"); time.sleep(4.2); m=sp(); do("damage Ann 1 minecraft:mob_attack by @e[tag=e_0,limit=1]"); time.sleep(.1); h=sp()
print("## rhythm",b,"full",m,"after being hit",h)
do("effect give Ann minecraft:instant_health 1 9"); time.sleep(.7); do("damage Ann 9 minecraft:generic"); time.sleep(.6); 
set_up(S,'lifesteal',[(8,11)],health=100); do("item replace entity Ann hotbar.8 with minecraft:air"); print("## lifesteal", " | ".join(watch(120,"ep attack e_0 9 13")))
set_up(S,'lifesteal',[(8,11)],health=900); print("## lifesteal big", " | ".join(watch(180,"ep attack e_0 13 13")))
