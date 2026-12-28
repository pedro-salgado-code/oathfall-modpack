"""One release of the pack, read from the exact zips that Pedro gets."""
import functools, io, json, pathlib, re, tomllib, urllib.parse, urllib.request, zipfile

HERE = pathlib.Path(__file__).resolve().parent
BUILDS = pathlib.Path("/mnt/project-files/modpack/full-test-1.20.1")
TOOLS = pathlib.Path("/mnt/project-files/modpack/parts/tools")
CACHE = pathlib.Path("/tmp/verify-cache")


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8"}), timeout=120).read()


@functools.cache
def known_files():
    """CurseForge file id -> file name. Every ids list ever written counts, so older releases stay readable."""
    return {v["file"]: name for p in sorted(TOOLS.glob("curseforge-ids*.json")) for name, v in json.loads(p.read_text()).items()}


def parts(version, kind):
    found = sorted(BUILDS.glob(f"*-v{version}-{kind}*.zip"))
    if not found:
        raise SystemExit(f"No {kind} zip for version {version} in {BUILDS}")
    return found


class Release:
    def __init__(self, profile, server_zips):
        self.profile = zipfile.ZipFile(profile)
        self.server_zips = [zipfile.ZipFile(z) for z in server_zips]
        self.manifest = json.loads(self.profile.read("manifest.json"))
        self.version = self.manifest["version"]
        prefix = self.manifest.get("overrides", "overrides") + "/"
        self.client = {n[len(prefix):]: (self.profile, n) for n in self.profile.namelist() if n.startswith(prefix) and not n.endswith("/")}
        self.server = {n: (z, n) for z in self.server_zips for n in z.namelist() if not n.endswith("/")}

    @classmethod
    def named(cls, version):
        return cls(parts(version, "curseforge-profile")[-1], parts(version, "server-files"))

    @functools.cached_property
    def listed(self):
        """project id -> (file id, file name or None) from the CurseForge list"""
        return {f["projectID"]: (f["fileID"], known_files().get(f["fileID"])) for f in self.manifest["files"]}

    def client_jars(self):
        return {n for _, n in self.listed.values() if n and n.endswith(".jar")} | {p[5:] for p in self.client if p.startswith("mods/") and p.endswith(".jar")}

    def server_jars(self):
        return {p[5:] for p in self.server if p.startswith("mods/") and p.endswith(".jar")}

    @staticmethod
    def read(side, path):
        z, n = side[path]
        return z.read(n)

    def jar(self, name):
        """Bytes of a mod: from our zips, or downloaded from CurseForge once for the mods only players need."""
        for side in (self.server, self.client):
            if "mods/" + name in side:
                return self.read(side, "mods/" + name)
        return download(*next((p, i) for p, (i, n) in self.listed.items() if n == name))


@functools.cache
def curseforge_file(project, file_id):
    """What CurseForge itself says about a file. None when that project has no such file."""
    return json.loads(fetch(f"https://www.curseforge.com/api/v1/mods/{project}/files/{file_id}"))["data"]


def download(project, file_id):
    p = CACHE / "curseforge" / str(file_id)
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        name = urllib.parse.quote(curseforge_file(project, file_id)["fileName"])
        data = fetch(f"https://mediafilez.forgecdn.net/files/{file_id // 1000}/{file_id % 1000}/{name}")
        tmp = p.with_name(p.name + ".part")
        tmp.write_bytes(data)
        tmp.rename(p)
    return p.read_bytes()


def parse(path, data):
    """Settings file -> nested data. None for formats that are not settings."""
    text = data.decode("utf-8-sig", "replace")
    if path == "config/phantasm.json":  # this mod's own reader allows whole-line // comments
        text = "\n".join(l for l in text.split("\n") if not l.lstrip().startswith("//"))
    if path.endswith((".json", ".mcmeta")):
        return json.loads(text)
    if path.endswith(".toml"):
        return tomllib.loads(text)
    return None


def keys(data, at=()):
    """Every named setting inside nested data. Lists count as one value, because their entries come and go by design."""
    if not isinstance(data, dict):
        return {at}
    return {at}.union(*(keys(v, at + (k,)) for k, v in data.items())) if data else {at}


def mod_info(data):
    """(mod ids inside, {mod id: (needed mod id, side)}) of a jar, including jars packed inside it."""
    ids, needs = set(), []
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = z.namelist()
        if "META-INF/mods.toml" in names:
            text = z.read("META-INF/mods.toml").decode("utf-8", "replace").replace("\r", "")
            try:
                t = tomllib.loads(text)
                ids |= {m["modId"] for m in t.get("mods", [])}
                deps = t.get("dependencies", {})
                if isinstance(deps, dict):
                    needs = [(m, d["modId"], d.get("side", "BOTH").upper()) for m, ds in deps.items() for d in ds if d.get("mandatory")]
            except (tomllib.TOMLDecodeError, KeyError, TypeError):
                ids |= set(re.findall(r'(?m)^\s*modId\s*=\s*"([^"]+)"', text.split("[[dependencies")[0]))
        for n in names:
            if n.startswith("META-INF/jarjar/") and n.endswith(".jar"):
                inner, _ = mod_info(z.read(n))
                ids |= inner
    return ids, needs
