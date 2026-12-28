cd /tmp/w; rm -rf bal; mkdir -p bal/config; cp full/config/structurify.json bal/config/; cp -r full/config/openloader bal/config/
B=/mnt/project-files/modpack/balance; P=/mnt/project-files/modpack/parts
python3 $B/balance.py /tmp/qb/config bal/config && python3 $B/keybindings.py bal/config
cp -r $P/missing-mods/config/. bal/config/
cp new/ancient-city-overhaul-1.1.zip bal/config/openloader/data/
for x in quests quests-acts-5-6 loot monsters dragon-fight interface menu quest-look peoples shop hud ping-transmog races trees performance caves events end sort-beams-dummy cats gibs music random-dungeons village-start-animations enchants flashy-attacks aether-slots long-days waystones-free water-jewelry wizard-armor race-evolution; do [ -d $P/$x/config ] && cp -r $P/$x/config/. bal/config/ && echo "merged $x"; done
python3 $P/loot/aether_weapons.py bal/config >/dev/null; echo aether ok
python3 -I /mnt/project-files/modpack/parts/interface/source/make.py /mnt/project-files/modpack/balance/acts.json bal/config; cp -r bal/config/openloader /dev/null 2>/dev/null; true

C=bal/config/betterdungeons-forge-1_20.toml; [ -f $C ] || cp /tmp/w/betterdungeons.toml $C; sed -i 's/"Enable Small Nether Dungeons" = false/"Enable Small Nether Dungeons" = true/' $C
echo tutorialStep:none >> bal/config/defaultoptions/options.txt # no beginner tips over the race menu
echo soundCategory_music:0.5 >> bal/config/defaultoptions/options.txt # the soundtrack is loud

mkdir -p bal/kubejs; for x in quests shop events elites random-dungeons village-start-animations pregen monsters; do cp -r $P/$x/kubejs/. bal/kubejs/; done
rm -f bal/config/oathfall_hud-client.toml
# ModernFix's proto chunk release can block the server's shutdown for good while new land is still being made
echo 'mixin.perf.release_protochunks=false' > bal/config/modernfix-mixins.properties
# last: offers the elemental jewelry in the finished loot lists, shop and missions
python3 $P/water-jewelry/merge.py bal/config
# the G screen shows the Aether's slots, so its own button would open an empty screen
printf '\t"Disables the accessories button" = true\n' >> bal/config/aether-client.toml
