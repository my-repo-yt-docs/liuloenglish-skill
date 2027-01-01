"""Peekaboo with Lulo, new thumbnails: A = mystery silhouette with "?", B = one huge elephant. Lulo small at the left."""
import subprocess, sys, json, cv2, numpy as np
GX = -1.9
E = dict(t='PEEKABOO!', w=9.2, ty=1.28, tc=0xffffff, oc=0xd81b60, theme='jungle2', gx=GX, lulo=[-3.75, 3.55, 1.0, .62], pose=dict(wingL=-.95, wingR=-.95, talk=1, nod=-.05, face=dict(blush=.8, feel='surprised')),
  bush=[[-5.9, 1.4, 2.0, 1.2, 1], [-3.2, 1.2, 2.6, 1.0, 0], [-.9, 1.15, 2.9, 1.05, 1], [1.2, 1.2, 2.9, 1.1, 0], [3.3, 1.3, 2.6, 1.15, 1], [5.8, 1.45, 2.0, 1.3, 0]], fl=[[-5.0, 2.35, 4, .8, 0xffffff], [5.3, 2.5, 4, .9, 0xffffff]])
if 'keep' not in sys.argv:
    json.dump(dict(tex='tex_lulo', w=1920, h=1080, jobs=[dict(kind='peek3', args=[dict(E, layer=i)], prev=[0]) for i in range(3)]), open('three/tp.json', 'w'))
    subprocess.run('mkdir -p prev; rm -f prev/*; node cap3d.mjs tp.json', shell=True, cwd='three')
from animal_party import *
from thumb_moon_full import outl
bg, ft, mk = [cv2.imread(f'three/prev/{i:02d}.jpg') for i in range(3)]
yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32); CX_, CY_ = 1290, 400; r = np.hypot(xx - CX_, yy - CY_)
# natural 3D scenery: light depth blur, air haze towards the horizon, soft sunlight behind the animal (no rays)
def scene(img, haze, glow):
    f = cv2.GaussianBlur(img, (0, 0), 3.2).astype(np.float32); z = np.clip(1 - np.abs(yy - 480) / 520, 0, 1)[..., None] * haze; f = f * (1 - z) + np.array([245, 240, 215.]) * z
    g = (np.clip(1 - r / 820, 0, 1)[..., None] ** 1.3) * glow; return np.clip(f * (1 - g) + np.array([205, 250, 255.]) * g, 0, 255).astype(np.uint8).copy()
k = cv2.morphologyEx(cv2.cvtColor(mk, cv2.COLOR_BGR2GRAY), cv2.MORPH_CLOSE, np.ones((5, 5))).astype(np.float32)[..., None] / 255
def tex(n, h): s = cv2.imread(f'three/tex_party/{n}.png', -1); return cv2.resize(s, None, fx=h / s.shape[0], fy=h / s.shape[0], interpolation=cv2.INTER_CUBIC)
def finish(fr, out):
    sh = cv2.GaussianBlur(k[..., 0], (0, 0), 16)[..., None] * .35; f = fr * (1 - sh * (1 - k)); f = np.clip(f * (1 - k) + ft * k, 0, 255).astype(np.uint8)
    hs = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(np.float32); hs[..., 1] = np.clip(hs[..., 1] * 1.1, 0, 255); f = cv2.cvtColor(hs.astype(np.uint8), cv2.COLOR_HSV2BGR); cv2.imwrite(out, cv2.resize(f, (1280, 720), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 94])
# A: clean dark shape with one big "?"
a = scene(bg, .22, .55); s = tex('elephant', 930); h_ = np.linspace(0, 1, s.shape[0])[:, None, None]; s[..., :3] = (np.array([125, 40, 80.]) * (1 - h_) + np.array([66, 14, 40.]) * h_).astype(np.uint8)
n_, lb, st, _ = cv2.connectedComponentsWithStats((s[..., 3] < 128).astype(np.uint8))
for z in range(1, n_):
    x, y, w, h, ar = st[z]
    if x > 0 and y > 0 and x + w < s.shape[1] and y + h < s.shape[0] and ar < 60000: s[cv2.dilate((lb == z).astype(np.uint8), np.ones((9, 9))) > 0, 3] = 255
blend(a, outl(s, 15), 1300, 505); q = fword_spr('?', 620, 1).copy(); f = (q[..., 1] > 110) & (q[..., 3] > 0); q[f, :3] = (40, 230, 255); blend(a, rot(q, -6, pivot_top=False), 1300, 385); finish(a, 'out/thumbnail_peekaboo_A.jpg')
# B
b = scene(bg, .15, .35); blend(b, outl(tex('elephant', 930), 15), 1300, 505); finish(b, 'out/thumbnail_peekaboo_B.jpg')
