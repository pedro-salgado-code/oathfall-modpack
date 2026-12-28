#!/bin/bash
cd /tmp/w
for v in "$@"; do
 setsid python3 -B scripts/stage.py $v > run/stage-$v.log 2>&1 & p=$!
 for i in $(seq 260); do sleep 1; [ -f run/ready ] && [ "$(cat run/ready)" = $v ] && break; kill -0 $p 2>/dev/null || break; done
 if [ "$(cat run/ready 2>/dev/null)" != $v ]; then echo "$v FAILED"; tail -3 run/stage-$v.log; kill $p; sleep 25; continue; fi
 python3 -B scripts/setup.py
 python3 -B scripts/fight.py ${v}_claymore simplyswords:netherite_claymore side 4 4
 python3 -B scripts/fight.py ${v}_claymore_fp simplyswords:netherite_claymore first 4 4
 if [ $v = all -o $v = ours ]; then
  python3 -B scripts/fight.py ${v}_sword simplyswords:netherite_longsword side 4 4 "" '{Unbreakable:1b,Enchantments:[{id:"oathfall_enchants:chain_lightning",lvl:1s}]}'
  python3 -B scripts/fight.py ${v}_katana simplyswords:netherite_katana side 4 4 "" '{Unbreakable:1b,Enchantments:[{id:"oathfall_enchants:frostbite",lvl:1s}]}'
  python3 -B scripts/fight.py ${v}_axe arsenal:unique_double_axe_1 side 4 4 "" '{Unbreakable:1b,Enchantments:[{id:"oathfall_enchants:lifesteal",lvl:1s}]}'
  python3 -B scripts/fight.py ${v}_sickles rogues:ruby_sickle side 4 4 rogues:ruby_sickle
 fi
 python3 -B scripts/load.py $v
 echo "$v done"; [ "$v" = "$KEEP" ] && exit
 kill $p; for i in $(seq 25); do kill -0 $p 2>/dev/null || break; sleep 1; done
done
