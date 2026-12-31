"""Monkey's Party thumbnail: a giant 3D present bursts open and the friends jump out (3D box/background, 2D animals)"""
import subprocess, sys, cv2, numpy as np
if 'keep' not in sys.argv: subprocess.run('rm -f prev/*; node cap3d.mjs s3.json', shell=True, cwd='three')
from animal_party import *
from thumb_moon_full import outl
def tx(n, h, a=0):
    s = cv2.imread(f'three/tex_full/{n}.png', -1); s = s[:, ::-1].copy() if n in ('cow', 'pig') else s; s = cv2.resize(s, None, fx=h / s.shape[0], fy=h / s.shape[0], interpolation=cv2.INTER_AREA if h < s.shape[0] else cv2.INTER_CUBIC)
    if a: H_, W_ = s.shape[:2]; d = int(np.hypot(H_, W_)) + 4; c = np.zeros((d, d, 4), np.uint8); y, x = (d - H_) // 2, (d - W_) // 2; c[y:y + H_, x:x + W_] = s; s = cv2.warpAffine(c, cv2.getRotationMatrix2D((d / 2, d / 2), a, 1), (d, d), flags=cv2.INTER_CUBIC)
    return outl(s, 11)
bg, ft, mk = [cv2.imread(f'three/prev/{i:02d}.jpg') for i in range(3)]
yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32); cx, cy = 960, 560; r = np.hypot((xx - cx) * .8, yy - cy); an = np.arctan2(yy - cy, xx - cx)
ray = cv2.GaussianBlur((np.sin(an * 16) > 0).astype(np.float32), (0, 0), 2.5); g = np.clip(1 - r / 1000, 0, 1) * (.62 + .5 * ray) + np.clip(1 - r / 560, 0, 1) * .9; g = np.clip(g, 0, 1)[..., None]
fr = np.clip(bg * (1 - g) + np.array([120, 240, 255.]) * g, 0, 255).astype(np.uint8)
for n, h, x, y, a in (('frog', 350, 225, 640, 12), ('pig', 360, 1700, 690, -8), ('rabbit', 400, 1690, 245, -12), ('cow', 560, 1345, 420, -8), ('lion', 580, 555, 420, 14), ('monkey_call', 800, 950, 455, 0)): blend(fr, tx(n, h, a), x, y)
k = (cv2.cvtColor(mk, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255)[..., None]; sh = cv2.GaussianBlur(k[..., 0], (0, 0), 16)[..., None] * .35; fr = fr * (1 - sh * (1 - k)); fr = np.clip(fr * (1 - k) + ft * k, 0, 255).astype(np.uint8)
hs = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV).astype(np.float32); hs[..., 1] = np.clip(hs[..., 1] * 1.18, 0, 255); hs[..., 2] = np.clip(hs[..., 2] * 1.07, 0, 255); fr = cv2.cvtColor(hs.astype(np.uint8), cv2.COLOR_HSV2BGR)
o = cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA); cv2.imwrite('out/thumbnail_monkey_party_3d.jpg', o, [cv2.IMWRITE_JPEG_QUALITY, 93])
z = np.full((190, 1280, 3), 255, np.uint8); z[5:185, 5:325] = cv2.resize(o, (320, 180), interpolation=3); z[5:99, 340:508] = cv2.resize(o, (168, 94), interpolation=3); cv2.imwrite('scratch/fx/t4.jpg', np.vstack([o, z]))
