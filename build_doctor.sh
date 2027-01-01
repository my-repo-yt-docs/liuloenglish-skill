#!/bin/bash
# resumable: doctor 3D scenes (2 at a time, browser restarts every 3 clips) -> 1440p HEVC
cd /home/claude/liulo; O=out/doctor; mkdir -p $O three/doctor; rm -f /home/claude/liulo/three/doctor/*.lock /home/claude/liulo/three/doctor/*.part.mp4
N=$(python3 -c "import json;print(len(json.load(open('three/doctor_jobs.json'))['jobs']))")
(cd three; seq 1 2 | xargs -P 2 -I{} sh -c "sleep {}; for k in \$(seq 40); do node cap3d.mjs doctor_jobs.json; [ \$(ls doctor/*.json | wc -l) = $N ] && break; sleep 1; done")
if [ $(ls three/doctor/*.json | wc -l) != $N ]; then rm -f /home/claude/liulo/three/doctor/*.lock; for k in $(seq 20); do (cd three; node cap3d.mjs doctor_jobs.json); [ $(ls three/doctor/*.json | wc -l) = $N ] && break; done; fi
echo SCENESDONE; python3 render_chunks.py doctor_story_tl.py -1 12 $O
HEVC=23 xargs -P 2 -I{} python3 render_master.py doctor_story_tl.py {} 12 $O 1440 < <(seq 0 11)
[ $(ls $O/h??.mp4 | wc -l) = 12 ] && echo ALLCHUNKS > scratch/veh/pdoc.txt && ./encode_hevc.sh $O out/Lulo_Doctor_1440p.mp4 23 && echo FULLDONE
