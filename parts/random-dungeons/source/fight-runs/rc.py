import sys; sys.path.insert(0,'/tmp/verify')
from game import Rcon
r=Rcon(25601)
for c in sys.argv[1:]: print('>',c,'\n ',r.send(2,c)[:1500])
