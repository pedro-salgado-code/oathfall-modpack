#!/bin/bash
# build.sh <libraries dir of an installed Forge 47.4.32> <out.jar> <mods folder of the pack>   (needs a JDK 17+)
set -e
OUT=$(realpath -m "$2"); cd "$(dirname "$0")"; T=$(mktemp -d); INNER=$(mktemp -d)
MODS=$(ls "$3"/{spell_power,spell_engine,more_rpg_library}-forge-*.jar | tr '\n' ':')
unzip -qoj "$(ls "$3"/spell_power-forge-*.jar)" 'META-INF/*.jar' -d "$INNER"   # tiny_config
CP=$(find -L "$1" "$INNER" -name '*.jar' ! -name '*slim*' ! -name '*extra*' ! -name '*unpacked*' ! -name 'server-1.20.1.jar' | tr '\n' ':')
javac --release 17 -proc:none -cp "$CP$MODS" -d "$T" $(find src -name '*.java')
cp -r META-INF pack.mcmeta oathfall_no_spell_enchants.mixins.json "$T"
jar cfm "$OUT" MANIFEST.MF -C "$T" .
