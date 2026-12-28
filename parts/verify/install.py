#!/usr/bin/env python3
"""Installs Minecraft 1.20.1 + Forge for tests, server and client side by side, in /tmp/verify-cache/mc. Safe to run again.
Forge's own installer cannot be used here, because the host it asks for Mojang's name list is blocked. This runs its steps instead."""
import concurrent.futures as cf, json, os, pathlib, subprocess, zipfile
from release import CACHE, fetch

MC, FORGE = "1.20.1", "47.4.32"
ROOT = CACHE / "mc"
LIB = ROOT / "libraries"
JAVA = "/usr/lib/jvm/java-17-openjdk-amd64/bin/java"
FORGE_JSON = ROOT / "forge.json"
VANILLA_JSON = ROOT / "vanilla.json"
DONE = ROOT / f"done-{FORGE}"


def get(url, to):
    if not to.exists():
        to.parent.mkdir(parents=True, exist_ok=True)
        tmp = to.with_name(to.name + ".part")
        tmp.write_bytes(fetch(url))
        tmp.rename(to)
    return to


def maven(coordinate):
    c, _, ext = coordinate.partition("@")
    group, name, version, *extra = c.split(":")
    return LIB / group.replace(".", "/") / name / version / f"{name}-{version}{''.join('-' + e for e in extra)}.{ext or 'jar'}"


def on_linux(lib):
    allowed = "rules" not in lib
    for r in lib.get("rules", []):
        if r.get("os", {}).get("name", "linux") == "linux":
            allowed = r["action"] == "allow"
    return allowed


def install():
    if DONE.exists():
        return
    subprocess.run([JAVA, "-version"], check=True, capture_output=True)
    ROOT.mkdir(parents=True, exist_ok=True)
    inst = get(f"https://maven.minecraftforge.net/net/minecraftforge/forge/{MC}-{FORGE}/forge-{MC}-{FORGE}-installer.jar", ROOT / "installer.jar")
    z = zipfile.ZipFile(inst)
    profile, forge = json.loads(z.read("install_profile.json")), json.loads(z.read("version.json"))
    FORGE_JSON.write_text(json.dumps(forge))
    index = json.loads(fetch("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"))
    get(next(v["url"] for v in index["versions"] if v["id"] == MC), VANILLA_JSON)
    vanilla = json.loads(VANILLA_JSON.read_text())
    libs = {l["downloads"]["artifact"]["path"]: l["downloads"]["artifact"]["url"] for l in profile["libraries"] + forge["libraries"] + [l for l in vanilla["libraries"] if on_linux(l)]}
    with cf.ThreadPoolExecutor(12) as pool:
        list(pool.map(lambda i: get(i[1], LIB / i[0]), [i for i in libs.items() if i[1]]))
    for n in z.namelist():
        if n.startswith("maven/") and not n.endswith("/"):
            to = LIB / n[6:]
            to.parent.mkdir(parents=True, exist_ok=True)
            to.write_bytes(z.read(n))
    for side in ("server", "client"):  # one after the other: both write the same name lists
        patch(side, z, profile, vanilla)
    DONE.touch()


def patch(side, z, profile, vanilla):
    jar = get(vanilla["downloads"][side]["url"], ROOT / f"{side}.jar")
    values = dict(SIDE=side, MINECRAFT_JAR=str(jar), MINECRAFT_VERSION=MC, ROOT=str(ROOT), INSTALLER=str(ROOT / "installer.jar"), LIBRARY_DIR=str(LIB))
    for k, v in profile["data"].items():
        v = v[side]
        if v[0] == "[":
            values[k] = str(maven(v[1:-1]))
        elif v[0] == "'":
            values[k] = v[1:-1]
        else:
            p = ROOT / "data" / side / v.strip("/")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(z.read(v[1:]))
            values[k] = str(p)
    for step in profile["processors"]:
        if side not in step.get("sides", [side]):
            continue
        args = []
        for a in step["args"]:
            a = str(maven(a[1:-1])) if a[0] == "[" else a
            for k, v in values.items():
                a = a.replace("{" + k + "}", v)
            args.append(a)
        for a in args:
            if a.startswith(str(LIB)):
                pathlib.Path(a).parent.mkdir(parents=True, exist_ok=True)
        if "DOWNLOAD_MOJMAPS" in args:
            get(vanilla["downloads"][side + "_mappings"]["url"], pathlib.Path(args[args.index("--output") + 1]))
            continue
        tool = maven(step["jar"])
        manifest = zipfile.ZipFile(tool).read("META-INF/MANIFEST.MF").decode()
        main = next(l.split(": ")[1].strip() for l in manifest.splitlines() if l.startswith("Main-Class"))
        r = subprocess.run([JAVA, "-cp", ":".join(map(str, [tool, *map(maven, step["classpath"])])), main, *args], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"{side}: {step['jar']} failed\n{(r.stdout + r.stderr)[-1500:]}")


if __name__ == "__main__":
    install()
    print("installed in", ROOT)
