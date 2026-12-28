# sv.sh stop|start : test server without a client
W='forge.1.20.1-47.4.32.unix_args'
if [ "$1" = stop ]; then timeout 3 bash -c 'echo stop > /tmp/fin/in'; for i in $(seq 90); do pgrep -f "$W" >/dev/null || break; sleep 1; done
else cd /tmp/fin; rm -f l1.log; (setsid bash /tmp/w/live.sh /tmp/fin l1.log >/dev/null 2>&1 &); for i in $(seq 150); do grep -q 'Done (.*For help' l1.log 2>/dev/null && break; sleep 1; done; sleep 4; fi
