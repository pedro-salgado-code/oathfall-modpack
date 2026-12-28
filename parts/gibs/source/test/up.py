import sys,time,shutil,pathlib,subprocess
sys.dont_write_bytecode=True
sys.path.insert(0,'/tmp/verify')
from release import Release
from game import Server,RUN
from client import Client
import install
extra=[pathlib.Path(a) for a in sys.argv[2:]]; what=sys.argv[1]   # server | client
rel=Release.named("0.8.0")
if what=="server":
    s=Server("gib"); s.put(rel); s.start(); print("up",flush=True)
    s.p.wait()
else:
    c=Client("ann","TesterAnn",91,"5G"); c.put(rel,light="LIGHT" in __import__("os").environ); (c.dir/"options.txt").write_text("renderDistance:5\nsimulationDistance:5\nmaxFps:260\nenableVsync:false\ngraphicsMode:0\nao:false\nrenderClouds:\"false\"\nmipmapLevels:0\n") if "LIGHT" in __import__("os").environ else None
    for f in extra: shutil.copy(f,c.dir/"mods")
    cfg=pathlib.Path("/tmp/t/cfg")
    if cfg.exists(): shutil.copytree(cfg,c.dir/"config",dirs_exist_ok=True)
    import os
    if "SHADER" in os.environ:
        z=sorted(p.name for p in (c.dir/"shaderpacks").iterdir()); print(z,flush=True)
        (c.dir/"config/oculus.properties").write_text("enableShaders=true\nshaderPack="+[n for n in z if os.environ["SHADER"] in n][0]+"\n")
        for j in (c.dir/"mods").glob("DistantHorizons*"): j.unlink()
        for j in (c.dir/"mods").glob("oathfall-speed*"): j.unlink()
        (c.dir/"options.txt").write_text("renderDistance:3\nsimulationDistance:5\n")
    c.start(25600); print("started",flush=True); c.p.wait(); c.screen.kill()
