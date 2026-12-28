import sys, shutil, time
sys.path.insert(0, "/tmp/verify")
import install
from client import Client
from game import Server
from release import Release
from player_checks import joined, ANN
rel = Release.named("0.9.3")
s = Server("inv"); s.new_world(); s.put(rel)
shutil.copy("/tmp/s/invtest.js", s.dir / "kubejs/server_scripts/invtest.js")
s.start()
c = Client("ann", ANN, 91); c.put(rel); c.start(s.port)
joined(s, c)
c.choose_race()
print("READY", flush=True)
time.sleep(10**6)
