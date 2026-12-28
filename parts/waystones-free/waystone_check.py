#!/usr/bin/env python3
"""What does waystone travel cost? A real player warps far away, to the Nether and back. About 4 minutes, 8 GB.
usage: waystone_check.py <version> [waystones-common.toml to put on the server]"""
import json, pathlib, re, shutil, sys, time
sys.path.insert(0, "/tmp/verify")
import install
from client import Client
from game import Server
from release import Release

PROBE = """
const W = { Api: Java.loadClass('net.blay09.mods.waystones.api.WaystonesAPI'), Style: Java.loadClass('net.blay09.mods.waystones.api.WaystoneStyles'),
  M: Java.loadClass('net.blay09.mods.waystones.core.PlayerWaystoneManager'), Mode: Java.loadClass('net.blay09.mods.waystones.core.WarpMode'),
  Sync: Java.loadClass('net.blay09.mods.waystones.core.WaystoneSyncManager'), Pos: Java.loadClass('net.minecraft.core.BlockPos') }
let stones = []
function wsay(c, f) { let t; try { t = JSON.stringify(f(c.source.server, c.source.server.players[0])) } catch (e) { t = 'ERROR ' + e } c.source.sendSystemMessage(Text.of('=' + t)); return 1 }
ServerEvents.commandRegistry(e => {
  e.register(e.commands.literal('wsplace').executes(c => wsay(c, (server, p) => {
    stones = [['minecraft:overworld', 8, 201, 6], ['minecraft:overworld', 5000, 201, 6], ['minecraft:the_nether', 8, 100, 6]].map(a => {
      let level = null
      server.getAllLevels().forEach(l => { if (String(l.dimension) == a[0]) level = l })
      const pos = new W.Pos(a[1], a[2], a[3])
      const w = W.Api.placeWaystone(level, pos, W.Style.DEFAULT).get()
      w.setName(a[0].split(':')[1] + ' ' + a[1])
      W.M.activateWaystone(p, w)
      return w
    })
    W.Sync.sendActivatedWaystones(p)
    return stones.length
  })))
  e.register(e.commands.literal('wscost').executes(c => wsay(c, (server, p) => {
    const out = {}
    W.Mode.values().forEach(m => { out[String(m)] = stones.map(w => Number(W.M.predictExperienceLevelCost(p, w, m, null))) })
    return out
  })))
})
"""
install.install()
release = Release.named(sys.argv[1])
s = Server("waystones", 25660)
s.new_world()
s.put(release)
conf = s.dir / "config/waystones-common.toml"
conf.unlink(missing_ok=True)
if len(sys.argv) > 2:
    shutil.copy(sys.argv[2], conf)
c = Client("waystones-player", "Ann", 78)
c.put(release, light=True)
(s.dir / "kubejs/server_scripts/waystone_probe.js").write_text(PROBE)
try:
    s.start()
    c.start(25660)
    end = time.time() + 240
    while "Ann" not in s.do("list"):
        if time.time() > end:
            raise SystemExit(f"the player did not join, see {c.picture('not-joined')}")
        time.sleep(1)
    time.sleep(15)
    c.choose_race()
    for cmd in ("gamemode survival Ann", "effect give Ann minecraft:resistance 9999 4 true", "effect give Ann minecraft:fire_resistance 9999 0 true", "forceload add 0 0 15 15", "forceload add 5000 0 5000 15",
                "execute in minecraft:the_nether run forceload add 0 0 15 15", "experience set Ann 30 levels"):
        s.do(cmd)
    time.sleep(12)
    for where in ("overworld run fill 0 200 0 12 200 12", "overworld run fill 5000 200 0 5012 200 12", "the_nether run fill 0 99 0 12 99 12"):
        print(s.do(f"execute in minecraft:{where} minecraft:stone").strip())
    s.do("execute in minecraft:the_nether run fill 0 100 0 12 104 12 minecraft:air")
    s.do("tp Ann 6.5 201 6.5 -90 20")
    time.sleep(3)
    print("placed", s.do("wsplace").strip())
    print("cost in levels, for [here, 5000 blocks away, Nether]:", s.do("wscost").strip())
    for row, name in ((242, "5000 blocks away"), (286, "Nether")):
        s.do("execute in minecraft:overworld run tp Ann 6.5 201 6.5 -90 20")
        time.sleep(6)
        c.x("click", 3)
        time.sleep(3)
        c.picture("menu")
        c.click(330, row)
        time.sleep(6)
        print("warp by the menu,", name, "|", s.do("data get entity Ann XpLevel").strip(), "|", s.do("data get entity Ann Pos").strip(), "|", s.do("data get entity Ann Dimension").strip())
    print("\n".join(re.findall(r"ERROR.*waystone_probe.*", s.text())[:5]))
    s.stop()
finally:
    c.stop()
    s.kill()
