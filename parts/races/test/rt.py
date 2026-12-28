import sys,shutil; sys.path.insert(0,'/tmp/verify')
from game import *; from release import Release
name,port,new=sys.argv[1],int(sys.argv[2]),sys.argv[3]=='new'
s=Server(name,port,'4000M')
if not (s.dir/'mods').exists(): s.put(Release.named('0.6.2'))
elif new and not (s.dir/'mods/oathfall-races-1.0.0.jar').exists(): print('existing world, old setting:',[l.strip() for l in open(s.dir/'config/elementary_races-common.toml') if 'elfForestStepDurationSeconds =' in l])
shutil.copy('/tmp/tm/racetest.jar',s.dir/'mods')
if new:
    shutil.copytree('/tmp/part/config',s.dir/'config',dirs_exist_ok=True); shutil.copy('/tmp/part/mods/oathfall-races-1.0.0.jar',s.dir/'mods')
(s.dir/'racetest').touch(); a=s.dir/'racetest-answer.json'; a.unlink(missing_ok=True)
s.start(300); e=time.time()+100
while not a.exists() and time.time()<e: time.sleep(1)
time.sleep(1); t=s.text(); print(name,'answer',a.exists(),s.troubles()); print('\n'.join([l for l in t.splitlines() if 'oathfall' in l.lower() or 'racetest' in l.lower() or 'orrecting' in l and 'elementary_races-common' in l][:15])[:3000])
s.p.kill() if '--kill' in sys.argv else s.stop()
if a.exists(): shutil.copy(a,f'/tmp/w/{name}.json')
