#!/bin/bash
# resumable: 3D scenes -> 1080p masters -> audio -> 1440p HEVC
cd /home/claude/liulo; mkdir -p out/lulo2 three/moon_full; rm -f scratch/veh/pm.txt
(cd three; for i in 1 2 3; do node cap3d.mjs lulo_moon_jobs.json | tee /tmp/cap.log; grep -q ALLJOBS /tmp/cap.log && break; done)
python3 render_chunks.py lulo_moon_tl.py -1 12 out/lulo2
seq 0 11 | xargs -P 2 -I{} python3 render_master.py lulo_moon_tl.py {} 12 out/lulo2 1440
[ $(ls out/lulo2/c??.mp4 | wc -l) = 12 ] && echo ALLCHUNKS > scratch/veh/pm.txt && ./encode_hevc.sh out/lulo2 out/Lulo_Vehicles_Surprise_Eggs_1440p.mp4 23 && echo FULLDONE
