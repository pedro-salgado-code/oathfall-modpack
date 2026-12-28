"""Writes srg2moj.tsrg and moj2srg.tsrg from the name lists that the Forge installer left behind."""
import re, sys
L, out = sys.argv[1:3]
V = "1.20.1-20230612.114412"
merged = f"{L}/de/oceanlabs/mcp/mcp_config/{V}/mcp_config-{V}-mappings-merged.txt"
moj = f"{L}/net/minecraft/client/{V}/client-{V}-mappings.txt"
PRIM = dict(void="V", int="I", long="J", float="F", double="D", boolean="Z", byte="B", char="C", short="S")
def desc(t):
    n = t.count("[]"); t = t.replace("[]", "")
    return "[" * n + (PRIM.get(t) or f"L{t.replace('.', '/')};")
names, cls = {}, None
for l in open(moj):
    if l.startswith("#"): continue
    if not l.startswith(" "):
        cls = l.split(" -> ")[0].replace(".", "/"); names[cls] = {}
        continue
    left, obf = l.strip().split(" -> ")
    m = re.match(r"(?:\d+:\d+:)?(\S+) ([^\s(]+)(?:\((.*)\))?", left)
    ret, name, args = m.groups()
    if args is None: names[cls][("f", obf)] = name
    else: names[cls][("m", obf, "(" + "".join(desc(a) for a in args.split(",") if a) + ")" + desc(ret))] = name
lines = open(merged).read().split("\n")
obf2cls = {}
for l in lines:
    if l and not l.startswith(("\t", "tsrg2")):
        p = l.split(" "); obf2cls[p[0]] = p[1]
def d2(d): return re.sub(r"L([^;]+);", lambda m: f"L{obf2cls.get(m[1], m[1])};", d)
a, b, cls = [], [], None
for l in lines:
    if not l or l.startswith("tsrg2"): continue
    if not l.startswith("\t"):
        cls = l.split(" ")[1]; a.append(f"{cls} {cls}"); b.append(f"{cls} {cls}"); continue
    if l.startswith("\t\t"): continue
    p = l.strip().split(" ")
    if len(p) >= 3 and p[1].startswith("("):
        name = names.get(cls, {}).get(("m", p[0], d2(p[1])))
        if name and name != p[2]: a.append(f"\t{p[2]} {d2(p[1])} {name}"); b.append(f"\t{name} {d2(p[1])} {p[2]}")
    else:
        srg = p[-1] if not p[-1].isdigit() else p[1]
        name = names.get(cls, {}).get(("f", p[0]))
        if name and name != srg: a.append(f"\t{srg} {name}"); b.append(f"\t{name} {srg}")
open(f"{out}/srg2moj.tsrg", "w").write("\n".join(a) + "\n"); open(f"{out}/moj2srg.tsrg", "w").write("\n".join(b) + "\n")
print(len(a), "lines")
