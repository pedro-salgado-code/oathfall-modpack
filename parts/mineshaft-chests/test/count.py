import sys,json,time,struct,zlib,pathlib,collections
import install
from game import Server
from release import Release
ver,port,origins=sys.argv[1],int(sys.argv[2]),json.loads(sys.argv[3])
extra=json.loads(sys.argv[4]) if len(sys.argv)>4 else {}
IDS=["bettermineshafts:mineshaft_"+k for k in "acacia desert dripstone ice jungle lush mesa mushroom oak overgrown red_desert spruce spruce_snowy".split()]
s=Server(f"shaft-{port}",port,"4500M"); s.new_world(); s.put(Release.named(ver))
for f,t in extra.items(): (s.dir/f).parent.mkdir(parents=True,exist_ok=True);(s.dir/f).write_text(t)
t0=time.time(); shafts=[]
try:
    s.start(); print("up",time.time()-t0,flush=True)
    for x,z in origins:
        h=s.ask("shaft",ids=IDS,x=x,z=z)
        if h and all((h['x'],h['z'])!=(o['x'],o['z']) for o in shafts): shafts.append(h)
    print("shafts",[(h['id'][26:],h['x'],h['z'],len(h['pieces'])) for h in shafts],time.time()-t0,flush=True)
    todo=[]
    for h in shafts:
        c=set()
        for p in h['pieces']:
            for cx in range(p[1]>>4,(p[4]>>4)+1):
                for cz in range(p[3]>>4,(p[6]>>4)+1): c.add((cx,cz))
        h['chunks']=sorted(c); todo.append(h['chunks'])
    for h,c in zip(shafts,todo):
        for i in range(0,len(c),60):
            b=[list(q) for q in c[i:i+60]]
            s.ask("force",chunks=b,first=True)
            end=time.time()+180
            while s.ask("force",chunks=b)<len(b) and time.time()<end: time.sleep(.5)
            left=len(b)-s.ask("force",chunks=b,last=True)
            if left: print("unbuilt",left)
        print(h['id'],len(c),"chunks",round(time.time()-t0),flush=True)
    s.do("save-all flush"); s.stop()
finally: s.kill()
print(s.troubles())
json.dump(shafts,open(f"/tmp/shafts-{port}.json","w"))
