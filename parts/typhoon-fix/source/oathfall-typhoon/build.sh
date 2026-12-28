#!/bin/bash
# build.sh <libraries dir of an installed Forge 47.4.32> <spell_power jar> <more_rpg_library jar> <out.jar>   (needs JDK 17+)
set -e
L=$(realpath "$1"); MODS=$(realpath "$2"):$(realpath "$3"); OUT=$(realpath -m "$4")
cd "$(dirname "$0")"; T=$(mktemp -d)
CP=$MODS:$(find -L "$L" -name '*.jar' ! -name '*slim*' ! -name '*extra*' ! -name '*unpacked*' ! -name 'server-1.20.1.jar' | tr '\n' ':')
javac --release 17 -proc:none -cp "$CP" -d "$T" $(find src -name '*.java')
cp -r META-INF pack.mcmeta oathfall_typhoon.mixins.json "$T"
jar cfm "$OUT" MANIFEST.MF -C "$T" .
