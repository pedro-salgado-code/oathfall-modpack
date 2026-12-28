# rebuild configs and put the current mod set into the test server and client (fresh world unless KEEP=1)
cd /tmp/w; bash mkcfg.sh; K=/tmp/w/bal/kubejs
[ -p /tmp/fin/in ] && timeout 3 bash -c 'echo stop > /tmp/fin/in'; pkill -f 'gameDir /tmp/cl/run'; for i in $(seq 90); do pgrep -f 'forge.1.20.1-47.4.32.unix_args' >/dev/null || break; sleep 1; done
cd /tmp/fin; [ -n "$KEEP" ] || rm -rf world; rm -rf mods config kubejs; mkdir mods; cp /tmp/w/n6/srv/*.jar /tmp/w/hitlog.jar mods/; cp -r /tmp/w/bal/config config; cp -r $K kubejs; rm -rf defaultconfigs; cp -r /mnt/project-files/modpack/balance/defaultconfigs .; [ -d world/serverconfig ] && cp defaultconfigs/* world/serverconfig/; sed -i 's/^allow-flight=.*/allow-flight=true/' server.properties
cd /tmp/cl; rm -rf run/mods run/config run/kubejs; mkdir run/mods; cp /tmp/w/n6/all/*.jar run/mods/; cp -r /tmp/w/bal/config run/config; cp -r $K run/kubejs
bash /tmp/w/join.sh
