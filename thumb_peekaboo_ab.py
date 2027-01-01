"""Peekaboo with Lulo, new thumbnails: A = mystery silhouette with "?", B = one huge elephant. Lulo small at the left."""
import subprocess, sys, json, cv2, numpy as np
E = dict(t='PEEKABOO!', w=9.2, ty=1.28, tc=0xffffff, oc=0xd81b60, gx=0, lulo=[-3.75, 3.55, 1.0, .62], pose=dict(wingL=-.95, wingR=-.95, talk=1, nod=-.05, face=dict(blush=.8, feel='surprised')),
  bush=[[-5.9, 1.4, 2.0, 1.2, 1], [-3.2, 1.2, 2.6, 1.0, 0], [-.9, 1.15, 2.9, 1.05, 1], [1.2, 1.2, 2.9, 1.1, 0], [3.3, 1.3, 2.6, 1.15, 1], [5.8, 1.45, 2.0, 1.3, 0]], fl=[[-5.0, 2.35, 4, .8, 0xffffff], [5.3, 2.5, 4, .9, 0xffffff]])
if 'keep' not in sys.argv:
    json.dump(dict(tex='tex_lulo', w=1920, h=1080, jobs=[dict(kind='peek3', args=[dict(E, layer=i)], prev=[0]) for i in range(3)]), open('three/tp.json', 'w'))
    subprocess.run('mkdir -p prev; rm -f prev/*; node cap3d.mjs tp.json', shell=True, cwd='three')
from animal_party import *
from thumb_moon_full import outl
bg, ft, mk = [cv2.imread(f'three/prev/{i:02d}.jpg') for i in range(3)]
yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32); CX_, CY_ = 1250, 430
ang = np.arctan2(yy - CY_, xx - CX_); ray = (np.sin(ang * 14) > 0).astype(np.float32); ray = cv2.GaussianBlur(ray, (0, 0), 1.5)[..., None]; r = np.hypot(xx - CX_, yy - CY_)
sun = np.array([40, 205, 255.]) * ray + np.array([10, 170, 255.]) * (1 - ray); g = np.clip(1 - r / 900, 0, 1)[..., None]; sun = sun * (1 - g * .6) + np.array([190, 250, 255.]) * g * .6
k = cv2.morphologyEx(cv2.cvtColor(mk, cv2.COLOR_BGR2GRAY), cv2.MORPH_CLOSE, np.ones((5, 5))).astype(np.float32)[..., None] / 255
def tex(n, h): s = cv2.imread(f'three/tex_party/{n}.png', -1); return cv2.resize(s, None, fx=h / s.shape[0], fy=h / s.shape[0], interpolation=cv2.INTER_CUBIC)
def finish(fr, out):
    sh = cv2.GaussianBlur(k[..., 0], (0, 0), 16)[..., None] * .35; f = fr * (1 - sh * (1 - k)); f = np.clip(f * (1 - k) + ft * k, 0, 255).astype(np.uint8)
    hs = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(np.float32); hs[..., 1] = np.clip(hs[..., 1] * 1.1, 0, 255); f = cv2.cvtColor(hs.astype(np.uint8), cv2.COLOR_HSV2BGR); cv2.imwrite(out, cv2.resize(f, (1280, 720), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 94])
# A: clean dark shape with one big "?"
a = sun.astype(np.uint8).copy(); s = tex('elephant', 930); h_ = np.linspace(0, 1, s.shape[0])[:, None, None]; s[..., :3] = (np.array([125, 40, 80.]) * (1 - h_) + np.array([66, 14, 40.]) * h_).astype(np.uint8)
n_, lb, st, _ = cv2.connectedComponentsWithStats((s[..., 3] < 128).astype(np.uint8))
for z in range(1, n_):
    x, y, w, h, ar = st[z]
    if x > 0 and y > 0 and x + w < s.shape[1] and y + h < s.shape[0] and ar < 60000: s[cv2.dilate((lb == z).astype(np.uint8), np.ones((9, 9))) > 0, 3] = 255
blend(a, outl(s, 15), 1300, 505); q = fword_spr('?', 620, 1).copy(); f = (q[..., 1] > 110) & (q[..., 3] > 0); q[f, :3] = (40, 230, 255); blend(a, rot(q, -6, pivot_top=False), 1300, 385); finish(a, 'out/thumbnail_peekaboo_A.jpg')
# B
b = sun.copy(); b[...] = np.array([235, 170, 30.]) * ray + np.array([215, 140, 10.]) * (1 - ray); b = b * (1 - g * .6) + np.array([255, 240, 190.]) * g * .6; b = b.astype(np.uint8).copy(); blend(b, outl(tex('elephant', 930), 15), 1300, 505); finish(b, 'out/thumbnail_peekaboo_B.jpg')
