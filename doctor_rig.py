"""Doctor Lulo: 8 animals, sore and healthy pose -> puffy meshes three/tex_doc/pa_<name>_<0|1>.png, three/doctor_rig.json. Also repairs the drawings (elephant's trunk, hippo's and rabbit's extra red spots)."""
import json, shutil, base64, numpy as np, cv2
from scipy import ndimage as nd
import puff_rig as PR
from dino_rig import ss
b = PR.b
# sheet, (sad: inside point, centre x, foot y), (happy: same), sore spot, height in px
AN = dict(elephant=('d1', (460, 380, 460, 488), (1095, 350, 1103, 487), (515, 275), 480), rabbit=('d1', (470, 920, 470, 1010), (1100, 880, 1105, 1007), (275, 695), 500),
 giraffe=('d2', (465, 400, 467, 500), (1120, 400, 1130, 502), (480, 297), 498), crocodile=('d2', (430, 880, 430, 1008), (1115, 880, 1120, 1012), (430, 712), 490),
 bear=('d3', (320, 460, 322, 577), (935, 400, 935, 579), (338, 405), 570), monkey=('d3', (325, 1060, 325, 1222), (935, 1040, 940, 1225), (205, 965), 605),
 penguin=('d4', (330, 420, 320, 595), (915, 430, 920, 595), (240, 468), 585), hippo=('d4', (340, 1050, 340, 1240), (930, 1040, 930, 1247), (337, 680), 600))
def heal(im, x0, y0, x1, y1, base, q=None):
    """red glow -> skin colour, keeping light and dark"""
    r = im[y0:y1, x0:x1, :3].astype(np.float32); B, G, R_ = r[..., 0], r[..., 1], r[..., 2]; k = np.clip((R_ - np.maximum(B, G) - 12) / 45, 0, 1) if q is None else np.clip((R_ - q * B - 4) / 22, 0, 1) * np.clip((R_ - 70) / 40, 0, 1); k = cv2.GaussianBlur(k, (0, 0), 1.5)[..., None]; v = r.max(2, keepdims=True) / 255; im[y0:y1, x0:x1, :3] = np.clip(r * (1 - k) + np.array(base, np.float32) * (.35 + .65 * v) * k, 0, 255).astype(np.uint8)
S = {k: cv2.imread(f'assets/doctor_hd/{k}.png', -1) for k in ('d1', 'd2', 'd3', 'd4')}
heal(S['d4'], 150, 915, 244, 1022, (236, 158, 182), .84); heal(S['d1'], 355, 975, 440, 1010, (240, 232, 236))
# the healthy elephant gets his trunk back: cut from the sore pose, painted blue, turned up a little
e = S['d1']; poly = np.array([(412, 180), (430, 168), (455, 170), (480, 180), (498, 205), (520, 235), (540, 257), (541, 281), (529, 298), (511, 302), (495, 295), (466, 272), (436, 243), (417, 217), (409, 195)]); m = np.zeros(e.shape[:2], np.uint8); cv2.fillPoly(m, [poly], 255); t = e.copy(); heal(t, 470, 225, 548, 308, (246, 172, 104), .52); m = cv2.GaussianBlur(m, (0, 0), 1.2).astype(np.float32) / 255
feather = np.zeros_like(m); yy, xx = np.mgrid[0:e.shape[0], 0:e.shape[1]]; feather = ss(0, 34, (xx - 418) * .7 + (yy - 176) * .7); m = m * feather; A = cv2.getRotationMatrix2D((430, 190), 34, 1.0); A[:, 2] += (1070 - 430, 186 - 190); tt = cv2.warpAffine(t[..., :3], A, (e.shape[1], e.shape[0]), flags=cv2.INTER_CUBIC).astype(np.float32); mm = cv2.warpAffine(m, A, (e.shape[1], e.shape[0]))[..., None]; e[..., :3] = np.clip(e[..., :3] * (1 - mm) + tt * mm, 0, 255).astype(np.uint8)
for k, v in S.items(): cv2.imwrite(f'assets/fruit_hd/_{k}.png', v)
J = {}
for n, (s, a, c, so, hh) in AN.items():
    r = dict(sore=[round((so[0] - a[2]) / hh, 4), round((a[3] - so[1]) / hh, 4)], p=[])
    for i, (px, py, cx, fy) in enumerate((a, c)):
        rgb, al, x0, y0 = PR.cut('_' + s, px, py); K = 2; big = cv2.resize(rgb, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC); A_ = cv2.GaussianBlur(cv2.resize(al, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC), (0, 0), 1.1); A_ = np.clip((A_ - .5) * 1.9 + .5, 0, 1); cv2.imwrite(f'three/tex_doc/pa_{n}_{i}.png', np.dstack([np.clip(big, 0, 255), A_ * 255]).astype(np.uint8)); Z, X, Y, ny = PR.depth(rgb, al, 120); h, w = al.shape
        r['p'].append(dict(nx=120, ny=ny, w=round(w / hh, 4), h=round(h / hh, 4), x=round((x0 + w / 2 - cx) / hh, 4), y=round((fy - y0 - h / 2) / hh, 4), z=b(Z)))
    J[n] = r; print(n, r['sore'], r['p'][0]['w'], r['p'][1]['w'])
json.dump(J, open('three/doctor_rig.json', 'w')); shutil.copy('three/tex_dino/dim.json', 'three/tex_doc/dim.json')
