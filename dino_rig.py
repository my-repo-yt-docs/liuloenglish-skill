"""Picture -> puffy 3D puppet. Cuts each animal from the sheet, builds a smooth depth (parts separated by the drawn black lines),
and movement weights (head, jaw, tail, legs). Writes three/dino/<name>.png and three/dino_rig.json.   python3 dino_rig.py [names]"""
import sys, json, base64, os, numpy as np, cv2
from scipy import ndimage as nd, sparse as sp
from scipy.sparse.linalg import spsolve
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
# all points are sheet pixels. head: pivot, direction, from, to (px along the direction) | jaw: hinge, lip point, depth | tail: start, direction, length | legs: x0, x1, hip y, foot y, phase, near
D = dict(
 trex=dict(f='sheet1', at=(200, 200), head=[(345, 215), (-.85, -.53), 20, 120], jaw=[(262, 165), (60, 178), 40, 300], tail=[(545, 265), (1, -.25), 190], legs=[(195, 365, 340, 470, 0, 0), (440, 590, 330, 470, 1, 1)], arms=[(183, 262, 262, 350), (292, 384, 235, 335)]),
 triceratops=dict(f='sheet1', at=(1000, 200), head=[(1120, 260), (-1, -.1), -20, 110], jaw=[(945, 290), (850, 318), 26, 375], tail=[(1350, 330), (1, -.1), 160], legs=[(915, 1045, 385, 475, 0, 0), (1060, 1192, 360, 475, 1, 1), (1192, 1250, 425, 472, 0, 0), (1268, 1400, 360, 475, 0, 1)]),
 stegosaurus=dict(f='sheet1', at=(300, 750), head=[(255, 760), (-1, 0), 0, 90], jaw=[(182, 768), (80, 800), 30, 860], tail=[(560, 790), (1, -.25), 230], legs=[(145, 285, 860, 950, 0, 0), (278, 402, 850, 970, 1, 1), (402, 462, 905, 962, 0, 0), (470, 610, 840, 965, 0, 1)]),
 brachiosaurus=dict(f='sheet1', at=(1150, 800), head=[(1060, 740), (-.35, -.94), 0, 260], jaw=[(942, 592), (875, 606), 22, 657], tail=[(1320, 850), (1, .1), 190], legs=[(955, 1075, 900, 975, 0, 0), (1075, 1172, 870, 990, 1, 1), (1172, 1255, 930, 975, 0, 0), (1240, 1365, 870, 990, 0, 1)]))
D.update(
 velociraptor=dict(f='sheet2', at=(400, 220), head=[(310, 190), (-.85, -.4), 10, 110], jaw=[(195, 160), (70, 180), 40, 262], tail=[(500, 210), (1, -.35), 280], legs=[(215, 395, 385, 470, 0, 0), (432, 590, 330, 480, 1, 1)], arms=[(140, 258, 285, 385), (255, 432, 255, 390)]),
 ankylosaurus=dict(f='sheet2', at=(1100, 250), head=[(1000, 260), (-1, 0), 0, 90], jaw=[(905, 318), (835, 330), 25, 380], tail=[(1290, 280), (1, -.5), 230], legs=[(845, 980, 375, 455, 0, 0), (1005, 1143, 340, 470, 1, 1), (1143, 1187, 405, 445, 0, 0), (1195, 1340, 330, 465, 0, 1)]),
 parasaurolophus=dict(f='sheet2', at=(420, 720), head=[(270, 730), (-.5, -.87), 10, 70], jaw=[(160, 672), (90, 690), 28, 752], tail=[(560, 750), (1, -.1), 200], legs=[(160, 255, 835, 930, 0, 0), (245, 362, 800, 985, 1, 1), (350, 440, 895, 960, 0, 0), (440, 592, 850, 985, 0, 1)]),
 spinosaurus=dict(f='sheet2', at=(1100, 780), head=[(1010, 690), (-.9, -.45), 10, 110], jaw=[(920, 658), (780, 668), 45, 770], tail=[(1320, 760), (1, -.15), 200], legs=[(1015, 1180, 925, 985, 0, 0), (1190, 1350, 850, 990, 1, 1)], arms=[(875, 1000, 810, 890), (975, 1120, 830, 940)]),
 pteranodon=dict(f='sheet3', at=(360, 310), head=[(320, 250), (-.7, -.7), 0, 60], poly=[(100, 262), (170, 195), (180, 120), (410, 8), (424, 24), (350, 190), (325, 240), (275, 272), (190, 314), (168, 300), (172, 240)], jaw=[(245, 212), (150, 250), 26, 314], wings=[(190, 200, 10, 200, 340), (370, 260, 780, 60, 305)], legs=[(395, 485, 400, 470, 0, 0), (490, 580, 345, 430, 1, 1)]),
 plesiosaurus=dict(f='sheet3', at=(1200, 260), head=[(1040, 230), (-.7, -.7), 0, 110], jaw=[(900, 118), (835, 140), 28, 205], tail=[(1370, 280), (1, -.3), 150], legs=[(895, 1070, 330, 420, 0, 0), (1095, 1180, 370, 445, 1, 0), (1110, 1330, 320, 455, 0, 1), (1300, 1520, 330, 420, 1, 1)]),
 pachycephalosaurus=dict(f='sheet3', at=(350, 760), head=[(235, 680), (-.75, -.66), 0, 45], jaw=[(145, 662), (85, 690), 25, 738], tail=[(520, 780), (1, -.2), 270], legs=[(225, 385, 880, 975, 0, 0), (420, 560, 850, 990, 1, 1)], arms=[(140, 225, 800, 880), (220, 310, 800, 885)]),
 diplodocus=dict(f='sheet3', at=(1150, 780), head=[(1010, 730), (-.45, -.89), 0, 250], jaw=[(835, 553), (770, 568), 22, 608], tail=[(1250, 820), (1, .05), 280], legs=[(880, 1005, 890, 975, 0, 0), (995, 1095, 880, 995, 1, 1), (1098, 1182, 920, 970, 0, 0), (1180, 1300, 870, 990, 0, 1)]))
def puff(a, dark, c=1.0, lam=.02):
    h, w = a.shape; id_ = -np.ones((h, w), int); m = a; id_[m] = np.arange(m.sum()); y, x = np.where(m); n = len(y); k = id_[y, x]; R = [k]; Cc = [k]; V = [4 + lam * dark[y, x]]
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        q = id_[np.clip(y + dy, 0, h - 1), np.clip(x + dx, 0, w - 1)]; g = q >= 0; R.append(k[g]); Cc.append(q[g]); V.append(-np.ones(g.sum()))
    u = spsolve(sp.csc_matrix((np.concatenate(V), (np.concatenate(R), np.concatenate(Cc))), (n, n)), np.ones(n)); z = np.zeros((h, w)); z[y, x] = np.sqrt(np.maximum(u, 0)); return z
def build(k, d):
    im = cv2.imread(f"assets/dino_hd/{d['f']}.png", -1); L, _ = nd.label(im[..., 3] > 60); cx, cy = d['at']; l = L[cy, cx]; x0, y0, x1, y1 = (lambda o: (o[1].start - 4, o[0].start - 4, o[1].stop + 4, o[0].stop + 4))(nd.find_objects(L)[l - 1]); x0, y0 = max(x0, 0), max(y0, 0)
    c = im[y0:y1, x0:x1].astype(np.float32); m = nd.binary_dilation(L[y0:y1, x0:x1] == l, iterations=3); al = c[..., 3] / 255 * m; al = np.clip((al - .12) / .8, 0, 1)
    hsv = cv2.cvtColor(np.clip(c[..., :3], 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.08, 0, 255); rgb = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32); good = (al > .95); ix = nd.distance_transform_edt(~good, return_distances=False, return_indices=True); rgb = rgb[ix[0], ix[1]]                   # colour bleeds outwards: no light fringe
    K = 2; big = cv2.resize(rgb, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC); A = cv2.GaussianBlur(cv2.resize(al, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC), (0, 0), 1.1); A = np.clip((A - .5) * 1.9 + .5, 0, 1); cv2.imwrite(f'three/dino/{k}.png', np.dstack([np.clip(big, 0, 255), A * 255]).astype(np.uint8))
    h, w = al.shape; s = 420 / max(w, h); g = cv2.resize(al, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); v = cv2.resize(rgb, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_AREA).max(2); a = g > .4; dk = (v < 70) & a; Lb, _ = nd.label(dk, np.ones((3, 3))); rim = a & ~nd.binary_erosion(a, iterations=3); a0 = a; a = nd.binary_erosion(a, iterations=2); keep = np.unique(Lb[rim & dk]); dk = np.isin(Lb, keep[keep > 0]) & nd.binary_erosion(a, iterations=1)
    z = puff(a, dk.astype(float)); z = nd.gaussian_filter(z, 1.6) * np.clip(nd.distance_transform_edt(a) / 3, 0, 1) ** .5; z /= np.percentile(z[a], 99)
    nx = 190; ny = int(nx * h / w); X, Y = np.meshgrid(np.linspace(0, w - 1, nx + 1), np.linspace(0, h - 1, ny + 1)); Z = cv2.remap(z.astype(np.float32), (X * s).astype(np.float32), (Y * s).astype(np.float32), cv2.INTER_LINEAR); gx, gy = X + x0, Y + y0; W = []
    (px, py), (ux, uy), f0, f1 = d['head']; n = np.hypot(ux, uy); hd = ss(f0, f1, ((gx - px) * ux + (gy - py) * uy) / n); legs = [ss(hy, fy, gy) * ss(a0 - 6, a0 + 6, gx) * (1 - ss(a1 - 6, a1 + 6, gx)) for a0, a1, hy, fy, *_ in d['legs']]; hd = hd * (1 - np.clip(sum(legs), 0, 1))
    if 'poly' in d: pm = np.zeros(im.shape[:2], np.float32); cv2.fillPoly(pm, [np.array(d['poly'])], 1); pm = cv2.GaussianBlur(pm, (0, 0), 5); hd = cv2.remap(pm, gx.astype(np.float32), gy.astype(np.float32), cv2.INTER_LINEAR) * ss(-20, 50, 320 - gx + (250 - gy) * .8)
    wg = [np.clip(((gx - a) * (c - a) + (gy - b_) * (e - b_)) / ((c - a) ** 2 + (e - b_) ** 2), 0, 1) ** 1.3 * (1 - ss(ym, ym + 40, gy)) * (1 - np.clip(hd * 1.3, 0, 1)) for a, b_, c, e, ym in d.get('wings', [])]
    for a0, a1, q0, q1 in d.get('arms', []): hd = hd * (1 - .8 * ss(q0, q0 + 40, gy) * ss(a0 - 10, a0 + 10, gx) * (1 - ss(a1 - 10, a1 + 10, gx)))
    (hx, hy), (lx, ly), dp, yb = d['jaw']; t = (gx - hx) / (lx - hx); line = hy + (ly - hy) * t; jw = ss(0, dp, gy - line) * ss(-.25, .25, t) * (1 - ss(yb - 4, yb + 14, gy))
    (tx, ty), (ux, uy), tl = d.get('tail', [(5000, 0), (1, 0), 10]); n = np.hypot(ux, uy); tw = np.clip(((gx - tx) * ux + (gy - ty) * uy) / n / tl, 0, 1) * ss(-10, 40, gx - tx); tw *= 1 - ss(0, 1, sum(legs))
    arms = [ss(q0, q1, gy) * ss(a0 - 8, a0 + 8, gx) * (1 - ss(a1 - 8, a1 + 8, gx)) for a0, a1, q0, q1 in d.get('arms', [])]
    b = lambda q: base64.b64encode(np.clip(np.asarray(q) * 255, 0, 255).astype(np.uint8).tobytes()).decode(); q = lambda x, y: [round((x - x0 - w / 2) / h, 4), round((y1 - 4 - y) / h, 4)]
    return dict(wings=[b(x) for x in wg], nx=nx, ny=ny, w=round(w / h, 4), z=b(Z), head=b(hd), jaw=b(jw), tail=b(tw), hp=q(*d['head'][0]), jp=q(hx, hy), tp=q(tx, ty), tl=round(tl / h, 3), legs=[dict(w=b(l), p=q((c[0] + c[1]) / 2, c[2]), ph=c[4], near=c[5]) for l, c in zip(legs, d['legs'])], arms=[dict(w=b(l), p=q((c[0] + c[1]) / 2 + 10, c[2])) for l, c in zip(arms, d.get('arms', []))])
if __name__ == '__main__':
    os.makedirs('three/dino', exist_ok=True); F = 'three/dino_rig.json'; J = json.load(open(F)) if os.path.exists(F) else {}
    for k in (sys.argv[1:] or D): J[k] = build(k, D[k]); print(k, J[k]['nx'], J[k]['ny'], J[k]['w'])
    json.dump(J, open(F, 'w'))
