#!/bin/bash
# build.sh <Minecraft libraries folder with Forge 47.4.32 client installed> <out.jar>   (needs a JDK 17+)
cd "$(dirname "$0")"; T=$(mktemp -d)
CP=$(find -L "$1" -name '*.jar' ! -name '*slim*' ! -name '*extra*' ! -name '*unpacked*' | tr '\n' ':')
javac --release 17 -proc:none -cp "$CP" -d "$T" $(find src -name '*.java') && cp -r META-INF pack.mcmeta assets "$T" && jar cf "$2" -C "$T" .
