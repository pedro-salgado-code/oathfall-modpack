"""server + one client, 0.9.3; argument 'new' adds the spell looks. Stays up until /tmp/sl/quit exists."""
import sys, time, pathlib, shutil
sys.path.insert(0, "/tmp/wl/verify")
from release import Release; from game import Server; from client import Client
new = sys.argv[1] == "new"
r = Release.named("0.9.3"); s = Server("sl", 25600, "4500M"); s.put(r); s.new_world()
if new:
    shutil.copytree("/mnt/project-files/modpack/parts/spell-looks/config/openloader/data/oathfall_spell_looks", s.dir / "config/openloader/data/oathfall_spell_looks")
(s.dir / "ops.json").write_text("[]")
s.start(600); print("server up", flush=True)
c = Client("ann", "Ann", 91, "4G"); c.put(r, light=True)
if new: shutil.copytree("/mnt/project-files/modpack/parts/spell-looks/config/openloader/resources/oathfall_spell_looks", c.dir / "config/openloader/resources/oathfall_spell_looks")
if new: (c.dir / "config/jade").mkdir(parents=True, exist_ok=True)
if new: shutil.copy("/mnt/project-files/modpack/parts/spell-looks/config/jade/hide-entities.json", c.dir / "config/jade/hide-entities.json")
c.start(25600)
try:
    t = time.time()
    while "Ann joined the game" not in s.text():
        if time.time() - t > 500 or c.p.poll() is not None: raise SystemExit("client did not join")
        time.sleep(1)
    time.sleep(15); c.choose_race(); print("ready", flush=True)
    q = pathlib.Path("/tmp/sl/quit")
    while not q.exists() and c.p.poll() is None: time.sleep(1)
    q.unlink(missing_ok=True)
finally:
    c.stop(); s.kill()
