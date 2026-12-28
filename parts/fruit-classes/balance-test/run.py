#!/usr/bin/env python3
"""Fruit balance on a real server with simulated players. usage:
  run.py setup <release> <overlay> <spmovesets.jar> <fighter.jar>   makes the server folder
  run.py dummy <out.jsonl> [act ...]                                3 minutes on a dummy that cannot die, per fruit and gear
  run.py moves <out.jsonl>                                          each move on its own (act 3 gear)
  run.py boss <out.jsonl> <plan.json>                               real fights, [{"boss":id,"act":n,"fruit":name|null,"kit":"melee"}]
Needs /tmp/verify (a copy of parts/verify) and bossfight.jar from parts/fight-test/bosses."""
import json, shutil, sys, time, re
from pathlib import Path
sys.path.insert(0, "/tmp/verify")
import game, release

MOVES = dict(nowy=7, pyro=7, lectro=6, nebu=6, zyra=6, atsu=6, ope=7, sonna=7, nita=7, vita=6, fryda=6, goddy=7, darky=7)
ACT_MOVES = {1: 3, 2: 5, 3: 7, 4: 7, 5: 7, 6: 7}   # moves earned by the time of that act's bosses
# armor set and weapon a player has when meeting that act's bosses
KITS = {"melee": {1: ("paladins:paladin_armor", "paladins:iron_claymore"), 2: ("rogues:berserker_armor", "paladins:diamond_claymore"),
                  4: ("rogues:netherite_berserker_armor", "paladins:netherite_claymore"), 6: ("armory_rpgs:destroyer_armor", "arsenal:unique_claymore_1")},
        "mage": {1: ("wizards:wizard_robe", "wizards:staff_wizard"), 2: ("wizards:fire_robe", "wizards:staff_fire"),
                 4: ("wizards:netherite_fire_robe", "wizards:staff_netherite_fire"), 6: ("armory_rpgs:scarlet_robe", "arsenal:unique_staff_damage_1")}}
LEVELS = {1: (2, 2), 2: (3, 3), 3: (4, 4), 4: (4, 5), 5: (4, 5), 6: (4, 5)}   # protection, sharpness
NAME = "base"
D = game.RUN / NAME


def setup(version, overlay, *jars):
    server = game.Server(NAME)
    server.put(release.Release.named(version))
    shutil.copytree(overlay, D, dirs_exist_ok=True)
    for jar in (*jars, "/mnt/project-files/modpack/parts/fight-test/bosses/bossfight.jar"):
        shutil.copy(jar, D / "mods")
    (D / "kubejs/server_scripts/chunky_when_empty.js").unlink(missing_ok=True)


def start():
    server = game.Server(NAME, 25600, "6000M")
    game.PROPERTIES.update({"generate-structures": "false"})
    props = {**game.PROPERTIES, "server-port": 25600, "rcon.port": 25601}
    (D / "server.properties").write_text("".join(f"{k}={v}\n" for k, v in props.items()))
    server.new_world()
    server.start(600)
    for rule in ("doMobSpawning false", "doDaylightCycle false", "doWeatherCycle false", "announceAdvancements false", "doImmediateRespawn true"):
        server.do("gamerule " + rule)
    server.do("time set noon")
    return server


def floor(server, x, z, half):
    """A stone floor high above the world, so land, water and caves play no part."""
    server.do(f"forceload add {x - half} {z - half} {x + half} {z + half}")
    server.do(f"fill {x - half} 199 {z - half} {x + half} 199 {z + half} minecraft:stone")


def gear(server, act, kit):
    armor, weapon = KITS[kit][max(a for a in KITS[kit] if a <= act)]
    protection, sharpness = LEVELS[act]
    out = {}
    for slot in ("head", "chest", "legs", "feet", "mainhand"):
        item = weapon if slot == "mainhand" else f"{armor}_{slot}"
        enchant, level = ("sharpness", sharpness) if slot == "mainhand" else ("protection", protection)
        nbt = "" if slot == "mainhand" and kit == "mage" else f'{{Enchantments:[{{id:"minecraft:{enchant}",lvl:{level}s}}]}}'
        answer = server.do(f"scaled {act} {item}{nbt}").strip()
        if not answer.startswith(item.split(":")[0]):
            raise SystemExit(f"no such item {item}: {answer}")
        out[slot] = answer
    return out


def wait(server, names, ticks, wall):
    server.do(f"sprint {ticks}")
    end = time.time() + wall
    while time.time() < end and "running" in server.do("ft status"):
        time.sleep(1)
    for n in names:
        server.do("ft stop " + n)
    server.do("sprint 0")


def result(name):
    f = D / f"fight-test/{name}.json"
    return json.loads(f.read_text()) if f.exists() else None


def start_fighter(server, name, job):
    (D / f"job-{name}.json").write_text(json.dumps(job))
    (D / f"fight-test/{name}.json").unlink(missing_ok=True)
    said = server.do(f"ft start {name} job-{name}.json")
    if not said.startswith("started"):
        raise SystemExit(said)
    return said


def dummy(server, out, acts, fruits=None, batch=14, ticks=3600, plan_of=None):
    wanted = fruits or list(MOVES)
    for act in acts:
        plan = [dict(fruit=None, kit="melee", swing=True)]
        for f in wanted:
            plan += [dict(fruit=f, kit="melee", swing=False), dict(fruit=f, kit="melee", swing=True), dict(fruit=f, kit="mage", swing=False)]
        if plan_of:
            plan = plan_of(act)
        gears = {k: gear(server, act, k) for k in KITS}
        for start_at in range(0, len(plan), batch):
            part = plan[start_at:start_at + batch]
            names = []
            server.do("wipe")
            for i, p in enumerate(part):
                x, z, name, tag = 160 * (i % 4), 160 * (i // 4), f"a{act}n{start_at + i}", f"d{i}"
                floor(server, x, z, 40)
                server.do(f'summon minecraft:iron_golem {x}.5 200 {z + 2}.5 {{NoAI:1b,PersistenceRequired:1b,Tags:["{tag}"]}}')
                server.do(f"attribute @e[tag={tag},limit=1] minecraft:generic.max_health base set 1024")
                server.do(f"data merge entity @e[tag={tag},limit=1] {{Health:1024f}}")
                job = dict(pos=[x + .5, 200, z], gear=gears[p["kit"]], target={"tag": tag}, mode="trade", dummy=True, swing=p["swing"], potions=0, food=0, maxTicks=ticks, wait=1)
                if p["fruit"]:
                    job.update(fruit=p["fruit"], moves=min(MOVES[p["fruit"]], ACT_MOVES[act]), only=p.get("only", 0))
                start_fighter(server, name, job)
                names.append(name)
            t = time.time()
            wait(server, names, ticks + 40, 600)
            for name, p in zip(names, part):
                r = result(name)
                row = dict(p, act=act, seconds=r["seconds"], dps=round(r["dealt"] / max(r["seconds"], 1), 2), casts=r.get("casts"), spends=r.get("spends"), total=round(r["dealt"]), used=r.get("used"),
                           charge=r.get("chargeSeconds"), tp=r["teleports"])
                out.write(json.dumps(row) + "\n"); out.flush()
                print(act, p["fruit"] or "weapon", p["kit"], p.get("only") or ("both" if p["fruit"] and p["swing"] else "moves" if p["fruit"] else ""), row["dps"], "dps", "paid", row["spends"], "total", row["total"], "charge", row["charge"], flush=True)
            print(f"act {act}: {start_at + len(part)}/{len(plan)} in {time.time() - t:.0f}s", flush=True)


# these wait for a talk, an item or a visitor before they fight
WAKE = {"eeeabsmobs:immortal": "{isActive:1b}", "aether:valkyrie_queen": "{Ready:1b}", "netherman:azazel_human": "{BossState:5}", "cataclysm:ancient_remnant": "{has_necklace:1b,Power:1b}"}


def per_move(server, out, act=3, ticks=2400):
    """Each move on its own, with melee gear: what one use of it does."""
    dummy(server, out, [act], ticks=ticks, batch=14, plan_of=lambda a: [dict(fruit=f, kit="melee", swing=False, only=k) for f, n in MOVES.items() for k in range(1, n + 1)])


def boss(server, out, plan, ticks=12000, batch=9):
    for start_at in range(0, len(plan), batch):
        part = plan[start_at:start_at + batch]
        server.do("wipe"); server.do("sprint 60"); time.sleep(1); server.do("sprint 0"); server.do("wipe")
        names, info = [], []
        for i, p in enumerate(part):
            x, z, name, tag, act, kit = 256 * (i % 3), 256 * (i // 3) + 1024, f"b{start_at + i}", f"boss{start_at + i}", p["act"], p.get("kit", "melee")
            floor(server, x, z, 48)
            job = dict(pos=[x + 13, 200, z], gear=gear(server, act, kit), target={"tag": tag}, mode="trade", swing=True, potions=0, food=0, wait=1, giveUp=3000, maxTicks=ticks)
            if p.get("fruit"):
                job.update(fruit=p["fruit"], moves=min(MOVES[p["fruit"]], ACT_MOVES[act]))
            start_fighter(server, name, job)
            server.do(f'summon {p["boss"]} {x} 200 {z} {{Tags:["{tag}"]}}')
            server.do(f"tag @e[type={p['boss']},x={x},y=200,z={z},distance=..32] add {tag}")
            if p["boss"] in WAKE:
                server.do(f"data merge entity @e[tag={tag},limit=1] " + WAKE[p["boss"]])
            hp = re.search(r"is ([\d.]+)", server.do(f"attribute @e[tag={tag},limit=1] minecraft:generic.max_health get"))
            names.append(name); info.append(dict(p, hp=hp and float(hp[1]), tag=tag))
        t = time.time()
        wait(server, names, ticks + 40, 600)
        for name, p in zip(names, info):
            r = result(name)
            left = re.search(r": ([\d.]+)f", server.do(f"data get entity @e[tag={p.pop('tag')},limit=1] Health"))
            row = dict(p, ended=r["ended"], seconds=r["seconds"], downs=r["downs"], left=float(left[1]) if left else 0, dealt=round(r["dealt"]),
                       maxHealth=r["maxHealth"], casts=r.get("casts"), spends=r.get("spends"), total=round(r["dealt"]), skipped=r["skipped"])
            out.write(json.dumps(row) + "\n"); out.flush()
            print(row["act"], row["boss"], row["fruit"], row.get("kit", "melee"), row["ended"], f"{row['seconds']:.0f}s", "downs", row["downs"], "left", row["left"], "hp", row["hp"], flush=True)
        print(f"{start_at + len(part)}/{len(plan)} in {time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    what, *rest = sys.argv[1:]
    if what == "setup":
        setup(*rest)
    else:
        server = start()
        try:
            with open(rest[0], "a") as out:
                if what == "dummy":
                    dummy(server, out, [int(a) for a in rest[1:]] or list(range(1, 7)))
                elif what == "moves":
                    per_move(server, out)
                else:
                    boss(server, out, json.loads(Path(rest[1]).read_text()))
        finally:
            server.kill()
