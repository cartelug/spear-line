#!/bin/bash
# Encode the deliverables from the master render. Run from ad/ after render.mjs --video-only and mix.mjs:
#   the-call/src/deliver.sh
# AAC overshoots the master's -1.2 dBTP, so the sound goes in 1 dB lower (2 dB at 128 kbps).
# In:  out/the-call/final.mp4 (60 fps, CRF 16) and the-call/audio/mix.wav (-14 LUFS master)
# Out: the-call/spear-line-the-call-60s-1080x1920.mp4    TikTok, Reels, Shorts: 60 fps, 8 Mbps
#      the-call/spear-line-the-call-60s-whatsapp-720x1280.mp4   WhatsApp: 30 fps, under 16 MB
#      the-call/spear-line-the-call-16s-1080x1920.mp4    beats 0-16 + 104-120, joined on bar lines
set -e
IN=out/the-call/final.mp4; MIX=the-call/audio/mix.wav; D=the-call; T=out/the-call/tmp; mkdir -p $T
CS="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
enc() { # <video-in> <audio-in> <out> <WxH> <fps> <vkbps> <akbps> <audio gain dB>
  local VF="fps=$5,scale=${4/x/:}:flags=lanczos,format=yuv420p" L=4.1; [ "$5" -gt 30 ] && L=4.2
  local X="-c:v libx264 -profile:v high -level $L -g $(($5*2)) -bf 2 -b:v ${6}k -maxrate $(($6*16/10))k -bufsize $(($6*3))k $CS"
  ffmpeg -v error -y -i "$1" -vf "$VF" $X -preset medium -pass 1 -passlogfile $T/p -an -f mp4 /dev/null
  ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -vf "$VF" $X -preset slow -pass 2 -passlogfile $T/p \
    -af volume=${8}dB -c:a aac -b:a ${7}k -ar 48000 -movflags +faststart -shortest "$3"
  ls -la "$3"
}
# the 16 s cut: picture 0-8 s + 52-60 s; sound the same, with a 20 ms crossfade at the join
ffmpeg -v error -y -i $IN -filter_complex "[0:v]trim=0:8,setpts=PTS-STARTPTS[a];[0:v]trim=52:60,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1[v]" \
  -map "[v]" -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p $T/v16.mp4
ffmpeg -v error -y -i $MIX -filter_complex "[0:a]atrim=0:8.01,asetpts=PTS-STARTPTS[a];[0:a]atrim=51.99:60,asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d=0.02:c1=tri:c2=tri[o]" \
  -map "[o]" -c:a pcm_f32le $T/a16.wav
enc $IN $MIX $D/spear-line-the-call-60s-1080x1920.mp4 1080x1920 60 8000 256 -1
enc $IN $MIX $D/spear-line-the-call-60s-whatsapp-720x1280.mp4 720x1280 30 1850 128 -2
enc $T/v16.mp4 $T/a16.wav $D/spear-line-the-call-16s-1080x1920.mp4 1080x1920 60 9000 256 -1
