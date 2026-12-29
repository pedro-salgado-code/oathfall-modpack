#!/usr/bin/env python3
"""Plays a release with real game clients: updates an older world, then two players together. About 15 minutes, 11 GB of memory.
usage: player_checks.py <new version> <version of the older world>
       player_checks.py <new version> shaders      (only the shader check, in a new world: 5 minutes, 8 GB)
Pictures and logs stay in /tmp/verify-run/. Exit code 1 when anything fails."""
import collections, json, re, signal, subprocess, sys, time
import numpy as np
import install
from client import Client
from game import Server, need_memory
from release import HERE, Release

ANN, BEN = "TesterAnn", "TesterBen"
CHESTS = [(2, 201, z) for z in range(0, 14, 2)]
NOT_TESTED = "NOT TESTED: "   # the machine could not run the check. It says nothing about the pack, and it is not a pass
ACCEPTED_KEYS = json.loads((HERE / "accepted.json").read_text())["shared_keys"]


def wait(what, seconds, *alive):
    end = time.time() + seconds
    while time.time() < end:
        try:
            answer = what()
        except KeyError:
            answer = None
        if answer:
            return answer
        if not all(c.alive() for c in alive):
            return None
        time.sleep(1)
    return None


def joined(server, client, seconds=300):
    refused = lambda: "registered: disconnected_screen" in client.log.read_text(errors="replace")
    wait(lambda: f"{client.player} joined the game" in server.text() or refused(), seconds, client)
    if f"{client.player} joined the game" not in server.text():
        client.picture("not-joined")
        raise RuntimeError(f"{client.player} did not get into the game, see {client.log}\n{client.log.read_text(errors='replace')[-1500:]}")
    time.sleep(15)   # the world and the first screens still load


def shared_keys(client):
    """Keys that two or more actions use at the same time. oathfall-fruits lists them itself, because it knows when each key
    works. Older versions: every key used twice, read from the options the game wrote."""
    log = client.log.read_text(errors="replace")
    if any(p.name.startswith("oathfall-fruits") for p in (client.dir / "mods").iterdir()):
        if not (client.dir / "config/oathfall_keys.txt").exists():
            return {"every key": ["was not set up by oathfall-fruits"]}
        pairs = collections.defaultdict(set)
        for key, one, two in re.findall(r"Shared key (\S+): (\S+) (\S+)", log):
            pairs[key if key.startswith("key.") else "key.keyboard." + key] |= {one, two}
        return {k: sorted(v) for k, v in pairs.items()}
    text = (client.dir / "options.txt").read_text()
    by_key = collections.defaultdict(set)
    for action, key, modifier in re.findall(r"(?m)^key_(.+?):(key\.[\w.]+)(?::(\w+))?$", text):
        if key != "key.keyboard.unknown":
            by_key[key + ("+" + modifier if modifier not in ("", "NONE") else "")].add(action)
    return {k: sorted(v) for k, v in by_key.items() if len(v) > 1}


def number_keys(server, client):
    """A number key is a fruit move once that move is earned and the fruit is on, and picks a hotbar slot otherwise."""
    if not any(p.name.startswith("spmovesets") for p in (client.dir / "mods").iterdir()):
        return
    name = client.player

    def slots(*numbers):
        out = []
        for n in numbers:
            client.x("key", n)
            time.sleep(0.6)
            out.append(int(re.search(r"data: (\d)", server.do(f"data get entity {name} SelectedItemSlot"))[1]))
        return out

    def expect(what, numbers, want):
        got = slots(*numbers)
        if got != want:
            yield f"{what}: pressing {numbers} selected slots {got} and not {want}"

    server.do(f"execute as {name} run fruit choose nowy")
    server.do(f"execute as {name} run fruit moves 2")
    time.sleep(3)
    yield from expect("with 2 moves", [3, 5, 8, 1, 2], [2, 4, 7, 7, 7])
    client.x("key", "x")
    time.sleep(1)
    yield from expect("with the fruit off", [1, 2], [0, 1])
    time.sleep(3)
    client.x("key", "x")
    server.do(f"execute as {name} run fruit moves 0")


def older_world(server, old):
    server.new_world()
    server.put(old)
    server.start()
    ann = Client("ann", ANN, 91)
    ann.put(old)
    ann.start(server.port)
    try:
        joined(server, ann)
        server.do("fill -2 200 -2 20 200 20 minecraft:stone")
        server.do(f"gamemode creative {ANN}")
        server.do(f"execute in minecraft:overworld run tp {ANN} 6 201 6")
        items = server.ask("one_of_each")
        for n, (x, y, z) in enumerate(CHESTS):
            server.do(f"setblock {x} {y} {z} minecraft:chest")
            for slot, item in enumerate(items[n * 27:n * 27 + 27]):
                server.do(f"item replace block {x} {y} {z} container.{slot} with {item}")
        for item in ("minecraft:diamond_sword", "icarus:white_feathered_wings", "rogues:diamond_dagger"):
            server.do(f"give {ANN} {item}")
        for quest in server.ask("quests")[:12]:
            server.do(f"ftbquests change_progress {ANN} complete {quest}")
        time.sleep(3)
        kept = {"chests": [server.ask("chest", x=x, y=y, z=z) for x, y, z in CHESTS], "ann": server.ask("players")[ANN], "items": items}
    finally:
        ann.stop()
    server.stop()
    if len(kept["ann"]["quests"]) < 12 or not kept["ann"]["items"]:
        raise RuntimeError(f"the older world was not prepared: {kept['ann']}")
    return kept


def compare(kept, server):
    now = [server.ask("chest", x=x, y=y, z=z) for x, y, z in CHESTS]
    for a, b in zip(kept["chests"], now):
        yield from (f"{i} disappeared from a chest" for i in a if not b or i not in b)
    me = server.ask("players")[ANN]
    yield from (f"{i} disappeared from the backpack" for i in kept["ann"]["items"] if i not in me["items"])
    lost = set(kept["ann"]["quests"]) - set(me["quests"])
    if lost:
        yield f"{len(lost)} of {len(kept['ann']['quests'])} finished missions are open again"


def armored_zombies(server, clients):
    """Reforged Armors missing on the server crashed every client that saw one."""
    for metal in ("iron", "diamond", "netherite", "golden", "chainmail", "leather"):
        gear = ",".join(f'{{id:"minecraft:{metal}_{p}",Count:1b}}' for p in ("boots", "leggings", "chestplate", "helmet"))
        server.do(f"summon minecraft:zombie 10 201 6 {{NoAI:1b,Silent:1b,ArmorItems:[{gear}]}}")
    time.sleep(8)
    yield from (f"{c.player}'s game crashed when armored zombies appeared" for c in clients if not c.alive())
    server.do("kill @e[type=minecraft:zombie]")


def party(server, ann, ben):
    ann.say("/ftbteams party create Verify")
    ann.say(f"/ftbteams party invite {BEN}")
    ben.x("key", "t")
    time.sleep(1)
    ben.picture("invited")
    ben.click(48, 391)   # [Accept], the newest chat line
    ben.x("key", "Escape")
    a, b = (server.ask("players")[p] for p in (ANN, BEN))
    if set(a["quests"]) != set(b["quests"]):
        yield f"the party does not share missions: {len(a['quests'])} and {len(b['quests'])} finished, see {ben.dir}/invited.png"
        return
    todo = [q for q in server.ask("quests") if q not in a["quests"]][0]
    server.do(f"ftbquests change_progress {BEN} complete {todo}")
    time.sleep(1)
    if todo not in server.ask("players")[ANN]["quests"]:
        yield f"a mission finished by {BEN} does not count for {ANN}"


def revive(server, ben, holding):
    """Holding something that opens a screen, like the quest book every player starts with, can end the rescue."""
    server.do("gamemode survival @a")
    server.do(f"item replace entity {BEN} weapon.mainhand with {holding}")
    server.do(f"effect give {ANN} minecraft:instant_health 1 20 true")
    server.do(f"tp {ANN} 6 201 6")
    server.do(f"damage {ANN} 1000 minecraft:mob_attack")
    if not wait(lambda: server.ask("players")[ANN]["down"], 8):
        yield f"a deadly hit did not leave {ANN} down and waiting for help"
        return
    time.sleep(1)
    server.do(f"tp {BEN} 6.5 201 4.5 0 42")   # look down: a downed player lies on the ground, and the mod wants you to look at them
    time.sleep(1)
    ben.picture("friend-down")
    ben.x("mousedown", 3)
    up = wait(lambda: not server.ask("players")[ANN]["down"], 25)
    ben.x("mouseup", 3)
    time.sleep(1)
    after = ben.picture("friend-revived-" + holding.split(":")[1])
    if not up:
        ben.x("key", "Escape")
        yield f"{BEN} held the use button for 25 s next to {ANN} and could not revive them, see {after}"
        server.do(f"revive {ANN}")
    elif server.ask("players")[ANN]["health"] <= 0:
        yield f"{ANN} died instead of being revived"


def boss_hits(server):
    """Even a huge boss hit may not pass the limit of its act."""
    limits = json.loads((server.dir / "config/rpgpack/boss_damage.json").read_text())
    server.do(f"attribute {ANN} minecraft:generic.max_health base set 500")
    for boss in ("mowziesmobs:frostmaw", "minecraft:warden", "cataclysm:ignis"):
        server.do(f"effect give {ANN} minecraft:instant_health 1 20 true")
        time.sleep(1)
        server.do(f"summon {boss} 60 201 6 {{NoAI:1b,Tags:[\"verify\"]}}")
        before = server.ask("players")[ANN]["health"]
        server.do(f"damage {ANN} 300 minecraft:mob_attack by @e[tag=verify,limit=1]")
        taken = before - server.ask("players")[ANN]["health"]
        server.do("execute as @e[tag=verify] run data merge entity @s {Health:0f}")
        server.do("kill @e[tag=verify]")
        if not 0 < taken <= limits[boss]["max"] + 0.5:
            yield f"a 300 hit from {boss} took {taken:.1f} health, the limit is {limits[boss]['max']}"
        time.sleep(1)
    server.do(f"attribute {ANN} minecraft:generic.max_health base set 20")


def die_and_respawn(server, client, damage="1000 minecraft:lava"):
    """Lava kills at once, any other damage first leaves the player down for a minute. Then the real Respawn button."""
    server.do(f"effect clear {client.player}")
    server.do(f"damage {client.player} {damage}")
    if not wait(lambda: not server.ask("belongings", player=client.player)["alive"], 80):
        raise RuntimeError(f"{client.player} did not die")
    time.sleep(3)   # the button only works after a second
    client.picture("dead")
    client.click(427, 284)
    if not wait(lambda: server.ask("belongings", player=client.player)["alive"], 20):
        raise RuntimeError(f"{client.player} could not press Respawn, see {client.picture('no-respawn')}")
    time.sleep(3)
    client.picture("respawned")


def wings_stay(server, client):
    """A player who died far away had no wings to fly back with. All other items still go into the corpse, and nothing doubles."""
    me = client.player
    server.do("gamemode survival @a")
    server.do("execute in minecraft:overworld run forceload add 0 0")   # or the corpse is out of sight after respawning far away
    server.do("kill @e[type=corpse:corpse]")
    server.do("kill @e[type=minecraft:item]")
    server.do(f"clear {me}")
    server.do(f"curios clear {me}")
    server.do(f"tp {me} 6 201 6")
    worn = {"back 0": "icarus:white_feathered_wings"}
    carried = {"slot 3": "icarus:red_dragon_wings", "slot 20": "minecraft:elytra", "slot 38": "deeperdarker:soul_elytra", "slot 40": "icarus:flandres_wings"}
    others = {"slot 0": "minecraft:diamond_sword", "slot 39": "minecraft:diamond_helmet", "back 1": "sophisticatedbackpacks:backpack"}
    where = {"slot 0": "hotbar.0", "slot 3": "hotbar.3", "slot 20": "inventory.11", "slot 38": "armor.chest", "slot 39": "armor.head", "slot 40": "weapon.offhand"}
    for slot, item in {**worn, **carried, **others}.items():
        if slot.startswith("back"):
            server.do(f"curios replace back {slot[-1]} {me} with {item}")
        else:
            cursed = "{Enchantments:[{id:'minecraft:vanishing_curse',lvl:1s}]}" if slot == "slot 20" else ""
            server.do(f"item replace entity {me} {where[slot]} with {item}{cursed}")
    before = server.ask("belongings", player=me)
    missing = {**worn, **carried, **others}.items() - before["player"].items()
    if missing:
        raise RuntimeError(f"could not prepare the player: {missing}, has {before['player']}")
    die_and_respawn(server, client)
    now = server.ask("belongings", player=me)
    for slot, item in {**worn, **carried}.items():
        if now["player"].get(slot) != item:
            yield f"{item} was in {slot} before death and is not there after it"
    for item in {**worn, **carried}.values():
        copies = [*now["player"].values(), *now["corpses"], *now["ground"]].count(item)
        if copies != 1:
            yield f"there are {copies} of {item} after one death instead of 1"
    for item in others.values():
        if now["corpses"].count(item) != 1 or item in now["player"].values():
            yield f"{item} did not go into the corpse once"
    if now["unkeptFliers"]:
        yield f"a player can fly with {now['unkeptFliers']}, but death still takes them. Add them to the tag oathfall:kept_wings"
    server.do("kill @e[type=corpse:corpse]")   # a killed corpse drops what it holds
    server.do("kill @e[type=minecraft:item]")
    server.do("execute in minecraft:overworld run forceload remove 0 0")
    server.do("tp @a 6 201 6")


def worn_totem(server, client):
    """A Totem of Undying in the Charm slot (G) saves a player whose hands are full, exactly once, and one in the hand goes first."""
    me, totem = client.player, "minecraft:totem_of_undying"
    def deadly_hit():
        time.sleep(1.5)   # a player who was just hit cannot be hurt for a moment
        server.do(f"damage {me} 1000 minecraft:mob_attack")
        time.sleep(1)
        return server.ask("players")[me]["down"], server.ask("belongings", player=me)
    server.do("gamemode survival @a")
    server.do(f"clear {me}")
    server.do(f"curios clear {me}")
    server.do(f"tp {me} 6 201 6")
    server.do(f"item replace entity {me} weapon.mainhand with minecraft:diamond_sword")
    server.do(f"item replace entity {me} weapon.offhand with {totem}")
    said = server.do(f"curios replace charm 0 {me} with {totem}")
    if server.ask("belongings", player=me)["player"].get("charm 0") != totem:
        yield f"a totem cannot be worn in the Charm slot: {said}"
        return
    down, now = deadly_hit()
    if down or not now["alive"] or "slot 40" in now["player"] or now["player"].get("charm 0") != totem:
        yield f"with a totem in the hand and one worn, only the one in the hand should be used: down {down}, {now['player']}"
    server.do(f"item replace entity {me} weapon.offhand with minecraft:shield")
    down, now = deadly_hit()
    client.picture("worn-totem")
    if down or not now["alive"] or "charm 0" in now["player"]:
        yield f"the worn totem did not save {me} from a deadly hit: down {down}, {now['player']}"
    if now["player"].get("slot 40") != "minecraft:shield":
        yield f"the worn totem changed the off hand: {now['player']}"
    down, _ = deadly_hit()
    if not down:
        yield "a deadly hit without any totem did not leave the player down, so the check above proves nothing"
    server.do(f"revive {me}")


def dragon(server):
    """True Ending's flying guards did not appear next to the pillars of Better End Island. A fight needs at least two."""
    server.do(f"gamemode creative {ANN}")
    server.do(f"effect give {ANN} minecraft:slow_falling 300 0 true")
    server.do(f"execute in minecraft:the_end run tp {ANN} 12 100 12")
    there = lambda kind: "Test passed" in server.do(f"execute in minecraft:the_end if entity @e[type={kind}]")
    if not wait(lambda: there("minecraft:ender_dragon"), 120):
        yield "the Ender Dragon did not appear when a player came to the bell tower"
        return
    def guards():
        said = re.search(r"count: (\d+)", server.do("execute in minecraft:the_end if entity @e[type=minecraft:phantom,tag=trueEnding_guardphantom]"))
        return int(said[1]) if said else 0
    if not wait(lambda: guards() >= 2, 60):
        yield f"the Ender Dragon has {guards()} flying guards instead of at least 2"
    server.do(f"execute in minecraft:overworld run tp {ANN} 6 201 6")


def blood_moon(server):
    """Forces a blood moon. Every player needs a horde, and the morning must end it."""
    server.do("gamemode survival @a")
    server.do("effect give @a minecraft:resistance 900 4 true")
    server.do("tp @a 6 201 6")
    server.do("weather clear 24000")
    names = sorted(server.ask("hordes", old=True)["players"])   # new players are spared for an hour
    server.do(f"time add {(11900 - server.ask('hordes')['time']) % 24000}")   # "time set" would cancel the moon
    said = server.do("ec setLunarEvent enhancedcelestials2defaultlunarevents:blood_moon")
    time.sleep(60)   # dusk has to pass at normal speed, or the moon does not rise
    now = server.ask("hordes")
    if now["moon"] != "enhancedcelestials2defaultlunarevents:blood_moon":
        yield f"no blood moon came up: {now['moon']} at {now['time']}, the command said: {said}"
        return
    server.do(f"time add {max(0, 14000 - now['time'])}")
    seen = {name: set() for name in names}
    def two_waves():
        for name, h in server.ask("hordes")["players"].items():
            seen[name] |= set(re.findall(r"\w+@\w+", h["monsters"]))   # like Husk@4b1
        return all(len(m) >= 5 for m in seen.values())
    wait(two_waves, 90)   # 3 or 4 monsters a minute for each of two friends, more for one alone
    yield from (f"{name} got {len(m)} monsters in two waves of a blood moon instead of at least 5" for name, m in seen.items() if len(m) < 5)
    server.do(f"time add {(24500 - server.ask('hordes')['time']) % 24000}")
    if not wait(lambda: not any(h["active"] for h in server.ask("hordes")["players"].values()), 15):
        yield "a horde goes on after sunrise"
    server.do("difficulty peaceful")   # clears the monsters
    time.sleep(2)
    server.do("difficulty normal")
    server.do("effect clear @a")


def steady_health_bar(server, client):
    """In 0.7.0 to 0.9.0 the health bar jumped up and down while walking. Walking closer only moves it up the screen, so every step back down is shaking."""
    who = client.player
    for c in ("time set noon", "weather clear", f"gamemode adventure {who}", "forceload add 198 198 201 236"):
        server.do(c)
    wait(lambda: "filled" in server.do("fill 199 240 198 201 240 236 minecraft:stone"), 60, client)
    server.do(f"tp {who} 200.5 241 200.5 0 0")
    time.sleep(15)   # the player's game loads the land there
    server.do('summon cataclysm:ender_golem 200.5 241 230.5 {NoAI:1b,Silent:1b,PersistenceRequired:1b,Tags:["bar"],Rotation:[180f,0f]}')
    time.sleep(5)
    client.picture("health-bar")
    film = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-f", "x11grab", "-framerate", "30", "-video_size", "854x480", "-i", client.display, "-t", "5", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                            stdout=subprocess.PIPE)
    time.sleep(0.7)
    client.x("keydown", "w")
    raw = b"".join(iter(lambda: film.stdout.read(854 * 480 * 3) if film.poll() is None or film.stdout.peek(1) else b"", b""))
    client.x("keyup", "w")
    server.do("kill @e[tag=bar]")
    server.do("forceload remove 198 198 201 236")
    heights, last = [], None
    for frame in np.frombuffer(raw, np.uint8).reshape(-1, 480, 854, 3):
        if last is not None and (frame == last).all():
            continue
        last = frame
        r, g, b = np.moveaxis(frame[80:330, 330:524].astype(int), 2, 0)
        rows = np.where(((g > r * 1.6) & (g > b * 2.5) & (g > 90)).sum(1) > 25)[0]   # the green of a full bar
        if len(rows):
            heights.append(int(rows[0]))
    if len(heights) < 12 or heights[0] - heights[-1] < 10:
        yield f"no health bar to follow while walking to a monster ({heights}), see {client.dir}/health-bar.png"
        return
    back = sum(max(0, b - a) for a, b in zip(heights, heights[1:]))
    print("       health bar:", back, "px back down in", len(heights), "pictures")
    if back > 12:   # 55 on 0.9.0, 0 to 3 once fixed
        yield f"the health bar jumps while walking: {back} pixels back down, heights {heights}"


def no_graphics(client):
    """Without a graphics card, shaders are drawn by llvmpipe. On some processors its code is invalid, and the system ends the game."""
    report = client.dir / f"hs_err_pid{client.p.pid}.log"   # Java writes one when it notices the crash itself
    if client.p.poll() == -signal.SIGILL or report.exists() and "SIGILL" in report.read_text(errors="replace"):
        return NOT_TESTED + "the software graphics of this machine crashed (illegal instruction), not the shader pack. Run 'player_checks.py <version> shaders' on another machine"


def shaders(server, client, release):
    """Both packs reach the folder the shader menu lists, and one of them really draws the world."""
    packs = [n for _, n in release.listed.values() if n.endswith(".zip")]
    if len(packs) < 2:
        yield f"players get {len(packs)} shader packs instead of 2"
    for pack in packs:
        if not (client.dir / "shaderpacks" / pack).exists():
            yield f"{pack} did not reach the shaderpacks folder"
    if not packs:
        return
    (client.dir / "config/oculus.properties").write_text(f"enableShaders=true\nshaderPack={packs[-1]}\n")
    client.start(server.port)
    joined_before = server.text().count(f"{client.player} joined the game")
    if not wait(lambda: server.text().count(f"{client.player} joined the game") > joined_before, 300, client):
        yield no_graphics(client) or "the game did not get into the world with shaders on"
        return
    if not wait(lambda: f"Using shaderpack: {packs[-1]}" in client.log.read_text(errors="replace"), 90, client):
        yield f"{packs[-1]} was not switched on, see {client.log}"
    server.do("time set noon")
    time.sleep(45)
    if no_graphics(client):
        yield no_graphics(client)
        return
    if client.alive():
        client.choose_race()   # a new player's race screen comes late here, and it would hide the world in the picture
        time.sleep(5)
        client.picture("shaders")
    log = client.log.read_text(errors="replace")
    if not client.alive() or re.search(r"Failed to create shader rendering pipeline|ShaderCompileException", log):
        yield f"{packs[-1]} does not work, see {client.log}"


class Report:
    def __init__(self, version):
        self.version, self.results, self.t0 = version, {}, time.time()

    def __call__(self, name, problems):
        try:
            found = list(problems)
        except Exception as e:
            found = [f"the check itself crashed: {type(e).__name__}: {e}"]
        self.results[name] = found
        print("ok  " if not found else "????" if self.untested(found) else "FAIL", name, f"({time.time() - self.t0:.0f} s)")
        for p in found[:15]:
            print("       -", p)
        sys.stdout.flush()

    @staticmethod
    def untested(found):
        return bool(found) and all(p.startswith(NOT_TESTED) for p in found)

    def end(self):
        """Exit code 1 unless every check really passed."""
        passed = sum(not f for f in self.results.values())
        untested = sum(map(self.untested, self.results.values()))
        print(f"{self.version}: {passed} of {len(self.results)} checks passed" + (f", {untested} could not be tested on this machine" if untested else ""))
        return 0 if passed == len(self.results) else 1


def only_shaders(version):
    need_memory(8)
    install.install()
    new, report = Release.named(version), Report(version)
    s, ann = Server("shaders", 25660, "3500M"), Client("shaders-ann", ANN, 93)
    try:
        s.new_world()
        s.put(new)
        s.start()
        ann.put(new)
        report("Both shader packs arrive and one draws the world", shaders(s, ann, new))
    finally:
        ann.stop()
        s.kill()
    return report.end()


def main(new_version, old_version):
    need_memory(11)
    install.install()
    new, old = Release.named(new_version), Release.named(old_version)
    report, clients = Report(new_version), []

    s = Server("players", 25640, "3500M")
    try:
        kept = older_world(s, old)
        s.put(new)
        s.start()
        report(f"A world from {old_version} opens in {new_version}", s.troubles())
        ann, ben = Client("ann", ANN, 91), Client("ben", BEN, 92, "2800M")
        ann.put(new)
        ben.put(new, light=True)
        for c in (ann, ben):
            clients.append(c)
            c.start(s.port)
            joined(s, c)
        if set(s.ask("players")) != {ANN, BEN}:
            raise RuntimeError(f"both players joined, but only {list(s.ask('players'))} stayed. Check the memory, then {s.log}")
        ann.picture("joined")
        for c in clients:
            c.choose_race()
        s.do("tp @a 6 201 6")
        report("Items and finished missions are still there", compare(kept, s))
        report("Armored zombies do not crash the game", armored_zombies(s, clients))
        report("A party shares its missions", party(s, ann, ben))
        report("A friend can revive you", revive(s, ben, "minecraft:air"))
        report("A friend holding the quest book can revive you", revive(s, ben, "ftbquests:book"))
        report("Boss hits stay under the limit of their act", boss_hits(s))
        report("Wings stay through death", wings_stay(s, ann))
        report("A worn totem saves you", worn_totem(s, ann))
        report("The Ender Dragon brings its guards", dragon(s))
        report("A blood moon brings a horde to every player", blood_moon(s))
        report("The health bar stays steady while walking", steady_health_bar(s, ann))
        report("Number keys are moves or hotbar, never dead", number_keys(s, ann))
        report("No new key conflicts", (f"{k} does {', '.join(v)}" for k, v in shared_keys(ann).items() if not set(v) <= set(ACCEPTED_KEYS.get(k, []))))
        report("Nobody's game crashed", (f"{c.player}'s game is gone, see {c.log}" for c in clients if not c.alive()))
        for c in clients:
            c.stop()
        report("Both shader packs arrive and one draws the world", shaders(s, ann, new))
        ann.stop()
        s.stop()
        report("The server had no errors or long freezes", s.troubles() + [f"stood still for {x:.0f} s" for x in s.freezes(20)])
    finally:
        for c in clients:
            c.stop()
        s.kill()
    return report.end()


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    sys.exit(only_shaders(sys.argv[1]) if sys.argv[2] == "shaders" else main(*sys.argv[1:]))
