exec(open("h.py").read())
e = json.load(open("expect.json")); a = it("count")
r = it("rest"); b = it("count")
tot = lambda x, k: x["inv"].get(k, 0) + x["ground"].get(k, 0)
want = dict(e["excluded"])
for k, v in r["gave"].items(): want[k] = want.get(k, 0) + v
print("claimed one by one", r["claimed"], "choices", r["choices"])
print("missing", {k: (v, tot(b, k) - tot(a, k)) for k, v in want.items() if tot(b, k) - tot(a, k) < v}, "expected", sum(want.values()), "got", sum(tot(b, k) - tot(a, k) for k in set(b["ground"])))
print("unclaimed", it("expect")["unclaimed"], "ground stacks", b["entities"], sum(b["ground"].values()), "maxAge", b["maxAge"])
