#!/bin/bash
# resumable: Lulo vehicles 3D scenes (2 at a time) -> native 1440p masters -> HEVC. Clear three/lulo_moon and out/lulo2 first when voices/text change.
cd /home/claude/liulo; O=out/lulo2; mkdir -p $O three/lulo_moon; rm -f scratch/veh/pm.txt three/lulo_moon/*.lock three/lulo_moon/*.part.mp4
# each browser stops after 3 clips (job.max) so its memory is freed
(cd three; seq 1 2 | xargs -P 2 -I{} sh -c 'sleep {}; for k in $(seq 40); do node cap3d.mjs lulo_moon_jobs.json; [ $(ls lulo_moon/*.json | wc -l) = 33 ] && break; sleep 1; done')
if [ $(ls three/lulo_moon/*.json | wc -l) != 33 ]; then rm -f three/lulo_moon/*.lock; for k in $(seq 20); do (cd three; node cap3d.mjs lulo_moon_jobs.json); [ $(ls three/lulo_moon/*.json | wc -l) = 33 ] && break; done; fi
python3 render_chunks.py lulo_moon_tl.py -1 12 $O
HEVC=25 xargs -P 2 -I{} python3 render_master.py lulo_moon_tl.py {} 12 $O 1440 < <(seq 0 11)
[ $(ls $O/h??.mp4 | wc -l) = 12 ] && echo ALLCHUNKS > scratch/veh/pm.txt && ./encode_hevc.sh $O out/Lulo_Vehicles_Surprise_Eggs_1440p.mp4 23 && echo FULLDONE
