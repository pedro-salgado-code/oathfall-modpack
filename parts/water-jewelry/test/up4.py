"""The world with 1.0.0 and its items gets 1.1.0 the way Pedro would do it: old jar out, new files over it."""
import sys, time, pathlib, shutil, zipfile
sys.path.insert(0, "/tmp/verify")
from game import Server; from client import Client
D = pathlib.Path("/tmp/dev/water"); J = "oathfall-water-1.0.0.jar"
s = Server("water", 25600, "4500M"); c = Client("ann", "Ann", 91, "3G")
if (s.dir / "mods" / J).exists():
    s.start(400); print("old version up", flush=True); c.start(25600)
    while "Ann joined the game" not in s.text(): time.sleep(1)
    time.sleep(10); s.do("curios clear Ann"); s.do("clear Ann")
    for i, x in enumerate(["jewelry:aquamarine", "jewelry:aquamarine_ring", "jewelry:netherite_aquamarine_necklace", "jewelry:unique_water_ring", "relics_rpgs:medium_proc_water_power"]): s.do(f"item replace entity Ann hotbar.{i} with {x}")
    s.do("curios replace necklace 0 Ann with jewelry:unique_water_necklace"); time.sleep(1); print(s.do("data get entity Ann Inventory"), flush=True)
    s.stop(); c.stop(); (s.dir / "mods" / J).unlink(); (c.dir / "mods" / J).unlink()
zipfile.ZipFile(D / "oathfall-water-server.zip").extractall(s.dir); shutil.copy(D / "mods/oathfall-water-1.1.0.jar", c.dir / "mods"); shutil.copy(D / "test/water_probe.js", s.dir / "kubejs/server_scripts")
s.start(400); print("new version up", s.troubles(), flush=True); c = Client("ann", "Ann", 91, "3G").start(25600)
while "Ann joined the game" not in s.text(): time.sleep(1)
time.sleep(12); print(s.do("data get entity Ann Inventory"), flush=True); print("joined", flush=True); c.p.wait()
