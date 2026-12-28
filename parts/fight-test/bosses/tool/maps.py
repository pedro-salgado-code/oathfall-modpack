"""srg names -> Mojang names, for ForgeAutoRenamingTool. usage: maps.py <mcp mappings-merged.txt> <mojang server mappings.txt> <out.tsrg>"""
import re,sys
merged,moj,out=sys.argv[1:]
P={'int':'I','void':'V','boolean':'Z','float':'F','double':'D','long':'J','byte':'B','short':'S','char':'C'}
def d(t):
    n=t.count('[]'); t=t.replace('[]','')
    return '['*n+(P.get(t) or 'L'+t.replace('.','/')+';')
M={};cls=None
for l in open(moj):
    if l.startswith('#'):continue
    if not l.startswith(' '):
        a,b=l.rstrip(':\n').split(' -> '); cls=a.replace('.','/'); continue
    a,b=l.strip().split(' -> '); a=re.sub(r'^(\d+:\d+:)','',a)
    t,n=a.split(' ',1)
    if '(' in n:
        n,ar=n.rstrip(')').split('('); M[cls,b,'('+''.join(d(x) for x in ar.split(',') if x)+')'+d(t)]=n
    else: M[cls,b]=n
C={}
L=open(merged).read().split('\n')
for l in L[1:]:
    if l and not l.startswith('\t'): a,b=l.split(' ')[:2]; C[a]=b
fix=lambda s:re.sub(r'L([^;]+);',lambda m:'L'+C.get(m[1],m[1])+';',s)
with open(out,'w') as f:
    f.write('tsrg2 left right\n')
    for l in L[1:]:
        if not l: continue
        if not l.startswith('\t'): cls=C[l.split(' ')[0]]; f.write(f'{cls} {cls}\n'); continue
        if l.startswith('\t\t'): continue
        p=l.strip().split(' ')
        if len(p)==2:
            n=M.get((cls,p[0]))
            if n and p[1]!=n: f.write(f'\t{p[1]} {n}\n')
        else:
            ds=fix(p[1]); n=M.get((cls,p[0],ds))
            if n and p[2]!=n: f.write(f'\t{p[2]} {ds} {n}\n')
