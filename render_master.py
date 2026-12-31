"""Render a long timeline in resumable 1440p chunks. python3 render_chunks.py full.py k n outdir  (full.py must define tl and X)"""
import sys, os, subprocess, numpy as np
exec(open(sys.argv[1]).read()); k, n, od = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; R = X.R; os.makedirs(od, exist_ok=True)
if k < 0: R.mix(tl, od + '/audio.wav', 31); print('AUDIO', tl.t); sys.exit()
N = int(tl.t * R.FPS); a, b = N * k // n, N * (k + 1) // n; HV = os.environ.get('HEVC'); out = f"{od}/{'h' if HV else 'c'}{k:02d}.mp4"      # HEVC=29: straight to the final 1440p HEVC, no big master in between
if os.path.exists(out): sys.exit()
OW, OH = (2560, 1440) if '1440' in sys.argv[5:] else (R.W, R.H); AP = getattr(X, 'AP', X); cv2 = X.cv2
def full(fr):
    '''the 3D picture at 1440p, and only the 2D drawing on top (bubbles, words) enlarged'''
    up = cv2.resize(fr, (OW, OH), interpolation=cv2.INTER_LANCZOS4)
    if not AP.HI or AP.HI[0] is None: return up
    hi, lo = AP.HI; d = (cv2.absdiff(fr, lo).max(2) > 3).astype(np.uint8) * 255
    if not d.any(): return hi
    m = cv2.GaussianBlur(cv2.dilate(d, np.ones((5, 5), np.uint8)), (0, 0), 1.2); m = cv2.resize(m, (OW, OH), interpolation=cv2.INTER_LINEAR); y, x = np.where(m > 0); y0, y1, x0, x1 = y.min(), y.max() + 1, x.min(), x.max() + 1; o = hi.copy(); a = m[y0:y1, x0:x1, None].astype(np.float32) / 255; o[y0:y1, x0:x1] = (up[y0:y1, x0:x1] * a + hi[y0:y1, x0:x1] * (1 - a) + .5).astype(np.uint8); return o
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}', '-r', str(R.FPS), '-i', '-', *(['-c:v', 'libx265', '-preset', 'veryfast', '-crf', HV, '-x265-params', 'log-level=error:keyint=250:open-gop=0:aq-mode=3:pools=2', '-tag:v', 'hvc1'] if HV else ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-g', str(R.FPS * 2)]), '-pix_fmt', 'yuv420p', out + '.tmp.mp4'], stdin=subprocess.PIPE)
fr = np.zeros((R.H, R.W, 3), np.uint8); S = tl.scenes
for i in range(a, b):
    AP.HI = None; t = i / R.FPS; j = next((q for q, s in enumerate(S) if s.t0 <= t < s.t1), len(S) - 1); sc = S[j]; sc.draw(fr, t - sc.t0)
    if j > 0 and t - sc.t0 < .2: tmp = fr.copy(); S[j - 1].draw(fr, t - S[j - 1].t0); w = (t - sc.t0) / .2; X.cv2.addWeighted(tmp, w, fr, 1 - w, 0, dst=fr)
    p.stdin.write((full(fr) if OW != R.W else fr).tobytes())
    if (i - a) % 600 == 0: print(k, i - a, '/', b - a, flush=True)
p.stdin.close(); assert p.wait() == 0; os.replace(out + '.tmp.mp4', out); print('CHUNK', k, flush=True)
