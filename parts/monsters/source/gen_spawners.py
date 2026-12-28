"""python3 -I gen_spawners.py <mods folder> <datapack folder> [acts.json]"""
import glob, json, os, re, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nbt import spawner_mobs
from tables import CHANCE, MIX, NETHER, OVERWORLD_ONLY, PLACES, YUNG

ACTS = "/mnt/project-files/modpack/balance/acts.json"

def rule(mob, act, chance, nether, keep):
    rows = {m: w for m, (w, first) in MIX[mob].items() if first <= act and not (nether and m in OVERWORLD_ONLY)}
    if keep: rows[mob] = 2 * max(rows.values())
    dark = {"block_light_limit": {"min_inclusive": 0, "max_inclusive": 11}, "sky_light_limit": {"min_inclusive": 0, "max_inclusive": 15}}
    potentials = [{"weight": w, "data": {"entity": {"id": m}, "custom_spawn_rules": dark}} for m, w in rows.items()]
    return {"processor_type": "minecraft:rule", "rules": [{
        "input_predicate": {"predicate_type": "minecraft:random_block_match", "block": "minecraft:spawner", "probability": chance},
        "location_predicate": {"predicate_type": "minecraft:always_true"},
        "output_state": {"Name": "minecraft:spawner"},
        "block_entity_modifier": {"type": "minecraft:append_static", "data": {"SpawnPotentials": potentials}}}]}

def elements(pool):
    todo = [e["element"] for e in pool.get("elements", [])]
    while todo:
        e = todo.pop()
        if "location" in e: yield e
        todo += e.get("elements", [])

def main(mods, out, acts=ACTS):
    act_of = {s: int(a) for a, names in json.load(open(acts))["structures"].items() for s in names}
    templates, pools, processors = {}, {}, {}
    for jar in glob.glob(os.path.join(mods, "*.jar")):
        z = zipfile.ZipFile(jar)
        for name in z.namelist():
            if m := re.match(r"data/([^/]+)/structures/(.+)\.nbt$", name):
                key = f"{m[1]}:{m[2]}"
                if key.startswith(("dungeons_arise:", *PLACES)):
                    if mobs := spawner_mobs(z.read(name)): templates[key] = mobs
            elif m := re.match(r"data/([^/]+)/worldgen/(template_pool|processor_list)/(.+)\.json$", name):
                try: data = json.loads(z.read(name))
                except ValueError: continue  # commented JSON of mods we do not touch
                (pools if m[2] == "template_pool" else processors)[f"{m[1]}:{m[3]}"] = data

    def write(kind, key, data):
        ns, path = key.split(":")
        p = os.path.join(out, "data", ns, "worldgen", kind, path + ".json")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        json.dump(data, open(p, "w"), indent=1)

    def act(template):
        if template.startswith("dungeons_arise:"):
            folder = template.split("/")[0].replace("mushroom_village_old", "mushroom_village")
            return act_of.get(folder)
        return next(a for p, a in PLACES.items() if template.startswith(p))

    changed, untouched = [], []
    for key, pool in pools.items():
        hit = False
        for e in elements(pool):
            t = e["location"]
            mobs = set(templates.get(t, ()))
            if not mobs: continue
            if len(mobs) > 1 or not mobs <= MIX.keys() or act(t) is None:
                # one rule covers the whole template, so mixed ones are skipped, except the all-Nether bastion rooms
                if not (t.startswith("grand_bastions:") and mobs & MIX.keys()):
                    untouched.append((t, sorted(mobs), act(t))); continue
            mob = "minecraft:piglin" if "minecraft:piglin" in mobs else sorted(mobs)[0]
            p = e.get("processors", "minecraft:empty")
            if isinstance(p, str): p = processors.get(p, {"processors": []}) if p != "minecraft:empty" else {"processors": []}
            p = p if isinstance(p, list) else p["processors"]
            e["processors"] = {"processors": [*p, rule(mob, act(t), CHANCE, t.startswith(NETHER), False)]}
            hit = True; changed.append((t, mob, act(t)))
        if hit: write("template_pool", key, pool)
    for name, (mob, a, chance) in YUNG.items():
        key = "betterdungeons:" + name
        data = processors[key]
        data["processors"].append(rule(mob, a, chance, "nether" in name, True))
        write("processor_list", key, data)
    print(len(changed), "templates and", len(YUNG), "lists changed")
    for t in sorted(untouched): print("left alone", *t)

main(*sys.argv[1:])
