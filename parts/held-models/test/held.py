import shutil, sys, time, re
from release import Release
from game import Server
from client import Client
from player_checks import joined
r = Release.named("0.9.2")
s = Server("held", 25680, "3500M"); s.put(r); s.start()
s.do("gamerule doDaylightCycle false"); s.do("time set noon"); s.do("gamerule doMobSpawning false")
try:
    for run in ("before", "after"):
        name = "Ann" + run
        c = Client("held-" + run, name, 95 if run == "before" else 96, "4G"); c.put(r)
        shutil.copy("/tmp/w/held-diag.jar", c.dir / "mods")
        if run == "after": shutil.copy("/mnt/project-files/modpack/parts/held-models/mods/oathfall-held-models-1.0.0.jar", c.dir / "mods")
        c.start(25680)
        try:
            joined(s, c); c.choose_race()
            print(run, *re.findall(r"HELDDIAG.*|Registered \d+ spell models.*", c.log.read_text(errors="replace")), sep="\n  ", flush=True)
            s.do(f"gamemode creative {name}")
            c.x("key", "F5"); c.x("key", "F5")
            for item in ("bards_rpg:ruby_lute", "bards_rpg:diamond_lyre", "forcemaster_rpg:ruby_knuckle"):
                s.do(f"item replace entity {name} weapon.mainhand with {item}"); time.sleep(4)
                c.picture(run + "-" + item.split(":")[1])
        finally: c.stop()
finally: s.stop()
