#!/usr/bin/env python3
"""make_config.py <structurify.json in> <out>: gives each place in distances.json its least distance from the world's middle."""
import json, pathlib, sys

table = json.loads(pathlib.Path(__file__).with_name("distances.json").read_text())
config = json.loads(pathlib.Path(sys.argv[1]).read_text())
ours = {p: a["min"] for a in table.values() for p in a["places"]}
config["structures"] = [s for s in config["structures"] if s["name"] not in ours] + [
    {"name": p, "override_global_distance_from_world_center": True, "enable_min_distance_from_world_center": True, "min_distance_from_world_center": m}
    for p, m in ours.items()]
pathlib.Path(sys.argv[2]).write_text(json.dumps(config, indent=2))
