"""Demo: the user's own 2D backgrounds rebuilt in 3D (theme3 in party3d.js); the original picture shows in the corner for the first 2 s"""
import sys, importlib, types, subprocess, copy; sys.path.insert(0, '.')
import numpy as np, cv2, moon as X
X.R = X.AP.R; R = X.R; T = importlib.import_module('topics.lulo_moon'); T.DIR3 = 'three/bgdemo/'; tl = X.build(T); R.CUR_T = X.AP.E._M
BG = dict(motorcycle='jungle', tractor='farm2', ice_cream_truck='rainbow', police_car='night_city'); S = [s for s in tl.scenes if isinstance(s, X.MRide) and s.r['key'] in BG]
n = types.SimpleNamespace(audio=[], t=0, scenes=S); off = []
for s in S:
    n.audio += [(a[0] - s.t0 + n.t,) + tuple(a[1:]) for a in tl.audio if s.t0 <= a[0] < s.t1]; off.append(n.t); n.t += s.t1 - s.t0
R.mix(n, 'out/bgd.wav', 31); print(n.t)
def card(k):
    im = cv2.imread(f'assets/bgs/{BG[k]}.jpg'); im = cv2.resize(im, (520, 292), interpolation=cv2.INTER_AREA); c = np.full((292 + 24 + 52, 544, 3), 255, np.uint8); c[12:304, 12:532] = im
    from PIL import Image, ImageDraw, ImageFont; p = Image.fromarray(c); d = ImageDraw.Draw(p); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 32); d.text((272, 334), 'Tranh gốc của bạn', font=f, fill=(90, 40, 30), anchor='mm'); return np.array(p)
C = [card(s.r['key']) for s in S]; fr = np.zeros((R.H, R.W, 3), np.uint8)
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{R.W}x{R.H}', '-r', '30', '-i', '-', '-i', 'out/bgd.wav', '-vf', 'scale=1280:720:flags=lanczos', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out/Demo_Nen_3D.mp4'], stdin=subprocess.PIPE)
for i in range(int(n.t * 30)):
    t = i / 30; j = max(q for q in range(len(S)) if off[q] <= t); e = t - off[j]; S[j].draw(fr, e)
    k = min(1, (2.6 - e) / .35)
    if k > 0: c = C[j]; h, w = c.shape[:2]; x, y = R.W - w - 30, 30; fr[y:y + h, x:x + w] = (fr[y:y + h, x:x + w] * (1 - k) + c * k).astype(np.uint8)
    p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait(); print('OK')
