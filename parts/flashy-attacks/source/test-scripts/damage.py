"""damage dealt in 12 s of held attack on one foe that can't move"""
import sys; sys.path.insert(0,'/tmp/w/scripts')
from r import *
import re
cam()
for item in ("simplyswords:netherite_longsword","simplyswords:netherite_claymore","rogues:netherite_dagger"):
    do("tp Ann 8 201 8 0 5"); give(item); foes([(8,10.3)],health=1000,ai=0,kb=1); time.sleep(2)
    x("mousedown",1); time.sleep(12); x("mouseup",1); time.sleep(.5)
    h=float(re.search(r"([\d.]+)f",do("data get entity @e[tag=e_0,limit=1] Health"))[1]); print(sys.argv[1],item,round(1000-h,1),flush=True)
