from lib import *
import json,re,pathlib
# usage: survey.py out.json types...   kills each type, writes pieces made and seconds until the server removes the body
out=pathlib.Path(sys.argv[1]); types=sys.argv[2:]; res=json.loads(out.read_text()) if out.exists() else {}
N=int(os.environ.get("N","6")); ZZ=float(os.environ.get("Z","-3")); GAP=int(os.environ.get("GAP","9")); P=pathlib.Path('/tmp/t/pieces.csv')
def alive(i): return 'passed' in do(f"execute if entity @e[tag=t{i}]")
todo=[t for t in types if t not in res]
end=time.time()+float(os.environ.get('LIMIT','100'))
while todo and time.time()<end:
    b,todo=todo[:N],todo[N:]
    do("gibclear"); do("tp TesterAnn 0 206 -28 0 8"); xs=[(i-(N-1)/2)*GAP for i in range(len(b))]
    ok=[]
    for i,t in enumerate(b):
        a=do(f"summon {t} {xs[i]} 201 {ZZ} {{NoAI:1b,Silent:1b,Tags:[\"t{i}\",\"t\"],Rotation:[180f,0f],PersistenceRequired:1b}}"); ok.append('ummoned' in a)
        if not ok[-1]: res[t]=dict(error=a.strip()[:100])
    time.sleep(2.2)
    if os.environ.get('PIC'): subprocess.run(["import","-window","root",f"/tmp/t/pic-{b[0].replace(':','_')}-a.png"],env=c.env)
    here=[alive(i) for i in range(len(b))]
    n0=len(P.read_text().splitlines()) if P.exists() else 0
    do('gibwatch')
    for i in range(len(b)):
        if here[i]: do(f"damage @e[tag=t{i},limit=1] 100000 minecraft:player_attack by TesterAnn")
    forced=set(); time.sleep(1)
    for i in range(len(b)):
        if here[i] and alive(i):
            forced.add(i); do(f"data merge entity @e[tag=t{i},limit=1] {{Health:0f}}")
    t0=time.time()
    while True:
        do("gibanswer"); w={int(re.search(r't(\d)',x['tag'])[1]):x for x in json.loads((RUN/"gib/kubejs/gibwatch.json").read_text())['list']}
        if time.time()-t0>12 or (time.time()-t0>1.0 and all(x['gone'] for x in w.values())): break
        time.sleep(.3)
    lines=P.read_text().splitlines()[n0:] if P.exists() else []
    cnt=[0]*len(b)
    for l in lines:
        x=float(l.split(',')[1]); cnt[min(range(len(b)),key=lambda i:abs(xs[i]-x))]+=1
    for i,t in enumerate(b):
        if ok[i]: res[t]=dict(pieces=cnt[i],there=here[i],ticks=w.get(i,{}).get('dead'),gone=w.get(i,{}).get('gone'),up=w.get(i,{}).get('up'),forced=i in forced)
    out.write_text(json.dumps(res,indent=0))
print(len(todo),'left')
