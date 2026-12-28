import sys,json,zipfile,collections,pickle
sys.path.insert(0,'/tmp/w/verify')
from release import *
r=Release.named("0.9.0")
from concurrent.futures import ThreadPoolExecutor
def scan(b):
    o={};s=set()
    z=zipfile.ZipFile(io.BytesIO(b))
    for n in z.namelist():
        p=n.split('/')
        if len(p)>3 and p[0]=='data' and p[2]=='weapon_attributes' and n.endswith('.json'):
            try:o[p[1]+':'+'/'.join(p[3:])[:-5]]=json.loads(z.read(n))
            except Exception as e: print('bad',n,e)
        if len(p)>3 and p[0]=='assets' and p[2] in('attack_animations','player_animations','player_animation') and n.endswith('.json'): s.add(p[1]+':'+'/'.join(p[3:])[:-5])
    return o,s
A={};S=set();src={}
for n in sorted(r.server_jars()):
    o,s=scan(r.jar(n)); A.update(o);S|=s
    for k in o: src[k]=n
for p in r.server:
    if 'weapon_attributes' in p: print('own',p)
M,ms=scan(open([p for p in __import__('glob').glob('dl/malfu*.jar')][0],'rb').read())
pickle.dump((A,S,src,M,ms),open('attrs.pkl','wb'))
print(len(A),len(M),len(set(A)&set(M)),len(ms)); print(sorted(set(A)&set(M)))
print(collections.Counter(v.get('parent') for v in A.values()).most_common(60))
def res(D,k):
    v=D.get(k,{});a=(v.get('attributes') or {}).get('attacks')
    return a if a else (res(D,v['parent']) if v.get('parent') else None)
u=collections.Counter()
for k in A:
    for a in res(A,k) or []: u[a.get("animation","NONE:"+k)]+=1
print(len(u),u.most_common(80)); print('missing',[x for x in u if x not in S])
for k in ('bettercombat:sword','bettercombat:claymore','bettercombat:dagger'):
    print(k,json.dumps(A[k])[:1500]);print(' M',json.dumps(M.get(k))[:1500])
