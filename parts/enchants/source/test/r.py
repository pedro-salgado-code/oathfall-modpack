import sys, time, json, pathlib
sys.path.insert(0, "/tmp/verify")
from game import Rcon
K = pathlib.Path("/tmp/verify-run/ench/kubejs")
R = Rcon(25601)
def do(*cs):
    for c in cs:
        out = R.send(2, c)
        if not c.startswith("kill") and any(w in out for w in ("Incorrect", "Unknown", "error", "Invalid", "Expected", "No entity")): print("!!", c[:80], "->", out[:200])
    return out
def give(item, power=None, slot="weapon.mainhand", more=""):
    tag = "{Unbreakable:1b" + (f',Enchantments:[{{id:"oathfall_enchants:{power}",lvl:1s}}]' if power else "") + more + "}"
    return do(f"item replace entity Ann {slot} with {item}{tag}")
def foes(places, health=200, kind="minecraft:zombie", ai=0, extra=""):
    do("kill @e[type=!minecraft:player]"); time.sleep(.3); do("kill @e[type=minecraft:item]","kill @e[type=minecraft:experience_orb]")
    for i, (x, z) in enumerate(places):
        do(f'summon {kind} {x} 201 {z} {{NoAI:{0 if ai else 1}b,Silent:1b,PersistenceRequired:1b,Tags:["e_{i}"],ArmorItems:[{{}},{{}},{{}},{{id:"minecraft:stone_button",Count:1b}}],Attributes:[{{Name:"generic.max_health",Base:{health}}},{{Name:"generic.armor",Base:0}},{{Name:"generic.knockback_resistance",Base:{0 if ai else 1}}}],Health:{health}f{extra}}}')
def watch(ticks, *cs):
    f = K / "ep.json"; f.unlink(missing_ok=True); do(f"ep watch {ticks}", *cs)
    end = time.time() + ticks / 10 + 15
    while not f.exists():
        if time.time() > end: raise SystemExit("no watch answer")
        time.sleep(.1)
    time.sleep(.1); return json.loads(f.read_text())["log"]
