#!/bin/bash
# build.sh <Neat-1.20.1-41-FORGE.jar> <decompiled HealthBarRenderer.java> <Minecraft client libraries folder> <out.jar>
set -e; H=$(cd "$(dirname "$0")"; pwd); T=$(mktemp -d); mkdir "$T/src" "$T/out"
python3 -I "$H/patch.py" "$2" "$T/src/HealthBarRenderer.java"
CP="$1":$(find "$3" -name '*.jar' ! -name '*slim*' ! -name '*extra*' ! -name '*unpacked*' | tr '\n' ':')
javac --release 17 -proc:none -nowarn -cp "$CP" -d "$T/out" "$T/src/HealthBarRenderer.java"
cp "$1" "$4"; jar uf "$4" -C "$T/out" .
