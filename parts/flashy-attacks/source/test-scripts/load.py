"""frames per second and server time per tick while cutting into 33 foes at normal speed"""
import sys; sys.path.insert(0,'/tmp/w/scripts')
from r import *
do("tp Ann 8 201 8 0 5","attribute Ann minecraft:generic.knockback_resistance base set 1"); give("simplyswords:netherite_claymore"); cam()
foes([(X+.5*(Z%2),Z) for X in range(3,14) for Z in (10,11,12)],health=4000); time.sleep(3)
x("mousedown",1); time.sleep(6); (W/"run/fps.txt").unlink(missing_ok=True); F=[];T=[]
for i in range(4):
    time.sleep(5); F.append((W/"run/fps.txt").read_text()); T.append(do("forge tps").split("Overall")[-1].split("Mean TPS")[0].strip(" :"))
x("mouseup",1); print(do("list")[-60:],do("data get entity Ann Pos"),do("data get entity Ann Health"),do("execute if entity @e[type=minecraft:zombie]")); shot(W/f"run/load-{sys.argv[1]}.png"); subprocess.run(["cp","/tmp/verify-run/flash/start-1.log",str(W/f"run/server-{sys.argv[1]}.log")]); subprocess.run(["cp","/tmp/verify-run/ann/client.log",str(W/f"run/client-{sys.argv[1]}.log")]); print(sys.argv[1],"fps",F,"tick",T,flush=True)
