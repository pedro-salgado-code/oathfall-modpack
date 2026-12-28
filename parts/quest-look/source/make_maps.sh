#!/bin/bash
# Redraws all quest maps from ../../quests/layout.json and rewrites source/images.json there. Usage: bash make_maps.sh
cd "$(dirname "$0")"; T=$(mktemp -d); P=../config/openloader/resources/quest_look/assets/rpgpack_quests/textures
python3 side_tabs.py || exit 1
ls act*.toml getting_started.toml | xargs -P 4 -I{} sh -c "python3 act_map.py {} ../../quests $P > $T/{}.log 2>&1 || echo FAILED {}"
grep -H tight $T/*.log
grep -h '^{' $T/*.log | python3 -c "
import sys, json
d = {}
for l in sys.stdin: d |= json.loads(l)
open('../../quests/source/images.json', 'w').write(json.dumps(dict(sorted(d.items())), indent=1) + '\n'); print(len(d), 'maps')"
# lets the game scale the maps smoothly, so thin lines and small names stay whole when zoomed out
for f in $P/act_*.png $P/getting_started.png; do echo '{"texture": {"blur": true, "clamp": true}}' > $f.mcmeta; done
