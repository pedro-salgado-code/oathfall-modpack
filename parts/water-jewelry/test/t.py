import sys, time, json, pathlib, collections, re
sys.path.insert(0, "/tmp/verify")
from game import Rcon
K = pathlib.Path("/tmp/verify-run/water/kubejs/wp.json"); R = Rcon(25601)
def do(c): return R.send(2, c)
def ask(q):
    K.unlink(missing_ok=True); out = do("wp " + q)
    return json.loads(K.read_text()) if K.exists() else out
