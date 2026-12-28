import sys,time,subprocess,os
sys.dont_write_bytecode=True
sys.path.insert(0,'/tmp/verify')
from client import Client
from game import Rcon,RUN
c=Client.__new__(Client); c.dir=RUN/"ann"; c.player="TesterAnn"; c.display=":91"; c.env={**os.environ,"DISPLAY":":91"}; c.p=None
r=Rcon(25601); do=lambda x:r.send(2,x)
