# remap.sh <in.jar> <out.jar> [--reverse]
L=/tmp/verify-cache/mc/libraries; S=$L/net/minecraft/server/1.20.1-20230612.114412/server-1.20.1-20230612.114412
if [ "$3" ]; then E="-e /tmp/b/tool/forge-moj.jar -e /tmp/b/tool/mc-moj.jar"; else E="-e $L/net/minecraftforge/forge/1.20.1-47.4.32/forge-1.20.1-47.4.32-server.jar -e $S-srg.jar"; fi
java -jar $L/net/minecraftforge/ForgeAutoRenamingTool/0.1.22/ForgeAutoRenamingTool-0.1.22-all.jar --input $1 --output $2 --map /tmp/b/tool/srg2moj.tsrg $3 $E --log /tmp/b/tool/remap.log 2>/dev/null
