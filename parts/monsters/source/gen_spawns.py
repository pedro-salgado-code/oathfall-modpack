"""python3 -I gen_spawns.py <spawns dump> <biome groups json> <Threateningly Mobs jar> <datapack folder>"""
import collections, gzip, json, os, re, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tables import BANNED, ROOM_SWAPS, DARK_FOREST, SPAWNS, SPREAD

NORMAL_TOTAL = 400
STEPS = (0.1, 0.25, 0.5, 0.75, 1.0)

def write(root, path, data):
    p = os.path.join(root, "data", path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        json.dump(data, f, indent=1)

def own_totals(dump):
    """Weight of the monsters a biome has without Threateningly Mobs and without slimes (slime chunks only)."""
    totals = {}
    for line in open(dump):
        _, biome, category, rest = line.strip().split("|", 3)
        if category == "MONSTER":
            rows = [e.split("=") for e in rest.split(",") if e]
            totals[biome] = sum(int(r[1]) for r in rows if not r[0].startswith("threateningly_mobs:") and r[0] != "minecraft:slime")
    return totals

def main(dump, groups_file, jar, out):
    groups, totals = json.load(open(groups_file)), own_totals(dump)
    z = zipfile.ZipFile(jar)
    for name in z.namelist():
        m = re.match(r"data/threateningly_mobs/forge/biome_modifier/(.+)\.json$", name)
        if not m: continue
        d = json.loads(z.read(name))
        s = d.get("spawners")
        if not s: continue
        ids = {e["type"] for e in (s if isinstance(s, list) else [s])}
        if ids & set(BANNED) or ids & {m for tiers in SPAWNS.values() for t in tiers.values() for m in t} and m[1] != "nibbler_biome_modifier":
            write(out, f"threateningly_mobs/forge/biome_modifier/{m[1]}.json", {"type": "forge:none"})
    for name, (spacing, separation) in SPREAD.items():
        path = f"threateningly_mobs/worldgen/structure_set/{name}.json"
        d = json.loads(z.read("data/" + path))
        d["placement"].update(spacing=spacing, separation=separation)
        write(out, path, d)
    for room, (old, new) in ROOM_SWAPS.items():
        path = f"threateningly_mobs/structures/{room}.nbt"
        raw = gzip.decompress(z.read("data/" + path))
        tag = lambda s: len(s).to_bytes(2, "big") + s.encode()
        assert tag(old) in raw
        p = os.path.join(out, "data", path)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(gzip.compress(raw.replace(tag(old), tag(new)), mtime=0))
    write(out, "threateningly_mobs/advancements/icebroodmother_defeat.json",
          {"criteria": {"never": {"trigger": "minecraft:impossible"}}})
    buckets = collections.defaultdict(list)
    for group, biomes in groups.items():
        for b in biomes:
            step = min(STEPS, key=lambda s: abs(s - totals[b] / NORMAL_TOTAL))
            buckets[group, step].append(b)
    buckets["dark_forest", 1.0] = DARK_FOREST
    for (group, step), biomes in sorted(buckets.items()):
        tag = f"monsters/{group}_{int(step * 100)}"
        write(out, f"rpgpack_monsters/tags/worldgen/biome/{tag}.json", {"replace": False, "values": [{"id": b, "required": False} for b in sorted(biomes)]})
        rows = [{"type": e, "weight": max(1, round(w * step)), "minCount": lo, "maxCount": hi}
                for tier in SPAWNS[group].values() for e, (w, lo, hi) in tier.items()]
        write(out, f"rpgpack_monsters/forge/biome_modifier/{tag}.json", {"type": "forge:add_spawns", "biomes": f"#rpgpack_monsters:{tag}", "spawners": rows})
        print(tag, len(biomes), "biomes")
    write(out, "minecraft/worldgen/structure_set/nether_complexes.json", {
        "structures": [{"structure": "minecraft:bastion_remnant", "weight": 1}],
        "placement": {"type": "minecraft:random_spread", "spacing": 27, "separation": 15, "salt": 30084232,
                      "exclusion_zone": {"other_set": "incendium:greater_structures", "chunk_count": 8}}})
    with open(os.path.join(out, "pack.mcmeta"), "w") as f:
        json.dump({"pack": {"pack_format": 15, "description": "Monster mix, bastions and dungeon spawners"}}, f)

main(*sys.argv[1:])
