# several boss fights side by side in real time. usage: t9.py <boss> <seconds> <runs> <power...>
from r import *
import sys, collections
FT=K.parent/"fight-test"; boss,limit,runs,powers=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4:]
jobs=[(p,i) for i in range(runs) for p in powers]
P=lambda p,x="":f'minecraft:netherite_{p}{{Unbreakable:1b,Enchantments:[{{id:"minecraft:protection",lvl:4s}}{x}]}}'
for q in FT.glob("G*"): q.unlink()
R.send(2,"kill @e[type=!minecraft:player]")
spots=[(n%4*70,300+n//4*70) for n in range(len(jobs))]
for x,z in spots: do(f"forceload add {x-20} {z-20} {x+24} {z+24}")
time.sleep(5)
for n,((p,i),(x,z)) in enumerate(zip(jobs,spots)):
    do(f"fill {x-20} 200 {z-20} {x+24} 200 {z+24} minecraft:stone")
    for y in range(201,207): R.send(2,f"fill {x-20} {y} {z-20} {x+24} {y} {z+24} minecraft:air")
    o=f',{{id:"oathfall_enchants:{p}",lvl:1s}}'
    gear={"head":P("helmet"),"chest":P("chestplate",o if p=="last_stand" else ""),"legs":P("leggings"),"feet":P("boots"),"mainhand":f'minecraft:netherite_sword{{Unbreakable:1b,Enchantments:[{{id:"minecraft:sharpness",lvl:5s}}{o if p not in("none","last_stand") else ""}]}}'}
    (K.parent/f"job-G{n}.json").write_text(json.dumps({"dim":"minecraft:overworld","pos":[x,201,z-5],"gear":gear,"target":{"tag":f"b{n}"},"mode":"dodge","potions":0,"food":16,"maxTicks":limit*20}))
    do(f'summon {boss} {x} 201 {z+5} {{Tags:["b{n}"],PersistenceRequired:1b}}',f"ft start G{n} job-G{n}.json")
end=time.time()+limit+15
while time.time()<end and len(list(FT.glob("G*.json")))<len(jobs): time.sleep(1)
for n,(p,i) in enumerate(jobs):
    f=FT/f"G{n}.json"
    if not f.exists(): R.send(2,f"ft stop G{n}"); time.sleep(.3)
    d=json.loads(f.read_text()); t=d["seconds"]; print(f"{p:14} {d['ended']:9} {t:6.1f}s dealt {d['dealt']:.0f} ({d['dealt']/t:.2f}/s) downs {d['downs']} taken {d['taken']:.0f} ({d['taken']/t:.2f}/s)")
