#!/bin/bash
# usage: encode.sh <frames-pattern> <audio> <out> <WxH> <vkbps> <akbps> <logname>
set -e
IN=$1; AU=$2; OUT=$3; SZ=$4; VB=$5; AB=$6; LG=$7
VF="scale=${SZ/x/:}:flags=lanczos:in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p"
COMMON="-c:v libx264 -profile:v high -level 4.1 -g 48 -bf 2 -b:v ${VB}k -maxrate $((VB*16/10))k -bufsize $((VB*3))k -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
ffmpeg -v error -y -framerate 24 -i "$IN" -vf "$VF" $COMMON -preset medium -pass 1 -passlogfile "$LG" -an -f mp4 /dev/null
ffmpeg -v error -y -framerate 24 -i "$IN" -i "$AU" -map 0:v -map 1:a -vf "$VF" $COMMON -preset slow -pass 2 -passlogfile "$LG" -c:a aac -b:a ${AB}k -ar 48000 -movflags +faststart -shortest "$OUT"
ls -la "$OUT"
