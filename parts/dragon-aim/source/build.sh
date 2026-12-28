#!/bin/bash
# build.sh <libraries dir of an installed Forge 47.4.32> <dir with the spell_engine and saintsdragons jars> <out.jar>   (needs a JDK 17+)
set -e
OUT=$(realpath -m "$3"); MODS=$(realpath "$2"); LIB=$(realpath "$1")
cd "$(dirname "$0")"; T=$(mktemp -d)
CP=$(find -L "$LIB" -name '*.jar' ! -name '*slim*' ! -name '*extra*' ! -name '*unpacked*' ! -name 'server-1.20.1.jar' | tr '\n' ':')$(ls "$MODS"/spell_engine*.jar "$MODS"/saintsdragons*.jar | tr "\n" ":")
javac --release 17 -proc:none -cp "$CP" -d "$T" $(find src -name '*.java')
cp -r META-INF pack.mcmeta oathfall_aim.mixins.json "$T"
jar cfm "$OUT" MANIFEST.MF -C "$T" .
