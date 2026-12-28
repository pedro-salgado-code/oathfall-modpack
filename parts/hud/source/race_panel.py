#!/usr/bin/env python3
"""Race ability icon: moved away from the spell bar, night and gold colours, Spanish texts in English.
Usage: race_panel.py DEFAULT_HUD_JSON OUT_JSON   (the game writes the default to config/elementary-races/hud.json)"""
import json, sys

MESSAGES = {
    "DISABLED": "Racial active abilities are disabled on this server.",
    "COOLDOWN": "Recharging: {seconds} s.",
    "FULL_HEALTH": "You are at full health. The ability is still ready.",
    "EXISTING_SPEED": "You already have Speed. The ability is still ready.",
    "EXISTING_RESISTANCE": "You already have Resistance. The ability is still ready.",
    "EXISTING_STRENGTH": "You already have Strength. The ability is still ready.",
    "WATER_REQUIRED": "Get into water to use {ability}.",
    "DISMOUNT": "Dismount to use {ability}.",
    "GROUND_REQUIRED": "You need solid ground, out of water and lava.",
    "ELYTRA": "Stop gliding to use {ability}.",
    "ALREADY_FLYING": "You can already fly. The ability is still ready.",
    "FLIGHT_BLOCKED": "Flying is blocked here. The ability is still ready.",
    "ACTIVATION_FAILED": "{ability} could not start. No recharge used.",
    "UNAVAILABLE": "This ability is not available yet.",
    "ACTIVATED": "{ability} activated.",
    "HOWL_RESULT": "Howl: {count} enemies found.",
    "FLIGHT_START": "Flight: {seconds} s. Space goes up, Shift goes down.",
    "FLIGHT_WARNING": "{seconds} s of flight left. Look for a place to land.",
    "FLIGHT_END": "Your flight is over.",
    "READY": "{ability} is ready.",
}
LABELS = {
    "disabled": "Abilities disabled", "ready": "Ready", "active": "Active", "cooldown": "Recharging", "blocked": "Not available",
    "water": "Get into water", "ground": "Needs solid ground", "mount": "Dismount first", "health": "Full health",
    "potion": "Effect already active", "flight": "Already flying", "elytra": "Stop gliding", "sync": "Confirming...",
    "blockedHint": "Uses no recharge", "cooldownHint": "Waiting to recharge",
}
hud = json.load(open(sys.argv[1], encoding="utf-8"))
for name, ours in (("messages", MESSAGES), ("labels", LABELS)):
    if hud[name].keys() != ours.keys():
        raise SystemExit(f"The mod's {name} changed: {sorted(hud[name].keys() ^ ours.keys())}")
    hud[name] = ours
hud["anchor"] = "BOTTOM_RIGHT"
hud["colors"].update(frame="#D09C52", background="#14141C")
json.dump(hud, open(sys.argv[2], "w", encoding="utf-8"), indent=2, ensure_ascii=False)
