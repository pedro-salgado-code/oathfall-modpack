#!/bin/bash
# sends stdin as one python block, waits for the end mark
cd /tmp/w/t; M=END$RANDOM$RANDOM; S=$(stat -c %s out.log); cat > blk.py; echo "exec(open('/tmp/w/t/blk.py').read())" > in; echo "print('$M')" > in
for i in $(seq ${1:-110}); do sleep 1; tail -c +$((S+1)) out.log | grep -q "^[> ]*$M" && break; done; tail -c +$((S+1)) out.log | grep -v "$M" | tail -c 6000
