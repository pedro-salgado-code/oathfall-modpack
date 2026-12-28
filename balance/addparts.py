# addparts.py: fetch the jars in parts/monsters/mods.json from CurseForge into n6/all and n6/srv and record their ids
import json,subprocess,zipfile,shutil,os
B="https://www.curseforge.com/api/v1/mods/"
R=json.load(open("cfid/res.json"))
for m in json.load(open("/mnt/project-files/modpack/parts/"+__import__("sys").argv[1]+"/mods.json")):
    n=m["file"]; q="cfid/dl/"+n
    if not os.path.exists(q): subprocess.run(["curl","-sL","-m","120","-o",q,f"{B}{m['project']}/files/{m['id']}/download"])
    z=zipfile.ZipFile(q); assert z.testzip() is None
    R[n]=dict(project=m["project"],slug=n,file=m["id"],name=n,exact=True)
    shutil.copy(q,"n6/all/"+n)
    if m["side"]!="client": shutil.copy(q,"n6/srv/"+n)
    print(n,os.path.getsize(q),[l.strip() for l in z.read("META-INF/mods.toml").decode().split("\n") if l.strip().startswith("modId")])
json.dump(R,open("cfid/res.json","w"))
