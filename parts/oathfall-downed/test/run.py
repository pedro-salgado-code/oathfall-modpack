import sys, json, time, pathlib
sys.path.insert(0, "/tmp/verify")
import game
port, name, lanes, *jobs = sys.argv[1:]
if jobs[0].startswith("@"): jobs = open(jobs[0][1:]).read().split()
d = game.RUN/name/"downed-test"; d.mkdir(exist_ok=True); r = d/"results.json"; r.unlink(missing_ok=True)
(d/"jobs.json").write_text(json.dumps(dict(lanes=int(lanes), jobs=jobs)))
R = game.Rcon(int(port)+1); R.send(2, "dn run"); end=time.time()+540
while not r.exists() and time.time()<end: time.sleep(1)
time.sleep(.5)
out = json.loads(r.read_text()) if r.exists() else sys.exit("no result")
pathlib.Path(f"/tmp/w/res-{name}-{int(time.time())}.json").write_text(json.dumps(out))
print(f"{'monster':44}{'hitBefore':>9}|{'huntDown':>9}{'last':>5}{'tried':>6}{'landed':>7}{'moved':>6}|{'huntFriend':>10}{'hitFr':>6}|{'huntAfter':>9}  notes")
for o in sorted(out, key=lambda o:o['job']):
    g=lambda k:o.get(k,0)
    print(f"{o['job']:44}{g('0.hitA'):>9}|{g('1.huntA'):>9}{g('1.lastHuntA'):>5}{g('1.triedA'):>6}{g('1.hitA'):>7}{g('moved'):>6}|{g('1.huntB'):>10}{g('1.hitB'):>6}|{g('2.huntA'):>9}  "
      + " ".join(f"{k}={o[k]}" for k in ("error","down","stillDown","mobAlive","effects","0.forced") if k in o and o[k] not in (True,"[]")))
