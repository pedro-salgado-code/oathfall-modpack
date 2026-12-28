#!/usr/bin/env python3
"""Tries oathfall-days with a real server and a player who does NOT have the mod. About 8 minutes, 8 GB.
usage: long_days_check.py <version>      (copy parts/verify to /tmp/verify first)"""
import pathlib, re, shutil, sys, time
sys.path.insert(0, "/tmp/verify")
import install
from client import Client
from game import Server
from release import Release

PARTS = pathlib.Path("/mnt/project-files/modpack/parts")
PROBE = """
ServerEvents.commandRegistry(e => e.register(e.commands.literal('daycheck').executes(c => {
  const l = c.source.server.overworld()
  c.source.sendSystemMessage(Text.of('game=' + l.getLevelData().getGameTime() + ' day=' + l.getLevelData().getDayTime()))
  return 1 })))
ServerEvents.commandRegistry(e => e.register(e.commands.literal('gotobed').executes(c => {
  const p = c.source.server.players[0]
  c.source.sendSystemMessage(Text.of(String(p.startSleepInBed(p.blockPosition()).left())))
  return 1 })))
"""
CLIENT_LOG = "ClientEvents.tick(e => { const l = e.player.level; console.log('SUN ' + l.getLevelData().getGameTime() + ' ' + l.getLevelData().getDayTime()) })\n"
bad = []


def say(ok, text):
    print("ok  " if ok else "FAIL", text, flush=True)
    if not ok:
        bad.append(text)


def clock(s):
    return [int(v) for v in re.findall(r"=(\d+)", s.do("daycheck"))]


def speed(s, seconds):
    g0, d0 = clock(s)
    time.sleep(seconds)
    g1, d1 = clock(s)
    return (d1 - d0) / (g1 - g0)


def wait(test, limit):
    end = time.time() + limit
    while time.time() < end:
        if test():
            return True
        time.sleep(1)
    return False


install.install()
release = Release.named(sys.argv[1])
s = Server("long-days", 25640)
s.new_world()
s.put(release)
c = Client("long-days-player", "Ann", 77)
c.put(release, light=True)
shutil.copy(next((PARTS / "long-days/mods").glob("*.jar")), s.dir / "mods")
scripts = s.dir / "kubejs/server_scripts"
moon = (PARTS / "events/kubejs/server_scripts/blood_moon_horde.js").read_text()
assert "1: { monsters: 6, rare: 0 }" in moon
(scripts / "blood_moon_horde.js").write_text(moon.replace("1: { monsters: 6, rare: 0 }", "1: { monsters: 6, rare: 1 }"))  # the rare monster always comes
(scripts / "day_probe.js").write_text(PROBE)
(c.dir / "kubejs/client_scripts").mkdir(parents=True, exist_ok=True)
(c.dir / "kubejs/client_scripts/sun_log.js").write_text(CLIENT_LOG)
def heard(text):
    return text in c.log.read_text(errors="replace")
try:
    s.start()
    c.start(25640)
    if not wait(lambda: "Ann" in s.do("list"), 240):
        raise SystemExit(f"the player did not join, see {c.picture('not-joined')}")
    time.sleep(15)
    c.choose_race()
    for cmd in ("op Ann", "gamemode survival Ann", "effect give Ann minecraft:resistance 9999 4 true", "forceload add -16 -16 32 32", "fill 0 200 0 12 200 12 minecraft:stone", "tp Ann 6 201 6", "weather clear 24000", "time add " + str(24000 - clock(s)[1] % 24000 + 2000)):
        s.do(cmd)
    time.sleep(3)
    v = speed(s, 15)
    say(abs(v - 0.5) < 0.02, f"by day the sun moves at {v:.3f} of the normal speed")
    lines = [tuple(map(int, m)) for m in re.findall(r"SUN (\d+) (\d+)", c.log.read_text(errors="replace"))][-240:]
    steps = [b[1] - a[1] for a, b in zip(lines, lines[1:])]
    # The two games' clocks are not in step, so one tick can hold two messages. A step of 2 is 0.03 degrees. A step back would be a visible jump.
    say(len(steps) > 100 and min(steps) >= 0 and max(steps) <= 3, f"the player's sun: {len(steps)} game ticks, steps {({k: steps.count(k) for k in sorted(set(steps))})}, difference to the server {clock(s)[1] - lines[-1][1]}")
    c.picture("day")
    conf = s.dir / "config/oathfall_days.properties"
    old = conf.read_text()
    conf.write_text(re.sub(r"nightMinutes=.*", "nightMinutes=40", old))
    time.sleep(7)
    d1 = speed(s, 6)
    s.do(f"time add {(13500 - clock(s)[1]) % 24000}")
    v = speed(s, 10)
    say(abs(v - 0.25) < 0.03 and abs(d1 - 0.5) < 0.03, f"a 40 minute night, changed while running: night {v:.3f}, day {d1:.3f}")
    conf.write_text(old)
    s.do("setblock 6 201 6 minecraft:red_bed[part=foot,facing=south]")
    s.do("setblock 6 201 7 minecraft:red_bed[part=head,facing=south]")
    s.do("tp Ann 6.5 201.6 7.5")
    time.sleep(3)
    before = clock(s)[1]
    said = s.do("gotobed")
    woke = wait(lambda: clock(s)[1] // 24000 > before // 24000, 25)
    say(woke and clock(s)[1] % 24000 < 200, f"sleeping skips the night: {before % 24000} -> {clock(s)[1] % 24000} ({said})")
    s.do("fill 6 201 6 6 201 7 minecraft:air")
    s.do("tp Ann 6 201 6")
    # a whole blood moon, with dusk at the new speed
    s.ask("hordes", old=True)
    s.do(f"time add {(11900 - clock(s)[1]) % 24000}")
    print("    ", s.do("ec setLunarEvent enhancedcelestials2defaultlunarevents:blood_moon"))
    up = wait(lambda: s.ask("hordes")["moon"], 90)
    now = s.ask("hordes")
    say(up, f"the blood moon rises: {now['moon']} at {now['time']}")
    s.do(f"time add {max(0, 13990 - now['time'])}")
    say(wait(lambda: s.ask("hordes")["players"]["Ann"]["active"], 60), "the horde starts")
    g0 = clock(s)[0]
    c.picture("blood-moon")
    say(wait(lambda: heard("Something far worse walks"), 200), f"the rare monster comes {(clock(s)[0] - g0) / 20:.0f} s after the start (planned 130), horde still on: {s.ask('hordes')['players']['Ann']['active']}")
    say(wait(lambda: not s.ask("hordes")["players"]["Ann"]["active"], 200), f"the horde ends by itself after {(clock(s)[0] - g0) / 20:.0f} s (planned 240)")
    say(c.alive(), "the player's game still runs")
    say(not s.troubles() and not re.search(r"ERROR.*blood_moon_horde", s.text()), f"no errors on the server {s.troubles()}")
    s.stop()
finally:
    c.stop()
    s.kill()
print(len(bad), "problems")
sys.exit(bool(bad))
