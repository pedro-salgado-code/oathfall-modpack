#!/usr/bin/env python3
"""Runs a release on a real server: new world, numbers, restart. About 15 minutes, 6 GB of memory.
usage: server_checks.py <version> [port]        (use another port to test two versions at once)
Logs stay in /tmp/verify-run/world-<version>/. Exit code 1 when anything fails."""
import ast, json, pathlib, re, sys, time
import install
from game import Server, need_memory
from release import Release

PACK = pathlib.Path("/mnt/project-files/modpack")
IDLE = 45          # seconds of doing nothing after a start: a mod that freezes the server shows up here
FREEZE = 8         # seconds a waiting server may stand still
BUILT = 24         # nearest places per dimension whose land is finished before the restart: only finished places were ever forgotten
ROLLS = 150        # per chest or boss list


def plan(name):
    return json.loads((PACK / name).read_text())


def places(release):
    text = release.read(release.server, "kubejs/server_scripts/quest_compass.js").decode()
    return json.JSONDecoder().raw_decode(text[text.index("{"):])[0]


def find_all(server, wanted):
    out = {}
    for key, p in wanted:
        hit = server.ask("find", dim=p["dim"], ids=p["ids"])
        out[key] = hit
    return out


def build_land(server, wanted, found):
    near = []
    for dim in {wanted[k]["dim"] for k in found}:
        near += sorted((k for k in found if wanted[k]["dim"] == dim), key=lambda k: found[k]["x"] ** 2 + found[k]["z"] ** 2)[:BUILT]
    ask = [dict(dim=wanted[k]["dim"], x=found[k]["x"], z=found[k]["z"]) for k in near]
    server.ask("build", places=ask, first=True)
    end = time.time() + 420
    while (done := server.ask("build", places=ask)) < len(near):
        if time.time() > end:
            return [f"only {done} of {len(near)} places were built in 7 minutes"]
        time.sleep(3)
    server.ask("build", places=ask, last=True)   # or the server keeps building while it should stop
    return []


def idle(server):
    before = len(server.freezes(FREEZE))
    server.do("list")
    time.sleep(1)
    before = len(server.freezes(FREEZE))
    time.sleep(IDLE)
    return [f"the server stood still for {s:.0f} s while nothing happened" for s in server.freezes(FREEZE)[before:]]


def boss_strength(server):
    acts = plan("balance/acts.json")
    want = {}
    for act, bosses in acts["bosses"].items():
        hit = acts["tiers"][act]["hit"]
        for b, (hp, dmg) in bosses.items():
            health = acts.get("health", {}).get(b, acts["tiers"][act]["health"])
            want[b] = (hp * min(2.5, max(1, health / hp)), dmg * min(2.2, max(1, hit / dmg)) if dmg else None)
    got = server.ask("bosses", ids=list(want))
    for b, (health, damage) in want.items():
        g = got[b]
        if "error" in g:
            yield f"{b} cannot be spawned: {g['error']}"
            continue
        if abs(g["health"] - health) > health * 0.02:
            yield f"{b} has {g['health']:.0f} health, the plan says {health:.0f}"
        if damage and g["damage"] and abs(g["damage"] - damage) > damage * 0.02:
            yield f"{b} hits for {g['damage']:.1f}, the plan says {damage:.1f}"


def loot_by_act(server, release):
    tags = json.loads(release.read(release.server, "config/rpg_series/tag_cache.json"))["cache"]
    earliest = {}  # item -> first act (and only at the gate boss, when .5) it may appear in
    for tag, act in (("loot_tier/tier_2_weapons", 1.5), ("loot_tier/tier_2_armors", 1.5), ("loot_tier/tier_3_weapons", 3.5), ("loot_tier/tier_3_armors", 3.5),
                     ("loot_tier/tier_5_weapons", 5), ("loot_tier/tier_5_armors", 5), ("loot_theme/aether", 3)):
        for i in tags["rpg_series:" + tag]:
            earliest[i] = act
    earliest |= {i: 4 for i in server.ask("uniques")}
    gear = set(earliest) | {i for t in ("tier_0_weapons", "tier_1_weapons", "tier_1_armors") for i in tags["rpg_series:loot_tier/" + t]}
    lists = plan("parts/loot/table-acts.json")
    names = list(lists)
    for n in range(0, len(names), 40):
        for name, got in server.ask("loot", tables=names[n:n + 40], rolls=ROLLS).items():
            act, kind = lists[name]["act"], lists[name]["kind"]
            if got == {"missing": 1}:
                yield f"{name} is in parts/loot/table-acts.json but not in this version"
                continue
            early = [i for i in got if earliest.get(i, 0) > act + (0.5 if kind == "gate" else 0)]
            if early:
                yield f"{name} (act {act} {kind}) gives {', '.join(sorted(early)[:3])} too early"
            if kind in ("boss", "gate", "treasure") and not gear & set(got) and not gear & set(server.ask("loot", tables=[name], rolls=1000)[name]):
                yield f"{name} (act {act} {kind}) gives no class gear"


def item_numbers(server, release):
    base = "config/openloader/data/"
    armor = json.loads(release.read(release.server, base + "rpgpack/data/rpgpack/item_attributes/armor.json"))
    ask = [dict(id=i, slot=s) for i, d in armor.items() for s in d["equipment_slots"]]
    got = server.ask("bonuses", items=ask)
    for i, d in armor.items():
        for slot, bonuses in d["equipment_slots"].items():
            have = got[f"{i}/{slot}"]
            for b in bonuses:
                if not any(a == b["attribute"] and op.lower() == b["operation"] and abs(v - b["amount"]) < 0.002 for a, op, v in have):
                    yield f"{i} lacks its bonus {b['attribute']} {b['amount']:+.0%}"
    limits = ast.literal_eval(re.search(r"^WEAPON_DPS = (\{.*?\})", (PACK / "parts/loot/gen_loot.py").read_text(), re.S | re.M)[1])
    changed = json.loads(release.read(release.server, base + "loot/data/rpgpack/item_attributes/weapons.json"))
    held = {i: limits[i.split(":")[1]] for i in changed if i.split(":")[1] in limits}
    got = server.ask("bonuses", items=[dict(id=i, slot="mainhand") for i in held])
    for i, limit in held.items():
        total = lambda n: sum(v for a, op, v in got[f"{i}/mainhand"] if a == "minecraft:generic." + n and op == "ADDITION")
        dps = (1 + total("attack_damage")) * (4 + total("attack_speed"))
        if dps > limit * 1.05:
            yield f"{i} deals {dps:.1f} damage per second, the plan allows {limit}"


def main(version, port=25600):
    need_memory(6)
    install.install()
    release, results, t0 = Release.named(version), {}, time.time()

    def report(name, problems):
        results[name] = list(problems)
        print("FAIL" if results[name] else "ok  ", name, f"({time.time() - t0:.0f} s)")
        for p in results[name][:15]:
            print("       -", p)
        if len(results[name]) > 15:
            print(f"       - and {len(results[name]) - 15} more")
        sys.stdout.flush()

    s = Server(f"world-{version}", int(port))
    s.new_world()
    s.put(release)
    try:
        s.start()
        report("A new world starts", s.troubles())
        report("A waiting server does not freeze", idle(s))
        report("Bosses are as strong as planned", boss_strength(s))
        report("Loot fits its act, on the very first start", loot_by_act(s, release))
        report("Armor bonuses and weapon limits work", item_numbers(s, release))
        wanted = places(release)
        before = find_all(s, wanted.items())
        report(f"All {len(wanted)} mission places exist", [f"no {k} within 1,600 blocks" for k, hit in before.items() if not hit or "missing" in hit])
        found = {k: h for k, h in before.items() if h and "missing" not in h}
        # The order matters: places are planned in one session, built in the next, and forgotten in the one after.
        s.stop()
        s.start()
        report("The world starts again", s.troubles() + idle(s))
        report("The land around the nearest places gets built", build_land(s, wanted, found))
        # Two places too close together: the game drops one while the land is built. That is wanted, so the list is made after it.
        found = {k: h for k, h in find_all(s, [(k, wanted[k]) for k in found]).items() if h}
        s.stop()
        s.start()
        after = find_all(s, reversed([(k, wanted[k]) for k in found]))
        report("Every place is still there after a restart", [f"{k} was at {found[k]['x']}, {found[k]['z']} and is gone from there" for k in found
               if after[k] != found[k] or not s.ask("record", dim=wanted[k]["dim"], **{q: found[k][q] for q in ("x", "z", "id")})])
        s.stop()
        report("The server stops by itself", s.troubles())
    finally:
        s.kill()
    failed = sum(map(bool, results.values()))
    print(f"{version}: {len(results) - failed} of {len(results)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    sys.exit(main(*sys.argv[1:]))
