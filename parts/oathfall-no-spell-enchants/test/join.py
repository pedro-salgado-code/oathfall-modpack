import sys,time,pathlib,shutil
sys.path.insert(0,"/tmp/verify")
import game
from client import Client
from release import Release
from player_checks import joined
R=game.Rcon(25601); do=lambda c:R.send(2,c)
class S:
    port=25600; log=sorted((game.RUN/"ench").glob("start-*.log"))[-1]
    def text(self): return self.log.read_text(errors="replace")
c=Client("ann","TesterCat",91); c.put(Release.named("0.9.3"),light=True)
for j in pathlib.Path("/tmp/w/srv/mods").glob("*.jar"):
    if not j.name.startswith(("Chunky","DistantHorizons","oathfall-speed","oathfall-no-spell")): shutil.copy(j,c.dir/"mods")
for d in("config","kubejs"): shutil.copytree("/tmp/w/srv/"+d,c.dir/d,dirs_exist_ok=True)
t=time.time(); c.start(25600)
try:

    while "TesterCat" not in do("list"): time.sleep(1)
    print("joined",round(time.time()-t)); time.sleep(12); c.choose_race()
    do("gamemode creative TesterCat"); do("time set noon"); do("fill -3 -60 -3 3 -50 6 air"); do("fill -5 -61 -5 5 -61 8 stone")
    print(do("setblock 0 -60 2 enchantinginfuser:advanced_enchanting_infuser")); do("fill -2 -60 4 2 -58 4 bookshelf")
    do("tp TesterCat 0.5 -60 0.5 0 35"); do("clear TesterCat")
    do('item replace entity TesterCat hotbar.0 with paladins:netherite_claymore{Enchantments:[{id:"spell_power:spell_power",lvl:5s},{id:"minecraft:sharpness",lvl:3s}]}')
    do("item replace entity TesterCat hotbar.1 with paladins:paladin_armor_chest")
    do("gamemode survival TesterCat"); do("xp set TesterCat 600 levels"); time.sleep(3)
    c.x("key","3"); time.sleep(1); c.x("click","3"); time.sleep(3)
    c.click(281,391); c.click(238,116); time.sleep(2); c.picture("sword")
    c.click(281,391); c.click(317,391); c.click(238,116); time.sleep(2); c.picture("chest")
    for i in range(12): c.x("click","5")
    time.sleep(1); c.picture("chest2")
    print(do("data get entity TesterCat Inventory[0]")[:400]); print("alive",c.alive())
finally: c.picture("end"); c.stop()
