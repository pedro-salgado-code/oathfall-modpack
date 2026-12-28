import sys,time,re,json,shutil,pathlib,gzip,struct
sys.argv=['x']
import install
from game import Server
from release import Release
r=Release.named('0.8.0'); s=Server('l8',25600,'4500M')
M=[pathlib.Path('/tmp/vs')/n for n in ('villagespawnpoint-1.20.1-6.1.jar','collective-1.20.1-9.8.jar')]
def spawn():
    b=gzip.decompress((s.dir/'world/level.dat').read_bytes()); o=[]
    for k in (b'SpawnX',b'SpawnY',b'SpawnZ'):
        i=b.index(k)+6; o.append(struct.unpack('>i',b[i:i+4])[0])
    return o
def run(tag,mods,seed=None):
    s.put(r)
    for m in M:
        if mods: shutil.copy(m,s.dir/'mods')
    if seed is not None:
        s.new_world(); p=s.dir/'server.properties'; p.write_text(re.sub(r'level-seed=.*',f'level-seed={seed}',p.read_text()))
    t=time.time(); s.start(600); up=time.time()-t
    s.do('save-all flush'); time.sleep(1)
    x,y,z=[int(float(v)) for v in (spawn())]
    log=s.text(); ln=[l[:160] for l in log.splitlines() if 'Village Spawn' in l or 'illage found' in l]
    print('   data',s.do('data get storage x y')[:60]) if 0 else None
    s.do(f'forceload add {x-16} {z-16} {x+16} {z+16}'); time.sleep(3)
    near=s.do(f'execute positioned {x} {y} {z} run locate structure #minecraft:village')
    vill=s.do(f'execute positioned {x} {y} {z} if entity @e[type=villager,distance=..100]')
    print(tag,'| start %.0fs'%up,'| spawn',x,y,z,'|',near[:200],'| villagers:',vill,'|',s.troubles(),s.freezes(5),flush=True)
    for l in ln: print('   ',l,flush=True)
    s.do('save-all flush'); s.stop()
install.install()
for sd in (1,2,3,20261224): run(f'new {sd} + mod',True,sd)
