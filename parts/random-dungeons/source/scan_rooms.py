import sys,glob,collections
import gzip,struct
def rd(f):
    b=gzip.decompress(open(f,'rb').read()); p=0
    def u(fmt):
        nonlocal p; n=struct.calcsize('>'+fmt); v=struct.unpack_from('>'+fmt,b,p)[0]; p+=n; return v
    def st():
        nonlocal p; n=u('H'); s=b[p:p+n].decode('utf8','replace'); p+=n; return s
    def pl(t):
        nonlocal p
        if t in(1,2,3,4,5,6): return u('bhiqfd'[t-1])
        if t==7: n=u('i'); p+=n; return n
        if t==8: return st()
        if t==9:
            k=u('b'); n=u('i'); return [pl(k) for _ in range(n)]
        if t==10:
            d={}
            while (k:=u('b')): 
                nm=st(); d[nm]=pl(k)
            return d
        n=u('i'); return [u('i' if t==11 else 'q') for _ in range(n)]
    u('b'); st(); return pl(10)
items=collections.defaultdict(collections.Counter); ent=collections.Counter(); lt=collections.Counter(); meta=collections.Counter(); sp=collections.Counter(); gear=collections.Counter()
for f in glob.glob(sys.argv[1]+'/data/dimdungeons/structures/*.nbt'):
    r=f.split('/')[-1][:-4]; d=rd(f)
    pal=(d.get('palette') or d['palettes'][0])
    for b in d['blocks']:
        n=b.get('nbt')
        if not n: continue
        blk=pal[b['state']]['Name']
        for i in n.get('Items',[]): items[blk][i['id']]+=i.get('Count',1)
        if 'LootTable' in n: lt[n['LootTable']]+=1
        if 'metadata' in n: meta[n['metadata']]+=1
        if 'spawner' in blk: sp[str(n.get('SpawnData',{}).get('entity',n.get('SpawnData')))[:80]]+=1
        for k in ('RecordItem','item','Book','objectInserted'):
            if k in n: items[blk][str(n[k].get('id'))]+=1
    for e in d['entities']:
        n=e['nbt']; n.setdefault('id','?'); ent[n['id']]+=1
        for i in n.get('ArmorItems',[])+n.get('HandItems',[])+[n.get('Item',{})]+n.get('Items',[]): 
            if i.get('id'): gear[n['id']+' '+i['id']]+=1
for k,v in items.items(): print(k,dict(v.most_common(45)))
print('loot',lt);print('meta',meta);print('spawners',sp);print('entities',ent);print('gear',dict(gear))
