"""Fruit pictures and the white monster (4 poses) -> puffy 3D meshes: three/tex_fr/pf_*.png (colour), pm_*.png (fur mask), three/puff_rig.json"""
import json, base64, os, shutil, numpy as np, cv2
from scipy import ndimage as nd
from dino_rig import puff, ss
b = lambda q: base64.b64encode(np.clip(np.asarray(q) * 255, 0, 255).astype(np.uint8).tobytes()).decode()
# fruit: sheet, a point inside | monster poses: sheet point, body centre x, foot y, arms [(x0, x1, y0, y1, pivot)], cheeks, eyes and mouth ellipses kept in their own colours
FR = dict(apple=('f1', 430, 350), orange=('f1', 1130, 300), banana=('f1', 480, 880), pear=('f1', 1150, 850), blueberry=('f2', 380, 350), grapes=('f2', 1150, 210), dragonfruit=('f2', 380, 800), strawberry=('f2', 1170, 800), watermelon=('f3', 420, 300), pineapple=('f3', 1140, 350), coconut=('f3', 420, 780), salad=('f3', 1150, 800), crown=('f3', 1140, 120))
MO = dict(
 m1=dict(at=(430, 350), cx=430, fy=489, arms=[(225, 322, 285, 400, 328, 290), (540, 640, 285, 400, 534, 290)], eyes=[(374, 164, 42, 42), (488, 162, 46, 44)], mouth=(430, 226, 60, 36)),
 m2=dict(at=(1100, 400), cx=1105, fy=491, arms=[(885, 1000, 232, 350, 1008, 300), (1190, 1320, 232, 350, 1182, 300)], eyes=[(1042, 132, 47, 40), (1161, 131, 47, 40)], mouth=(1100, 217, 64, 62)),
 m3=dict(at=(430, 950), cx=430, fy=1000, arms=[], eyes=[], mouth=(0, 0, 1, 1), cheeks=[(345, 706), (515, 706)]),
 m4=dict(at=(1085, 850), cx=1095, fy=1002, arms=[(870, 965, 640, 740, 965, 780), (1235, 1330, 675, 740, 1232, 770)], eyes=[(1036, 630, 45, 46), (1162, 634, 46, 45)], mouth=(1089, 692, 56, 46)))
def cut(sheet, px, py, clip=None):
    im = cv2.imread(f'assets/fruit_hd/{sheet}.png', -1); L, _ = nd.label(im[..., 3] > 60); l = L[py, px]; assert l, (sheet, px, py); m0 = L == l
    if clip: m0[clip:] = 0
    o = nd.find_objects(m0.astype(int))[0]; y0, y1, x0, x1 = max(o[0].start - 4, 0), o[0].stop + 4, max(o[1].start - 4, 0), o[1].stop + 4; c = im[y0:y1, x0:x1].astype(np.float32); m = nd.binary_dilation(m0[y0:y1, x0:x1], iterations=3 if not clip else 1)
    if sheet == 'monster' or 1: inner = nd.binary_fill_holes(m0[y0:y1, x0:x1])
    al = np.clip((c[..., 3] / 255 * m - .12) / .8, 0, 1); al[y1 - y0 - 4 - 1:] *= 1; rgb = c[..., :3]; ix = nd.distance_transform_edt(~(al > .95), return_distances=False, return_indices=True); return rgb[ix[0], ix[1]], al, x0, y0
def save(name, rgb, al, K=2):
    big = cv2.resize(rgb, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC); A = cv2.GaussianBlur(cv2.resize(al, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC), (0, 0), 1.1); A = np.clip((A - .5) * 1.9 + .5, 0, 1); cv2.imwrite(f'three/tex_fr/pf_{name}.png', np.dstack([np.clip(big, 0, 255), A * 255]).astype(np.uint8))
def depth(rgb, al, nx=120, crease=1):
    h, w = al.shape; s = 420 / max(w, h); g = cv2.resize(al, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); v = cv2.resize(rgb, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_AREA).max(2); a = g > .4; dk = (v < 70) & a; Lb, _ = nd.label(dk, np.ones((3, 3))); rim = a & ~nd.binary_erosion(a, iterations=3); a = nd.binary_erosion(a, iterations=2); keep = np.unique(Lb[rim & dk]); dk = np.isin(Lb, keep[keep > 0]) & nd.binary_erosion(a, iterations=1)
    z = puff(a, dk.astype(float) * crease); z = nd.gaussian_filter(z, 1.6) * np.clip(nd.distance_transform_edt(a) / 3, 0, 1) ** .5; z /= np.percentile(z[a], 99); ny = int(nx * h / w); X, Y = np.meshgrid(np.linspace(0, w - 1, nx + 1), np.linspace(0, h - 1, ny + 1)); return cv2.remap(z.astype(np.float32), (X * s).astype(np.float32), (Y * s).astype(np.float32), cv2.INTER_LINEAR), X, Y, ny
def main():
    J = {}
    for k, (s, px, py) in FR.items():
        rgb, al, x0, y0 = cut(s, px, py, 212 if k == 'crown' else None); save(k, rgb, al); Z, X, Y, ny = depth(rgb, al); h, w = al.shape; u = max(h, w); J[k] = dict(nx=120, ny=ny, w=round(w / u, 4), h=round(h / u, 4), x=0, y=0, z=b(Z)); print(k, w, h)
    for k, d in MO.items():
        rgb, al, x0, y0 = cut('monster', *d['at']); save(k, rgb, al); Z, X, Y, ny = depth(rgb, al, 132); h, w = al.shape; gx, gy = X + x0, Y + y0
        lab = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); Ls, a_, b_ = lab[..., 0] / 255, lab[..., 1] - 128, lab[..., 2] - 128
        m = (1 - ss(0, 4.5, b_)) * (1 - ss(9, 16, a_)) * ss(.2, .42, Ls); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); xx += x0; yy += y0
        for ex, ey, rx, ry in d['eyes'] + [d['mouth']]: m *= ss(.94, 1.06, np.hypot((xx - ex) / rx, (yy - ey) / ry))
        bx, by = dict(m1=(430, 355), m2=(1100, 375), m3=(425, 880), m4=(1085, 835))[k]; m *= ss(.8, .97, np.hypot((xx - bx) / 80, (yy - by) / 73))
        m = cv2.GaussianBlur(m, (0, 0), .8); cv2.imwrite(f'three/tex_fr/pm_{k}.png', np.clip(cv2.resize(m, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC) * 255, 0, 255).astype(np.uint8))
        win = lambda a0, a1, q0, q1: ss(a0 - 10, a0 + 6, gx) * (1 - ss(a1 - 6, a1 + 10, gx)) * ss(q0 - 10, q0 + 12, gy) * (1 - ss(q1 - 4, q1 + 10, gy)); arms = []
        for a0, a1, q0, q1, pvx, pvy in d['arms']: arms.append(dict(w=b((ss(0, 12, (gx - (530 + (gy - 300) * .55)) if pvx > d['cx'] else ((330 - (gy - 300) * .55) - gx)) if k == 'm1' else 1) * win(a0, a1, q0, q1) * ss(0, 45, np.hypot(gx - pvx, gy - pvy))), p=[round((pvx - d['cx']) / 480, 4), round((d['fy'] - pvy) / 480, 4)]))
        J[k] = dict(nx=132, ny=ny, w=round(w / 480, 4), h=round(h / 480, 4), x=round((x0 + w / 2 - d['cx']) / 480, 4), y=round((d['fy'] - y0 - h / 2) / 480, 4), z=b(Z), arms=arms, cheeks=[dict(p=[round((x - d['cx']) / 480, 4), round((d['fy'] - y) / 480, 4)]) for x, y in d.get('cheeks', [])], hue=k); print(k, w, h)
    json.dump(J, open('three/puff_rig.json', 'w')); shutil.copy('three/tex_dino/dim.json', 'three/tex_fr/dim.json')
if __name__ == '__main__': main()
