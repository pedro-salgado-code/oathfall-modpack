from t import *
import subprocess, os
env = {**os.environ, "DISPLAY": ":91"}
x = lambda *a: subprocess.run(["xdotool", *map(str, a)], env=env, check=True, capture_output=True)
def pic(n): subprocess.run(["import", "-window", "root", f"/tmp/s/{n}.png"], env=env, check=True)
S = ("water", "air", "earth", "nature")
def row(): p = ask("power"); return {s: p[s] for s in S}
print("Tidecaller's Shell worn since 1.0.0:", row()["water"])
do("gamemode survival Ann"); do("setblock 0 250 0 minecraft:barrel")
def staff():   # 7 flat power in every school, like a netherite staff of that school
    do('item replace entity Ann weapon.mainhand with elemental_wizards_rpg:staff_netherite_aqua{AttributeModifiers:[' + ",".join('{AttributeName:"spell_power:%s",Name:"t",Amount:7,Operation:0,Slot:"mainhand",UUID:[I;1,2,3,%d]}' % (s, i) for i, s in enumerate(S)) + "]}")
staff(); do("curios clear Ann"); time.sleep(1); print("bare", row())
for g in ("aquamarine", "peridot"):
    for pre in ("", "netherite_"):
        do("curios clear Ann"); do(f"curios replace ring 0 Ann with jewelry:{pre}{g}_ring"); do(f"curios replace necklace 0 Ann with jewelry:{pre}{g}_necklace"); time.sleep(.7); print(pre + g, row())
    do("curios clear Ann"); do(f"curios replace spell_trinket 0 Ann with relics_rpgs:jewel_figurine_{g}"); time.sleep(.7); print("figurine", g, row())
for s in S:
    do("curios clear Ann"); do(f"curios replace ring 0 Ann with jewelry:unique_{s}_ring"); do(f"curios replace necklace 0 Ann with jewelry:unique_{s}_necklace"); time.sleep(.7); print("legendary", s, row()[s])
do("execute in minecraft:overworld run tp Ann 0 251 5 180 5"); do("curios clear Ann"); x("key", "1"); x("key", "F5"); x("key", "F5")
for s in S:   # each orb with the real key
    do("clear Ann"); do("item replace entity Ann hotbar.0 with elemental_wizards_rpg:staff_netherite_aqua"); do("curios clear Ann"); do("effect clear Ann"); time.sleep(.5); b = row()[s][0]
    do(f"curios replace spell_trinket 0 Ann with relics_rpgs:medium_proc_{s}_power"); time.sleep(1.5)
    x("keydown", "2"); time.sleep(.15); x("keyup", "2"); time.sleep(.3); pic("orb_" + s); time.sleep(.5); print("orb", s, b, "->", row()[s][0], s in do("data get entity Ann ActiveEffects")); time.sleep(.5)
x("key", "F5")
print(json.dumps(ask("tables")))
