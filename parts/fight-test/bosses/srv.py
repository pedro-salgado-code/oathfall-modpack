"""keeps a server up. usage: srv.py a|b ; talk with rc.py"""
import sys; sys.path.insert(0,'/tmp/verify')
import game
n=sys.argv[1]; s=game.Server(n,dict(a=25600,b=25700)[n],"3400M"); s.starts=9
s.start(); print("UP",flush=True); s.p.wait()
