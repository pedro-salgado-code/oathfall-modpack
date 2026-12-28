#!/usr/bin/env python3
"""The Druids mod jar ships its camp, loot and recipes in Minecraft 1.21 folders and formats, so 1.20.1 reads none of them.
Writes a data pack with 1.20.1 copies of them.   usage: python3 -I build.py <druids.jar> <output folder>"""
import gzip, json, pathlib, shutil, struct, sys, zipfile

jar, out = zipfile.ZipFile(sys.argv[1]), pathlib.Path(sys.argv[2])
shutil.rmtree(out, ignore_errors=True)


def write(path, data):
    (out / path).parent.mkdir(parents=True, exist_ok=True)
    (out / path).write_bytes(data if isinstance(data, bytes) else (json.dumps(data, indent=1) + "\n").encode())


# ---- NBT, keeping the tag types so the file can be written back
SIMPLE = {1: ">b", 2: ">h", 3: ">i", 4: ">q", 5: ">f", 6: ">d"}
ARRAYS = {7: 1, 11: 4, 12: 8}


def read(b, p, t):
    if t in SIMPLE:
        return struct.unpack_from(SIMPLE[t], b, p)[0], p + struct.calcsize(SIMPLE[t])
    if t in ARRAYS:
        end = p + 4 + struct.unpack_from(">i", b, p)[0] * ARRAYS[t]
        return b[p:end], end
    if t == 8:
        n = struct.unpack_from(">H", b, p)[0]
        return b[p + 2:p + 2 + n].decode(), p + 2 + n
    if t == 9:
        kind, n, p, items = b[p], struct.unpack_from(">i", b, p + 1)[0], p + 5, []
        for _ in range(n):
            v, p = read(b, p, kind)
            items.append(v)
        return (kind, items), p
    d = {}
    while True:
        kind, p = b[p], p + 1
        if not kind:
            return d, p
        name, p = read(b, p, 8)
        v, p = read(b, p, kind)
        d[name] = [kind, v]


def pack(t, v):
    if t in SIMPLE:
        return struct.pack(SIMPLE[t], v)
    if t in ARRAYS:
        return v
    if t == 8:
        return struct.pack(">H", len(v.encode())) + v.encode()
    if t == 9:
        return struct.pack(">bi", v[0], len(v[1])) + b"".join(pack(v[0], x) for x in v[1])
    return b"".join(bytes([k]) + pack(8, n) + pack(k, x) for n, (k, x) in v.items()) + b"\0"


raw = gzip.decompress(jar.read("data/druids/structure/druid_camp.nbt"))
root = read(raw, 3, 10)[0]
root["DataVersion"][1] = 3465
for block in root["palette"][1][1]:
    if block["Name"][1] == "minecraft:short_grass":
        block["Name"][1] = "minecraft:grass"          # its name before 1.20.3
root["entities"][1] = (root["entities"][1][0], [])     # one item frame, written in the 1.21 item format
write("data/druids/structures/druid_camp.nbt", gzip.compress(b"\x0a\0\0" + pack(10, root), mtime=0))

# ---- camp chests
chest = json.loads(jar.read("data/druids/loot_table/chests/druid_camp_loot.json"))
chest["pools"][0]["entries"] = [{"type": "minecraft:item", "name": "spell_engine:spell_scroll", "functions": [
    {"function": "spell_engine:spell_bind_randomly", "pool": "#druids:spell_scroll/nature", "tier": {"min": 1, "max": 2}, "count": 1}]}]
write("data/druids/loot_tables/chests/druid_camp_loot.json", chest)

# ---- recipes and their recipe-book unlocks
TAGS = {"c:seeds": "forge:seeds", "c:rods/wooden": "forge:rods/wooden"}


def old_tags(x):
    if isinstance(x, dict):
        return {k: TAGS.get(v, v) if k == "tag" else old_tags(v) for k, v in x.items()}
    return [old_tags(v) for v in x] if isinstance(x, list) else x


for name in jar.namelist():
    if not name.endswith(".json"):
        continue
    if name.startswith("data/druids/recipe/"):
        r = old_tags(json.loads(jar.read(name)))
        res = r["result"]
        if r["type"].split(":")[1] in ("smelting", "blasting"):
            r["result"] = res["id"]
        else:
            r["result"] = {"item": res["id"], **({"count": res["count"]} if "count" in res else {})}
        write(name.replace("/recipe/", "/recipes/"), r)
    if name.startswith("data/druids/advancement/recipes/"):
        a = json.loads(jar.read(name))
        for c in a["criteria"].values():
            for item in c.get("conditions", {}).get("items", []):
                if isinstance(item.get("items"), str):
                    v = item.pop("items")
                    item.update({"tag": TAGS.get(v[1:], v[1:])} if v.startswith("#") else {"items": [v]})
        write(name.replace("/advancement/", "/advancements/"), a)

write("pack.mcmeta", {"pack": {"pack_format": 15, "description": "Druid camp and druid recipes for 1.20.1"}})
