# hang.py <name> <port> [jar prefix to leave out ...]: the steps of server_checks up to the stop that got stuck
import sys,time,subprocess
sys.path.insert(0,"/tmp/verify")
from game import *; from release import Release; import server_checks as C
name,port,out=sys.argv[1],int(sys.argv[2]),sys.argv[3:]
import os,shutil,json; V=os.environ.get("VER","0.7.0"); r=Release.named(V); s=Server("hang-"+name,port); s.new_world(); s.put(r)
for j in (s.dir/"mods").iterdir():
    if any(j.name.startswith(o) for o in out): print("without",j.name); j.unlink()
shutil.copy("/tmp/w/diag.jar",s.dir/"mods/")
SAVE=f"/tmp/w/hangworld-{V}"
for x in os.environ.get("MFIX","").split():
    open(s.dir/"config/modernfix-mixins.properties","a").write("\n"+x+"\n"); print(x)
def stop(tag):
    t=time.time(); s.do("stop")
    for n in range(24):
        try: s.p.wait(10); print(tag,"stopped after %.0f s"%(time.time()-t),flush=True); return True
        except subprocess.TimeoutExpired: pass
        if n in(5,11): open(f"/tmp/w/hang-{name}-{n}.txt","w").write(subprocess.run(["jstack",str(s.p.pid)],capture_output=True,text=True).stdout)
    print(tag,"STUCK",flush=True); s.kill(); return False
try:
    w=C.places(r)
    if os.path.exists(SAVE): shutil.copytree(SAVE,s.dir/"world"); f=json.load(open(SAVE+".json"))
    else:
     s.start(); b=C.find_all(s,w.items()); f={k:h for k,h in b.items() if h and "missing" not in h}; print("found",len(f),flush=True)
     stop("first"); shutil.copytree(s.dir/"world",SAVE); json.dump(f,open(SAVE+".json","w"))
    s.start(); C.idle(s); print("built",list(C.build_land(s,w,f))[:2],flush=True); stop("second")
finally: s.kill()
