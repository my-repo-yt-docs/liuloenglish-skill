"""Vehicles for Kids / Surprise Eggs thumbnail: the 3D Lulo bursts out of a giant egg, vehicles fly out around him"""
import subprocess, sys, json, cv2, numpy as np
E=dict(sky=['#2f7bff','#8fe3ff'],floor=0x7ddc6a,cols=['#ff4d6d','#ffd93d','#7a3cff'],K=2.85,ey=2.3,lk=.84,ly=4.32,pose=dict(wingL=-.85,wingR=-.85,talk=1,tilt=.04,nod=-.06),tk=1.25,tp=[2.9,7.0,-3],tr=-.6,t1='SURPRISE',t2='EGGS!',w1=5.5,w2=3.6,y1=1.42,y2=.56,oc=0x3b1060)
if 'keep' not in sys.argv:
    json.dump(dict(tex='tex_lulo',w=1920,h=1080,jobs=[dict(kind='eggBurst',args=[dict(E,layer=i)],prev=[0]) for i in range(3)]),open('three/th.json','w'))
    subprocess.run('rm -f prev/*; node cap3d.mjs th.json', shell=True, cwd='three')
from animal_party import *
from thumb_moon_full import outl
def tx(n, h, a=0, f=0):
    s = cv2.imread(f'three/tex_lulo/{n}.png', -1); s = s[:, ::-1].copy() if f else s; q = h / s.shape[0]; s = cv2.resize(s, None, fx=q, fy=q, interpolation=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC)
    H_, W_ = s.shape[:2]; d = int(np.hypot(H_, W_)) + 4; c = np.zeros((d, d, 4), np.uint8); y, x = (d - H_) // 2, (d - W_) // 2; c[y:y + H_, x:x + W_] = s
    return outl(cv2.warpAffine(c, cv2.getRotationMatrix2D((d / 2, d / 2), a, 1), (d, d), flags=cv2.INTER_CUBIC), 11)
bg, ft, mk = [cv2.imread(f'three/prev/{i:02d}.jpg') for i in range(3)]
yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32); cx, cy = 960, 520; r = np.hypot((xx - cx) * .8, yy - cy); an = np.arctan2(yy - cy, xx - cx)
ray = cv2.GaussianBlur((np.sin(an * 16) > 0).astype(np.float32), (0, 0), 2.5); g = np.clip(1 - r / 1050, 0, 1) * (.35 + .6 * ray) + np.clip(1 - r / 620, 0, 1) * .8; g = np.clip(g, 0, 1)[..., None]
fr = np.clip(bg * (1 - g) + np.array([110, 235, 255.]) * g, 0, 255).astype(np.uint8)
for n, h, x, y, a, f in (('rocket', 470, 1600, 330, -8, 0), ('police_car', 330, 330, 260, 8, 0), ('bus', 480, 1610, 770, 6, 0), ('fire_truck', 500, 320, 730, 8, 0)): blend(fr, tx(n, h, a, f), x, y)
k = cv2.morphologyEx(cv2.cvtColor(mk, cv2.COLOR_BGR2GRAY), cv2.MORPH_CLOSE, np.ones((9, 9))).astype(np.float32)[..., None] / 255; sh = cv2.GaussianBlur(k[..., 0], (0, 0), 16)[..., None] * .35; fr = fr * (1 - sh * (1 - k)); fr = np.clip(fr * (1 - k) + ft * k, 0, 255).astype(np.uint8)
hs = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV).astype(np.float32); hs[..., 1] = np.clip(hs[..., 1] * 1.15, 0, 255); hs[..., 2] = np.clip(hs[..., 2] * 1.05, 0, 255); fr = cv2.cvtColor(hs.astype(np.uint8), cv2.COLOR_HSV2BGR)
cv2.imwrite('out/thumbnail_lulo_vehicles.jpg', cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
