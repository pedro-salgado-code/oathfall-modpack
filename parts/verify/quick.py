#!/usr/bin/env python3
"""Quick file checks of a release against the one before it. No game needed, about 20 seconds.
usage: quick.py <new version> <previous version>      reads the zips in full-test-1.20.1/
       quick.py --files <profile.zip> <server.zip>[,<server part 2>...] <previous version>
Exit code 1 when anything fails."""
import concurrent.futures as cf, json, re, sys, zipfile
from release import HERE, Release, curseforge_file, keys, mod_info, parse

ACCEPTED = json.loads((HERE / "accepted.json").read_text())
CONFIG = ("config/", "kubejs/", "defaultconfigs/")


def curseforge_list(new, old):
    files = new.manifest["files"]
    if not files:
        yield "the CurseForge list is empty, so the import would show 0 mods"
        return
    seen = [f["projectID"] for f in files]
    yield from (f"project {p} is listed twice" for p in {p for p in seen if seen.count(p) > 1})
    yield from (f"{f} is not required, so CurseForge may skip it" for f in files if not f.get("required"))
    yield from (f"file {i} (project {p}) is missing from parts/tools/curseforge-ids*.json" for p, (i, n) in new.listed.items() if not n)
    if new.manifest["minecraft"] != old.manifest["minecraft"]:
        yield f"Minecraft or Forge changed: {old.manifest['minecraft']} to {new.manifest['minecraft']}"
    if new.version == old.version:
        yield f"both releases say they are version {new.version}"


def curseforge_files(new, old):
    def look(item):
        project, (file_id, name) = item
        f = curseforge_file(project, file_id)
        label = name or f"project {project}"
        if not f:
            return f"{label}: CurseForge has no file {file_id} in project {project}"
        if f["status"] != 4:
            return f"{label}: CurseForge no longer offers this file"
        if new.manifest["minecraft"]["version"] not in f["gameVersions"]:
            return f"{label}: not made for this Minecraft version"
        ours = new.server.get(f"mods/{name}")
        if ours and ours[0].getinfo(ours[1]).file_size != f["fileLength"]:
            return f"{label}: the server has a different file than the one players download"
    with cf.ThreadPoolExecutor(16) as pool:
        yield from filter(None, pool.map(look, new.listed.items()))


def lost(new, old):
    """name -> plain description, for everything the older release had and this one lacks"""
    out = {}
    names = lambda r: {p: n or f"project {p}" for p, (_, n) in r.listed.items()}
    slug = lambda jar: re.split(r"[-_ ]v?\d", jar, maxsplit=1)[0].lower()
    now, before = names(new), names(old)
    here = {slug(n) for n in now.values()} | {slug(j) for j in new.client_jars()}
    for p, n in before.items():
        if p not in now and slug(n) not in here:
            out[("shader pack " if n.endswith(".zip") else "mod ") + n] = "was in the CurseForge list"
    for j in old.client_jars() | old.server_jars():
        for r, where in ((new.client_jars(), "players"), (new.server_jars(), "the server")):
            had = j in (old.client_jars() if where == "players" else old.server_jars())
            if had and slug(j) not in {slug(x) for x in r}:
                out.setdefault("mod " + j, f"no longer reaches {where}")
    for side, a, b in (("players", new.client, old.client), ("server", new.server, old.server)):
        for path in b:
            if not path.startswith(CONFIG):
                continue
            if path not in a:
                out.setdefault("file " + path, f"no longer reaches the {side}")
            elif a[path][0].getinfo(a[path][1]).CRC != b[path][0].getinfo(b[path][1]).CRC:
                try:
                    x, y = parse(path, new.read(a, path)), parse(path, old.read(b, path))
                except ValueError:
                    continue
                gone = keys(y) - keys(x) if y is not None else set()
                for k in gone:
                    if k[:-1] not in gone:
                        out.setdefault(f"setting {path}: {' > '.join(map(str, k))}", "gone")
    return out


def nothing_lost(new, old):
    ok = ACCEPTED["removed"].get(new.version, {})
    yield from (f"{what} ({why})" for what, why in sorted(lost(new, old).items()) if what not in ok)


def quest_ids(r):
    """ids of chapters, missions and tasks, and ids of rewards"""
    progress, rewards = {}, {}
    for p in r.server:
        if p.startswith("config/ftbquests/quests/") and p.endswith(".snbt"):
            links = False
            inside = None  # indent of the rewards list we are in
            for line in r.read(r.server, p).decode().splitlines():
                indent = len(line) - len(line.lstrip("\t"))
                if re.match(r"\tquest_links: \[", line) and line.count("[") > line.count("]"):  # shortcuts to a mission in another chapter hold no progress
                    links = True
                elif line == "\t]":
                    links = False
                if links:
                    continue
                if inside is None and re.match(r"\s*rewards: \[", line) and line.count("[") > line.count("]"):
                    inside = indent
                into = rewards if inside is not None or "/reward_tables/" in p or re.match(r"\s*rewards: \[", line) else progress
                into.update({i: p for i in re.findall(r'\bid: "([0-9A-F]{16})"', line)})
                if inside == indent and line.strip().startswith("]"):
                    inside = None
    return progress, rewards


def quests_kept(new, old):
    (a, a_rewards), (b, b_rewards) = quest_ids(new), quest_ids(old)
    gone = sorted(set(b) - set(a))
    if gone:
        yield f"{len(gone)} of {len(b)} chapter, mission or task ids are gone, and saved progress hangs on them: {', '.join(gone[:5])} from {b[gone[0]]}"
    changed = set(b_rewards) - set(a_rewards)
    if changed:
        yield f"NOTE {len(changed)} of {len(b_rewards)} rewards were replaced. Finished missions offer their new reward again"


def client_only(jar):
    return any(jar.lower().startswith(p.lower()) for p in ACCEPTED["client_only"])


def server_matches_client(new, old):
    c, s = new.client_jars(), new.server_jars()
    yield from (f"{j} is on the server but players do not get it" for j in sorted(s - c) if not j.lower().startswith(tuple(p.lower() for p in ACCEPTED["server_only"])))
    yield from (f"{j} reaches players but is not on the server (add it to client_only in accepted.json only if the server never needs it)" for j in sorted(c - s) if not client_only(j))
    yield from (f"{j} is for players only but sits on the server" for j in sorted(s) if client_only(j))
    for p in sorted(q for q in set(new.client) | set(new.server) if q.startswith(CONFIG + ("mods/",))):
        if p in ACCEPTED["server_settings"]:
            if p not in new.server:
                yield f"{p} is missing from the server files"
            if p in new.client and b"savedLodsOnly" in new.read(new.client, p):
                yield f"{p} for players is the server's file, which stops their own far land"
            continue
        if p.startswith("mods/") and p not in new.client:
            continue
        if p not in new.client or p not in new.server:
            if not (p.startswith("mods/") and client_only(p[5:])):
                yield f"{p} is only in the {'server' if p in new.server else 'player'} files"
        elif new.client[p][0].getinfo(new.client[p][1]).CRC != new.server[p][0].getinfo(new.server[p][1]).CRC:
            yield f"{p} differs between player and server files"


def dependencies(new, old):
    infos = {j: mod_info(new.jar(j)) for j in new.client_jars() | new.server_jars()}
    for where, jars, skip in (("server", new.server_jars(), "CLIENT"), ("players", new.client_jars(), "SERVER")):
        have = {"minecraft", "forge", "java"}.union(*(infos[j][0] for j in jars))
        for j in sorted(jars):
            ids, needs = infos[j]
            needs = [d for _, d, side in needs if side != skip] + [d for i in ids for d in ACCEPTED["extra_needs"].get(i, [])]
            yield from (f"{j} needs the mod '{d}', which the {where} files lack" for d in sorted(set(needs)) if d not in have)


def files_readable(new, old):
    for p in new.server:
        if p.startswith(CONFIG):
            try:
                parse(p, new.read(new.server, p))
            except ValueError as e:
                yield f"{p} is broken: {e}"


def datapacks(new, old):
    owners = {}
    for p in new.server:
        m = re.match(r"config/openloader/(data|resources)/([^/]+)/(.+)", p)
        if m:
            owners.setdefault((m[1], m[2]), set()).add(m[3])
    for (kind, pack), files in owners.items():
        if "pack.mcmeta" not in files:
            yield f"openloader/{kind}/{pack} has no pack.mcmeta, so the game skips it"
    packs = {k: v for k, v in owners.items() if k[0] == "data"}
    seen = {}
    for (_, pack), files in packs.items():
        for f in files - {"pack.mcmeta"}:
            if f.endswith("loot_modifiers/global_loot_modifiers.json") and not parse("x.json", new.read(new.server, f"config/openloader/data/{pack}/{f}")).get("replace"):
                continue  # Forge joins these lists
            if f in seen and "/tags/" not in f:
                yield f"data packs {seen[f]} and {pack} both contain {f}, and the load order is random"
            seen[f] = pack


def old_bugs(new, old):
    """One rule per bug that already reached Pedro or a test world."""
    cfg = lambda p: parse(p, new.read(new.server, p)) if p in new.server else None
    races = cfg("defaultconfigs/elementary_races-settlements.toml")
    if any(j.startswith("elementary_races") for j in new.server_jars()):
        if not races or keys_named(races, "dwarfCapitalEnabled") != [False]:
            yield "the Races dwarf city search is on, which froze the server 30 s at a time"
    cache = cfg("config/rpg_series/tag_cache.json")
    if not cache or sum(map(len, cache["cache"].values())) < 100:
        yield "config/rpg_series/tag_cache.json is empty, so a new server gives almost no class loot"
    overlap = cfg("config/structurify.json")["general"]["prevent_structure_overlap"]
    fixed = any("keepplaces" in j for j in new.server_jars())
    for j in new.server_jars():
        if j.startswith("rpgpack-balance"):
            with new.server["mods/" + j][0].open("mods/" + j) as f:
                fixed |= any("KeepPlacesMixin" in n for n in zipfile.ZipFile(f).namelist())
    if overlap and not fixed:
        yield "Structurify still forgets places after a restart (needs our KeepPlaces fix)"
    if any(j.lower().startswith("modernfix") for j in new.server_jars()):
        path = "config/modernfix-mixins.properties"
        text = new.read(new.server, path).decode() if path in new.server else ""
        if not re.search(r"(?m)^\s*mixin\.perf\.release_protochunks\s*=\s*false\s*$", text):
            yield "ModernFix release_protochunks is on, so the server hangs on 'Saving worlds' when it stops while new land is made"
    spiders = re.compile(rb"threateningly_mobs:(shadow_spider|ice_weaver|cave_hunter|ice_brood_mother)")
    lists = [p for p in new.server if p.startswith("config/openloader/data/") and p.endswith(".json") and spiders.search(new.read(new.server, p))]
    if lists:
        yield f"{len(lists)} monster lists hold modded spiders, which Pedro does not want: {lists[0]}"
    if "kubejs/server_scripts/no_modded_spiders.js" not in new.server:
        yield "no_modded_spiders.js is missing, so modded spiders stay in worlds that already exist"
    if any(j.startswith("aether-") for j in new.server_jars()):
        shown = [p for p in new.server if p.startswith("config/openloader/data/") and re.search(r"/curios/slots/aether_\w+\.json$", p)
                 and {"replace": True, "use_native_gui": True}.items() <= parse(p, new.read(new.server, p)).items()]
        if len(shown) < 6:
            yield f"only {len(shown)} of 6 Aether slots show in the accessories screen (G), so worn gloves look lost"
    if any(j.startswith(("bards_rpg", "forcemaster_rpg")) for j in new.client_jars()) and not any(j.startswith("oathfall-held-models") for j in new.client_jars()):
        yield "oathfall-held-models is missing, so lutes, lyres and knuckles are a purple cube in the hand"
    listed = " ".join(n or "" for _, n in new.listed.values())
    yield from (f"the {s} shader pack is missing" for s in ("Bliss", "ComplementaryUnbound") if s not in listed)
    keybinds = "config/defaultoptions/keybindings.txt"
    want = {"key_iris.keybind.reload:key.keyboard.unknown": "R reloads shaders while rolling", "key_gui.xaero_enlarge_map:key.keyboard.unknown": "Z zooms and enlarges the map"}
    text = new.read(new.client, keybinds).decode() if keybinds in new.client else ""
    yield from (f"key clash is back: {why}" for line, why in want.items() if line not in text)


def keys_named(d, name):
    return [v for k, v in d.items() if k == name] + [x for v in d.values() if isinstance(v, dict) for x in keys_named(v, name)]


CHECKS = {
    "CurseForge list is filled and valid": curseforge_list,
    "CurseForge offers every listed file": curseforge_files,
    "Nothing disappeared since the last version": nothing_lost,
    "Quest progress survives the update": quests_kept,
    "Server and player files match": server_matches_client,
    "Every mod has the mods it needs": dependencies,
    "Settings files are readable": files_readable,
    "Data packs load and do not fight": datapacks,
    "Old bugs stay fixed": old_bugs,
}


def failures(problems):
    """Lines that start with NOTE are worth reading but do not stop a release."""
    return [p for p in problems if not p.startswith("NOTE ")]


def run(new, old):
    results = {}
    for name, check in CHECKS.items():
        try:
            results[name] = list(check(new, old))
        except Exception as e:
            results[name] = [f"the check itself crashed: {type(e).__name__}: {e}"]
    return results


def main(argv):
    if argv[0] == "--files":
        new, old = Release(argv[1], argv[2].split(",")), Release.named(argv[3])
    else:
        new, old = Release.named(argv[0]), Release.named(argv[1])
    print(f"{new.version} against {old.version}")
    results = run(new, old)
    for name, problems in results.items():
        print("FAIL" if failures(problems) else "ok  ", name)
        for p in problems[:25]:
            print("       -", p)
        if len(problems) > 25:
            print(f"       - and {len(problems) - 25} more")
    failed = sum(bool(failures(p)) for p in results.values())
    print(f"{len(results) - failed} of {len(results)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1:]))
