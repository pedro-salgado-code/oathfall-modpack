# usage: pack.py <jar dir> <config dir> <name> <version> <out.zip>
import json,sys,os,zipfile
jd,cd,name,ver,out=sys.argv[1:]
R=json.load(open("cfid/res.json")); files=[];ov=[]
for f in sorted(os.listdir(jd)):
    if f in R: files.append(dict(projectID=R[f]["project"],fileID=R[f]["file"],required=True))
    else: ov.append(f)
SHADERS=[(610844,7251787),(385587,10018768)] # Bliss, Complementary Unbound: no jars, so the jar folder never lists them
files+=[dict(projectID=p,fileID=i,required=True) for p,i in SHADERS]
import re,glob
rel=glob.glob("/mnt/project-files/modpack/full-test-1.20.1/*-v*-curseforge-profile.zip")
new={x["projectID"] for x in files}; REMOVED={238372,570431} # taken out on purpose: Neat (our edited copy replaces it), Trade Cycling (Easy Villagers does the same)
for f in rel:
    if re.search(r"-v0\.",f):
        lost={x["projectID"] for x in json.loads(zipfile.ZipFile(f).read("manifest.json"))["files"]}-new-REMOVED
        if lost: sys.exit(f"STOP: in {os.path.basename(f)} but missing now: {lost}")
m=dict(minecraft=dict(version="1.20.1",modLoaders=[dict(id="forge-47.4.32",primary=True)]),manifestType="minecraftModpack",manifestVersion=1,name=name,version=ver,author="",files=files,overrides="overrides")
with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
    z.writestr("manifest.json",json.dumps(m,indent=2))
    for f in ov: z.write(f"{jd}/{f}",f"overrides/mods/{f}")
    for r,_,fs in os.walk(cd):
        for f in fs: p=os.path.join(r,f); z.write(p,"overrides/config/"+os.path.relpath(p,cd))
    K="/tmp/w/bal/kubejs"
    for r,_,fs in os.walk(K):
        for f in fs: p=os.path.join(r,f); z.write(p,"overrides/kubejs/"+os.path.relpath(p,K))
    D="/mnt/project-files/modpack/balance/defaultconfigs"
    for f in os.listdir(D): z.write(D+"/"+f,"overrides/defaultconfigs/"+f)
print(len(files),"listed; bundled:",ov,os.path.getsize(out)//1024,"KB; dup projects",len(files)-len({x["projectID"] for x in files}))
