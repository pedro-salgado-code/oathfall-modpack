#!/bin/bash
# Usage: build.sh <game libraries folder> <out.jar>. Needs lib/official.jar and o2s.tsrg (see README).
set -e; cd "$(dirname "$0")"; unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS
A=$1; ART=$(find -L $A/net/minecraftforge/ForgeAutoRenamingTool -name '*all.jar'); T=$(mktemp -d)
CP=lib/official.jar:$(find -L $A -name '*.jar' ! -name 'server-1.20.1*' ! -name 'forge-1.20.1*' ! -name '*all.jar' | tr '\n' ':')
javac --release 17 -proc:none -nowarn -cp "$CP" -d $T src/fighttest/*.java
cp -r META-INF pack.mcmeta $T; jar cf $T.jar -C $T .
java -jar $ART --input $T.jar --output "$2" --map o2s.tsrg --lib lib/official.jar --log $T.log; echo built "$2"
