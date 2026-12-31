"""Window masks of the vehicles (where the 3D Lulo shows through) + seat position, aligned with three/tex_moon/<key>.png. Output: three/tex_lulo (textures) and three/win.json"""
import cv2, json, os, shutil, numpy as np
from vehicle_tex import RAW, P, hh
A, O = 'three/tex_moon', 'three/tex_lulo'; os.makedirs(O, exist_ok=True); D = json.load(open(f'{A}/dim.json')); WN = {}; keep = {}
for k, f in RAW.items():
    im = cv2.imread(f'/mnt/user-data/uploads/{f}-image.png', -1); a = im[..., 3]; ys, xs = np.where(a > 8); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; p = P[k]; h, w = y1 - y0 + 8, x1 - x0 + 8; fu = lambda x, y: [round((x - x0 + 4) / w - .5, 4), round(1 - (y - y0 + 4) / h, 4)]
    shutil.copy(f'{A}/{k}.png', f'{O}/{k}.png'); keep[k] = D[k]
    if p[0] in ('in', 'ell'):
        m = np.zeros(im.shape[:2], np.uint8)
        if p[0] == 'in': cv2.fillPoly(m, [np.array(p[4], np.int32)], 255, cv2.LINE_AA)
        else: cv2.ellipse(m, p[4][:2], p[4][2:], 0, 0, 360, 255, -1, cv2.LINE_AA)
        m = cv2.copyMakeBorder(m[y0:y1, x0:x1], 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=0); t = cv2.imread(f'{A}/{k}.png', -1); m = cv2.resize(m, (t.shape[1], t.shape[0]), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{O}/{k}_w.png', np.dstack([np.full((*m.shape, 3), 255, np.uint8), m])); keep[k + '_w'] = D[k]
        WN[k] = dict(m='win', c=fu(p[1], p[2]), h=round(p[3] / h, 4))
    else: WN[k] = dict(m=p[0], c=fu(p[1], p[2] - p[3] / 2), h=round(p[3] / h, 4))
shutil.copy(f'{A}/rocket_off.png', f'{O}/rocket_off.png'); keep['rocket_off'] = D['rocket_off']; json.dump(keep, open(f'{O}/dim.json', 'w')); json.dump(WN, open('three/win.json', 'w')); print(WN)
