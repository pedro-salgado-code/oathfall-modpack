#!/bin/bash
# build.sh <Minecraft libraries dir with Forge 47.4.32 installed> <elementary_races jar> <out.jar>   (needs a JDK 17+)
set -e; cd "$(dirname "$0")"; T=$(mktemp -d)
CP=$(find -L "$1" -name '*.jar' ! -name '*slim*' ! -name '*extra*' ! -name '*unpacked*' ! -name 'server-1.20.1.jar' | tr '\n' ':')$2
javac --release 17 -proc:none -cp "$CP" -d "$T" $(find src -name '*.java')
cp -r META-INF pack.mcmeta oathfall_races.mixins.json "$T"
jar cfm "$3" MANIFEST.MF -C "$T" .
