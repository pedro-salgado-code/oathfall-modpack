#!/bin/bash
# build.sh <Minecraft libraries folder with the Forge 47.4.32 client installed> <Reactive Music 1.3.5 jar> <out.jar>   (needs a JDK 17+)
cd "$(dirname "$0")"; T=$(mktemp -d)
CP=$(find -L "$1" -name '*.jar' ! -name '*slim*' ! -name '*extra*' ! -name '*unpacked*' | tr '\n' ':')$2
javac --release 17 -proc:none -cp "$CP" -d "$T" $(find src -name '*.java') || exit 1
mkdir "$T/oathfall_music" && cp -r ReactiveMusic.yaml CREDITS.txt music "$T/oathfall_music" && cp -r META-INF pack.mcmeta oathfall_music.mixins.json "$T" && jar cfm "$3" MANIFEST.MF -C "$T" .
