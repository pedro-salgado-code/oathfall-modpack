import sys; sys.path.insert(0,"/tmp/verify")
import game
R=game.Rcon(25601)
for c in sys.argv[1:]:
    f=game.RUN/"ench/ep.txt"; f.unlink(missing_ok=True); R.send(2,"ep "+c); print("##",c); print(f.read_text() if f.exists() else "")
