import sys,time,json,pathlib,subprocess,os
sys.path.insert(0,"/tmp/w/verify")
from game import Rcon
W=pathlib.Path("/tmp/w"); R=Rcon(25601); ENV={**os.environ,"DISPLAY":":91"}
def do(*cs):
    for c in cs:
        out=R.send(2,c)
        if not c.startswith("kill") and any(w in out for w in ("Incorrect","Unknown","rror","Invalid","Expected","No entity","No player","not loaded")): print("!!",c[:90],"->",out[:200])
    return out
def x(*a): subprocess.run(["xdotool",*map(str,a)],env=ENV,check=True,capture_output=True)
def slow(n): (W/"run/slow.txt").write_text(str(n)); time.sleep(.3)
def cam(*a): (W/"run/cam.txt").write_text(" ".join(map(str,a))); time.sleep(.3)
def shot(n): subprocess.run(["import","-window","root",str(n)],env=ENV,check=True)
def arena():
    do("gamerule doMobSpawning false","gamerule doDaylightCycle false","gamerule doWeatherCycle false","gamerule sendCommandFeedback false","weather clear","time set 6000","gamemode survival Ann","forceload add -16 -16 32 48",
       "tp Ann 8 201 8 0 0"); time.sleep(3)
    do("fill -8 200 -4 24 200 34 minecraft:grass_block","fill 0 200 4 16 200 24 minecraft:stone_bricks","fill 2 200 6 14 200 22 minecraft:polished_andesite",
       "fill -8 201 28 24 207 28 minecraft:deepslate_bricks","fill -8 201 -4 -8 206 28 minecraft:deepslate_bricks","fill 24 201 -4 24 206 28 minecraft:deepslate_bricks")
    for a in (-4,2,8,14,20): do(f"fill {a} 201 27 {a} 207 27 minecraft:polished_blackstone",f"setblock {a} 204 26 minecraft:lantern")
    do("effect give Ann minecraft:resistance infinite 255 true","effect give Ann minecraft:saturation infinite 0 true","effect give Ann minecraft:fire_resistance infinite 0 true")
def give(item,off="minecraft:air",tag="{Unbreakable:1b}"):
    do(f"item replace entity Ann weapon.mainhand with {item}{tag}",f"item replace entity Ann weapon.offhand with {off}{tag if off!='minecraft:air' else ''}")
def armor(): do(*[f"item replace entity Ann armor.{a} with minecraft:netherite_{b}" for a,b in dict(chest="chestplate",legs="leggings",feet="boots",head="helmet").items()])
def foes(places,health=400,kind="minecraft:zombie",ai=1,kb=0.6,extra=""):
    do("execute as @e[type=!minecraft:player,distance=0..] run tp @s 8 -200 8"); time.sleep(1); do("kill @e[type=!minecraft:player]"); time.sleep(.3); do("kill @e[type=minecraft:item]","kill @e[type=minecraft:experience_orb]")
    for i,(X,Z) in enumerate(places):
        do(f'summon {kind} {X} 201 {Z} {{NoAI:{0 if ai else 1}b,Silent:1b,PersistenceRequired:1b,Rotation:[180f,0f],Tags:["e_{i}"],ArmorItems:[{{}},{{}},{{}},{{id:"minecraft:iron_helmet",Count:1b}}],Attributes:[{{Name:"generic.max_health",Base:{health}}},{{Name:"generic.knockback_resistance",Base:{kb}}}],Health:{health}f{extra}}}')
def film(out,seconds,sl,fps=10,size="854x480"):
    """records `seconds` of game time while the game runs `sl` times slower"""
    return subprocess.Popen(["ffmpeg","-loglevel","error","-y","-f","x11grab","-framerate",str(fps),"-video_size",size,"-draw_mouse","0","-i",":91","-t",str(seconds*sl),"-c:v","libx264","-preset","ultrafast","-crf","12","-pix_fmt","yuv420p",str(out)],env=ENV)
