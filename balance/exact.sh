# exact.sh <version> <world dir or ""> : put the exact release zips on the test server and client, then join
pgrep -f unix_args >/dev/null && bash /tmp/w/sv.sh stop; Z=/tmp/w/out/oathfall-v$1; pkill -f 'gameDir /tmp/cl/run'; cd /tmp/fin; rm -rf world mods config kubejs defaultconfigs; for i in 1 2; do unzip -qo $Z-server-files-part$i.zip; done; [ -n "$2" ] && cp -r $2 world
cd /tmp/cl/run; rm -rf config kubejs mods defaultconfigs options.txt; mkdir t; unzip -q $Z-curseforge-profile.zip -d t; cp -r t/overrides/* .; rm -r t; for f in /tmp/w/n6/all/*.jar; do [ -f "mods/$(basename "$f")" ] || cp "$f" mods/; done
pgrep Xvfb >/dev/null || (setsid Xvfb :77 -screen 0 1280x720x24 >/dev/null 2>&1 &); sleep 2; bash /tmp/w/join.sh
