# places.py <out.json> [reverse]: locate many places from the spawn on the running test server and store the answers
import json,re,sys,time
A=json.load(open("/mnt/project-files/modpack/balance/acts.json"))["structures"]
L=[s for t in "124" for s in A[t]]
if len(sys.argv)>2: L=L[::-1]
f=open("/tmp/fin/in","w"); log=open("/tmp/fin/l1.log",errors="replace"); log.seek(0,2); R={}
t0=time.time()
for s in L:
    f.write(f"locate structure {s}\n"); f.flush(); t=time.time(); buf=""
    while time.time()-t<40:
        buf+=log.read(); m=re.search(r"nearest \S+ is at \[(-?\d+), ~, (-?\d+)\]",buf)
        if m: R[s]=[int(m[1]),int(m[2])]; break
        if re.search(r"Could not find|no structure with|can.t be found",buf,re.I): R[s]=None; break
        time.sleep(.05)
    else: R[s]="timeout"
    time.sleep(.05)
json.dump(R,open(sys.argv[1],"w")); print(len(R),"places",round(time.time()-t0),"s; none:",sum(v is None or v=="timeout" for v in R.values()))
