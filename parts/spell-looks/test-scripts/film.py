import sys, time, subprocess, os
sys.path.insert(0, "/tmp/wl/verify")
from game import Rcon
R = Rcon(25601); env = {**os.environ, "DISPLAY": ":91"}
def do(*cs):
    for c in cs:
        o = R.send(2, c)
        if any(w in o for w in ("Incorrect", "Unknown", "rror", "Invalid", "Expected", "No entity")): print("!!", c[:90], "->", o[:200])
    return o
def x(*a): subprocess.run(["xdotool", *map(str, a)], env=env, check=True, capture_output=True)
def pic(n): subprocess.run(["import", "-window", "root", f"/tmp/sl/{n}.png"], env=env, check=True)
def arena():
    do("gamerule doMobSpawning false", "gamerule doDaylightCycle false", "gamerule doWeatherCycle false", "gamerule sendCommandFeedback false", "weather clear", "time set 12800",
       "gamemode creative Ann", "gamerule announceAdvancements false", "forceload add -32 -32 48 48", "tp Ann 8 201 4 0 0"); time.sleep(5)
    do("fill -12 200 -10 28 200 30 minecraft:stone_bricks", "fill -12 201 -10 28 210 30 minecraft:air", "fill 0 200 0 16 200 22 minecraft:polished_andesite",
       "fill -12 201 30 28 204 30 minecraft:deepslate_bricks", "kill @e[type=!minecraft:player]")
    do("effect give Ann minecraft:resistance infinite 255 true", "effect give Ann minecraft:saturation infinite 0 true")
def foes(places, health=1000):
    do("tp @e[type=!minecraft:player,distance=..60] 8 -200 8", "kill @e[type=!minecraft:player]", "kill @e[type=item]")
    for i, (X, Z) in enumerate(places):
        do(f'summon minecraft:husk {X} 201 {Z} {{NoAI:1b,Silent:1b,PersistenceRequired:1b,Rotation:[180f,0f],Tags:["e{i}"],Attributes:[{{Name:"generic.max_health",Base:{health}}},{{Name:"generic.knockback_resistance",Base:1.0}}],Health:{health}f}}')
def equip(spell):
    do(f'item replace entity Ann weapon.mainhand with elemental_wizards_rpg:staff_aqua{{Unbreakable:1b,spell_engine:{{spell_container:{{access:"MAGIC",spell_ids:["elemental_wizards_rpg:{spell}"],max_spell_count:1}}}}}}',
       "item replace entity Ann hotbar.8 with more_rpg_classes:aqua_stone 64")

def record(name, seconds, hold, pre=0.6, fps=15):
    f = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "x11grab", "-framerate", str(fps), "-video_size", "854x480", "-draw_mouse", "0", "-i", ":91",
                          "-t", str(seconds), "-c:v", "libx264", "-preset", "ultrafast", "-crf", "14", "-pix_fmt", "yuv420p", f"/tmp/sl/{name}.mkv"], env=env)
    time.sleep(pre); x("mousedown", 3); time.sleep(hold); x("mouseup", 3); f.wait()

def health(): return [do(f"data get entity @e[tag=e{i},limit=1] Health").split(": ")[-1] for i in range(3)]

ONLY = sys.argv[2:]
def cast_all(tag):
    spots = {"waterball": [(8, 11), (6, 12), (10, 12)], "springwater": [(8, 9), (5, 7), (11, 7)], "healing_rain": [(8, 7), (6, 8), (10, 8)], "water_whip": [(8, 10.5), (6, 12), (10, 12)]}
    for short, hold, secs in [c for c in (("waterball", 1.6, 5), ("springwater", 2.6, 6), ("healing_rain", 2.4, 9), ("water_whip", 1.3, 4)) if not ONLY or c[0] in ONLY]:
        foes(spots[short]); equip("aqua_" + short)
        do("tp Ann 8 201 4 0 " + ("8" if short in ("waterball", "water_whip") else "20")); time.sleep(4)
        before = health()
        record(f"{tag}_{short}", secs, hold)
        time.sleep(10 if short == "healing_rain" else 2)
        print(tag, short, "health", before, "->", health(), flush=True)
