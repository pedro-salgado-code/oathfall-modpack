cd "$1"; rm -f in; mkfifo in; (timeout 900 ./run.sh nogui < in > "$2" 2>&1) & P=$!; exec 3>in
for i in $(seq 600); do grep -qE 'PROBE END|Exception in server tick' "$2" && break; kill -0 $P 2>/dev/null || break; sleep 1; done
echo stop >&3; wait $P; echo exit $?
