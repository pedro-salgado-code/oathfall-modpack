"""batch.py <first index> <name:type:theme:act:P:S:mode[:race]>... builds one dungeon per fighter and starts them"""
import sys,json,time; sys.path.insert(0,'/tmp/verify')
from game import Rcon
from job import job
r=Rcon(25601); i=int(sys.argv[1]); J=[]
n=-1
for a in sys.argv[2:]:
    # a leading + puts the fighter into the dungeon of the one before
    pair=a[0]=='+'; a=a.lstrip('+'); n+=not pair
    name,ty,th,act,P,S,mode=a.split(':'); J.append((name,i+n,job(i+n,int(act),(int(P),int(S)),mode)))
    pair or print(r.send(2,f'ddmake {ty} {th} {i+n}'))
while 'true' in r.send(2,'ddstatus'): time.sleep(2)
time.sleep(4)
for name,k,j in J:
    json.dump(j,open(f'/tmp/verify-run/dd/fight-test/{name}.job','w'))
    print(r.send(2,f'ft start {name} fight-test/{name}.job'))
