"""Reads the spawners out of a structure template."""
import gzip, struct

def parse(b):
    p = 0
    def text():
        nonlocal p
        n = struct.unpack_from(">H", b, p)[0]; p += 2 + n
        return b[p - n:p].decode("utf8", "replace")
    def value(t):
        nonlocal p
        if t in (1, 2, 3, 4, 5, 6):
            f, size = {1: (">b", 1), 2: (">h", 2), 3: (">i", 4), 4: (">q", 8), 5: (">f", 4), 6: (">d", 8)}[t]
            p += size
            return struct.unpack_from(f, b, p - size)[0]
        if t in (7, 11, 12):
            n = struct.unpack_from(">i", b, p)[0]; p += 4 + n * {7: 1, 11: 4, 12: 8}[t]
            return None
        if t == 8: return text()
        if t == 9:
            e, n = b[p], struct.unpack_from(">i", b, p + 1)[0]; p += 5
            return [value(e) for _ in range(n)]
        d = {}
        while True:
            e = b[p]; p += 1
            if e == 0: return d
            k = text(); d[k] = value(e)
    t = b[p]; p += 1; text()
    return value(t)

def spawner_mobs(raw):
    """Monster ids of the vanilla spawners in a template, in block order."""
    data = gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw
    if b"spawner" not in data: return []
    t = parse(data)
    palette = t.get("palette") or t["palettes"][0]
    out = []
    for block in t.get("blocks", []):
        if palette[block["state"]]["Name"] == "minecraft:spawner":
            e = ((block.get("nbt") or {}).get("SpawnData") or {})
            out.append((e.get("entity") or e).get("id", ""))
    return out
