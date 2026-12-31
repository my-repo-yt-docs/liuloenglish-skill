#!/bin/bash
# resumable: Lulo vehicles 3D scenes (2 at a time) -> native 1440p masters -> HEVC. Clear three/lulo_moon and out/lulo2 first when voices/text change.
cd /home/claude/liulo; O=out/lulo2; mkdir -p $O three/lulo_moon; rm -f scratch/veh/pm.txt three/lulo_moon/*.lock three/lulo_moon/*.part.mp4
for i in 1 2 3; do rm -f three/lulo_moon/*.lock; (cd three; seq 1 2 | xargs -P 2 -I{} sh -c 'sleep {}; node cap3d.mjs lulo_moon_jobs.json'); [ $(ls three/lulo_moon/*.json | wc -l) = 33 ] && break; done
python3 render_chunks.py lulo_moon_tl.py -1 12 $O
seq 0 11 | xargs -P 2 -I{} python3 render_master.py lulo_moon_tl.py {} 12 $O 1440
[ $(ls $O/c??.mp4 | wc -l) = 12 ] && echo ALLCHUNKS > scratch/veh/pm.txt && ./encode_hevc.sh $O out/Lulo_Vehicles_Surprise_Eggs_1440p.mp4 23 && echo FULLDONE
