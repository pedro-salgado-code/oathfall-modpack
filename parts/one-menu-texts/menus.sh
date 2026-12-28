export DISPLAY=:77; c(){ timeout 2 bash -c "echo '$1' > /tmp/fin/in"; sleep 0.5; }; shot(){ import -window root -crop 640x360+320+180 +repage /tmp/cl/m-$1.png; }
c "gamemode survival Tester"; c "clear Tester"; c "curios replace aether_gloves 0 Tester with aether:iron_gloves"
i=0; for e in elementary_races:breach elementary_races:density elementary_races:wind_burst dwarfs_tyranny:dwarfism goblins_tyranny:boing; do c "item replace entity Tester hotbar.$i with enchanted_book{StoredEnchantments:[{id:\"$e\",lvl:1s}]}"; i=$((i+1)); done
xdotool mousemove 640 200; xdotool key i; sleep 2; shot I; xdotool key e; sleep 2; shot E
for i in 0 1 2 3 4; do xdotool mousemove $((320+248+18*i)) 427; sleep 1.2; shot b$i; done
xdotool key g; sleep 2; shot G; xdotool key Escape
grep -a 'aether_gloves\|Unknown\|Incorrect' /tmp/fin/l1.log | tail -3 | cut -c1-200
