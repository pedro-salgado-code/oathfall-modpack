from t import *
tables = json.load(open("/tmp/s/tb.json")); tables.pop("tier_1_relics", None); n = collections.Counter(); rolls = 0
new = re.compile("aquamarine|peridot|_(?:water|air|earth|nature)_")
for tier, ts in tables.items():
    stop = time.time() + 10
    while time.time() < stop:
        rolls += 1; do("data remove block 0 250 0 Items"); do(f"loot replace block 0 250 0 container.0 loot {ts[rolls % len(ts)]}")
        for m in re.findall(r'id: "((?:jewelry|relics_rpgs):[^"]+)"', do("data get block 0 250 0 Items")): n[m] += 1
L = json.load(open("/tmp/verify-run/water/config/rpg_series/tag_cache.json"))["cache"]
want = [i for v in L.values() for i in v if new.search(i)]
print(rolls, "rolls", {i: n[i] for i in sorted(set(want))}); print("fire pair for comparison", n["jewelry:topaz_ring"], n["jewelry:unique_fire_ring"], n["relics_rpgs:medium_proc_fire_power"])
v = collections.Counter()
for k in range(400):
    do("data remove block 0 250 0 Items"); do("loot replace block 0 250 0 container.0 loot jewelry:blocks/gem_vein")
    for m in re.findall(r'id: "([^"]+)"', do("data get block 0 250 0 Items")): v[m] += 1
print("veins", dict(v))
for l in (4, 5):
    j = collections.Counter()
    for k in range(40):
        do(f'summon minecraft:villager 0 251 0 {{NoAI:1b,Tags:["j"],VillagerData:{{profession:"jewelry:jeweler",level:{l},type:"minecraft:plains"}}}}')
        for a, b in re.findall(r'buy: \{id: "minecraft:emerald", Count: (\d+)b.*?sell: \{id: "([^"]+)"', do("data get entity @e[tag=j,limit=1] Offers")): j[f"{b} {a}"] += 1
        do("kill @e[tag=j]")
    print("jeweler", l, {k: c for k, c in j.items() if new.search(k)}, "of", sum(j.values()))
for g in ("aquamarine", "peridot"):
    print([do(f"recipe give Ann {r}").strip() for r in (f"jewelry:{g}_ring", f"jewelry:{g}_necklace", f"jewelry:netherite_{g}_ring", f"jewelry:netherite_{g}_necklace", f"relics_rpgs:jewel_{g}_figurine")])
