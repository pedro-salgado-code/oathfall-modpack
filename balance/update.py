"""update.py <old> <new>: small zips with only the files that changed, to unpack over an existing server or profile folder."""
import json,sys,zipfile,glob,os
D="/mnt/project-files/modpack/full-test-1.20.1/oathfall-v"; old,new=sys.argv[1:]; ids="/mnt/project-files/modpack/parts/tools/curseforge-ids-"
def side(v,kind):
    out={}
    for f in sorted(glob.glob(f"{D}{v}-{kind}*.zip")):
        z=zipfile.ZipFile(f)
        for i in z.infolist():
            n=i.filename
            if n.endswith("/") or n in("manifest.json","modlist.html"): continue
            out[n.removeprefix("overrides/")]=(i.CRC,z,n)
    return out
def listed(v):
    m=json.loads(zipfile.ZipFile(f"{D}{v}-curseforge-profile.zip").read("manifest.json")); return {(f["projectID"],f["fileID"]) for f in m["files"]}
names={}
for k,r in json.load(open(ids+new+".json")).items(): names[(r["project"],r["file"])]=k
print("CurseForge files: new",[names.get(x,x) for x in listed(new)-listed(old)],"gone",listed(old)-listed(new))
for kind,name in(("server-files","server"),("curseforge-profile","players")):
    a,b=side(old,kind),side(new,kind); ch=[n for n in b if n not in a or a[n][0]!=b[n][0]]; o=f"/tmp/w/out/oathfall-update-{old}-to-{new}-{name}.zip"
    with zipfile.ZipFile(o,"w",zipfile.ZIP_DEFLATED) as z:
        for n in ch: z.writestr(n,b[n][1].read(b[n][2]))
        if name=="players":
            for x in listed(new)-listed(old): j=names.get(x); z.write("/tmp/w/n6/all/"+j,"mods/"+j)
    print(name,len(ch),"files",os.path.getsize(o)//1024,"KB; gone:",[n for n in a if n not in b]); print("  ",sorted({"/".join(n.split("/")[:5]) for n in ch})[:30], "changed:",[n for n in ch if n in a])
