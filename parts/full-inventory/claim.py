import time
exec(open("h.py").read())
c.click(835, 17); time.sleep(20)
a = it("count"); json.dump(a, open("after.json", "w"), indent=1)
e = json.load(open("expect.json")); json.dump(it("expect"), open("expect2.json","w"))
open("t0", "w").write(str(time.time()))
def report(a, want):
    missing = {k: (v, a["inv"].get(k, 0) + a["ground"].get(k, 0)) for k, v in want.items() if a["inv"].get(k, 0) + a["ground"].get(k, 0) < v}
    return missing
print("ground stacks", a["entities"], "items on ground", sum(a["ground"].values()), "maxAge", a["maxAge"])
print("backpack", a["inv"])
print("missing", report(a, e["all"]), "of", sum(e["all"].values()), "item kinds", len(e["all"]))
print("unclaimed left", json.load(open("expect2.json"))["unclaimed"])
c.x("key", "Escape"); time.sleep(1); c.x("key", "Escape"); time.sleep(6); c.picture("a")
