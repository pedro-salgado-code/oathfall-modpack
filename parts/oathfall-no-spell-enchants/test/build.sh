set -e; L=/tmp/verify-cache/mc/libraries; W=/tmp/oathfall-fruits-build; export JAVA_TOOL_OPTIONS= _JAVA_OPTIONS=; J=/usr/lib/jvm/java-17-openjdk-amd64/bin; ART=$(ls $L/net/minecraftforge/ForgeAutoRenamingTool/*/*-all.jar|head -1)
CP=$W/game.jar:$(find -L "$L" -name '*.jar' ! -path '*/net/minecraft/*' ! -path '*/net/minecraftforge/forge/*' ! -name '*-all.jar' | tr '\n' ':')
C=$(mktemp -d); $J/javac -nowarn --release 17 -proc:none -cp "$CP" -d $C src/eprobe/*.java; cp -r res/. $C; rm -f /tmp/w/er.jar; (cd $C && zip -qr /tmp/w/er.jar .)
$J/java -jar $ART --input /tmp/w/er.jar --output /tmp/w/eprobe.jar --map $W/moj2srg.tsrg --lib $W/game.jar >/tmp/w/er.log; echo ok
