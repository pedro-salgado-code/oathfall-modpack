import json,os,sys
root="/tmp/cl/mc"; lib=root+"/libraries"
f=json.load(open(root+"/versions/1.20.1-forge-47.4.32/1.20.1-forge-47.4.32.json"))
cp=[lib+"/"+l["downloads"]["artifact"]["path"] for l in f["libraries"]]+json.load(open("vlibs.json"))
cp=[c if c.startswith("/") else "/tmp/cl/"+c for c in cp]
seen=set(); o=[]
for c in cp:
    k="/".join(c.split("/")[:-2])+("natives" if "natives" in c else "")
    if k in seen: continue
    seen.add(k); o.append(c)
o.append(root+"/versions/1.20.1/1.20.1.jar")
sub=lambda a:a.replace("${library_directory}",lib).replace("${classpath_separator}",":").replace("${version_name}","1.20.1")
a=["/usr/lib/jvm/java-17-openjdk-amd64/bin/java","-Xmx7G","-Dorg.lwjgl.util.Debug=false"]+[sub(x) for x in f["arguments"]["jvm"]]+["-cp",":".join(o),f["mainClass"]]+f["arguments"]["game"]+["--version","1.20.1","--gameDir","/tmp/cl/run","--assetsDir","/tmp/cl/assets","--assetIndex","5","--username","Tester","--accessToken","0","--uuid","0"*32,"--width","640","--height","360"]
os.makedirs("/tmp/cl/assets/indexes",exist_ok=True); open("/tmp/cl/assets/indexes/5.json","w").write('{"objects":{}}')
os.chdir("/tmp/cl/run"); os.execv(a[0],a)
