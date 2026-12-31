import sys, time, re, pathlib
sys.path.insert(0, "/tmp/verify")
import game
from client import Client
from release import Release
from player_checks import wait, joined
R = game.Rcon(25701); do = lambda c: R.send(2, c)
class S: # the running server, as the checks see it
    port=25700
    log=sorted((game.RUN/"new").glob("start-*.log"))[-1]
    def text(self): return self.log.read_text(errors="replace")
s=S(); c = Client("ann", "TesterCat", 91)
c.put(Release.named("0.9.3"), light=True)
import shutil
for j in pathlib.Path("/tmp/w/srv/mods").glob("*.jar"):
    if not j.name.startswith(("Chunky","DistantHorizons","oathfall-speed")): shutil.copy(j, c.dir/"mods")
for j in (c.dir/"mods").glob("oathfall-fruits*"):
    if j.name!="oathfall-fruits-0.2.0.jar": j.unlink()
for d in ("config","kubejs"): shutil.copytree("/tmp/w/srv/"+d, c.dir/d, dirs_exist_ok=True)
c.start(25700); joined(s, c); 
import json
def st():
    t=do("data get entity TesterCat Pos"); h=do("data get entity TesterCat Health"); return re.findall(r"-?[\d.]+(?=[df])",t+h)
ow=lambda x: do("execute in minecraft:overworld run "+x)
ow("forceload add -32 -32 32 32")
def world():
    for x in ("fill -24 197 -24 24 200 24 stone","fill -24 201 -24 24 206 24 air","fill -24 207 -24 24 212 24 air","fill -25 201 -25 25 212 -25 barrier","fill -25 201 25 25 212 25 barrier","fill -25 201 -25 -25 212 25 barrier","fill 25 201 -25 25 212 25 barrier"): print(ow(x).strip())
world(); time.sleep(20); c.choose_race(); ow("tp TesterCat 0 201 0 0 0"); do("gamemode survival TesterCat"); do("time set noon"); do("weather clear"); ow("spawnpoint TesterCat 0 201 0"); time.sleep(6)
down=lambda: "1b" in do("data get entity TesterCat Glowing")
pos=lambda w: [round(float(v),1) for v in re.findall(r"-?[\d.]+(?=d)", do(f"data get entity {w} Pos"))]
hits=lambda: 0
def fight(kind, z, watch=20, label="w"):
    do("kill @e[type=!player]"); do("effect clear TesterCat"); do("effect give TesterCat instant_health 1 20 true"); ow("tp TesterCat 0 201 0 0 0"); time.sleep(1)
    ow(f"summon {kind} 0 201 {z} {{Tags:[r],PersistenceRequired:1b}}"); time.sleep(1)
    ow("execute as TesterCat run damage @e[tag=r,limit=1] 2 minecraft:player_attack by TesterCat")
    t0=time.time()
    while not down() and time.time()-t0<60:
        if time.time()-t0>12: do("damage TesterCat 4 minecraft:generic")
        time.sleep(.5)
    print(kind,"down after",round(time.time()-t0,1),"down",down())
    d=pos("TesterCat"); print(" ann",d,"mob",pos("@e[tag=r,limit=1]")); c.picture(label+"0")
    for i in range(1,watch//4+1):
        time.sleep(4); print(" ",i*4,"s: ann",pos("TesterCat"),"mob",pos("@e[tag=r,limit=1]"),"down",down()); c.picture(label+str(i))
fight("monsterexpansion:rakoth",10,20,"rakoth")
if "norevive" not in sys.argv:
    print(do("revive TesterCat").strip()); do("effect give TesterCat resistance 100 4 true"); time.sleep(10); print(" revived: down",down(),"ann",pos("TesterCat"),"mob",pos("@e[tag=r,limit=1]")); c.picture("up")


print("alive client", c.alive()); c.stop()
