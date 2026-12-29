"""Textures for the moon video: every vehicle clean (key) and with Monkey driving (key_m). dim.json: aspect; hk.json: height factor of key_m when the canvas grew upward."""
import cv2, json, os, numpy as np
from lulo_smooth import bleed, smooth
O = 'three/tex_moon'; os.makedirs(O, exist_ok=True); D = {}; HK = {}
mk = cv2.imread('assets/wild_hd/monkey_call.png', -1); H, W = mk.shape[:2]
head = mk[0:int(H * .60), int(W * .10):int(W * .84)].copy(); e = np.zeros(head.shape[:2], np.uint8); hh, hw = e.shape; cv2.ellipse(e, (hw // 2, int(hh * .52)), (int(hw * .47), int(hh * .55)), 0, 0, 360, 255, -1, cv2.LINE_AA); head[..., 3] = np.minimum(head[..., 3], e)
def save(n, i, m=1100, hk=1.):
    i = cv2.copyMakeBorder(i, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); k = min(1, m / max(i.shape[:2])); i = cv2.resize(i, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); i[..., :3] = bleed(i[..., :3], (i[..., 3] > 200).astype(np.uint8)); cv2.imwrite(f'{O}/{n}.png', i); D[n] = i.shape[1] / i.shape[0]; HK[n] = hk
def over(dst, s, x, y):
    y0, x0 = max(0, y), max(0, x); y1, x1 = min(dst.shape[0], y + s.shape[0]), min(dst.shape[1], x + s.shape[1]); q = s[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32); d = dst[y0:y1, x0:x1].astype(np.float32); a = q[..., 3:] / 255; b = d[..., 3:] / 255; oa = a + b * (1 - a); rgb = (q[..., :3] * a + d[..., :3] * b * (1 - a)) / np.maximum(oa, 1e-6); dst[y0:y1, x0:x1] = np.dstack([rgb, oa * 255]).astype(np.uint8)
def inside(img, cx, cy, h, poly=None, ell=None):
    lay = np.zeros_like(img); k = h / hh; s = cv2.resize(head, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); over(lay, s, int(cx - s.shape[1] / 2), int(cy - s.shape[0] / 2)); m = np.zeros(img.shape[:2], np.uint8)
    if poly: cv2.fillPoly(m, [np.array(poly, np.int32)], 255, cv2.LINE_AA)
    else: cv2.ellipse(m, (ell[0], ell[1]), (ell[2], ell[3]), 0, 0, 360, 255, -1, cv2.LINE_AA)
    g = img[..., :3].astype(np.float32); wh = np.clip((g.min(2) - 170) / 70, 0, 1)[..., None] * .6; a = lay[..., 3:] / 255. * (m[..., None] / 255.); c = lay[..., :3] * (1 - wh) + g * wh; o = img.copy(); o[..., :3] = np.clip(g * (1 - a) + c * a, 0, 255); return o
def seat(img, cx, by, h, up, under=False):
    big = cv2.copyMakeBorder(img, up, 0, 0, 0, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); s = cv2.resize(mk, None, fx=h / H, fy=h / H, interpolation=cv2.INTER_AREA); x, y = int(cx - s.shape[1] / 2), by + up - h
    if under: b = np.zeros_like(big); over(b, s, x, y); over(b, big, 0, 0); return b
    over(big, s, x, y); return big
# coordinates are those of the user's 1536x1024 pictures (assets/vehicle_hd is cropped: shift by OFF)
RAW = dict(car='aa81ab02', bus='45d2f42a', fire_truck='7afe8e85', police_car='52c97efe', ambulance='cad12a80', train='e61f69d6', helicopter='2ddaa6a2', airplane='230aba1c', boat='37e3e041', motorcycle='0e149889', submarine='93cca16a', ice_cream_truck='8738fd18', rocket='76553c18', tractor='c11690ff', bicycle='1c2f342d')
P = dict(car=('in', 640, 262, 250, [(362, 385), (505, 125), (600, 90), (900, 108), (948, 180), (892, 408), (560, 402)]), bus=('in', 430, 365, 230, [(236, 468), (252, 250), (290, 218), (765, 232), (797, 290), (778, 492)]),
 police_car=('in', 610, 330, 220, [(374, 418), (540, 215), (640, 195), (962, 200), (992, 250), (945, 442)]), ambulance=('in', 470, 325, 230, [(222, 432), (330, 222), (400, 190), (800, 190), (848, 230), (795, 442)]),
 fire_truck=('in', 320, 390, 225, [(125, 502), (150, 290), (190, 262), (545, 252), (566, 290), (554, 508)]), tractor=('in', 765, 240, 190, [(608, 326), (655, 150), (905, 128), (922, 160), (900, 362), (800, 340)]),
 helicopter=('in', 420, 510, 250, [(175, 602), (232, 480), (335, 385), (430, 358), (640, 382), (668, 432), (612, 658), (420, 642)]), airplane=('in', 408, 428, 130, [(286, 428), (342, 362), (505, 382), (520, 420), (485, 494), (420, 492)]),
 boat=('in', 730, 352, 150, [(436, 420), (585, 288), (1012, 308), (945, 444)]), submarine=('ell', 365, 592, 330, (365, 585, 152, 172)), rocket=('ell', 1042, 312, 226, (1042, 303, 114, 114)), ice_cream_truck=('in', 500, 470, 185, [(272, 568), (330, 400), (372, 378), (700, 368), (712, 410), (680, 572)]),
 train=('under', 1085, 345, 300, 40), bicycle=('seat', 1030, 330, 470, 170), motorcycle=('seat', 1120, 345, 430, 120))
if __name__ == '__main__':
    pv = []
    for k, f in RAW.items():
        im = cv2.imread(f'/mnt/user-data/uploads/{f}-image.png', -1); a = im[..., 3]; ys, xs = np.where(a > 8); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; p = P[k]; save(k, im[y0:y1, x0:x1]); h0 = y1 - y0
        if p[0] == 'in': m = inside(im, p[1], p[2], p[3], poly=p[4])[y0:y1, x0:x1]
        elif p[0] == 'ell': m = inside(im, p[1], p[2], p[3], ell=p[4])[y0:y1, x0:x1]
        else: m = seat(im, p[1], p[2], p[3], p[4], p[0] == 'under'); ys2 = np.where(m[..., 3].max(1) > 8)[0]; m = m[ys2.min():ys2.max() + 1, x0:x1]
        save(k + '_m', m, hk=m.shape[0] / h0); pv.append((k, cv2.imread(f'{O}/{k}_m.png', -1)))
    i = cv2.imread('/mnt/user-data/uploads/76553c18-image.png', -1); a = i[..., 3]; ys, xs = np.where(a > 8); i = i[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; m = np.full(i.shape[:2], 255, np.uint8); cv2.fillPoly(m, [np.array([(0, 455), (400, 455), (470, 470), (488, 515), (520, 560), (560, 630), (590, 715), (612, 742), (622, 770), (618, 1000), (0, 1000)], np.int32)], 0, cv2.LINE_AA); i[..., 3] = np.minimum(i[..., 3], m); save('rocket_off', i); D['rocket_off'] = D['rocket']
    save('monkey_call', mk, 1000)
    for n in ('hi', 'cheer', 'excited', 'party', 'laugh', 'wow', 'think', 'shock2'):
        i = smooth([q for q in (f'assets/lulo2/{n}.png', f'assets/lulo/{n}.png') if os.path.exists(q)][0], 900); cv2.imwrite(f'{O}/L_{n}.png', i); D['L_' + n] = i.shape[1] / i.shape[0]
    json.dump(D, open(O + '/dim.json', 'w')); json.dump(HK, open('three/hk.json', 'w')); T = []
    for k, i in pv: c = np.full((300, 440, 3), 170, np.uint8); z = min(430 / i.shape[1], 290 / i.shape[0]); i = cv2.resize(i, None, fx=z, fy=z, interpolation=3); a = i[..., 3:] / 255.; h, w = i.shape[:2]; c[:h, :w] = c[:h, :w] * (1 - a) + i[..., :3] * a; T.append(c)
    cv2.imwrite('scratch/fix/vt.jpg', np.vstack([np.hstack(T[q:q + 5]) for q in (0, 5, 10)]))
