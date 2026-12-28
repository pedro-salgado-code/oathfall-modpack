#!/bin/bash
# build.sh <server libraries dir> <out.jar> <structurify jar>:<hardcorerevival jar>:<balm jar>   (needs a JDK 17+ and an installed Forge 47.4.32 server)
cd "$(dirname "$0")"; T=$(mktemp -d)
CP=$(find -L "$1" -name '*.jar' ! -name '*slim*' ! -name '*extra*' ! -name '*unpacked*' ! -name 'server-1.20.1.jar' | tr '\n' ':')$3
javac --release 17 -proc:none -cp "$CP" -d "$T" $(find src -name '*.java') && cp -r META-INF pack.mcmeta rpgpack_balance.mixins.json "$T" && jar cfm "$2" MANIFEST.MF -C "$T" .
