import re,sys
L='/tmp/verify-cache/mc/libraries/'
M=L+'de/oceanlabs/mcp/mcp_config/1.20.1-20230612.114412/mcp_config-1.20.1-20230612.114412-mappings-merged.txt'
P=L+'net/minecraft/server/1.20.1-20230612.114412/server-1.20.1-20230612.114412-mappings.txt'
# proguard: official -> obf
cls={}; mem=[]
cur=None
for l in open(P):
    if l[0]=='#': continue
    if l[0]!=' ':
        a,b=l.strip().rstrip(':').split(' -> '); cls[a.replace('.','/')]=b.replace('.','/'); cur=a.replace('.','/')
    else:
        a,b=l.strip().split(' -> '); a=re.sub(r'^\d+:\d+:','',a); mem.append((cur,a,b))
prim=dict(void='V',int='I',long='J',float='F',double='D',boolean='Z',byte='B',short='S',char='C')
def d(t,obf):
    n=0
    while t.endswith('[]'): t=t[:-2]; n+=1
    if t in prim: r=prim[t]
    else:
        t=t.replace('.','/'); r='L'+(cls.get(t,t) if obf else t)+';'
    return '['*n+r
srg={}; cur=None
for l in open(M).read().splitlines()[1:]:
    if not l.startswith('\t'): cur=l.split(' ')[0]
    elif not l.startswith('\t\t'):
        s=l.strip().split(' ')
        srg[(cur,)+tuple(s[:-1])]=s[-1]
out=['tsrg2 official srg']; by={}
for c,a,b in mem: by.setdefault(c,[]).append((a,b))
miss=0
for c,o in cls.items():
    out.append(f'{c} {c}')
    for a,b in by.get(c,[]):
        ty,r=a.split(' ',1)
        if '(' in r:
            n,ar=r[:-1].split('('); ar=[x for x in ar.split(',') if x]
            if n[0]=='<': continue
            od='('+''.join(d(x,1) for x in ar)+')'+d(ty,1); nd='('+''.join(d(x,0) for x in ar)+')'+d(ty,0)
            s=srg.get((o,b,od))
            if s: out.append(f'\t{n} {nd} {s}')
            else: miss+=1
        else:
            s=srg.get((o,b))
            if s: out.append(f'\t{r} {s}')
            else: miss+=1
open('o2s.tsrg','w').write('\n'.join(out)+'\n'); print(len(out),miss)
