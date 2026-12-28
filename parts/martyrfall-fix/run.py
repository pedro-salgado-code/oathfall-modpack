import sys, shutil, time, re
sys.path.insert(0, "/tmp/verify")
import game, install
from release import Release

s = game.Server("cv", memory="6G")
s.put(Release.named("0.9.3"))
shutil.copy("/tmp/bf/test.jar", s.dir / "mods/zz-cvtest.jar")
fix = s.dir / "mods/oathfall-martyr-1.0.0.jar"
def health(tag):
    return s.do(f"data get entity @e[tag={tag},limit=1] Health")
for label, with_fix in (("WITHOUT FIX", False), ("WITH FIX", True)):
    if with_fix: shutil.copy("/tmp/bf/fix.jar", fix)
    else: fix.unlink(missing_ok=True)
    s.new_world(); s.start(600)
    print("==", label, "loaded:", "oathfall_martyr" in s.text() or with_fix)
    for c in ["forceload add -32 -32 32 32", "gamerule doMobSpawning false", "fill -12 119 -12 12 119 12 stone", "difficulty hard"]:
        s.do(c)
    for trial in range(3):
        s.do("kill @e[type=!player]"); time.sleep(3); s.do("fill -12 105 -12 12 119 12 stone"); s.do("fill -12 120 -12 12 135 12 air")
        s.do("summon saintsdragons:cindervane 0 120 0 {Tags:[\"d\"],PersistenceRequired:1b}")
        s.do("summon husk 6 120 0 {Tags:[\"h\"],NoAI:1b,PersistenceRequired:1b}")
        time.sleep(4)
        print(" trial", trial, "before:", health("d"), "| husk", health("h"))
        print("  boom:", s.do("cvboom @e[tag=d,limit=1]"))
        time.sleep(0.3)
        print("  after:", health("d"), "| husk", health("h"))
    s.stop()
    print(s.troubles())
