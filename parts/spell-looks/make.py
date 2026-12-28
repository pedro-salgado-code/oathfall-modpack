"""make.py <elemental_wizards jar> [out dir]
Gives water spells a new look: writes a data pack that replaces their spell files. Only effects and sounds change;
the script stops if anything else differs from the mod's own file."""
import copy, json, pathlib, sys, zipfile
import art

jar = zipfile.ZipFile(sys.argv[1])
out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else pathlib.Path(__file__).parent / "config/openloader")
data, res = out / "data/oathfall_spell_looks", out / "resources/oathfall_spell_looks"
NS = "data/elemental_wizards_rpg/spell/"
AQUA, DEEP, FOAM, TEAL = 0x33CCFFFF, 0x2266FFFF, 0xCCF6FFFF, 0x22FFDDFF   # red, green, blue, opacity


def p(name, count, shape="SPHERE", anchor="ENTITY", speed=(0.05, 0.2), color=None, scale=None, motion=None, facing=None, follow_range=False, **batch):
    if name.startswith(W):   # the mod's own water particles never draw in this pack, so each has a stand-in that does
        name, tint = STAND_INS[name[len(W):]]
        color = color or tint
    look = {k: v for k, v in dict(color=color, scale=scale, motion=motion, facing=facing, scale_with="RANGE" if follow_range else None).items() if v is not None}
    return {"id": name if ":" in name else "spell_engine:" + name, "appearance": look,
            "batch": {"count": float(count), "shape": shape, "anchor": anchor, "min_speed": speed[0], "max_speed": speed[1], **batch}}


def ring(effect, color, scale=None, anchor="GROUND", facing=None, follow_range=False):
    return p(effect, 1, "NONE", anchor, (0, 0), color, scale, facing=facing, follow_range=follow_range)


W = "more_rpg_classes:"
STAND_INS = {"big_splash": ("magic_frost", AQUA), "water_splash": ("minecraft:splash", None), "water_drop": ("minecraft:falling_water", None),
             "water_mist": ("smoke_medium", FOAM), "bubble": ("minecraft:bubble_pop", None)}


def shape(name, ticks, size, grow=None, spin=0, up=0.0, delay=0, rise=False):
    """one of our models: appears after `delay` ticks, grows from `grow` times its size, shrinks away at the end"""
    moves = []
    start = 0.0 if grow is None else grow
    if delay:
        first = [{"operation": "scale", "x": -1.0, "y": -1.0, "z": -1.0}]
    else:
        first = [{"operation": "scale", "x": start - 1, "y": -1.0 if rise else start - 1, "z": start - 1}]
    grown = min(ticks - 1, delay + max(2, (ticks - delay) // 3))
    if delay:
        moves.append({"start": delay, "end": delay + 1, "operation": "scale", "x": start, "y": 0.0 if rise else start, "z": start})
    moves.append({"start": delay + (1 if delay else 0), "end": grown, "easing": "EASE_OUT_CUBIC", "operation": "scale",
                  "x": 1 - start, "y": 1.0 if rise else 1 - start, "z": 1 - start})
    end = max(grown, ticks - max(3, ticks // 5))
    moves.append({"start": end, "end": ticks, "easing": "EASE_IN_CUBIC", "operation": "scale", "x": -1.0, "y": -1.0, "z": -1.0})
    if spin:
        moves.append({"start": 0, "end": ticks, "easing": "LINEAR", "operation": "rotate", "x": 0.0, "y": float(spin), "z": 0.0})
    return {"model_id": "oathfall_looks:spell_effect/" + name, "light_emission": "RADIATE", "scale": size, "duration": ticks,
            "positioning": {"vertical": up}, "initial": first, "animations": moves}


def cast_look(spell, *more):
    if "active" not in spell:
        return
    spell["active"]["cast"]["particles"] += [
        p("magic_spark", 2, "PIPE", speed=(0.05, 0.15), color=AQUA, motion="ASCEND", width_factor=2.5),
        p(W + "water_drop", 2, "PIPE", speed=(0.05, 0.12), width_factor=3.0),
        *more]


def waterball(s):
    cast_look(s)
    s["release"]["visuals"] = {"particles": [
        p(W + "water_splash", 6, speed=(0.1, 0.25))],
        "models": [shape("circle", 14, 1.0, grow=0.2, spin=180, up=0.05)]}
    proj = s["deliver"]["projectile"]["projectile"]["client_data"]
    proj["light_level"] = 12
    proj["travel_particles"] += [
        p("magic_spell", 4, "CIRCLE", speed=(0.02, 0.1), color=AQUA, motion="FLOAT", alignment="LOOK", scale=0.35),
        p("magic_spark", 3, "CIRCLE", speed=(0.02, 0.08), color=FOAM, motion="FLOAT", alignment="LOOK", scale=0.35),
        p(W + "bubble", 1, "CIRCLE", speed=(0.05, 0.15), alignment="LOOK"),
        p(W + "water_drop", 2, "CIRCLE", speed=(0.02, 0.1), alignment="LOOK")]
    fx = proj["composite_model"]["models"][0]["fx"]
    fx["scale"], fx["light_emission"] = 1.3, "RADIATE"
    proj["composite_model"]["models"].append({"rotate_degrees_per_tick": 35.0, "fx": {"model_id": "oathfall_looks:spell_effect/orbit", "light_emission": "RADIATE", "scale": 0.9}})
    hit = {"particles": [
        ring("area_effect_658", AQUA, 0.9),
        p("magic_spark", 14, speed=(0.2, 0.5), color=AQUA, motion="DECELERATE", scale=0.4),
        p(W + "water_splash", 8, speed=(0.1, 0.3)),
        p("magic_spark", 8, speed=(0.25, 0.5), color=FOAM, motion="DECELERATE", scale=0.4),
        p(W + "bubble", 10, speed=(0.1, 0.25))],
        "models": [shape("dome", 11, 1.7, grow=0.2, spin=90), shape("ring", 14, 2.2, grow=0.2, up=0.1), shape("crown", 14, 1.8, rise=True, grow=0.6)]}
    s["impacts"][0]["visuals"] = hit


def springwater(s):
    cast_look(s)
    s["release"]["visuals"] = {"particles": [
        ring("area_effect_658", FOAM, follow_range=True),
        p(W + "big_splash", 20, "PIPE", speed=(0.1, 0.4), width_factor=9.0, vertical_origin=0.1),
        p(W + "water_splash", 20, "CIRCLE", speed=(0.3, 0.7), vertical_origin=0.1),
        p("magic_spark", 25, "CIRCLE", speed=(0.5, 0.6), color=AQUA, motion="DECELERATE", vertical_origin=0.1),
        ],
        "models": [shape("circle", 50, 4.0, grow=0.6, spin=120, up=0.05), shape("ring", 16, 4.2, grow=0.55, up=0.15), shape("ring", 24, 4.2, grow=0.55, up=0.25, delay=5),
                   shape("geysers", 24, 3.6, grow=0.6, rise=True, spin=30)]}
    s["release"]["sound"] = {"id": "more_rpg_classes:water_magic_impact1", "volume": 1.4}
    for i in s["impacts"]:
        kind = i["action"]["type"]
        if kind in ("HEAL", "DAMAGE"):
            c = TEAL if kind == "HEAL" else DEEP
            # the heal lands on you too: no burst at the feet there, it hides your character
            i["visuals"]["particles"] += ([] if kind == "HEAL" else [ring("area_effect_637", c, 1.0)]) + [p("magic_spark", 20 if kind == "DAMAGE" else 8, "PILLAR", speed=(0.1, 0.4), color=c, motion="DECELERATE")]


def rain(s):
    cast_look(s)
    s["release"]["visuals"] = {"particles": [
        ring("area_effect_658", FOAM, follow_range=True),
        p("magic_spark", 40, "CIRCLE", speed=(0.4, 0.6), color=FOAM, motion="DECELERATE", vertical_origin=0.1)],
        "models": [shape("circle", 240, 3.4, grow=0.6, spin=720, up=0.05), shape("circle", 240, 2.2, grow=0.2, spin=-960, up=5.2, delay=8),
                   shape("ring", 20, 3.6, grow=0.55, up=0.15),
                   shape("geysers", 22, 2.6, grow=0.5, rise=True)]}


def rain_tick(s):
    for i in s["impacts"]:
        c = TEAL if i["action"]["type"] == "HEAL" else DEEP
        i["visuals"]["particles"] += [ring("area_effect_658", c, 0.8), p("magic_spark", 15, "PILLAR", speed=(0.1, 0.4), color=c, motion="DECELERATE"),
                                      p(W + "water_splash", 4, speed=(0.05, 0.2))]
        i["visuals"]["models"] = [shape("ring", 10, 0.7, grow=0.2, up=0.1), shape("crown", 12, 0.9, rise=True, grow=0.6)]
        if i["action"]["type"] == "HEAL":   # you stand in your own rain: no water rising over your legs
            del i["visuals"]["models"][1]


def water_whip(s):
    cast_look(s)
    s["release"]["visuals"]["particles"] += [p(W + "water_splash", 8, speed=(0.1, 0.3))]
    s["release"]["visuals"]["models"] = [shape("lash", 12, 6.0, grow=0.15, up=0.7)]
    hit = s["impacts"][0]["visuals"]
    hit["particles"] += [ring("area_effect_658", AQUA, 0.9), p("magic_spark", 8, speed=(0.25, 0.5), color=FOAM, motion="DECELERATE"),
                         p(W + "water_splash", 10, speed=(0.15, 0.35))]
    hit["models"] = [shape("strike", 12, 1.6, grow=0.3), shape("ring", 12, 1.6, grow=0.2, up=0.1), shape("crown", 12, 1.2, rise=True, grow=0.6)]


def rest(s):
    """the file without anything that is only seen or heard"""
    if isinstance(s, dict):
        return {k: rest(v) for k, v in s.items() if k not in ("particles", "travel_particles", "visuals", "sound", "client_data")}
    return [rest(v) for v in s] if isinstance(s, list) else s


for name, change in {"aqua_waterball": waterball, "aqua_springwater": springwater, "aqua_water_whip": water_whip,
                     "aqua_healing_rain": rain, "helper/aqua_healing_rain_impact": rain_tick}.items():
    old = json.loads(jar.read(NS + name + ".json"))
    new = copy.deepcopy(old)
    change(new)
    assert rest(new) == rest(old), name + ": something other than looks and sounds changed"
    to = data / (NS + name + ".json")
    to.parent.mkdir(parents=True, exist_ok=True)
    to.write_text(json.dumps(new, indent=1))
    print("ok", name)
(data / "pack.mcmeta").write_text(json.dumps({"pack": {"pack_format": 15, "description": "Oathfall spell looks"}}))
art.write(res)
