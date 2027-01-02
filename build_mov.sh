#!/bin/bash
# resumable: zodiac 3D scenes (2 at a time, browser restarts every 3 clips) -> 1440p HEVC
cd /home/claude/liulo; O=out/mov; mkdir -p $O three/movs; rm -f /home/claude/liulo/three/movs/*.lock /home/claude/liulo/three/movs/*.part.mp4
N=$(python3 -c "import json;print(len(json.load(open('three/mov_jobs.json'))['jobs']))")
(cd three; seq 1 2 | xargs -P 2 -I{} sh -c "sleep {}; for k in \$(seq 40); do node cap3d.mjs mov_jobs.json; [ \$(ls movs/*.json | wc -l) = $N ] && break; sleep 1; done")
if [ $(ls three/movs/*.json | wc -l) != $N ]; then rm -f /home/claude/liulo/three/movs/*.lock; for k in $(seq 20); do (cd three; node cap3d.mjs mov_jobs.json); [ $(ls three/movs/*.json | wc -l) = $N ] && break; done; fi
echo SCENESDONE; python3 render_chunks.py move_story_tl.py -1 12 $O
HEVC=23 xargs -P 2 -I{} python3 render_master.py move_story_tl.py {} 12 $O 1440 < <(seq 0 11)
[ $(ls $O/h??.mp4 | wc -l) = 12 ] && echo ALLCHUNKS > scratch/veh/pmov.txt && ./encode_hevc.sh $O out/Lulo_Move_Like_Animals_1440p.mp4 23 && echo FULLDONE
