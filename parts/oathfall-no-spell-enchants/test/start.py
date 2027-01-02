import sys, shutil
sys.path.insert(0,"/tmp/verify")
import game, install, subprocess, time
subprocess.Popen  # keep
s=game.Server("ench",25600,"6G")
for d in ("mods","config","kubejs","defaultconfigs"):
    shutil.rmtree(s.dir/d,ignore_errors=True); shutil.copytree("/tmp/w/srv/"+d,s.dir/d)
shutil.copy("/tmp/w/eprobe.jar",s.dir/"mods"); (s.dir/"kubejs/server_scripts/chunky_when_empty.js").unlink(missing_ok=True)
if not (s.dir/"libraries").exists(): (s.dir/"libraries").symlink_to(install.LIB)
(s.dir/"eula.txt").write_text("eula=true\n")
p={**game.PROPERTIES,"server-port":25600,"rcon.port":25601,"level-type":"minecraft\\:flat","generate-structures":"false"}
(s.dir/"server.properties").write_text("".join(f"{k}={v}\n" for k,v in p.items()))
s.new_world(); s.start(110); print("up",s.p.pid)
