"""Render a long timeline in resumable 1440p chunks. python3 render_chunks.py full.py k n outdir  (full.py must define tl and X)"""
import sys, os, subprocess, numpy as np
exec(open(sys.argv[1]).read()); k, n, od = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; R = X.R; os.makedirs(od, exist_ok=True)
if k < 0: R.mix(tl, od + '/audio.wav', 31); print('AUDIO', tl.t); sys.exit()
N = int(tl.t * R.FPS); a, b = N * k // n, N * (k + 1) // n; out = f'{od}/c{k:02d}.mp4'
if os.path.exists(out): sys.exit()
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{R.W}x{R.H}', '-r', str(R.FPS), '-i', '-', '-vf', 'scale=2560:1440:flags=bicubic', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-maxrate', '2100k', '-bufsize', '4200k', '-g', str(R.FPS * 2), '-pix_fmt', 'yuv420p', out + '.tmp.mp4'], stdin=subprocess.PIPE)
fr = np.zeros((R.H, R.W, 3), np.uint8); S = tl.scenes
for i in range(a, b):
    t = i / R.FPS; j = next((q for q, s in enumerate(S) if s.t0 <= t < s.t1), len(S) - 1); sc = S[j]; sc.draw(fr, t - sc.t0)
    if j > 0 and t - sc.t0 < .2: tmp = fr.copy(); S[j - 1].draw(fr, t - S[j - 1].t0); w = (t - sc.t0) / .2; X.cv2.addWeighted(tmp, w, fr, 1 - w, 0, dst=fr)
    p.stdin.write(fr.tobytes())
    if (i - a) % 600 == 0: print(k, i - a, '/', b - a, flush=True)
p.stdin.close(); assert p.wait() == 0; os.replace(out + '.tmp.mp4', out); print('CHUNK', k, flush=True)
