#!/bin/bash
# build.sh <game libraries dir (client)> <out.jar> <gibbed jar>:<lionfishapi jar>   (needs a JDK 17+ and an installed Forge 47.4.32)
cd "$(dirname "$0")"; T=$(mktemp -d)
CP=$(find -L "$1" -name '*.jar' ! -name '*slim*' ! -name '*extra*' ! -name '*unpacked*' ! -name '*server*' | tr '\n' ':')$3
javac --release 17 -proc:none -cp "$CP" -d "$T" $(find src -name '*.java') && cp -r META-INF pack.mcmeta oathfall_gibs.mixins.json "$T" && jar cfm "$2" MANIFEST.MF -C "$T" .
