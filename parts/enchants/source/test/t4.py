# real keys and mouse: roll, bow, dual daggers through Better Combat, staff
from r import *
import os, re
from client import Client; from game import RUN
c=Client.__new__(Client); c.dir=RUN/"ann"; c.env={**os.environ,"DISPLAY":":91"}
def q(x): return R.send(2,x).strip()
def ready(item,power,places,extra="",**kw):
    do("gamerule naturalRegeneration false","effect clear Ann","effect give Ann minecraft:instant_health 1 9","effect give Ann minecraft:saturation 1 20","effect give Ann minecraft:night_vision 600","tp Ann 8 201 8 0 5"); give(item,power,more=extra); foes(places,**kw); time.sleep(1)
def during(ticks,what):
    f=K/"ep.json"; f.unlink(missing_ok=True); do(f"ep watch {ticks}"); what()
    while not f.exists(): time.sleep(.1)
    time.sleep(.1); return " | ".join(json.loads(f.read_text())["log"])
near=[(8,10.4),(9.3,10.4),(6.7,10.4),(8,12.6)]
def clicks(n,gap):
    for _ in range(n): c.x("mousemove_relative","--","0","0"); c.x("click",1); time.sleep(gap)

import subprocess
def frames(name,n,gap=.12):
    for i in range(n): c.picture(f"{name}-{i}"); time.sleep(gap)
c.x("key","1"); do("kill @e[type=!minecraft:player]","clear Ann","difficulty normal")
ready("rogues:diamond_dagger",'battle_rhythm',near[:3]+[(9,12.3)],health=100); give("rogues:diamond_dagger",'chain_lightning',"weapon.offhand")
def hold(b,t): c.x("mousedown",b); time.sleep(t); c.x("mouseup",b)
print("## two daggers, chain only on the second:",during(70,lambda:hold(1,3)))
do("item replace entity Ann weapon.offhand with minecraft:air")
ready("minecraft:diamond_sword",None,[(8,14),(10,14)],health=100,ai=1); do('item replace entity Ann armor.feet with minecraft:diamond_boots{Enchantments:[{id:"oathfall_enchants:ember_step",lvl:1s}]}')
def rolls():
    c.x("keydown","d"); time.sleep(.1); c.x("key","r"); time.sleep(.3); c.x("keyup","d"); 
#do("summon minecraft:zombie 5.5 201 8 {NoAI:1b,Silent:1b,Tags:[e_side],Health:20f}","summon minecraft:zombie 10.5 201 8 {NoAI:1b,Silent:1b,Tags:[e_side2],Health:20f}")
print("## roll sideways with ember step:",during(100,lambda:(rolls(),time.sleep(.5),c.picture("t4-ember")))); print(q("data get entity Ann Pos")); 
do('item replace entity Ann armor.chest with minecraft:diamond_chestplate{Enchantments:[{id:"oathfall_enchants:last_stand",lvl:1s}]}')
do("effect give Ann minecraft:instant_health 1 9","tp Ann 8 201 8 0 5"); foes([(9,9),(6.5,9),(8,6.5)],health=100,ai=1); do("effect give @e[type=zombie] minecraft:slowness 100 6"); time.sleep(.8)
def pos(t): return [round(float(v),1) for v in re.findall(r'(-?[\d.]+)d',q(f"data get entity @e[tag={t},limit=1] Pos"))]
b=[pos(f"e_{i}") for i in range(3)]; hp=float(re.findall(r'([\d.]+)f',q("data get entity Ann Health"))[0])
do(f"damage Ann {hp-3} minecraft:out_of_world"); time.sleep(.7)
print("## last stand from",hp, q("data get entity Ann Health")[-5:], q("data get entity Ann AbsorptionAmount")[-5:], b,"->",[pos(f"e_{i}") for i in range(3)])
do("kill @e[type=zombie]"); do("give Ann runes:fire_stone 64","give Ann runes:arcane_stone 64","give Ann runes:frost_stone 64")
for staff in ("wizards:staff_fire","wizards:staff_arcane"):
    ready(staff,'chain_lightning',[(8,13),(10,14),(12,15)],health=100); do("tp Ann 8 201 8 0 -2")
    print("##",staff,during(90,lambda:hold(3,3.5))); c.picture("t4-"+staff.split("_")[1])
do("kill @e[type=zombie]","effect give Ann minecraft:instant_health 1 9")
