# run.sh <ft|th> : flat world, all pack mods + one tree mod, run the test
cd /tmp/w; bash sv.sh stop; cd /tmp/fin; rm -rf world mods/FallingTree* mods/treeharvester* mods/collective*; cp /tmp/w/trees/trees_test.js kubejs/server_scripts/
if [ $1 = ft ]; then cp /tmp/w/trees/FallingTree*.jar mods/; cp /tmp/w/trees/ft.json config/fallingtree.json 2>/dev/null; else cp /tmp/w/trees/{treeharvester,collective}*.jar mods/; cp /tmp/w/trees/th.json5 config/treeharvester.json5 2>/dev/null; fi
cp server.properties /tmp/w/trees/sp.bak; sed -i 's/^level-type=.*/level-type=minecraft\\:flat/;s/^generate-structures=.*/generate-structures=false/' server.properties
bash /tmp/w/sv.sh start; cp /tmp/w/trees/sp.bak server.properties; timeout 3 bash -c 'echo treetest > in'
for i in $(seq 420); do grep -q 'TT END' l1.log && break; sleep 1; done; grep -a 'TT ' l1.log | sed 's/.*TT /TT /' > /tmp/w/trees/$1.txt; wc -l /tmp/w/trees/$1.txt
