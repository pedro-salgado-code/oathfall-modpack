from r import *
import collections
t=json.load(open('/mnt/project-files/modpack/parts/loot/table-acts.json')); first={"chain_lightning":1,"ember_step":1,"frostbite":2,"battle_rhythm":2,"maelstrom":3,"restless_souls":3,"lifesteal":4,"last_stand":4}
N=40
pick=[k for k,v in t.items() if v["kind"] in("gate","boss","treasure")]+[k for k,v in t.items() if v["kind"]=="common"][:20]+["minecraft:chests/simple_dungeon","minecraft:chests/ancient_city"]
f=K/"ep-rolls.json"; tot=collections.defaultdict(collections.Counter); n=collections.Counter(); seen=set()
for i in range(0,len(pick),12):
    f.unlink(missing_ok=True); (K/"ep-tables.json").write_text(json.dumps({"tables":pick[i:i+12]})); do(f"ep rolls {N}")
    for k,got in json.loads(f.read_text()).items():
        v=t.get(k,{"act":0,"kind":"vanilla"}); key=(v["act"],v["kind"]); n[key]+=got.pop('rolls')
        for g,c in got.items():
            tot[key][g]+=c
            if v["act"] and first[g.split()[-1]]>v["act"]: print("TOO EARLY",k,g)
            if v["kind"] in("gate",): seen.add((k,sum(got.values())))
for k in sorted(n): print(k,"rolls",n[k],"books",sum(tot[k].values()),f"{sum(tot[k].values())/n[k]:.2f}",dict(tot[k]))
print(sorted(seen))
