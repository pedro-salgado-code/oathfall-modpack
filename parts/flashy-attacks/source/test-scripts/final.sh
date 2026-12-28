#!/bin/bash
# final.sh <variant> : the clips for Pedro
cd /tmp/w; v=$1; f() { python3 -B scripts/fight.py "${v}_$1" "$2" "$3" ${6:-3.2} 4 "$4" "$5"; }; e() { echo "{Unbreakable:1b,Enchantments:[{id:\"oathfall_enchants:$1\",lvl:1s}]}"; }
f claymore simplyswords:netherite_claymore side; f claymore_fp simplyswords:netherite_claymore first; f crowd simplyswords:netherite_longsword side "" "$(e chain_lightning)"
[ $v = now ] && exit
f chain simplyswords:netherite_longsword side "" "$(e chain_lightning)"; f frost_fp simplyswords:netherite_katana first "" "$(e frostbite)"; f blood simplyswords:netherite_greataxe side "" "$(e lifesteal)"
f fire simplyswords:emberblade side; f sickles rogues:netherite_sickle side rogues:netherite_sickle
