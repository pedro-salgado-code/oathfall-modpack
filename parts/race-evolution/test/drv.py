import sys,json,shutil,time,zipfile; sys.path.insert(0,'/tmp/verify')
from game import *; from release import Release; from client import Client
R=Release.named('0.9.3'); s=Server('evo',25700,'4500M'); c=Client('evoc','TesterAnn',95,'3500M')
def ev(q):
    f=s.dir/'kubejs/evo.json'; f.unlink(missing_ok=True); r=s.do('evo '+q); return json.loads(f.read_text()) if f.exists() else r
def join(t=300):
    e=time.time()+t; n0=s.text().count('TesterAnn joined the game')
    c.start(s.port)
    while time.time()<e and s.text().count('TesterAnn joined the game')==n0: time.sleep(1)
    time.sleep(15); print('joined',s.text().count('TesterAnn joined the game')>n0)
def shot(n): print(c.picture(n))
