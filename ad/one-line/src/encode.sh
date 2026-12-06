#!/bin/bash
# usage: [OFPS=30] encode.sh <frames-pattern> <audio> <out> <WxH> <vkbps> <akbps> <logname>
# The frames are rendered at 60 fps. Set OFPS to encode at a lower rate (WhatsApp gets 30, every other frame).
set -e
IN=$1; AU=$2; OUT=$3; SZ=$4; VB=$5; AB=$6; LG=$7
IFPS=${IFPS:-60}; OFPS=${OFPS:-$IFPS}
PRE=""; [ "$OFPS" != "$IFPS" ] && PRE="fps=$OFPS,"
VF="${PRE}scale=${SZ/x/:}:flags=lanczos:in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p"
LEVEL=4.1; [ "$OFPS" -gt 30 ] && LEVEL=4.2
COMMON="-c:v libx264 -profile:v high -level $LEVEL -g $((OFPS*2)) -bf 2 -b:v ${VB}k -maxrate $((VB*16/10))k -bufsize $((VB*3))k -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
ffmpeg -v error -y -framerate "$IFPS" -i "$IN" -vf "$VF" $COMMON -preset medium -pass 1 -passlogfile "$LG" -an -f mp4 /dev/null
ffmpeg -v error -y -framerate "$IFPS" -i "$IN" -i "$AU" -map 0:v -map 1:a -vf "$VF" $COMMON -preset slow -pass 2 -passlogfile "$LG" -c:a aac -b:a ${AB}k -ar 48000 -movflags +faststart -shortest "$OUT"
ls -la "$OUT"
