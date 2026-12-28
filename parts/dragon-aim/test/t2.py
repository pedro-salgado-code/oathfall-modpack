from t import *
def melee(tag,weapon="minecraft:netherite_sword",kind="saintsdragons:cindervane"):
    do('zz','kill @e[type=item]'); time.sleep(1)
    do(f'summon {kind} 8 200 16 {{NoAI:1b,Silent:1b,PersistenceRequired:1b,Rotation:[90f,0f]}}'); time.sleep(3)
    do(f"item replace entity Ann weapon.mainhand with {weapon}"); x("key","1"); a=hp(kind)
    do('tp Ann 15.5 200 14.3 facing 15.5 198.7 16.5'); time.sleep(2); pic(tag)
    for i in range(3): x("click",1); time.sleep(1.2)
    print(f"{tag}: melee on tail with {weapon}: {a} -> {hp(kind)}", flush=True)
def pet(tag):
    me=do("data get entity Ann UUID").split(": ")[1].strip()
    one(tag+'-wild','8.4 199.7 16.4')
    one(tag+'-pet','8.4 199.7 16.4',nbt=",Rotation:[90f,0f],Owner:"+me)
def species():
    for k in ("saintsdragons:volitans","saintsdragons:raevyx","saintsdragons:ignivorus","saintsdragons:stegonaut","saintsdragons:varasuchus"):
        one(k.split(':')[1],'8 199.9 12',nbt="",kind=k,z=12)
