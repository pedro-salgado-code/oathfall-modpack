# real keys and mouse: roll, bow, dual daggers through Better Combat, staff
from r import *
import os, re
from client import Client; from game import RUN
c=Client.__new__(Client); c.dir=RUN/"ann"; c.env={**os.environ,"DISPLAY":":91"}
def q(x): return R.send(2,x).strip()
def ready(item,power,places,extra="",**kw):
    do("gamerule naturalRegeneration false","effect clear Ann","effect give Ann minecraft:instant_health 1 9","tp Ann 8 201 8 0 5"); give(item,power,more=extra); foes(places,**kw); time.sleep(1)
def during(ticks,what):
    f=K/"ep.json"; f.unlink(missing_ok=True); do(f"ep watch {ticks}"); what()
    while not f.exists(): time.sleep(.1)
    time.sleep(.1); return " | ".join(json.loads(f.read_text())["log"])
near=[(8,10.4),(9.3,10.4),(6.7,10.4),(8,12.6)]
def clicks(n,gap):
    for _ in range(n): c.x("mousemove_relative","--","0","0"); c.x("click",1); time.sleep(gap)
ready("minecraft:diamond_sword",'chain_lightning',near); print("## sword clicks, chain:",during(60,lambda:clicks(3,.8))); c.picture("t3-sword")
ready("rogues:diamond_dagger",'maelstrom',near[:3]+[(11,12)],ai=0); give("rogues:diamond_dagger",'chain_lightning',"weapon.offhand")
print("## two daggers, chain only on the second:",during(60,lambda:clicks(4,.6))); do("item replace entity Ann weapon.offhand with minecraft:air")
do("give Ann minecraft:arrow 64")
def shoot(): c.x("mousedown",3); time.sleep(1.3); c.x("mouseup",3); time.sleep(.05); c.x("key","2")
ready("minecraft:bow",'chain_lightning',[(8,16),(10,17),(12,18)]); do("tp Ann 8 201 8 0 -2"); print("## bow, weapon switched at once:",during(70,shoot)); c.x("key","1")
def roll():
    c.x("key","r")
ready("minecraft:diamond_sword",None,[(8,9.6),(8,10.8),(11.5,9)]); do('item replace entity Ann armor.feet with minecraft:diamond_boots{Enchantments:[{id:"oathfall_enchants:ember_step",lvl:1s}]}')
def rolls():
    c.x("keydown","w"); time.sleep(.1); c.x("key","r"); time.sleep(.3); c.x("keyup","w"); time.sleep(.5); c.picture("t3-ember")
print("## roll with ember step:",during(90,rolls))
do('item replace entity Ann armor.chest with minecraft:diamond_chestplate{Enchantments:[{id:"oathfall_enchants:last_stand",lvl:1s}]}')
do("effect give Ann minecraft:instant_health 1 9"); do("tp Ann 8 201 8 0 5"); foes([(9,9),(6.5,9),(8,6.5)],ai=1); do("effect give @e[type=zombie] minecraft:slowness 100 6")
time.sleep(.8)
def pos(t): return [round(float(v),1) for v in re.findall(r'(-?[\d.]+)d',q(f"data get entity @e[tag={t},limit=1] Pos"))]
b=[pos(f"e_{i}") for i in range(3)]
do("damage Ann 3 minecraft:generic"); h=q("data get entity Ann Health"); time.sleep(.6); do("damage Ann 25 minecraft:generic") if 0 else None
hp=float(re.findall(r'([\d.]+)f',q("data get entity Ann Health"))[0]); print("health",hp)
do(f"attribute Ann minecraft:generic.armor base set 0")
do(f"damage Ann {hp-3} minecraft:out_of_world"); time.sleep(.15); c.picture("t3-stand"); time.sleep(.5)
print("## last stand", q("data get entity Ann Health"), q("data get entity Ann AbsorptionAmount"), b,"->",[pos(f"e_{i}") for i in range(3)])
do("kill @e[type=zombie]","effect give Ann minecraft:instant_health 1 9")
