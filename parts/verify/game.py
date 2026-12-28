"""Runs the exact release in a real server and a real game client. Everything lives under /tmp/verify-run/<name>/."""
import contextlib, json, os, pathlib, re, shutil, signal, socket, struct, subprocess, time
import install
from release import HERE, Release

RUN = pathlib.Path("/tmp/verify-run")
READY = re.compile(r"Done \(([\d.]+)s\)! For help")
SEED = 20261224
PROPERTIES = {"online-mode": "false", "allow-flight": "true", "enable-rcon": "true", "rcon.password": "verify", "max-tick-time": "-1",
              "view-distance": "6", "simulation-distance": "5", "spawn-protection": "0", "level-seed": SEED, "difficulty": "normal", "sync-chunk-writes": "false"}


def need_memory(gigabytes):
    """Too little memory makes players time out, which looks like a broken pack."""
    free = int(re.search(r"MemAvailable:\s+(\d+)", pathlib.Path("/proc/meminfo").read_text())[1]) / 2**20
    if free < gigabytes:
        raise SystemExit(f"This needs {gigabytes} GB of free memory and there is {free:.1f}. Wait for the other tests to finish.")


def unpack(side, prefixes, to):
    """Replaces exactly the folders a release ships, the way an update does."""
    for p in prefixes:
        shutil.rmtree(to / p, ignore_errors=True)
    for path, (z, name) in side.items():
        if path.startswith(prefixes):
            out = to / path
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(z.read(name))


class Rcon:
    def __init__(self, port):
        self.s = socket.create_connection(("127.0.0.1", port), timeout=900)
        self.send(3, "verify")

    def packet(self, kind, body):
        data = struct.pack("<ii", 7, kind) + body.encode() + b"\0\0"
        self.s.sendall(struct.pack("<i", len(data)) + data)

    def receive(self):
        def exactly(n):
            b = b""
            while len(b) < n:
                more = self.s.recv(n - len(b))
                if not more:
                    raise ConnectionError("the server went away")
                b += more
            return b
        data = exactly(struct.unpack("<i", exactly(4))[0])
        return data[8:-2].decode("utf-8", "replace")

    def send(self, kind, body):
        self.packet(kind, body)
        return self.receive()


class Server:
    def __init__(self, name, port=25600, memory="4500M"):
        self.dir, self.port, self.memory, self.p = RUN / name, port, memory, None
        self.dir.mkdir(parents=True, exist_ok=True)
        self.starts = 0

    def put(self, release):
        unpack(release.server, ("mods/", "config/", "kubejs/", "defaultconfigs/"), self.dir)
        for f in (HERE / "probes").glob("*.js"):
            shutil.copy(f, self.dir / "kubejs/server_scripts" / f.name)
        if not (self.dir / "libraries").exists():
            (self.dir / "libraries").symlink_to(install.LIB)
        (self.dir / "eula.txt").write_text("eula=true\n")  # Pedro accepted it for our private test servers of this pack
        props = {**PROPERTIES, "server-port": self.port, "rcon.port": self.port + 1}
        (self.dir / "server.properties").write_text("".join(f"{k}={v}\n" for k, v in props.items()))
        per_world = self.dir / "world/serverconfig"
        if per_world.exists():
            for f in (self.dir / "defaultconfigs").glob("*"):
                shutil.copy(f, per_world / f.name)

    def new_world(self):
        shutil.rmtree(self.dir / "world", ignore_errors=True)

    def start(self, limit=300):
        self.starts += 1
        self.log = self.dir / f"start-{self.starts}.log"
        args = install.LIB / f"net/minecraftforge/forge/{install.MC}-{install.FORGE}/unix_args.txt"
        self.p = subprocess.Popen([install.JAVA, f"-Xmx{self.memory}", "-XX:+UseSerialGC" if self.memory < "4" else "-XX:+UseG1GC", f"@{args}", "nogui"],
                                  cwd=self.dir, stdin=subprocess.DEVNULL, stdout=open(self.log, "w"), stderr=subprocess.STDOUT)
        end = time.time() + limit
        while not READY.search(self.text()):
            if self.p.poll() is not None or time.time() > end:
                self.kill()
                raise RuntimeError(f"the server did not start, see {self.log}\n{self.text()[-1500:]}")
            time.sleep(0.5)
        while True:
            try:
                self.rcon = Rcon(self.port + 1)
                return self
            except ConnectionRefusedError:
                time.sleep(0.2)

    def text(self):
        return self.log.read_text(errors="replace")

    def do(self, command):
        return self.rcon.send(2, command)

    def ask(self, question, **data):
        """Runs one probe from probes/verify.js and returns its answer."""
        out = self.dir / "kubejs/verify-answer.json"
        out.unlink(missing_ok=True)
        (self.dir / "kubejs/verify-question.json").write_text(json.dumps(data))
        said = self.do(f"verify {question}")
        if not out.exists():
            raise RuntimeError(f"probe {question} gave no answer: {said} {self.text()[-800:]}")
        answer = json.loads(out.read_text())
        if "error" in answer:
            raise RuntimeError(f"probe {question}: {answer['error']}")
        return answer["result"]

    def stop(self, limit=240):
        if self.p and self.p.poll() is None:
            self.do("stop")
            try:
                self.p.wait(limit)
            except subprocess.TimeoutExpired:
                self.kill()
                raise RuntimeError("the server did not stop by itself")

    def kill(self):
        if self.p and self.p.poll() is None:
            self.p.kill()
            self.p.wait()

    def troubles(self):
        """Crash reports, and errors that mean a part of the pack did not load."""
        out = [f"crash report {p.name}" for p in (self.dir / "crash-reports").glob("*.txt")] if (self.dir / "crash-reports").exists() else []
        return out + sorted({m for m in re.findall(r"(Encountered an unexpected exception.*|Exception in server tick loop.*|A single server tick took .*)", self.text())})

    def freezes(self, over=5.0):
        return [int(ms) / 1000 for ms in re.findall(r"Can't keep up! .*?Running (\d+)ms", self.text()) if int(ms) / 1000 >= over]
