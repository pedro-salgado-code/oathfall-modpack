import json,subprocess,os,zipfile,urllib.request as u
ip=json.load(open("ip.json")); root="/tmp/cl/mc"; lib=root+"/libraries/"
J="/usr/lib/jvm/java-17-openjdk-amd64/bin/java"
def path(c):
    ext="jar"
    if "@" in c: c,ext=c.split("@")
    p=c.split(":"); cl="-"+p[3] if len(p)>3 else ""
    return f"{lib}{p[0].replace('.','/')}/{p[1]}/{p[2]}/{p[1]}-{p[2]}{cl}.{ext}"
D={}
z=zipfile.ZipFile("inst.jar")
for k,v in ip["data"].items():
    x=v["client"]
    if x[0]=="[": D[k]=path(x[1:-1])
    elif x[0]=="'": D[k]=x[1:-1]
    else:
        q="/tmp/cl/x"+x; os.makedirs(os.path.dirname(q),exist_ok=True); open(q,"wb").write(z.read(x[1:])); D[k]=q
D.update(SIDE="client",MINECRAFT_JAR=root+"/versions/1.20.1/1.20.1.jar",ROOT=root,INSTALLER="/tmp/cl/inst.jar",LIBRARY_DIR=lib)
v=json.load(open(root+"/versions/1.20.1/1.20.1.json"))
for p in ip["processors"]:
    if "sides" in p and "client" not in p["sides"]: continue
    a=[]
    for x in p["args"]:
        if x[0]=="[": x=path(x[1:-1])
        for k in D: x=x.replace("{"+k+"}",D[k])
        a.append(x)
    if "DOWNLOAD_MOJMAPS" in a:
        o=a[a.index("--output")+1]; os.makedirs(os.path.dirname(o),exist_ok=True); open(o,"wb").write(u.urlopen(v["downloads"]["client_mappings"]["url"]).read()); print("maps ok"); continue
    j=path(p["jar"]); mf=zipfile.ZipFile(j).read("META-INF/MANIFEST.MF").decode(); mc=[l for l in mf.splitlines() if l.startswith("Main-Class")][0].split(": ")[1].strip()
    for x in a:
        if x.startswith(lib): os.makedirs(os.path.dirname(x),exist_ok=True)
    r=subprocess.run([J,"-cp",":".join([j]+[path(c) for c in p["classpath"]]),mc]+a,capture_output=True,text=True)
    print(p["jar"],r.returncode,(r.stdout+r.stderr)[-200:] if r.returncode else "")
