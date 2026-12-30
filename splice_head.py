"""Re-render only the scenes before scene `KEY` and join them with the already rendered rest: python3 splice_head.py part (0|1|audio|info)"""
import sys, json, os, subprocess, numpy as np
exec(open('moon_full_tl.py').read()); R = X.R; V = json.load(open('scratch/v1.json')); D = 'out/moonh'; os.makedirs(D, exist_ok=True)
nb = round(next(s for s in tl.scenes if type(s).__name__ == 'MEgg' and s.r['key'] == 'bus').t0 * 30); ob = round(V['bus'] * 30); m = sys.argv[1]
if m == 'info': print(nb, ob, V['N'] // 12, V['N'] * 2 // 12, [(f'{int(a)//60}:{int(a)%60:02d}', b) for a, b in tl.chapters]); sys.exit()
if m == 'audio': R.mix(tl, D + '/audio.wav', 31); sys.exit()
k = int(m); a, b = nb * k // 2, nb * (k + 1) // 2; out = f'{D}/p{k}.mp4'
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
fr = np.zeros((R.H, R.W, 3), np.uint8); S = tl.scenes
for i in range(a, b):
    t = i / 30; j = next(q for q, s in enumerate(S) if s.t0 <= t < s.t1); sc = S[j]; sc.draw(fr, t - sc.t0)
    if j > 0 and t - sc.t0 < .2: tmp = fr.copy(); S[j - 1].draw(fr, t - S[j - 1].t0); w = (t - sc.t0) / .2; X.cv2.addWeighted(tmp, w, fr, 1 - w, 0, dst=fr)
    p.stdin.write(fr.tobytes())
p.stdin.close(); assert p.wait() == 0; print('PART', k, b - a)
