import json,urllib.request as u,os,hashlib,concurrent.futures as cf
o=lambda x:u.urlopen(x,timeout=60).read()
m=json.loads(o("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"))
v=json.loads(o([x for x in m["versions"] if x["id"]=="1.20.1"][0]["url"]))
os.makedirs("mc/versions/1.20.1",exist_ok=True)
json.dump(v,open("mc/versions/1.20.1/1.20.1.json","w"))
open("mc/versions/1.20.1/1.20.1.jar","wb").write(o(v["downloads"]["client"]["url"]))
def ok(l):
    r=l.get("rules")
    if not r: return True
    a=False
    for x in r:
        if "os" not in x or x["os"].get("name")=="linux": a=x["action"]=="allow"
    return a
L=[l for l in v["libraries"] if ok(l)]
def d(l):
    a=l["downloads"]["artifact"]; p="mc/libraries/"+a["path"]
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p),exist_ok=True); open(p,"wb").write(o(a["url"]))
    return p
json.dump(list(cf.ThreadPoolExecutor(8).map(d,L)),open("vlibs.json","w"))
print(len(L))
