# generate finished land around the nearest places found by places.py
import json,sys,time
P=json.load(open(sys.argv[1])); n=int(sys.argv[2]); f=open("/tmp/fin/in","w")
near=sorted([v for v in P.values() if isinstance(v,list)],key=lambda v:v[0]**2+v[1]**2)
u=[]; [u.append(v) for v in near if v not in u]
c=lambda x:(f.write(x+"\n"),f.flush())
for x,z in u[:n]:
    c(f"forceload add {x-32} {z-32} {x+47} {z+47}"); time.sleep(6)
    c(f"forceload remove {x-32} {z-32} {x+47} {z+47}")
print(len(u[:n]),"areas, farthest",u[:n][-1]); c("save-all flush")
