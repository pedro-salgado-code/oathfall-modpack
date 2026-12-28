"""Real game clients, each in its own virtual screen and folder."""
import hashlib, json, os, shutil, subprocess, time
import install
from game import RUN, unpack
from release import download

HEAVY = ("DistantHorizons", "oathfall-speed", "oculus", "Enhanced-Celestials-2-Shaders", "AmbientSounds", "CreativeCore", "particlerain", "reactivemusic", "oathfall-music")  # left out for a second player, to save memory


def classpath():
    forge, vanilla = json.loads(install.FORGE_JSON.read_text()), json.loads(install.VANILLA_JSON.read_text())
    seen, out = set(), []
    for l in forge["libraries"] + [l for l in vanilla["libraries"] if install.on_linux(l)]:
        p = install.LIB / l["downloads"]["artifact"]["path"]
        key = str(p.parent.parent) + ("natives" if "natives" in p.name else "")
        if key not in seen:
            seen.add(key)
            out.append(str(p))
    return out


def offline_id(player):
    """The id an offline server gives this name. With a wrong one, FTB Teams does not work in the game."""
    b = bytearray(hashlib.md5(f"OfflinePlayer:{player}".encode()).digest())
    b[6], b[8] = b[6] & 0x0F | 0x30, b[8] & 0x3F | 0x80
    return b.hex()


class Client:
    def __init__(self, name, player, display, memory="3G"):
        self.dir, self.player, self.display, self.memory = RUN / name, player, f":{display}", memory
        self.dir.mkdir(parents=True, exist_ok=True)
        self.env = {**os.environ, "DISPLAY": self.display, "LIBGL_ALWAYS_SOFTWARE": "1", "LP_NUM_THREADS": "2"}
        self.p = self.screen = None

    def put(self, release, light=False):
        """What the CurseForge app builds from the profile: listed mods and shader packs, then our own files on top."""
        shutil.rmtree(self.dir)   # the app makes a new folder for every import, with fresh key settings
        self.dir.mkdir()
        unpack(release.client, ("mods/", "config/", "kubejs/", "defaultconfigs/"), self.dir)
        for jar in (self.dir / "mods").iterdir() if light else ():   # our own bundled jars
            if jar.name.startswith(HEAVY):
                jar.unlink()
        for project, (file_id, name) in release.listed.items():
            if light and name.startswith(HEAVY):
                continue
            to = self.dir / ("shaderpacks" if name.endswith(".zip") else "mods") / name
            to.parent.mkdir(exist_ok=True)
            to.write_bytes(release.jar(name) if name.endswith(".jar") else download(project, file_id))

    def start(self, port):
        self.log = self.dir / "client.log"
        args = json.loads(install.FORGE_JSON.read_text())
        fill = lambda a: a.replace("${library_directory}", str(install.LIB)).replace("${classpath_separator}", ":").replace("${version_name}", "forge-client")
        assets = install.ROOT / "assets"
        (assets / "indexes").mkdir(parents=True, exist_ok=True)
        (assets / "indexes/5.json").write_text('{"objects":{}}')
        jar = install.ROOT / "forge-client.jar"   # the loader ignores the plain game jar by this name
        if not jar.exists():
            shutil.copy(install.ROOT / "client.jar", jar)
        self.screen = subprocess.Popen(["Xvfb", self.display, "-screen", "0", "854x480x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1)
        self.p = subprocess.Popen([install.JAVA, f"-Xmx{self.memory}", "-XX:+UseSerialGC", *map(fill, args["arguments"]["jvm"]), "-cp", ":".join(classpath() + [str(jar)]),
                                   args["mainClass"], *args["arguments"]["game"], "--version", install.MC, "--gameDir", str(self.dir), "--assetsDir", str(assets), "--assetIndex", "5",
                                   "--username", self.player, "--accessToken", "0", "--uuid", offline_id(self.player), "--width", "854", "--height", "480", "--quickPlayMultiplayer", f"127.0.0.1:{port}"],
                                  cwd=self.dir, env=self.env, stdin=subprocess.DEVNULL, stdout=open(self.log, "w"), stderr=subprocess.STDOUT)
        return self

    def alive(self):
        return self.p.poll() is None and not list((self.dir / "crash-reports").glob("*"))

    def x(self, *args):
        subprocess.run(["xdotool", *map(str, args)], env=self.env, check=True, capture_output=True)

    def click(self, x, y):
        self.x("mousemove", x, y)
        time.sleep(0.5)
        self.x("click", 1)
        time.sleep(2)

    def say(self, text):
        """Types into the chat like a person. Some party commands refuse to run for someone else."""
        self.x("key", "t")
        time.sleep(1)
        self.x("type", "--delay", "30", text)
        time.sleep(0.5)
        self.x("key", "Return")
        time.sleep(2)

    def picture(self, name):
        out = self.dir / f"{name}.png"
        subprocess.run(["import", "-window", "root", str(out)], env=self.env, check=True)
        return out

    def colors(self, *points):
        where = " ".join(f"%[pixel:p{{{x},{y}}}]" for x, y in points)
        return subprocess.run(["convert", str(self.picture("now")), "-format", where, "info:"], check=True, capture_output=True, text=True).stdout.split()

    def choose_race(self):
        """Every new player starts on this screen, and it takes all keys and clicks. A slow game can miss a click."""
        gone = 0  # the screen can also appear late, so it must stay away for three looks
        for _ in range(16):
            if self.colors((60, 434), (8, 200)) != ["srgb(49,52,49)", "srgb(9,14,11)"]:
                gone += 1
                if gone == 3:
                    return
                time.sleep(4)
                continue
            gone = 0
            self.click(735, 434)
            self.x("mousemove", 427, 240)
            time.sleep(3)
        raise RuntimeError(f"{self.player} could not leave the race screen, see {self.picture('race-screen')}")

    def stop(self):
        for p in (self.p, self.screen):
            if p and p.poll() is None:
                p.terminate()
                try:
                    p.wait(20)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait()
