#!/bin/bash
# build.sh <libraries> <official.jar> <o2s.tsrg> <hardcorerevival.jar> <out.jar>   (official.jar and o2s.tsrg: see parts/fight-test/README.md)
set -e; cd "$(dirname "$0")"; unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS
A=$1; ART=$(find -L $A/net/minecraftforge/ForgeAutoRenamingTool -name '*all.jar'); T=$(mktemp -d)
CP=$2:$4:$(find -L $A -name '*.jar' ! -name 'server-1.20.1*' ! -name 'forge-1.20.1*' ! -name '*all.jar' | tr '\n' ':')
javac --release 17 -proc:none -nowarn -cp "$CP" -d $T src/dntest/*.java
cp -r META-INF pack.mcmeta $T; jar cf $T.jar -C $T .
java -jar $ART --input $T.jar --output "$5" --map $3 --lib $2 --log $T.log; echo built "$5"
