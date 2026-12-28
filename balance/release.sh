# release.sh <version>: build Oathfall profile + server parts into out/, run the file checks; copy them with "release.sh <version> send"
set -e; cd /tmp/w; V=$1; D=/mnt/project-files/modpack/full-test-1.20.1; F="curseforge-profile server-files-part1 server-files-part2"
if [ "$2" = send ]; then for x in $F; do cp out/oathfall-v$V-$x.zip $D/; done; sleep 10; for x in $F; do cmp out/oathfall-v$V-$x.zip $D/oathfall-v$V-$x.zip; done; echo copied; exit; fi
python3 cfid/pack6.py n6/all bal/config "Oathfall" $V out/oathfall-v$V-curseforge-profile.zip
python3 srvzip.py $V; python3 split.py $V; cp cfid/res.json /mnt/project-files/modpack/parts/tools/curseforge-ids-$V.json
