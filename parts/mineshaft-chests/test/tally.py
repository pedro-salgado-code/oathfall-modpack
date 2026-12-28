import sys,json,struct,zlib,gzip,pathlib,collections,io
port=sys.argv[1]; shafts=json.load(open(f"/tmp/shafts-{port}.json")); W=pathlib.Path(f"/tmp/verify-run/shaft-{port}/world")
def nbt(b):
    p=0
    def u(f):
        nonlocal p; n=struct.calcsize(f); v=struct.unpack_from(f,b,p)[0]; p+=n; return v
    def st():
        nonlocal p; n=u('>H'); v=b[p:p+n].decode('utf8','replace'); p+=n; return v
    def val(t):
        nonlocal p
        if t<=6: return u({1:'>b',2:'>h',3:'>i',4:'>q',5:'>f',6:'>d'}[t])
        if t==7: n=u('>i'); p+=n; return None
        if t==8: return st()
        if t==9:
            e=u('>b'); n=u('>i'); return [val(e) for _ in range(n)]
        if t==10:
            d={}
            while True:
                e=u('>b')
                if e==0: return d
                k=st(); d[k]=val(e)
        n=u('>i'); p+=n*(4 if t==11 else 8); return None
    u('>b'); st(); return val(10)
cache={}
def chunk(kind,cx,cz):
    f=W/kind/f"r.{cx>>5}.{cz>>5}.mca"
    if f not in cache: cache[f]=f.read_bytes() if f.exists() else b''
    d=cache[f]
    if not d: return None
    i=4*((cx&31)+32*(cz&31)); off=int.from_bytes(d[i:i+3],'big')*4096
    if not off: return None
    n=struct.unpack_from('>I',d,off)[0]; c=d[off+4]; raw=d[off+5:off+4+n]
    return nbt(zlib.decompress(raw) if c==2 else gzip.decompress(raw) if c==1 else raw)
tot=[]
for h in shafts:
    inside=lambda x,y,z: any(a<=x<=d+1 and lo<=y<=hi+1 and c<=z<=f+1 for _,a,lo,c,d,hi,f in h['pieces'])
    C=collections.Counter(); full=0; seen=set()
    for cx,cz in h['chunks']:
        e=chunk('entities',cx,cz); r=chunk('region',cx,cz)
        full+= bool(r and r.get('Status')=='minecraft:full')
        for m in (e or {}).get('Entities',[]):
            if 'minecart' in m['id'] and inside(*m['Pos']): C[m['id']+' '+m.get('LootTable','')]+=1
        for t in (r or {}).get('block_entities',[]):
            if ('chest' in t['id'] or 'barrel' in t['id'] or 'lootr' in t['id']) and inside(t['x'],t['y'],t['z']): C[t['id']+' '+str(t.get('LootTable',t.get('table','')))]+=1
    P=collections.Counter(p[0] for p in h['pieces'])
    print(h['id'][26:],h['x'],h['z'],f"full {full}/{len(h['chunks'])}",dict(P),'\n    ',dict(C))
