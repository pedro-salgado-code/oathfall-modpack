cd /tmp/w; for c in ch/*; do python3 run.py $1 $2 12 @$c > sweep-$2-$(basename $c).txt 2>&1; done; echo finished > sweep-$2.done
