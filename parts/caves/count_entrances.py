# mouth.py regiondir : counts walkable cave mouths leading at least 20 blocks down, per 256x256 patch
import sys,struct,zlib,re,numpy as np
from scipy import ndimage as nd
R=sys.argv[1]
def nbt(b):
    p=0
    def rd(t):
        nonlocal p
        if t==1: v=b[p];p+=1;return v
        if t==2: v=struct.unpack_from('>h',b,p)[0];p+=2;return v
        if t==3: v=struct.unpack_from('>i',b,p)[0];p+=4;return v
        if t==4: v=struct.unpack_from('>q',b,p)[0];p+=8;return v
        if t==5: p+=4;return 0
        if t==6: p+=8;return 0
        if t==7: n=rd(3);p+=n;return None
        if t==8: n=struct.unpack_from('>H',b,p)[0];p+=2;s=b[p:p+n];p+=n;return s.decode('utf8','replace')
        if t==9:
            k=b[p];p+=1;n=rd(3);return [rd(k) for _ in range(n)]
        if t==10:
            d={}
            while True:
                k=b[p];p+=1
                if k==0:return d
                n=rd(8);d[n]=rd(k)
        if t==11: n=rd(3);p+=4*n;return None
        if t==12: n=rd(3);v=np.frombuffer(b,'>u8',n,p).astype(np.uint64);p+=8*n;return v
    p=1;rd(8);return rd(10)
OPEN=re.compile(r'(:|_)(air|leaves|log|wood|grass|fern|flower|bush|vine|snow$|sapling|mushroom|tulip|roots|poppy|dandelion|lichen|carpet|petals|cornflower|allium|orchid|daisy|lilac|peony|sugar_cane|bamboo|torch|cobweb|stem|dripleaf|azalea|bluet|lilac|rose)')
def cls(n):
    if n in('minecraft:grass_block','minecraft:mangrove_roots'):return 1
    if 'water' in n or 'lava' in n or 'kelp' in n or 'seagrass' in n:return 2
    return 0 if OPEN.search(n) else 1
def patch(x0,z0):
    A=np.ones((256,384,256),np.uint8);got=0
    for cx in range(x0>>4,(x0>>4)+16):
        for cz in range(z0>>4,(z0>>4)+16):
            try:f=open(f'{R}/r.{cx>>5}.{cz>>5}.mca','rb')
            except OSError:continue
            f.seek(4*((cx&31)+(cz&31)*32));o=int.from_bytes(f.read(3),'big')
            if not o:continue
            f.seek(o*4096);n=int.from_bytes(f.read(4),'big');f.read(1);d=nbt(zlib.decompress(f.read(n-1)))
            if 'full' not in d['Status']:continue
            got+=1;a=np.zeros((16,384,16),np.uint8)
            for s in d['sections']:
                y=s['Y'];y=y-256 if y>127 else y
                if not -4<=y<20 or 'block_states' not in s:continue
                pal=np.array([cls(q['Name']) for q in s['block_states']['palette']],np.uint8)
                if len(pal)==1:v=np.full(4096,pal[0])
                else:
                    bits=max(4,int(len(pal)-1).bit_length());per=64//bits;L=s['block_states']['data']
                    v=((L[:,None]>>(np.arange(per,dtype=np.uint64)*np.uint64(bits)))&np.uint64((1<<bits)-1)).reshape(-1)[:4096].astype(int);v=pal[v]
                a[:,(y+4)*16:(y+5)*16,:]=v.reshape(16,16,16).transpose(2,0,1)
            i=(cx-(x0>>4))*16;k=(cz-(z0>>4))*16;A[i:i+16,:,k:k+16]=a
    op=A==0
    blocked=np.flip(np.cumsum(np.flip(~op,1),1),1)>0
    sky=op&~blocked; cov=op&blocked
    top=384-np.argmax(np.flip(~op,1),1)
    land=(np.take_along_axis(A,(top-1)[:,None,:],1)[:,0]==1)
    lab,n=nd.label(cov); ys=np.arange(384)
    if not n:return 0,0,land.mean(),got,[]
    vol=np.bincount(lab.ravel());sl=nd.find_objects(lab);lo=np.array([0]+[s[1].start for s in sl])
    near=nd.binary_dilation(sky)&cov
    g,m=nd.label(nd.binary_dilation(near,iterations=2)); 
    out=[]
    for j,s in enumerate(nd.find_objects(g),1):
        q=(g[s]==j)&near[s];c=int(q.sum())
        if c<6:continue
        ids=np.unique(lab[s][q]);yy=s[1].start
        if any(vol[i]>=1500 and lo[i]<=yy-20 for i in ids):
            w=np.argwhere(q);ce=w.mean(0).astype(int);out.append((x0+s[0].start+int(ce[0]),yy+int(ce[1])-64,z0+s[2].start+int(ce[2]),c))
    return len(out),sum(o[3] for o in out),land.mean(),got,out
T=0;L=0;big=0
for x in(-3072,0,3072):
    for z in(-3072,1024,4096):
        n,c,l,got,o=patch(x,z);T+=n;L+=l;b=sum(q[3]>=30 for q in o);big+=b
        print(x,z,'mouths',n,'large',b,'land %.2f'%l,'chunks',got,sorted(o,key=lambda q:-q[3])[:2],flush=True)
print('TOTAL mouths',T,'large',big,'land patches %.2f'%L,'per km2 of land: %.0f (large %.0f)'%(T/(L*.065536),big/(L*.065536)))
