"""Moving parts of the vehicle pictures: <key>_base.png (picture without the part), <key>_over.png (what stays in front), s_*.png (the part as a circle), spin.json (where it sits)"""
import cv2, json, numpy as np
from PIL import Image, ImageDraw
D = 'three/tex_lulo/'; O = 'three/tex_spin/'; R = 256; S = {}
L = lambda k: cv2.imread(f'{D}{k}.png', -1)
def ell(sh, cx, cy, rx, ry, soft=1.2):
    y, x = np.mgrid[0:sh[0], 0:sh[1]].astype(np.float32); d = np.hypot((x - cx) / rx, (y - cy) / ry); return np.clip((1 - d) * min(rx, ry) / soft, 0, 1)
def add(k, img, cx, cy, rx, ry, sp=1, **o): S.setdefault(k, []).append(dict(img=img, cx=cx, cy=cy, rx=rx, ry=ry, sp=sp, **o))
def poly(sh, pts): m = np.zeros(sh[:2], np.uint8); cv2.fillPoly(m, [np.round(np.float32(pts)).astype(np.int32)], 255); return m
save = lambda n, im: cv2.imwrite(f'{O}{n}.png', im)
def keep(im, m, soft=1):  # picture limited to a mask
    q = im.copy(); m = cv2.GaussianBlur(m, (0, 0), .8) if soft else m; q[..., 3] = (q[..., 3].astype(np.float32) * m / 255).astype(np.uint8); return q
class V:  # simple vector drawing on a circle canvas, 3x supersampled; r in units of the wheel radius
    def __init__(s): s.n = R * 6; s.im = Image.new('RGBA', (s.n, s.n)); s.d = ImageDraw.Draw(s.im); s.c = s.n / 2
    def disc(s, r, col, x=0, y=0): c = s.c; s.d.ellipse([c + (x - r) * c, c + (y - r) * c, c + (x + r) * c, c + (y + r) * c], fill=col)
    def pg(s, pts, col): s.d.polygon([(s.c + x * s.c, s.c + y * s.c) for x, y in pts], fill=col)
    def wedge(s, a, r0, r1, w0, w1, col): u = np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]]); s.pg([u * r0 + v * w0, u * r1 + v * w1, u * r1 - v * w1, u * r0 - v * w0], col)
    def save(s, n): save(n, cv2.cvtColor(np.array(s.im.resize((R * 2, R * 2), Image.LANCZOS)), cv2.COLOR_RGBA2BGRA))
# ---- rims that turn as they are
for k, W in dict(car=[(739, 600.5, 43.4, 77), (1035.3, 527, 38.7, 73)], bus=[(658.8, 623.5, 37, 64.6), (996.9, 582.5, 33.6, 59.5)], police_car=[(724.8, 582.9, 44.4, 76.3), (1046.9, 520, 33.3, 70.6)], ambulance=[(705, 605, 46, 73), (1030, 579.6, 34, 64.6)], fire_truck=[(647, 635, 35.7, 50), (994.5, 612.9, 32, 50)], ice_cream_truck=[(528, 716, 43.4, 50), (975.3, 697.2, 41, 49.5)], tractor=[(559.8, 584, 62.6, 88.8), (982, 513, 71.7, 115)]).items():
    im = L(k)
    for i, (cx, cy, rx, ry) in enumerate(W):
        # exact centre and size: fit an ellipse to the bright rim against the dark tyre
        g = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2HSV); m = ((g[..., 2] > 105)).astype(np.uint8) * 255; m[ell(m.shape, cx, cy, rx * 1.12, ry * 1.12) < .5] = 0; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15))); c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); (ex, ey), (d1, d2), an = cv2.fitEllipse(cv2.convexHull(c)); an = an if an < 90 else an - 180
        rx, ry, cx, cy = d1 / 2 + 1, d2 / 2 + 1, ex, ey; print(k, i, [round(v, 1) for v in (cx, cy, rx, ry, an)]); a = np.radians(an); y, x = np.mgrid[0:R * 2, 0:R * 2].astype(np.float32); u, v = (x - R + .5) / R * rx, (y - R + .5) / R * ry
        q = cv2.remap(im, (cx + u * np.cos(a) - v * np.sin(a)).astype(np.float32), (cy + u * np.sin(a) + v * np.cos(a)).astype(np.float32), cv2.INTER_CUBIC); q[..., 3] = (np.clip((1 - np.hypot(x - R + .5, y - R + .5) / R) * R / 5, 0, 1) * 255).astype(np.uint8); save(f's_{k}{i}', q); add(k, f's_{k}{i}', cx, cy, rx, ry, rot=float(a))
# ---- bicycle: new turning spokes with reflectors, the frame stays in front
v = V()
for i in range(16): a = i * np.pi / 8; v.wedge(a, .1, .99, .026, .026, (70, 74, 92, 255)); v.wedge(a, .1, .99, .015, .015, (232, 230, 240, 255))
for i, c in enumerate([(255, 77, 109), (62, 198, 255), (255, 217, 61), (98, 209, 63)]): a = i * np.pi / 2 + .196; x, y = .62 * np.cos(a), .62 * np.sin(a); v.disc(.15, (40, 40, 60, 255), x, y); v.disc(.122, c + (255,), x, y); v.disc(.03, (255, 255, 255, 230), x - .03, y - .035)
v.disc(.16, (60, 64, 80, 255)); v.disc(.13, (190, 196, 210, 255)); v.save('s_spokes')
im = L('bicycle'); base = im.copy(); over = np.zeros(im.shape[:2], np.uint8)
for cx, cy, rx, ry in ((245, 567.5, 131, 117), (925, 562, 94, 113)):
    ins = ell(im.shape, cx, cy, rx, ry) > .5; op = cv2.morphologyEx((im[..., 3] > 128).astype(np.uint8) * 255, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))); st = cv2.dilate(op, np.ones((3, 3))); base[ins & (st == 0)] = 0; over[ins & (st > 0)] = 255; add('bicycle', 's_spokes', cx, cy, rx + 3, ry + 3)
save('bicycle_base', base); save('bicycle_over', keep(im, over, 0))
# ---- train: two big red wheels under the rods
v = V(); v.disc(1, (24, 10, 14, 255)); v.disc(.965, (250, 28, 24, 255)); v.disc(.93, (225, 14, 14, 255))
for i in range(7): a = i * 2 * np.pi / 7; v.wedge(a, .24, .74, .06, .235, (70, 4, 8, 255)); v.wedge(a, .27, .7, .055, .2, (140, 8, 10, 255)); v.wedge(a + .42, .3, .8, .012, .02, (255, 120, 100, 255))
v.disc(.25, (225, 14, 14, 255)); v.save('s_train'); im = L('train'); g = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2HSV); over = np.zeros(im.shape[:2], np.uint8)
for cx, cy, rx, ry in ((482.8, 578.8, 48.9, 68.8), (606.3, 559.2, 44, 66.4)):
    ins = ell(im.shape, cx, cy, rx + 1, ry + 1) > .02; gr = ((g[..., 1] < 70) & (g[..., 2] > 100)) | ((g[..., 0] > 14) & (g[..., 0] < 34) & (g[..., 2] > 140)); m = cv2.morphologyEx((gr & ins).astype(np.uint8) * 255, cv2.MORPH_OPEN, np.ones((5, 5))); m = cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9))), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))); over[(m > 0) & ins] = 255; add('train', 's_train', cx, cy, rx, ry)
save('train_over', keep(im, over))
# ---- motorcycle: spokes and brake disc in front, spokes and sprocket at the back
def moto(n, brake):
    v = V(); v.disc(1, (18, 18, 24, 255)); v.disc(.97, (30, 31, 40, 255))
    for i in range(7): a = i * 2 * np.pi / 7; v.wedge(a, .2, 1, .13, .15, (20, 14, 10, 255)); v.wedge(a, .2, 1, .095, .115, (245, 150, 12, 255)); v.wedge(a, .2, 1, .03, .04, (255, 205, 40, 255))
    if brake:
        v.disc(.72, (18, 18, 24, 255)); v.disc(.69, (205, 208, 224, 255)); v.disc(.5, (18, 18, 24, 255)); v.disc(.47, (44, 45, 58, 255))
        for i in range(18): a = i * np.pi / 9; v.disc(.032, (24, 24, 32, 255), .595 * np.cos(a), .595 * np.sin(a))
        for i in range(6): a = i * np.pi / 3; v.disc(.06, (180, 184, 204, 255), .42 * np.cos(a), .42 * np.sin(a))
    v.save(n)
moto('s_moto_f', 1); moto('s_moto_r', 0); v = V(); v.disc(1, (24, 14, 8, 255)); v.disc(.95, (248, 164, 16, 255))
for i in range(9): a = i * 2 * np.pi / 9; v.disc(.13, (28, 20, 18, 255), .7 * np.cos(a), .7 * np.sin(a))
v.disc(.4, (225, 130, 10, 255)); v.save('s_sprocket')
im = L('motorcycle'); q = 380 / 900; F = lambda P: [(46 + x * q, 350 + y * q) for x, y in P]; B = lambda P: [(783 + x * q, 320 + y * q) for x, y in P]
over = poly(im.shape, F([(300, 0), (404, 110), (416, 180), (418, 330), (424, 372), (440, 387), (447, 400), (436, 470), (437, 530), (470, 560), (510, 552), (560, 535), (620, 570), (680, 577), (725, 555), (738, 510), (728, 470), (730, 430), (715, 345), (680, 325), (612, 335), (630, 285), (700, 214), (760, 225), (830, 325), (900, 300), (900, 0)]))
front = ell(im.shape, 225, 551, 105, 119) ; zone = np.zeros(im.shape[:2], np.uint8); [cv2.bitwise_or(zone, poly(im.shape, B(P)), zone) for P in ([(222, 215), (260, 192), (330, 182), (420, 205), (470, 262), (480, 286), (400, 272), (330, 262), (290, 235)], [(262, 562), (330, 588), (400, 606), (478, 624), (500, 640), (470, 688), (400, 712), (330, 698), (285, 650)])]
spr = poly(im.shape, B([(415, 392), (440, 395), (460, 345), (490, 330), (540, 350), (575, 400), (580, 470), (565, 540), (520, 590), (470, 598), (425, 580), (400, 540), (395, 522), (510, 516), (548, 490), (548, 440), (520, 418)]))
rest = cv2.bitwise_not(cv2.bitwise_or(cv2.bitwise_or(zone, spr), (front > .5).astype(np.uint8) * 255)); save('motorcycle_over', keep(im, cv2.bitwise_or(over, rest)))
add('motorcycle', 's_moto_f', 225, 551, 105, 119); add('motorcycle', 's_moto_r', *B([(430, 448)])[0], 78, 113); add('motorcycle', 's_sprocket', *B([(488, 463)])[0], 36, 57)
# ---- propellers
def blades(n, c1, c2, w, hub=None, r0=.1):
    v = V()
    for j, (g, col) in enumerate(((.035, (12, 16, 40, 255)), (0, c1), (-.045, c2))):
        for i in range(4): a = i * np.pi / 2 + np.pi / 4; t = np.linspace(0, 1, 40); u = np.array([np.cos(a), np.sin(a)]); p = np.array([-u[1], u[0]]); W = lambda t: w * np.sin(np.pi * np.clip(.12 + .86 * t, 0, 1) ** 1.25) ** .7 + g; ra = (.97 - max(g, 0) * 0 - r0 + g) ; A = [u * (r0 + ra * k) + p * max(.004, W(k)) for k in t]; Z = [u * (r0 + ra * k) - p * max(.004, W(k)) for k in t[::-1]]; v.pg(A + Z, col)
    if hub: v.disc(.2, (12, 16, 40, 255)); v.disc(.165, hub)
    v.save(n)
blades('s_prop', (30, 120, 245, 255), (90, 175, 255, 255), .17, (255, 196, 20, 255)); blades('s_sub', (20, 150, 240, 255), (80, 205, 255, 255), .21); blades('s_rotor', (92, 128, 200, 255), (170, 200, 245, 255), .075)
im = L('helicopter'); g = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2HSV); H, W = im.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; blue = (g[..., 0] > 95) & (g[..., 0] < 128) & (g[..., 1] > 50) & (im[..., 3] > 60)
top = (yy < 262) & (np.abs(xx - 484) > 60); n, lb = cv2.connectedComponents((blue & (yy < 262)).astype(np.uint8)); m = np.zeros((H, W), np.uint8)
for i in range(1, n):
    q = lb == i
    if q.sum() > 60 and yy[q].mean() < 235 and (np.abs(xx[q] - 484).max() > 70) and yy[q].max() < 262: m[q] = 255
red = ((g[..., 0] < 8) | (g[..., 0] > 172)) & (g[..., 1] > 120); m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))); m[red | ((np.abs(xx - 484) < 62) & (yy > 40))] = 0
dk = (g[..., 2] < 90) & (im[..., 3] > 60) & (yy < 165) & (np.abs(xx - 484) > 62) & (yy > 60) & (xx < 930); m[dk] = 255
tail = blue & (xx > 930) & (yy > 180) & (yy < 460); mt = cv2.dilate(tail.astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))); base = im.copy(); base[m > 0] = 0
rgb = cv2.inpaint(base[..., :3], mt, 9, cv2.INPAINT_TELEA); al = cv2.inpaint(base[..., 3], mt, 9, cv2.INPAINT_TELEA); base[..., :3] = np.where(mt[..., None] > 0, rgb, base[..., :3]); base[..., 3] = np.where(mt > 0, np.where(al > 150, 255, 0), base[..., 3]); nn, lb, st, _ = cv2.connectedComponentsWithStats((base[..., 3] > 40).astype(np.uint8)); big = 1 + np.argmax(st[1:, 4]); base[lb != big] = 0; save('helicopter_base', base)
ov = ((np.abs(xx - 484) < 66) & (yy < 112) & red).astype(np.uint8) * 255; ov = cv2.dilate(cv2.morphologyEx(ov, cv2.MORPH_CLOSE, np.ones((15, 15))), np.ones((9, 9))); save('helicopter_over', keep(im, ov)); add('helicopter', 's_rotor', 484, 98, 484, 92, 3.2); add('helicopter', 's_prop', 1027.6, 339.5, 72, 122, 3)
im = L('submarine'); g = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2HSV); H, W = im.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; blue = (g[..., 0] > 92) & (g[..., 0] < 122) & (g[..., 1] > 60) & (im[..., 3] > 60) & (xx > 990); m = cv2.dilate(cv2.morphologyEx(blue.astype(np.uint8) * 255, cv2.MORPH_OPEN, np.ones((5, 5))), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))); ye = (g[..., 0] < 34) & (g[..., 1] > 130) & (g[..., 2] > 120); m[ye] = 0; base = im.copy(); base[m > 0] = 0; save('submarine_base', base); ov = poly(im.shape, [(1000 + 0, 400), (1066, 400), (1066, 490), (1000, 490)]); ov = cv2.dilate((ye & (ov > 0)).astype(np.uint8) * 255, np.ones((9, 9))); save('submarine_over', keep(im, ov)); add('submarine', 's_sub', 1032, 445, 60, 128, 1.6)
json.dump(S, open('three/spin.json', 'w'))
