import sys, time, pathlib, shutil, glob
sys.path.insert(0, "/tmp/verify")
from release import Release; from client import Client
r = Release.named("0.9.3")
c = Client("ann", "Ann", 91, "3G"); c.put(r, light=True)
for j in glob.glob("/tmp/aim/extra/*.jar"): shutil.copy(j, c.dir / "mods")
(c.dir / "kubejs/client_scripts").mkdir(parents=True, exist_ok=True)
shutil.copy("/tmp/aim/zzc.js", c.dir / "kubejs/client_scripts/zz.js")
c.start(25600); c.p.wait()
