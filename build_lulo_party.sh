#!/bin/bash
# resumable: Lulo's Party (28 friends) 3D scenes (2 at a time) -> native 1440p masters -> HEVC under 400 MiB
cd /home/claude/liulo; O=out/lparty; mkdir -p $O three/lulo_party; rm -f scratch/veh/pm.txt three/lulo_party/*.lock three/lulo_party/*.part.mp4
[ -f three/lp_jobs.json ] || H3=1440 JOBS=three/lp_jobs.json python3 peek28.py topics.lulo_party_full out/lp jobs
for i in 1 2 3; do rm -f three/lulo_party/*.lock; (cd three; seq 1 2 | xargs -P 2 -I{} sh -c 'sleep {}; node cap3d.mjs lp_jobs.json'); [ $(ls three/lulo_party/*.json | wc -l) = 58 ] && break; done
python3 render_chunks.py lulo_party_tl.py -1 12 $O
seq 0 11 | xargs -P 2 -I{} python3 render_master.py lulo_party_tl.py {} 12 $O 1440
[ $(ls $O/c??.mp4 | wc -l) = 12 ] && echo ALLCHUNKS > scratch/veh/pm.txt && ./encode_hevc.sh $O out/Peekaboo_Animals_Lulo_1440p.mp4 25 && echo FULLDONE
