#!/bin/bash
# build.sh <libraries dir of an installed Forge 47.4.32> <out.jar> <ftb-quests jar>:<ftb-library jar>:<ftb-teams jar>   (needs a JDK 17+)
set -e
cd "$(dirname "$0")"; T=$(mktemp -d)
CP=$(find -L "$1" -name '*.jar' ! -name '*slim*' ! -name '*extra*' ! -name '*unpacked*' ! -name 'server-1.20.1.jar' | tr '\n' ':')$3
javac --release 17 -proc:none -cp "$CP" -d "$T" $(find src -name '*.java')
cp -r META-INF data pack.mcmeta oathfall_visits.mixins.json "$T"
jar cfm "$2" MANIFEST.MF -C "$T" .
