from lib import *
import random
random.seed(1)
M="zombie skeleton husk stray pillager".split(); M=["minecraft:"+m for m in M]+["threateningly_mobs:"+m for m in "frostbite lich_re elite_zombie_warrior snow_servent executioner moon_priest".split()]+["illagerinvasion:basher","variantsandventures:gelid"]
waves,per,every=[int(x) for x in sys.argv[1].split(',')]
F='/tmp/t/frames.csv'
def one(ch):
    open('/tmp/t/chance','w').write(str(ch)); do("gibclear"); do("tp TesterAnn 0 206 -28 0 12"); k=0
    for w in range(waves):
        for i in range(per):
            do(f"summon {M[k%len(M)]} {(i%10-4.5)*3} 201 {-14+(i//10)*3+w} {{NoAI:1b,Silent:1b,Tags:[\"t\",\"w{w}\"],PersistenceRequired:1b}}"); k+=1
    time.sleep(5); n=len(open(F).readlines()); 
    for w in range(waves):
        do(f"execute as @e[tag=w{w}] run damage @s 100000 minecraft:player_attack by TesterAnn"); time.sleep(every)
    time.sleep(2)
    L=[list(map(float,l.split(','))) for l in open(F).readlines()[n-3:]]
    b,a=L[:3],L[3:]
    print(f"chance {ch:3}: before fps {sum(x[1] for x in b)/3:.0f} | during fps mean {sum(x[1] for x in a)/len(a):.0f} min {min(x[1] for x in a):.0f} | worst frame ms {max(x[2] for x in a):.0f} | pieces max {max(x[3] for x in a):.0f} | tick ms mean {sum(x[4] for x in a)/len(a):.1f} worst {max(x[5] for x in a):.0f}",flush=True)
for ch in map(int,sys.argv[2].split(',')): one(ch)
