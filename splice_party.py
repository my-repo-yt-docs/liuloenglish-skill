"""New beginning for Monkey's Party: renders the scenes up to a keyframe of the old file after the dog scene starts and joins the rest without re-encoding. splice_party.py info|audio|0|1"""
import sys, json, os, subprocess, numpy as np
exec(open('party_full_tl.py').read()); R = X.R; V = json.load(open('scratch/party_v1.json')); D = 'out/partyh'; os.makedirs(D, exist_ok=True); OLD = 'scratch/party_v1.mp4'; m = sys.argv[1]
new = next(s for s in tl.scenes if getattr(s, 'k', '') == 'dog').t0; shift = round((V['dog'] - new) * 30)
kf = [float(x.split(',')[0]) for x in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-skip_frame', 'nokey', '-read_intervals', f"{V['dog']-3}%+10", '-show_entries', 'frame=pts_time', '-of', 'csv=p=0', OLD], capture_output=True, text=True).stdout.split()]
K = min(round(x * 30) for x in kf if x > V['dog'] + .3); N = K - shift
if m == 'info': print('new head frames', N, 'old keyframe', K, 'shift', shift, 'new length', tl.t, 'subframe', (V['dog'] - new) * 30 - shift); print([(f'{int(a)//60}:{int(a)%60:02d}', b) for a, b in tl.chapters]); print('KSEC', K / 30); sys.exit()
if m == 'audio': R.mix(tl, D + '/audio.wav', 31); sys.exit()
k = int(m); a, b = N * k // 2, N * (k + 1) // 2
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', f'{D}/p{k}.mp4'], stdin=subprocess.PIPE)
fr = np.zeros((R.H, R.W, 3), np.uint8); S = tl.scenes
for i in range(a, b):
    t = i / 30; j = next(q for q, s in enumerate(S) if s.t0 <= t < s.t1); sc = S[j]; sc.draw(fr, t - sc.t0)
    if j > 0 and t - sc.t0 < .2: tmp = fr.copy(); S[j - 1].draw(fr, t - S[j - 1].t0); w = (t - sc.t0) / .2; X.cv2.addWeighted(tmp, w, fr, 1 - w, 0, dst=fr)
    p.stdin.write(fr.tobytes())
p.stdin.close(); assert p.wait() == 0; print('PART', k, b - a)
