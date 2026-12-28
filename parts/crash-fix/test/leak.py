import sys,time,shutil,subprocess,re,os
sys.path.insert(0,'/tmp/verify')
from game import Server; from release import Release
name,port,mins,extra=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4:]
s=Server(name,port,'6G'); s.new_world(); s.put(Release.named('0.9.0'))
P='/mnt/project-files/modpack/parts/'
for j in ['/tmp/out/oathfall-stable-1.0.0.jar',P+'pregen/mods/Chunky-1.3.146.jar']+[e for e in extra if e.endswith('.jar')]: shutil.copy(j,s.dir/'mods')
if 'nopause' in extra:
    f=s.dir/'config/hordes-common.toml'; f.write_text(f.read_text().replace('pauseEventServer = true','pauseEventServer = false'))
try:
    s.start(); print('up',flush=True)
    for c in ['chunky quiet 30','chunky world overworld','chunky spawn','chunky radius 2500','chunky start']: s.do(c)
    t=time.time(); n=0
    while time.time()-t<mins*60 and s.p.poll() is None:
        time.sleep(0)
        time.sleep(60); n+=1
        h=subprocess.run(['/usr/lib/jvm/java-17-openjdk-amd64/bin/jmap','-histo:live',str(s.p.pid)],capture_output=True,text=True).stdout
        (s.dir/f'histo-{n}.txt').write_text(h)
        prog=re.findall(r'Task running for.*',s.text())[-1:]
        print(round(time.time()-t),'live MB',int(h.strip().splitlines()[-1].split()[2])//2**20,prog,flush=True)
finally: s.kill()
