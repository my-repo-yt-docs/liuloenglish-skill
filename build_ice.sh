#!/bin/bash
# resumable: zodiac 3D scenes (2 at a time, browser restarts every 3 clips) -> 1440p HEVC
cd /home/claude/liulo; O=out/ice; mkdir -p $O three/ices; rm -f /home/claude/liulo/three/ices/*.lock /home/claude/liulo/three/ices/*.part.mp4
N=$(python3 -c "import json;print(len(json.load(open('three/ice_jobs.json'))['jobs']))")
(cd three; seq 1 2 | xargs -P 2 -I{} sh -c "sleep {}; for k in \$(seq 40); do node cap3d.mjs ice_jobs.json; [ \$(ls ices/*.json | wc -l) = $N ] && break; sleep 1; done")
if [ $(ls three/ices/*.json | wc -l) != $N ]; then rm -f /home/claude/liulo/three/ices/*.lock; for k in $(seq 20); do (cd three; node cap3d.mjs ice_jobs.json); [ $(ls three/ices/*.json | wc -l) = $N ] && break; done; fi
echo SCENESDONE; python3 render_chunks.py ice_story_tl.py -1 12 $O
HEVC=23 xargs -P 2 -I{} python3 render_master.py ice_story_tl.py {} 12 $O 1440 < <(seq 0 11)
[ $(ls $O/h??.mp4 | wc -l) = 12 ] && echo ALLCHUNKS > scratch/veh/pice.txt && ./encode_hevc.sh $O out/Lulo_Ice_Cream_Shop_1440p.mp4 23 && echo FULLDONE
