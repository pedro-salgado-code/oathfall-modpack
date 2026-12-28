from r import *
import sys
C=(8,11)  # target straight ahead (yaw 0 = +z)
def run(name, power, places, ticks=80, attack="attack e_0 1 1", item="minecraft:diamond_sword", **kw):
    do("effect clear Ann","tp Ann 8 201 8 0 0"); give(item, power); foes(places, **kw); time.sleep(.7)
    print("##",name); print("  ", " | ".join(watch(ticks, "ep "+attack))); sys.stdout.flush()
ring=[(8,11),(10,12),(12,13),(14,14),(8,14.5),(16.5,15)]
run("plain sword",None,ring[:3])
run("chain",'chain_lightning',ring)
run("chain, 6 hits every 12 ticks",'chain_lightning',ring[:3],140,"attack e_0 6 13")
run("chain lone",'chain_lightning',ring[:1])
run("frost: 4 hits, then more",'frostbite',ring[:2],150,"attack e_0 9 13")
run("frost shatter (dies while frozen)",'frostbite',ring[:3],150,"attack e_0 9 13",health=36)
run("frost big",'frostbite',ring[:1],150,"attack e_0 8 13",health=400)
run("souls",'restless_souls',ring,150,"attack e_0 1 1",health=5)
do("damage Ann 12 minecraft:generic")
run("lifesteal",'lifesteal',ring[:1],150,"attack e_0 10 13",health=140)
do("damage Ann 6 minecraft:generic")
run("lifesteal big",'lifesteal',ring[:1],200,"attack e_0 14 13",health=900)
