import sys, shutil, pathlib, os
sys.path.insert(0, "/tmp/verify")
import game, install
name, port, *jars = sys.argv[1:]
s = game.Server(name, int(port), "6G")
for d in ("mods","config","kubejs","defaultconfigs"):
    shutil.rmtree(s.dir/d, ignore_errors=True); shutil.copytree("/tmp/w/srv/"+d, s.dir/d)
for j in ["/tmp/w/dntest.jar", *jars]: shutil.copy(j, s.dir/"mods")
if not (s.dir/"libraries").exists(): (s.dir/"libraries").symlink_to(install.LIB)
(s.dir/"eula.txt").write_text("eula=true\n")
p={**game.PROPERTIES,"server-port":port,"rcon.port":int(port)+1,"level-type":"minecraft\\:flat","generate-structures":"false","generator-settings":'{"biome":"minecraft\\:plains","layers":[{"block":"minecraft\\:bedrock","height":1}]}'}
(s.dir/"server.properties").write_text("".join(f"{k}={v}\n" for k,v in p.items()))
s.new_world(); s.start(600)
for c in ("gamerule doMobSpawning false","gamerule mobGriefing false","gamerule doDaylightCycle false","time set 18000","gamerule showDeathMessages true","gamerule keepInventory true"): s.do(c)
print("up", name, s.p.pid)
