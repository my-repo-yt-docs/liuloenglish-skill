#!/bin/bash
# waits for the masters, then encodes each chunk to 1440p HEVC (two at a time) and joins them: encode_hevc.sh DIR OUT CRF
D=$1; OUT=$2; CRF=${3:-23}
while ! grep -q ALLCHUNKS scratch/veh/pm.txt; do sleep 5; done
seq -w 0 11 | xargs -P 2 -I{} sh -c "[ -f $D/h{}.mp4 ] || (ffmpeg -y -loglevel error -i $D/c{}.mp4 -vf scale=2560:1440:flags=lanczos -c:v libx265 -preset veryfast -crf $CRF -x265-params log-level=error:keyint=250:open-gop=0:aq-mode=3:pools=2 -tag:v hvc1 -pix_fmt yuv420p $D/h{}.part.mp4 && mv $D/h{}.part.mp4 $D/h{}.mp4 && echo ENC {})"
for i in $(seq -w 0 11); do echo "file h$i.mp4"; done > $D/lh.txt
ffmpeg -y -loglevel error -f concat -i $D/lh.txt -i $D/audio.wav -map 0:v -map 1:a -c:v copy -tag:v hvc1 -c:a aac -b:a 160k -ar 48000 -af loudnorm=I=-15:TP=-1.5:LRA=11 -movflags +faststart -shortest $OUT && echo JOINED
