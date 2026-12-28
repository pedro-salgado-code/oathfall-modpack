import sys, time, subprocess, os
sys.path.insert(0, "/tmp/verify")
from game import Rcon
R = Rcon(25601)
def do(*cs):
    out=[R.send(2,c) for c in cs]; return out[-1]
env={**os.environ,"DISPLAY":":91"}
def x(*a): subprocess.run(["xdotool",*map(str,a)],env=env,check=True,capture_output=True)
def pic(n):
    p=f"/tmp/aim/{n}.png"; subprocess.run(["import","-window","root",p],env=env,check=True); return p
