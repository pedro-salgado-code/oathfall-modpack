import shutil, sys, time, pathlib, glob
sys.path.insert(0, "/tmp/verify")
from release import Release; from game import Server, RUN; from client import Client
r = Release.named("0.9.3"); s = Server("aim", 25600, "4500M")
s.put(r)
def extra(to):
    for j in glob.glob("/tmp/aim/extra/*.jar"): shutil.copy(j, to / "mods")
extra(s.dir); s.start(500); print("server up", flush=True)
c = Client("ann", "Ann", 91, "3G"); c.put(r, light=True); extra(c.dir); c.start(25600)
t = time.time()
while "Ann joined the game" not in s.text():
    if time.time() - t > 400 or c.p.poll() is not None: raise SystemExit("client did not join")
    time.sleep(1)
time.sleep(15); c.choose_race(); print("joined", c.picture("joined"), flush=True)
c.p.wait()
