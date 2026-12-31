"""Peekaboo Animals! (Monkey's Party compilation) thumbnail: friends peek out of 3D jungle bushes"""
import subprocess, sys, json, cv2, numpy as np
E = dict(t='PEEKABOO!', w=8.6, ty=1.33, tc=0xffe03a, oc=0x4a1470, gx=0, lulo=[0, 4.25, 1.0, .86], pose=dict(wingL=-.95, wingR=-.95, talk=1, nod=-.05, face=dict(blush=.8)),
  bush=[[-5.6, 1.52, 2.0, 1.35, 1], [-3.0, 1.32, 2.6, 1.15, 0], [-.9, 1.17, 2.9, 1.1, 1], [1.2, 1.17, 2.9, 1.1, 0], [3.2, 1.32, 2.6, 1.15, 1], [5.7, 1.52, 2.0, 1.35, 0]], fl=[[-4.6, 2.6, 4, .9, 0xff6fa8], [4.9, 2.5, 4, .9, 0xffffff], [-2.0, 2.45, 4.3, .7, 0xffffff], [2.2, 2.45, 4.3, .7, 0xff6fa8]])
if 'keep' not in sys.argv:
    json.dump(dict(tex='tex_lulo', w=1920, h=1080, jobs=[dict(kind='peek3', args=[dict(E, layer=i)], prev=[0]) for i in range(3)]), open('three/tp.json', 'w'))
    subprocess.run('rm -f prev/*; node cap3d.mjs tp.json', shell=True, cwd='three')
from animal_party import *
from thumb_party_burst_tx import tx
bg, ft, mk = [cv2.imread(f'three/prev/{i:02d}.jpg') for i in range(3)]
yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32); r = np.hypot((xx - 960) * .75, yy - 430); g = np.clip(1 - r / 760, 0, 1)[..., None] ** 1.2 * .75; bg = bg * np.array([.92, .82, .72]); fr = np.clip(bg * (1 - g) + np.array([120, 245, 255.]) * g, 0, 255).astype(np.uint8)
for n, h, x, y, a in (('giraffe', 600, 1430, 250, 6), ('lion', 720, 395, 455, 8), ('cow', 640, 1555, 520, -4)): blend(fr, tx(n, h, a), x, y)
k = cv2.morphologyEx(cv2.cvtColor(mk, cv2.COLOR_BGR2GRAY), cv2.MORPH_CLOSE, np.ones((5, 5))).astype(np.float32)[..., None] / 255; sh = cv2.GaussianBlur(k[..., 0], (0, 0), 16)[..., None] * .35; fr = fr * (1 - sh * (1 - k)); fr = np.clip(fr * (1 - k) + ft * k, 0, 255).astype(np.uint8)
hs = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV).astype(np.float32); hs[..., 1] = np.clip(hs[..., 1] * 1.12, 0, 255); hs[..., 2] = np.clip(hs[..., 2] * 1.06, 0, 255); fr = cv2.cvtColor(hs.astype(np.uint8), cv2.COLOR_HSV2BGR)
cv2.imwrite('out/thumbnail_peekaboo_lulo.jpg', cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
