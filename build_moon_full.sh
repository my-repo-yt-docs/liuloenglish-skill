#!/bin/bash
# resumable: 3D scenes -> 1080p masters -> audio -> 1440p HEVC
cd /home/claude/liulo; mkdir -p out/moonf three/moon_full; rm -f scratch/veh/pm.txt
(cd three; for i in 1 2 3; do node cap3d.mjs moon_full_jobs.json | tee /tmp/cap.log; grep -q ALLJOBS /tmp/cap.log && break; done)
python3 render_chunks.py moon_full_tl.py -1 12 out/moonf
seq 0 11 | xargs -P 2 -I{} python3 render_master.py moon_full_tl.py {} 12 out/moonf
[ $(ls out/moonf/c??.mp4 | wc -l) = 12 ] && echo ALLCHUNKS > scratch/veh/pm.txt && ./encode_hevc.sh out/moonf out/Monkeys_Trip_to_the_Moon_1440p.mp4 22 && echo FULLDONE
