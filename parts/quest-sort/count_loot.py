import zipfile,glob,json,gzip,struct,io,sys,re
def rd(b):
    f=io.BytesIO(b)
    def u(fmt,n): return struct.unpack(fmt,f.read(n))[0]
    def s(): return f.read(u('>H',2)).decode('utf8','replace')
    def v(t):
        if t==1: return u('>b',1)
        if t==2: return u('>h',2)
        if t==3: return u('>i',4)
        if t==4: return u('>q',8)
        if t==5: return u('>f',4)
        if t==6: return u('>d',8)
        if t==7: return f.read(u('>i',4))
        if t==8: return s()
        if t==9:
            it=u('>b',1); n=u('>i',4); return [v(it) for _ in range(n)]
        if t==10:
            d={}
            while True:
                tt=u('>b',1)
                if not tt: return d
                k=s(); d[k]=v(tt)
        if t==11: n=u('>i',4); f.read(4*n); return None
        if t==12: n=u('>i',4); f.read(8*n); return None
    t=u('>b',1); s(); return v(t)
data={}
for j in glob.glob('/tmp/jars/*.jar'):
    z=zipfile.ZipFile(j)
    for n in z.namelist():
        if n.startswith('data/') and ('/worldgen/' in n or n.endswith('.nbt')): data.setdefault(n,(z,n))
def get(p): z,n=data[p]; return z.read(n)
def ns(i): return i.split(':',1) if ':' in i else ('minecraft',i)
def nbt(i):
    a,b=ns(i)
    for d in ('structures','structure'):
        p=f'data/{a}/{d}/{b}.nbt'
        if p in data:
            raw=get(p)
            try: raw=gzip.decompress(raw)
            except Exception: pass
            return rd(raw)
def pool(i):
    a,b=ns(i); p=f'data/{a}/worldgen/template_pool/{b}.json'
    if p not in data: return None
    try: return json.loads(get(p))
    except Exception: return None
def locs(e):
    if 'location' in e and isinstance(e['location'],str): yield e['location']
    for x in e.get('elements',[]): yield from locs(x)
def analyze(sid):
    a,b=ns(sid); p=f'data/{a}/worldgen/structure/{b}.json'
    if p not in data: return None
    st=json.loads(get(p))
    start=st.get('start_pool')
    if not start: return {'type':st.get('type')}
    seenP=set(); seenN={}; todo=[start]
    while todo:
        q=todo.pop()
        if q in seenP: continue
        seenP.add(q); pl=pool(q)
        if not pl: continue
        if pl.get('fallback'): todo.append(pl['fallback'])
        for el in pl['elements']:
            for l in locs(el['element']):
                if l in seenN: continue
                t=nbt(l)
                if t is None: continue
                pal=t.get('palette') or t.get('palettes',[[]])[0]
                names=[x['Name'] for x in pal]
                ch=sp=solid=ent=0
                for bl in t['blocks']:
                    n=names[bl['state']]; d=bl.get('nbt') or {}
                    if n not in ('minecraft:air','minecraft:structure_void','minecraft:jigsaw','minecraft:cave_air'): solid+=1
                    if n.endswith('spawner'): sp+=1
                    if 'LootTable' in d or re.search(r'chest|barrel',n): ch+=1
                    if n=='minecraft:jigsaw' and d.get('pool','minecraft:empty')!='minecraft:empty': todo.append(d['pool'])
                seenN[l]=(ch,sp,solid)
    v=list(seenN.values())
    return {'pieces':len(v),'chests':sum(x[0] for x in v),'spawners':sum(x[1] for x in v),'blocks':sum(x[2] for x in v),'size':st.get('size')}
