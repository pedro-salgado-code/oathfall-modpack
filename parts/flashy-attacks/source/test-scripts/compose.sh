#!/bin/bash
# pieces of 40 fps at real speed (filmed 4x slower), then a slow-motion one; joined without encoding again
cd /tmp/w; mkdir -p out; F=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf; X="-c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -r 40 -an"
t() { echo "drawtext=fontfile=$F:text='$1':x=(w-tw)/2:y=12:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=8"; }
S="setpts=PTS/4,fps=40"; Z="crop=700:394:40:30,scale=854:480"
two() { ffmpeg -loglevel error -y -ss 1 -i clips/now_$2.mkv -ss 1 -i clips/ours_$2.mkv -filter_complex "[0:v]$S,crop=${3:-640:480:0:0},$(t Today)[a];[1:v]$S,crop=${3:-640:480:0:0},$(t New)[b];[a][b]hstack,scale=1280:-2,pad=1280:720:(ow-iw)/2:(oh-ih)/2" $X out/$1.mp4; }
one() { ffmpeg -loglevel error -y -ss 1 -i clips/ours_$2.mkv -vf "${4:-$S},${5:-$Z},$(t "$3"),scale=1280:720" $X out/$1.mp4; }
SL="setpts=PTS/1.6,minterpolate=fps=40:mi_mode=dup"
if [ $# = 0 ]; then set -- 1 2 3 4 5 6 7 8; fi
for i in "$@"; do case $i in
1) two 1 claymore 640:480:40:0;; 2) two 2 claymore_fp 640:480:107:0;; 3) two 3 crowd 640:480:0:0;;
4) one 4 fire "Fire weapon";; 5) one 5 chain "Chain Lightning";; 6) one 6 blood "Lifesteal greataxe";; 7) one 7 sickles "Two sickles";; 8) one 8 frost_fp "Frostbite, first person" "" "scale=854:480";;
esac; done
