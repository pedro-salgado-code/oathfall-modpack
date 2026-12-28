#!/bin/bash
# sheet.sh out.jpg clip... : 8 frames from each clip, one row each
o=$1; shift; i=0; r=(); for c in "$@"; do d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $c); ffmpeg -loglevel error -y -ss $(python3 -c "print($d*.25)") -i $c -vf "fps=8/($d*0.3),scale=320:-1,tile=8x1" -frames:v 1 /tmp/w/run/row$i.jpg; r+=(/tmp/w/run/row$i.jpg); i=$((i+1)); done; convert "${r[@]}" -append $o
