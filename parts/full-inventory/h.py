import sys, json, os, pathlib
sys.path.insert(0, "/tmp/verify")
from game import Server, Rcon
from client import Client
from player_checks import ANN
s = Server("inv"); s.rcon = Rcon(25601)
c = Client("ann", ANN, 91)
def it(op):
    f = s.dir / "kubejs/invtest.json"; f.unlink(missing_ok=True)
    said = s.do(f"invtest {op}")
    if not f.exists(): raise RuntimeError(said)
    r = json.loads(f.read_text())
    if "error" in r: raise RuntimeError(r["error"])
    return r
