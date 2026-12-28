"""Starts the server and one real player with the part installed, and leaves them running. The other scripts talk to the server by rcon."""
import shutil, sys, time, pathlib
sys.path.insert(0, "/tmp/verify")
from release import Release; from game import Server, RUN; from client import Client
r = Release.named("0.8.0"); s = Server("ench", 25600, "4500M")
s.put(r)
D = pathlib.Path("/tmp/dev")
def part(to):
    shutil.copy(D / "oathfall-enchants-1.0.0.jar", to / "mods"); shutil.copytree(D / "part/config", to / "config", dirs_exist_ok=True)
part(s.dir); shutil.copy(D / "test/enchant_probe.js", s.dir / "kubejs/server_scripts")
(s.dir / "ops.json").write_text("[]")
s.start(400); print("server up", flush=True)
c = Client("ann", "Ann", 91, "3G"); c.put(r, light=True); part(c.dir); c.start(25600)
t = time.time()
while "Ann joined the game" not in s.text():
    if time.time() - t > 300 or c.p.poll() is not None: raise SystemExit("client did not join")
    time.sleep(1)
time.sleep(15); c.choose_race(); print("joined", c.picture("joined"), flush=True)
c.p.wait()
