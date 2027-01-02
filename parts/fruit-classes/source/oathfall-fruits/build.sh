#!/bin/bash
# build.sh <libraries dir of parts/verify/install.py> <spell_engine jar, in the pack's mods folder> <spmovesets jar> [other jars, not needed any more] <out.jar>
# The source uses readable Minecraft names. They are turned into the names that the game uses at the end.
set -e; HERE=$(cd "$(dirname "$0")" && pwd); L=$(cd "$1" && pwd); M=$(dirname "$(realpath "$2")"); OUT=$(realpath -m "${@: -1}"); W=/tmp/oathfall-fruits-build
JEWELRY=$(ls "$M"/jewelry-forge-*.jar); DEPS=$(realpath "$2"):$(realpath "$3"):$JEWELRY:$(ls "$M"/{relics,curios,ranged_weapon_api}-forge-*.jar "$M"/combatroll-*.jar "$M"/elementary_races-*.jar "$M"/{puffish_skills,skill_tree}-*.jar "$M"/{ftb-teams,ftb-library,kubejs,hardcorerevival}-forge-*.jar | tr "\n" ":")
J=/usr/lib/jvm/java-17-openjdk-amd64/bin; ART=$(ls "$L"/net/minecraftforge/ForgeAutoRenamingTool/*/*-all.jar | head -1)
mkdir -p $W
if [ ! -f $W/game.jar ]; then   # once: the game with readable names
  python3 -I "$HERE/names.py" "$L" $W
  T=$(mktemp -d); for z in "$L"/net/minecraft/client/*/client-*-srg.jar "$L"/net/minecraftforge/forge/*/forge-*-client.jar "$L"/net/minecraftforge/forge/*/forge-*-universal.jar; do unzip -qo "$z" -d "$T"; done
  rm -rf "$T/META-INF"; (cd "$T" && zip -qr0 $W/game-srg.jar .)
  $J/java -jar "$ART" --input $W/game-srg.jar --output $W/game.jar --map $W/srg2moj.tsrg > $W/names.log
fi
CLASSES=$(mktemp -d); INNER=$(mktemp -d)
unzip -qoj "$JEWELRY" 'META-INF/*.jar' -d "$INNER"   # tiny_config, inside the jewelry jar
CP=$W/game.jar:$DEPS:$(find -L "$INNER" "$L" -name '*.jar' ! -path '*/net/minecraft/*' ! -path '*/net/minecraftforge/forge/*' ! -name '*-all.jar' | tr '\n' ':')
GEN=$(mktemp -d); python3 "$HERE/../../fruit_trees.py" --jar "$CLASSES" "$GEN"   # what the upgrades of the fruit trees do
python3 "$HERE/../../tree_icons.py" "$3" "$CLASSES/assets/oathfall_fruits/textures/tree"   # and their pictures (needs Pillow)
$J/javac -Xlint:-removal -Xlint:-deprecation --release 17 -proc:none -cp "$CP" -d "$CLASSES" $(find "$HERE/src" "$GEN" -name '*.java')
cp -r "$HERE"/resources/. "$CLASSES"; python3 "$HERE/../../../../balance/keybindings.py" --jar "$CLASSES/oathfall_fruits/keys.txt"; rm -f $W/readable.jar; (cd "$CLASSES" && zip -qr $W/readable.jar .)
$J/java -jar "$ART" --input $W/readable.jar --output "$OUT" --map $W/moj2srg.tsrg --lib $W/game.jar >> $W/names.log
echo "built $OUT"
