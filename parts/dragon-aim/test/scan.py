from r import *
import sys, re
def hp(kind):
    m=re.search(r"([\d.]+)f", do(f"data get entity @e[limit=1,type={kind}] Health")); return float(m[1]) if m else None
def cast(tag,target):
    do(f"tp Ann 8 200 2 facing {target}","item replace entity Ann hotbar.8 with runes:fire_stone 64"); time.sleep(1.5)
    x("mousedown",3); time.sleep(1.9); x("mouseup",3); time.sleep(0.6); pic(tag); time.sleep(1.5)
    n=do("data get entity Ann Inventory[{id:\"runes:fire_stone\"}].Count")
    return "cast" if "63b" in n else "NO CAST"
def run(kind,z,points,nbt=""):
    do("kill @e[type=!minecraft:player]","kill @e[type=item]"); time.sleep(1)
    do(f"summon {kind} 8 200 {z} {{NoAI:1b,Silent:1b,PersistenceRequired:1b{nbt}}}"); time.sleep(3)
    for i,p in enumerate(points):
        a=hp(kind); r=cast(f"s{i}-{kind.split(':')[1]}",p); b=hp(kind)
        print(f"{kind} aim {p}: {r}, health {a} -> {b}", flush=True)
