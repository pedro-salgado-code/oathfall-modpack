#!/usr/bin/env python3
"""Writes the settings and the English texts of the racial powers.
Usage: make.py ELEMENTARY_RACES_JAR   (default-common.toml is the file Races 4.0.0 writes by itself)"""
import json, pathlib, re, sys, zipfile

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "config"

SETTINGS = {
    "abilities": dict(
        humanRecoveryCooldownSeconds=60, humanRecoveryHearts=4.0,
        elfForestStepCooldownSeconds=40, elfForestStepDurationSeconds=8,
        dwarfStoneSkinDurationSeconds=8,
        orcWarCryCooldownSeconds=60, orcWarCryDurationSeconds=8,
        giantStompCooldownSeconds=45, giantStompRadius=5, giantStompSlownessDurationSeconds=4, giantStompKnockbackStrength=0.8,
        tieflingFlameCooldownSeconds=45, tieflingFlameRange=6, tieflingFlameDamageHearts=3.0, tieflingFlameBurnSeconds=5,
        fairyFlightCooldownSeconds=75, fairyFlightDurationSeconds=10,
        tritonDashCooldownSeconds=15, tritonDashStrength=1.0,
        lupineHowlDurationSeconds=8, lupineHowlRadius=24,
        faunLeapCooldownSeconds=12, faunLeapHorizontalStrength=1.1),
    "elfTalents": dict(
        eyeCooldown=40, eyeSpeedSeconds=8, eyeDrawPercent=30.0, eyeDamagePercent=30.0, eyeShots=6,
        veilCooldown=40, veilSpeedSeconds=8, veilJumpSeconds=10,
        shelterCooldown=40, shelterSpeedSeconds=8),
    "orcTalents": dict(
        furyCooldown=60, furyStrengthSeconds=10, furySpeedSeconds=10, furyGrowthSeconds=10,
        roarCooldown=60, roarStrengthSeconds=10, roarResistanceSeconds=12, roarGrowthSeconds=12,
        hordeCooldown=60, hordeStrengthSeconds=10, hordeAllySeconds=10, hordeGrowthSeconds=10, hordeRadius=12.0),
    "dwarfTalents": dict(
        heartCooldown=60, heartResistanceSeconds=8, heartHasteSeconds=20, heartStoneSeconds=8,
        shatterCooldown=60, shatterResistanceSeconds=8, shatterStoneSeconds=8, shatterDamage=8.0, shatterRadius=4.0, shatterKnockback=0.9,
        fortressCooldown=60, fortressResistanceSeconds=15, fortressSlownessSeconds=5, fortressStoneSeconds=15),
    "giantTalents": dict(
        devastatingCooldown=45, devastatingRadius=6.0, devastatingKnockback=1.1, devastatingDamage=12.0, devastatingSlowSeconds=5,
        monolithCooldown=45, marchCooldown=45, marchSeconds=12),
    "tieflingTalents": dict(
        infernoCooldown=45, infernoRange=8.0, infernoDamage=12.0, infernoBurnSeconds=8,
        doomCooldown=45, doomDebuffSeconds=8, awakeningCooldown=45, awakeningSeconds=15),
    "fairyTalents": dict(
        galeSeconds=16, galeCooldown=75, galeFlightBonusPercent=35.0,
        groveSeconds=10, groveCooldown=75, groveRadius=8.0,
        formSeconds=14, formCooldown=75),
    "tritonTalents": dict(
        wakeCooldown=15, wakeSwimPercent=40.0, wakeSeconds=8,
        carapaceCooldown=40, carapaceSeconds=12,
        chargeCooldown=15, chargeDamage=8.0),
    "lupineTalents": dict(
        instinctRadius=32, instinctSeconds=12, instinctCooldown=45,
        furyRadius=24, furySeconds=10, furyDamagePercent=25.0, furySpeedSeconds=10, furyCooldown=45,
        packHowlRadius=24, packOutlineSeconds=8, packSpeedSeconds=10, packAbsorptionSeconds=15, packRadius=12, packCooldown=45),
    "faunTalents": dict(
        adventurerCooldown=12, chargeDamage=10.0, chargeKnockback=1.2, chargeCooldown=12,
        danceAllySeconds=10, danceSelfSeconds=10, danceCooldown=40),
}

GEAR = "plus half your weapon damage or spell power"
CATALOG = {
    "human": "Gradually restores 4 hearts over 4 seconds. Requires missing health. Cooldown: 60 seconds.",
    "elf": "Speed II for 8 seconds. Cooldown: 40 seconds.",
    "dwarf": "Resistance II and a stone appearance for 8 seconds. Reduces most damage by 40%%. Cooldown: 60 seconds.",
    "orc": "Strength II for 8 seconds, with a roar, particles and 10%% visual growth. Normal hitbox and reach. Cooldown: 60 seconds.",
    "giant": f"From solid ground, hits visible enemies within 5 blocks for 3 hearts {GEAR}, knocks them back and applies Slowness II for 4 seconds. Cooldown: 45 seconds.",
    "tiefling": f"Fire in a frontal cone of 6 blocks: 3 hearts {GEAR}, and 5 seconds of burning. Does not burn blocks. Cooldown: 45 seconds.",
    "fairy": "Free flight for 10 seconds. Space ascends and Shift descends. If still airborne when it ends: Slow Falling for 5 seconds. Cooldown: 75 seconds.",
    "triton": "A strong dash in the direction you are looking, in water and on land. Cooldown: 15 seconds.",
    "lupine": "Strength I and Speed I for 8 seconds. Also detects hostile creatures and enemy players up to 24 blocks away, even through walls. Respects allies, invisibility and PvP protections. Cooldown: 45 seconds.",
    "faun": "A long forward leap from solid ground, out of water or lava and without riding or flying. Cooldown: 12 seconds.",
}
# %N$s are filled in by the game from the settings above.
POWERS = {
    "pioneer_breath": "Recover 7 hearts over 7 s and gain Speed II for 12 s.",
    "unyielding_breath": "Recover 5 hearts over 5 s and gain Resistance I for 12 s.",
    "shared_breath": "You: 5 hearts over 5 s.\nPlayers within 8 blocks: 5 hearts over 5 s and Regeneration I for 10 s. The caster does not receive regeneration.",
    "forest_step": "Speed II for %1$s s.",
    "ancestral_eye": ("Speed I:", "Speed II:"),
    "forest_veil": ("Speed I:", "Speed II:"),
    "ancestral_shelter": "Speed II: %1$s s. Resistance I: %2$s s. Absorption II: %3$s s (4 temporary hearts).",
    "war_cry": ("Strength I:", "Strength II:"),
    "ancestral_fury": "Strength III: %1$s s. Speed II: %2$s s. Cosmetic growth: +%4$s%% for %3$s s.",
    "unbreakable_roar": ("Strength I:", "Strength II:"),
    "horde_call": "You: Strength II %1$s s (no Speed). Other players within %5$s blocks at activation: Strength II and Speed I %2$s s. Cosmetic growth +%4$s%%: %3$s s.",
    "stone_skin": ("Resistance I ", "Resistance II "),
    "mountain_heart": ("Resistance I:", "Resistance II:"),
    "ancestral_shatter": f"Resistance II: %1$s s. Stone appearance: %2$s s. One wave within %4$s blocks: %3$s HP {GEAR}, before defenses, and %5$s knockback. Excludes allies and friendly pets. Leaves terrain intact.",
    "stomp": f"Radius %1$s blocks. Damage: %5$s HP {GEAR}, before defenses. Knockback %2$s. Slowness II: %3$s s. No terrain changes. Requires solid ground.",
    "devastating_stomp": f"Radius %1$s blocks. Damage: %5$s HP {GEAR}, before defenses. Knockback %2$s. Slowness III: %3$s s. One wave; terrain stays intact.",
    "monolith_awake": f"Stomp: radius %1$s, %5$s HP {GEAR}, knockback %2$s, Slowness II %3$s s. You: Resistance II, Slowness I and Absorption II for %6$s s. Real size/hitbox ×%7$s; no extra reach. Tight spaces may suffocate you.",
    "titan_march": f"Stomp: radius %1$s, %5$s HP {GEAR}, knockback %2$s, Slowness II %3$s s. You: Speed II and Jump Boost II for %6$s s. No terrain efficiency.",
    "flame": f"Frontal cone: %1$s blocks, %2$s HP {GEAR}, before defenses, and burning for %3$s s. No wall penetration or terrain changes.",
    "unleashed_inferno": f"Frontal cone: %1$s blocks, %2$s HP {GEAR}, before defenses, and fixed %3$s s burning. Persistent Embers does not extend it.",
    "infernal_doom": f"Cone: %1$s blocks, %2$s HP {GEAR} and burning %3$s s. Hit enemies: Weakness I and Slowness II for %4$s s. No appearance changes.",
    "infernal_awakening": f"Cone: %1$s blocks, %2$s HP {GEAR} and burning %3$s s. You: Fire Resistance and Absorption II for %5$s s, even without enemies. No size or skin changes.",
    "grove_blessing": ("Regeneration I ", "Regeneration II "),
    "marine_impulse": "Propels you in the direction you face, in water and on land. No mount.",
    "tidal_wake": "Impulse ×%8$s, in water and on land. +%3$s%% swimming for %4$s s. No mount.",
    "abyssal_charge": f"Normal impulse, in water and on land. Each contacted enemy takes %6$s HP {GEAR} once, before defenses, and Slowness I for %5$s s. No mount.",
    "hunter_howl": "Strength I and Speed I for %2$s s. Detects enemies within %1$s blocks for %2$s s, even through walls. Private outlines. Excludes allies and invisible entities; respects PvP and protection hooks.",
    "ancestral_instinct": "Strength I and Speed I for %2$s s. Detects enemies within %1$s blocks for %2$s s, through walls and including invisible hostile mobs. Private outlines; never reveals invisible players. Respects allies and PvP.",
    "predator_fury": "Strength I for %2$s s and Speed II for %5$s s. Detects enemies within %1$s blocks for %2$s s, including invisible hostile mobs. +%4$s%% melee against those prey. Private outlines; never reveals invisible players.",
    "pack_howl": "Strength I for you, %2$s s. You and allies within %7$s blocks receive Speed II (%5$s s) and Absorption II (%6$s s). Private howl: %1$s blocks, %2$s s. Applied once; does not share detection or grant Resistance.",
    "savage_charge": f"Uses the original leap. One enemy: %6$s HP {GEAR}, and %7$s knockback. Contact window: %8$s ticks. No extra fall protection; respects allies, PvP, defenses and walls.",
}
SECOND = {
    "blood_frenzy.ability": ("Strength II ", "Strength III "),
    "thunder_descent.ability": ("3 hearts of magic damage", f"3 hearts of magic damage, {GEAR},"),
    "avernus_heart.ability": ("3 hearts of fire damage", f"3 hearts of fire damage, {GEAR},"),
    "abyss_call.ability": ("2 hearts of magic damage", f"2 hearts of magic damage, {GEAR},"),
    "hunting_leap.ability": ("3 hearts of physical damage", f"3 hearts of physical damage, {GEAR},"),
}

# The race books fill in the numbers themselves, but name the old effects.
BOOK = {
    "Speed I for %1$s s.": "Speed II for %1$s s.",
    "Resistance I and a stone appearance for %1$s s.": "Resistance II and a stone appearance for %1$s s.",
    "Strength I for %1$s s, a roar and %2$s%% visual growth. Hitbox and reach remain unchanged.":
        "Strength II for %1$s s, a roar and %2$s%% visual growth. Hitbox and reach remain unchanged.",
    "From solid ground, knocks back visible targets within %1$s blocks and applies Slowness I for %2$s s. Respects allies and protections.":
        f"From solid ground, hits visible targets within %1$s blocks for 3 hearts {GEAR}, knocks them back and applies Slowness II for %2$s s. Respects allies and protections.",
    "A frontal cone of %1$s blocks and %2$s degrees. Initial damage: %3$s hearts before defenses; burns for %4$s s.":
        f"A frontal cone of %1$s blocks and %2$s degrees. Initial damage: %3$s hearts {GEAR}, before defenses; burns for %4$s s.",
    "Marine Dash in the direction you are looking. Only works in water. Strength: %1$s.":
        "Marine Dash in the direction you are looking, in water and on land. Strength: %1$s.",
    "Reveals hostile creatures and enemy players where PvP is permitted within %1$s blocks for %2$s s, even through walls. Excludes invisible, allied and protected targets.":
        "Strength I and Speed I for %2$s s. Reveals hostile creatures and enemy players where PvP is permitted within %1$s blocks for %2$s s, even through walls. Excludes invisible, allied and protected targets.",
    "Reveals hostile creatures within %1$s blocks for %2$s s, even through walls. Excludes invisible, allied and protected targets.":
        "Strength I and Speed I for %2$s s. Reveals hostile creatures within %1$s blocks for %2$s s, even through walls. Excludes invisible, allied and protected targets.",
}


def changed(old, change):
    """A tuple replaces one passage of the mod's text, so its other wording stays."""
    if isinstance(change, str):
        return change
    if old.count(change[0]) != 1:
        raise SystemExit(f"{change[0]!r} is not there exactly once: {old}")
    return old.replace(*change)


def settings():
    lines, section, left = [], "", {(s, k) for s, values in SETTINGS.items() for k in values}
    for line in (HERE / "default-common.toml").read_text(encoding="utf-8").splitlines():
        if m := re.fullmatch(r"\[(\w+)\]", line.strip()):
            section = m[1]
        elif m := re.fullmatch(r"(\s*)(\w+) = .*", line):
            if (section, m[2]) in left:
                left.remove((section, m[2]))
                line = f"{m[1]}{m[2]} = {SETTINGS[section][m[2]]}"
        lines.append(line)
    if left:
        raise SystemExit(f"Not in the mod's settings: {sorted(left)}")
    (OUT / "elementary_races-common.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")


def texts(jar):
    old = json.loads(zipfile.ZipFile(jar).read("assets/elementary_races/lang/en_us.json"))
    new = {}
    for race, text in CATALOG.items():
        new[f"catalog.elementary_races.{race}.active"] = text
    for power, change in POWERS.items():
        key = f"talents.elementary_races.ability.{power}.desc"
        new[key] = changed(old[key], change)
    for power, change in SECOND.items():
        key = f"subraces.elementary_races.{power}"
        new[key] = changed(old[key], change)
    for key, text in old.items():
        if key.startswith("subraces."):
            text = new.get(key, text)
            halved = re.sub(r"([Cc]ooldown: )(\d+)( s)", lambda m: f"{m[1]}{int(m[2]) // 2}{m[3]}", text)
            if halved != text:
                new[key] = halved
    book = {text: key for key, text in old.items() if key.startswith("text.elementary_races.builtin.")}
    for before, after in BOOK.items():
        new[book[before]] = after
    if unknown := new.keys() - old.keys():
        raise SystemExit(f"Unknown texts: {unknown}")
    pack = OUT / "openloader/resources/races"
    lang = pack / "assets/elementary_races/lang/en_us.json"
    lang.parent.mkdir(parents=True, exist_ok=True)
    lang.write_text(json.dumps(new, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (pack / "pack.mcmeta").write_text('{"pack": {"pack_format": 15, "description": "Oathfall racial power texts"}}\n')
    return len(new)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    settings()
    print(sum(map(len, SETTINGS.values())), "settings,", texts(sys.argv[1]), "texts")
