#!/bin/bash
# build.sh <spmovesets jar> <out.jar>   (run source/oathfall-fruits/build.sh first: it leaves the name lists used here)
set -e; HERE=$(cd "$(dirname "$0")" && pwd); L=/tmp/verify-cache/mc/libraries; W=/tmp/oathfall-fruits-build; DEPS=$(realpath "$1"); OUT=$(realpath -m "$2")
export JAVA_TOOL_OPTIONS= _JAVA_OPTIONS=; J=/usr/lib/jvm/java-17-openjdk-amd64/bin; ART=$(ls "$L"/net/minecraftforge/ForgeAutoRenamingTool/*/*-all.jar | head -1)
CP=$W/game.jar:$DEPS:$(find -L "$L" -name '*.jar' ! -path '*/net/minecraft/*' ! -path '*/net/minecraftforge/forge/*' ! -name '*-all.jar' | tr '\n' ':')
C=$(mktemp -d); $J/javac -nowarn --release 17 -proc:none -cp "$CP" -d "$C" $(find "$HERE/src" -name '*.java')
cp -r "$HERE"/resources/. "$C"; rm -f $W/fighter.jar; (cd "$C" && zip -qr $W/fighter.jar .)
$J/java -jar "$ART" --input $W/fighter.jar --output "$OUT" --map $W/moj2srg.tsrg --lib $W/game.jar > $W/fighter.log
echo "built $OUT"
