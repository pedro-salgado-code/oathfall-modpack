import zipfile,os,sys
o=f"/tmp/w/out/server-{sys.argv[1]}.zip"; S="/tmp/w/n6/srv/"
with zipfile.ZipFile(o,"w",zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir(S)): z.write(S+f,"mods/"+f,zipfile.ZIP_STORED)
    for d,n in (("/tmp/w/bal/config","config"),("/tmp/w/bal/kubejs","kubejs"),("/mnt/project-files/modpack/balance/defaultconfigs","defaultconfigs"),
        # server only: players must never get this DistantHorizons.toml
        ("/mnt/project-files/modpack/parts/far-land/config","config"),("/mnt/project-files/modpack/parts/far-land/kubejs","kubejs")):
        for r,_,fs in os.walk(d):
            for f in fs:
                p=os.path.join(r,f); q=n+"/"+os.path.relpath(p,d)
                if q=="config/DistantHorizons.toml" and "far-land" not in p: continue
                z.write(p,q)
print(os.path.getsize(o)//2**20,"MB")
