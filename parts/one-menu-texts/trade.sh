# trade.sh <name>: cycle trades by button and by key C, on a trader block villager and an ordinary one
export DISPLAY=:77; L=/tmp/fin/l1.log; c(){ timeout 2 bash -c "echo '$1' > /tmp/fin/in"; sleep 0.4; }
offers(){ if [ $1 = block ]; then c "data get block 0 201 2 Villager.tag.villager.Offers.Recipes"; else c "data get entity @e[type=villager,tag=tt,limit=1] Offers.Recipes"; fi; sleep 0.8; grep -aE 'has the following (block|entity) data|Found no elements|No entity' $L | tail -1 | sed 's/.*data: //' | md5sum | cut -c1-8; }
c "gamemode creative Tester"; c "forceload add 0 0"; c "fill -4 200 -4 4 200 4 stone"; c "fill -4 201 -4 4 205 4 air"; c "time set noon"; c "kill @e[type=villager,tag=tt]"
c "setblock 0 201 2 easy_villagers:trader{Villager:{id:\"easy_villagers:villager\",Count:1b,tag:{villager:{VillagerData:{profession:\"minecraft:librarian\",level:1,type:\"minecraft:plains\"}}}},Workstation:\"minecraft:lectern\"}"
c "setblock 2 201 -2 lectern"
c "summon villager 0.5 201 -1.5 {Tags:[tt],NoAI:1b,Silent:1b,VillagerData:{profession:\"minecraft:librarian\",level:1,type:\"minecraft:plains\"},Brain:{memories:{\"minecraft:job_site\":{value:{pos:[I;2,201,-2],dimension:\"minecraft:overworld\"}}}}}"
for k in block villager; do
 [ $k = block ] && c "tp Tester 0.5 201 0.5 0 30" || c "tp Tester 0.5 201 0.5 180 10"
 sleep 1.5; xdotool mousemove 640 360 click 3; sleep 2.5; import -window root -crop 640x360+320+180 +repage /tmp/cl/$1-$k.png
 s=$(offers $k); r=""; for i in 1 2 3; do xdotool mousemove 618 292; sleep 0.3; xdotool click 1; sleep 1; n=$(offers $k); r="$r $n"; done
 r2=""; for i in 1 2; do xdotool key c; sleep 1; r2="$r2 $(offers $k)"; done
 echo "$1 $k start $s | button$r | key C$r2"; xdotool key Escape; sleep 1
done
