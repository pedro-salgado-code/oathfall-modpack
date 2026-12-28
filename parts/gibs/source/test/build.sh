cd /tmp/t/mod; L=/tmp/verify-cache/mc/libraries
CP=$(find $L -name '*.jar' ! -name '*slim*' ! -name '*extra*' ! -name '*unpacked*' ! -name '*server*' | tr '\n' ':')
rm -rf out; mkdir out; javac --release 17 -proc:none -cp "$CP" -d out $(find src -name '*.java') 2>&1 | grep -v Picked; cp -r META-INF pack.mcmeta out; jar cf /tmp/cand/gibtest.jar -C out . 2>/dev/null
