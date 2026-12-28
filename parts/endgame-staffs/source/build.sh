#!/bin/bash
# build.sh <libraries dir of parts/verify/install.py> <folder with the server mods> <out.jar>
# The source uses readable Minecraft names. They are turned into the names that the game uses at the end.
set -e; HERE=$(cd "$(dirname "$0")" && pwd); L=$(cd "$1" && pwd); MODS=$(ls "$2"/{spell_engine,spell_power}-forge-*.jar | tr "\n" ":"); OUT=$(realpath -m "$3"); W=/tmp/oathfall-staffs-build
T=$(mktemp -d); unzip -qoj "$2"/spell_engine-forge-*.jar "META-INF/jars/tiny-config-*.jar" -d "$T"; MODS=$MODS$(ls "$T"/*.jar):$(ls "$2"/lne_wizards*.jar /home/user/w/lne/lne.jar 2>/dev/null | head -1):
J=/usr/lib/jvm/java-17-openjdk-amd64/bin; ART=$(ls "$L"/net/minecraftforge/ForgeAutoRenamingTool/*/*-all.jar | head -1)
mkdir -p $W
if [ ! -f $W/game.jar ]; then   # once: the game with readable names
  python3 -I "$HERE/names.py" "$L" $W
  T=$(mktemp -d); for z in "$L"/net/minecraft/client/*/client-*-srg.jar "$L"/net/minecraftforge/forge/*/forge-*-client.jar "$L"/net/minecraftforge/forge/*/forge-*-universal.jar; do unzip -qo "$z" -d "$T"; done
  rm -rf "$T/META-INF"; (cd "$T" && zip -qr0 $W/game-srg.jar .)
  $J/java -jar "$ART" --input $W/game-srg.jar --output $W/game.jar --map $W/srg2moj.tsrg > $W/names.log
fi
CLASSES=$(mktemp -d)
CP=$W/game.jar:$MODS$(find -L "$L" -name '*.jar' ! -path '*/net/minecraft/*' ! -path '*/net/minecraftforge/forge/*' ! -name '*-all.jar' | tr '\n' ':')
$J/javac -Xlint:-removal -Xlint:-deprecation --release 17 -proc:none -cp "$CP" -d "$CLASSES" $(find "$HERE/src" -name '*.java')
cp -r "$HERE"/resources/. "$CLASSES"; rm -f $W/readable.jar; (cd "$CLASSES" && zip -qr $W/readable.jar .)
$J/java -jar "$ART" --input $W/readable.jar --output "$OUT" --map $W/moj2srg.tsrg --lib $W/game.jar >> $W/names.log
echo "built $OUT"
