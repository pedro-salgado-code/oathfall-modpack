"""stage.py <variant> [shader]: server + one player with that variant, ready on a small arena; stays running."""
import shutil,sys,time,pathlib,os,signal
signal.signal(signal.SIGTERM,lambda *a: sys.exit())
sys.path.insert(0,"/tmp/w/verify")
from release import Release; from game import Server,RUN; from client import Client
v=sys.argv[1]; shader=len(sys.argv)>2; W=pathlib.Path("/tmp/w"); r=Release.named("0.9.0")
V=dict(now=[],trails=["bcp"],cuts=["slashh"],weight=["visceral"],moves=["moves"],all=["bcp","slashh","moves","colors"],cool=["cool"],ours=["ours","slashh","moves"])[v]
(W/"run/ready").unlink(missing_ok=True)
for f in ("slow.txt","cam.txt"): (W/"run"/f).write_text("")
s=Server("flash",25600,"4500M"); s.put(r); (s.dir/"ops.json").write_text("[]")
c=Client("ann","Ann",91,"4G"); c.put(r,light=True)
def add(d,client):
    sh=(W/"run/shader").read_text().strip() if client and (W/"run/shader").exists() else ""
    if sh:
        shutil.copy(next((W/"dl").glob("oculus*.jar")),d/"mods"); pack=next(p.name for p in (d/"shaderpacks").iterdir() if sh in p.name)
        (d/"config/oculus.properties").write_text(f"enableShaders=true\nshaderPack={pack}\n")
    shutil.copy(W/"teststage.jar",d/"mods")
    for p in V:
        q=W/"part"/p
        if (q/"mods").exists():
            for j in (q/"mods").glob("*.jar"): shutil.copy(j,d/"mods")
        if (q/"config").exists(): shutil.copytree(q/"config",d/"config",dirs_exist_ok=True)
add(s.dir,0); add(c.dir,1)
t=time.time()
c.start(25600)
try: s.start(400); print("server up",flush=True)
except BaseException: s.kill(); c.stop(); raise
try:
    while True:   # again: another client on the same server, with the parts as they are now
        n=s.text().count("Ann joined the game"); t=time.time()
        while s.text().count("Ann joined the game")==n and n==0 or s.text().count("Ann joined the game")<n+(n>0):
            if time.time()-t>240 or c.p.poll() is not None or s.p.poll() is not None: raise SystemExit("client did not join")
            time.sleep(1)
        time.sleep(15); c.choose_race(); print("joined",flush=True); (W/"run"/"ready").write_text(v); c.p.wait(); c.stop()
        if not (W/"run/again").exists(): break
        (W/"run/again").unlink(); (W/"run/ready").unlink(missing_ok=True); c.put(r,light=True); add(c.dir,1); c.start(25600)
finally: s.kill(); c.stop()
