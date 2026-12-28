#!/bin/bash
# build.sh <mod folder> <out.jar> [extra class path]
cd "$1"; T=$(mktemp -d); L=/tmp/verify-cache/mc/libraries; export JAVA_TOOL_OPTIONS= _JAVA_OPTIONS=
CP=/tmp/b/tool/forge-moj.jar:/tmp/b/tool/mc-moj.jar:$(find -L $L -name '*.jar' ! -path '*net/minecraft/*' ! -name 'forge-*-server.jar' ! -name 'forge-*-client.jar' | tr '\n' ':')$3
/usr/lib/jvm/java-17-openjdk-amd64/bin/javac -nowarn --release 17 -proc:none -cp "$CP" -d $T $(find src -name '*.java') || exit 1
cp -r META-INF pack.mcmeta $T; rm -f /tmp/b/moj.jar; (cd $T && zip -qr /tmp/b/moj.jar .); bash /tmp/b/tool/remap.sh /tmp/b/moj.jar "$2" --reverse >/dev/null 2>&1; ls -la "$2"
