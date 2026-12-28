import sys,time,shutil
sys.path.insert(0,'/tmp/verify')
from game import Server; from release import Release; from client import Client
r=Release.named('0.9.0'); s=Server('join',25620,'4000M'); c=Client('pedro-like','Ann',95,'4G')
s.new_world(); s.put(r); c.put(r); shutil.copy('/tmp/out/oathfall-stable-1.0.0.jar',c.dir/'mods')
t=time.time()
try:
    s.start(); c.start(s.port)
    while 'Ann' not in s.do('list') and c.alive() and time.time()-t<400: time.sleep(3)
    print('joined',s.do('list').strip(),round(time.time()-t)); time.sleep(30)
    print('after 30 s',s.do('list').strip(),'client alive',c.alive(),s.troubles()); c.picture('joined')
    print('mod listed', 'oathfall_stable' in c.log.read_text(errors='replace') or 'oathfall-stable' in c.log.read_text(errors='replace'))
finally: c.stop(); s.kill()
