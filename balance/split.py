import zipfile,sys
V=sys.argv[1]; z=zipfile.ZipFile(f"/tmp/w/out/server-{V}.zip"); P=[[],[]]; s=[0,0]
for i in sorted(z.infolist(),key=lambda i:-i.compress_size):
    k=0 if not i.filename.startswith("mods/") or s[0]<=s[1] else 1
    P[k].append(i); s[k]+=i.compress_size
for k in (0,1):
    with zipfile.ZipFile(f"/tmp/w/out/oathfall-v{V}-server-files-part{k+1}.zip","w",zipfile.ZIP_DEFLATED) as o:
        for i in P[k]: o.writestr(i,z.read(i),compress_type=i.compress_type)
print([x//2**20 for x in s],"MB")
