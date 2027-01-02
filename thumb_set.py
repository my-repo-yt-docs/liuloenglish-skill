"""Thumbnails of the waiting videos: each one has its own camera, light, colours and lettering. python3 thumb_set.py raw [names] | make [names]"""
import sys, json, subprocess; from animal_party import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
N = ['vehicles', 'sea', 'dino', 'monster', 'doctor', 'race', 'house', 'ice', 'garden', 'mv0', 'mv1', 'mv2']; md = sys.argv[1]; K = sys.argv[2].split(',') if len(sys.argv) > 2 else N
if md == 'raw':
    TEX = dict(vehicles='tex_lulo', sea='tex_fr', dino='tex_dn', monster='tex_fr', doctor='tex_doc', race='tex_zod', house='tex_fr', ice='tex_fr', garden='tex_gar', mv0='tex_mov', mv1='tex_mov', mv2='tex_mov')
    for k in K:
        json.dump(dict(tex=TEX[k], w=1920, h=1080, jobs=[dict(kind='thx', args=[dict(k=k, layer=i)], prev=[0]) for i in range(3)]), open('three/td.json', 'w')); subprocess.run(f"node cap3d_{'mv' if k[:2] == 'mv' else 'd'}.mjs td.json", shell=True, cwd='three')
        for i in range(3): os.replace(f"three/prev{'m' if k[:2] == 'mv' else 'd'}/{i:02d}.jpg", f'/tmp/thx_{k}_{i}.jpg')
        b, k0, k1 = [cv2.imread(f'/tmp/thx_{k}_{i}.jpg').astype(np.float32) for i in range(3)]; al = np.clip((1 - (k1 - k0).mean(2, keepdims=True) / 255 - .06) / .88, 0, 1); cv2.imwrite(f'/tmp/thx_{k}.png', np.dstack([np.clip(k0 / np.maximum(al, .05), 0, 255), al * 255]).astype(np.uint8)); cv2.imwrite(f'/tmp/thx_{k}.jpg', np.clip(b * (1 - al) + np.clip(k0 / np.maximum(al, .05), 0, 255) * al, 0, 255).astype(np.uint8))

def words(t, size, fill, edge, ew=.11, rim=None, rw=.07, ft='Fredoka', arc=0, wave=0, sh=(0, .05), shc=(0, 0, 0), sha=.35, gloss=1, track=0):
    """BGRA lettering: fill = one colour, (top, bottom) or a list for the letters (RGB); edge = outline, rim = second outline, arc = bend, wave = up and down"""
    S = 2; z = size * S; f = ImageFont.truetype(f'fonts/{ft}.ttf', z)
    try: f.set_variation_by_axes([800 if ft == 'Baloo2' else 700] if ft == 'Baloo2' else [700, 100])
    except Exception: pass
    ws = [f.getlength(c) + track * z for c in t]; W_ = int(sum(ws) + z * 1.2); H_ = int(z * 2.2 + abs(arc) * z); e = int(ew * z); r = int(rw * z) if rim else 0; out = [Image.new('RGBA', (W_, H_), (0, 0, 0, 0)) for _ in range(4)]; x = z * .6
    for i, c in enumerate(t):
        if c != ' ':
            L = Image.new('L', (int(ws[i] + z), int(z * 1.9)), 0); ImageDraw.Draw(L).text((z * .5, z * .25), c, font=f, fill=255); u = (x + ws[i] / 2) / W_ * 2 - 1; an = -u * arc * 28; dy = arc * z * (u * u) * .9 + (wave * z * (.5 if i % 2 else -.5)); px, py = int(x - z * .5), int(z * .1 + dy + (abs(arc) * z * .0)); m = np.array(L.rotate(an, resample=Image.BICUBIC))
            def put(k, a, col):
                im = Image.fromarray(np.dstack([np.full(a.shape, v, np.uint8) for v in col] + [a])) if not isinstance(col, np.ndarray) else Image.fromarray(np.dstack([col, a])); out[k].alpha_composite(im, (max(px, 0), max(py, 0)))
            dl = lambda a, n: cv2.GaussianBlur(cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))), (5, 5), 0)
            put(0, dl(m, e + r), shc); put(1, dl(m, e + r), rim) if rim else None; put(2, dl(m, e), edge)
            q = fill[i % len(fill)] if isinstance(fill, list) else fill
            if isinstance(q[0], tuple): g = np.linspace(0, 1, m.shape[0])[:, None, None]; g = np.clip((g - .25) / .5, 0, 1); cc = np.broadcast_to(np.array(q[0]) * (1 - g) + np.array(q[1]) * g, m.shape + (3,)).astype(np.uint8).copy()
            else: cc = np.broadcast_to(np.array(q), m.shape + (3,)).astype(np.uint8).copy()
            if gloss: er = cv2.erode(m, np.ones((int(z * .035),) * 2)); up = np.roll(er, int(z * .05), 0); hl = np.clip(er.astype(int) - up, 0, 255).astype(np.float32) / 255; hl = cv2.GaussianBlur(hl, (0, 0), 2)[..., None] * .75; cc = (cc * (1 - hl) + 255 * hl).astype(np.uint8)
            put(3, m, cc)
        x += ws[i]
    sd = np.array(out[0].filter(ImageFilter.GaussianBlur(z * .03))); sd = np.roll(np.roll(sd, int(sh[1] * z), 0), int(sh[0] * z), 1); sd[..., 3] = sd[..., 3] * sha; im = Image.fromarray(sd)
    for k in out[1:]: im.alpha_composite(k)
    a = np.array(im.resize((W_ // S, H_ // S), Image.LANCZOS)); ys, xs = np.where(a[..., 3] > 8); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; return a[..., [2, 1, 0, 3]].copy()
def turn(a, d): h, w = a.shape[:2]; n = int(np.hypot(h, w)) + 4; M_ = cv2.getRotationMatrix2D((w / 2, h / 2), d, 1); M_[:, 2] += [(n - w) / 2, (n - h) / 2]; return cv2.warpAffine(a, M_, (n, n), flags=cv2.INTER_CUBIC)
def plate(w, h, c, e, r=40, bw=14, stripe=None):
    im = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(s).rounded_rectangle((30, 42, w + 30, h + 42), r, fill=(0, 0, 0, 110)); im.alpha_composite(s.filter(ImageFilter.GaussianBlur(9))); d = ImageDraw.Draw(im); d.rounded_rectangle((30, 30, w + 30, h + 30), r, fill=e)
    if stripe: q = Image.new('RGBA', im.size, (0, 0, 0, 0)); dq = ImageDraw.Draw(q); [dq.polygon([(x, 0), (x + 46, 0), (x + 46 - h - 60, h + 60), (x - h - 60, h + 60)], fill=stripe) for x in range(-h, w + h + 200, 92)]; m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((30, 30, w + 30, h + 30), r, fill=255); im.paste(Image.alpha_composite(im, q), (0, 0), m); d = ImageDraw.Draw(im)
    d.rounded_rectangle((30 + bw, 30 + bw, w + 30 - bw, h + 30 - bw), max(4, r - bw), fill=c); return np.array(im)[..., [2, 1, 0, 3]].copy()
def soft(fr, c, a, x, y, R_): yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32); g = (np.clip(1 - np.hypot(xx - x, yy - y) / R_, 0, 1) ** 1.3 * a)[..., None]; return np.clip(fr * (1 - g) + np.array(c[::-1], np.float32) * g, 0, 255).astype(np.uint8)
RB = [(255, 70, 80), (255, 150, 30), (255, 214, 40), (70, 205, 90), (50, 160, 255), (160, 95, 255), (255, 110, 190)]
def base(k, blur=2.5, halo=None, tint=None):
    b = cv2.imread(f'/tmp/thx_{k}_0.jpg'); b = cv2.GaussianBlur(b, (0, 0), blur) if blur else b; f = cv2.imread(f'/tmp/thx_{k}.png', -1).astype(np.float32); a = f[..., 3:] / 255
    if tint: b = tint(b)
    sh = cv2.GaussianBlur(a[..., 0], (0, 0), 20)[..., None] * .25; fr = b * (1 - sh)
    if halo: h = cv2.GaussianBlur(cv2.dilate(a[..., 0], np.ones((halo[1],) * 2)), (0, 0), 3)[..., None]; fr = fr * (1 - h) + np.array(halo[0][::-1]) * h
    return np.clip(fr * (1 - a) + f[..., :3] * a, 0, 255).astype(np.uint8).copy()
def save(k, fr, sat=1.12):
    h = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV).astype(np.float32); h[..., 1] = np.clip(h[..., 1] * sat, 0, 255); fr = cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR); cv2.imwrite(f'out/thumb_new_{k}.jpg', cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 94])
def vehicles():
    f = base('vehicles', blur=2); p = turn(plate(1080, 190, (16, 140, 84), (255, 255, 255), 44, 13), 0); blend(f, p, 960, 965); blend(f, words('SURPRISE EGGS!', 136, (255, 255, 255), (255, 255, 255), ew=0, gloss=0, sha=0, ft='Baloo2'), 960, 965); save('vehicles', f)
def sea():
    f = base('sea', tint=lambda b: soft(b, (150, 240, 255), .45, 900, 60, 1000)); blend(f, words('SEA', 250, ((255, 255, 255), (150, 235, 255)), (10, 52, 140), arc=.0, wave=.06, ft='Baloo2'), 330, 190); blend(f, words('ANIMALS!', 158, ((255, 255, 255), (150, 235, 255)), (10, 52, 140), ft='Baloo2', wave=.06), 400, 420); save('sea', f)
def dino():
    f = base('dino', tint=lambda b: soft(b, (255, 236, 150), .5, 1250, 430, 900)); blend(f, turn(words('DINOSAUR', 158, ((255, 240, 90), (255, 120, 20)), (96, 22, 12), ew=.1, rim=(255, 255, 255), rw=.05), 7), 440, 165); blend(f, turn(words('EGGS!', 215, ((255, 255, 255), (255, 226, 190)), (96, 22, 12), ew=.1), 7), 420, 385); save('dino', f)
def monster():
    f = base('monster', halo=((255, 240, 120), 15)); blend(f, turn(words('HUNGRY', 160, [(255, 110, 190), (255, 180, 50), (90, 220, 120), (80, 190, 255), (190, 130, 255), (255, 110, 110)], (255, 255, 255), ew=.09, rim=(60, 16, 110), rw=.05, wave=.1), 9), 345, 830); blend(f, turn(words('MONSTER!', 138, [(80, 190, 255), (255, 110, 190), (255, 180, 50), (90, 220, 120), (190, 130, 255), (255, 110, 110), (255, 214, 40)], (255, 255, 255), ew=.09, rim=(60, 16, 110), rw=.05, wave=.1), -9), 1570, 830); save('monster', f, 1.08)
def doctor():
    f = base('doctor', blur=3, tint=lambda b: soft(b, (255, 255, 255), .55, 1450, 350, 900)); p = plate(820, 250, (255, 255, 255), (235, 50, 70), 125, 16); blend(f, p, 1450, 190); blend(f, words('DOCTOR', 170, (38, 130, 235), (255, 255, 255), ew=.0, ft='Baloo2', gloss=0, sha=0), 1450, 190); blend(f, words('LULO!', 210, (235, 50, 70), (255, 255, 255), ew=.11), 1450, 410); save('doctor', f)
def race():
    f = base('race', blur=3); blend(f, words('ANIMAL RACE!', 196, ((255, 246, 150), (255, 190, 20)), (190, 14, 30), ew=.12, rim=(255, 255, 255), rw=.05, arc=.3), 960, 140); save('race', f)
def house():
    f = base('house', tint=lambda b: soft(b, (255, 250, 190), .4, 300, 200, 900)); p = turn(plate(900, 420, (255, 206, 30), (30, 30, 36), 46, 34, stripe=(255, 206, 30, 255)), 5); blend(f, p, 500, 290); blend(f, turn(words('BUILD A', 165, (30, 30, 36), (255, 206, 30), ew=.0, gloss=0, sha=0), 5), 490, 210); blend(f, turn(words('HOUSE!', 210, (226, 44, 40), (255, 255, 255), ew=.08), 5), 505, 385); save('house', f)
def ice():
    f = base('ice', tint=lambda b: soft(b, (255, 255, 255), .5, 1350, 420, 900)); C_ = ((255, 120, 185), (236, 40, 130)); blend(f, turn(words('ICE', 300, C_, (255, 255, 255), ew=.1, rim=(120, 40, 20), rw=.045, ft='Baloo2'), 4), 1240, 215); blend(f, turn(words('CREAM', 290, ((120, 225, 255), (30, 150, 235)), (255, 255, 255), ew=.1, rim=(120, 40, 20), rw=.045, ft='Baloo2'), 4), 1360, 500); blend(f, turn(words('SHOP!', 290, ((255, 226, 90), (255, 160, 20)), (255, 255, 255), ew=.1, rim=(120, 40, 20), rw=.045, ft='Baloo2'), 4), 1400, 800); save('ice', f)
def garden():
    f = base('garden', blur=1.2); blend(f, words('MAGIC', 250, ((214, 255, 110), (84, 200, 40)), (255, 255, 255), ew=.09, rim=(40, 74, 16), rw=.05, wave=.05), 540, 640); blend(f, words('GARDEN!', 225, ((255, 246, 130), (255, 176, 20)), (255, 255, 255), ew=.09, rim=(40, 74, 16), rw=.05, wave=.05), 560, 900); save('garden', f)
def mv0(): pass
def mv1(): pass
def mv2():
    A = [base(f'mv{q}', blur=2) for q in range(3)]; yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32); f = np.zeros((1080, 1920, 3), np.float32); L = [655, 1265]; sl = .17      # three slanted comic pictures
    def sh(a, d): return cv2.warpAffine(a, np.float32([[1, 0, d], [0, 1, 0]]), (1920, 1080), borderMode=cv2.BORDER_REFLECT)
    P = [sh(A[0], -640), A[1], sh(A[2], 645)]; e = [xx + (yy - 540) * sl - l for l in L]; m0 = np.clip(.5 - e[0], 0, 1)[..., None]; m2 = np.clip(.5 + e[1], 0, 1)[..., None]; f = P[0] * m0 + P[2] * m2 + P[1] * (1 - m0) * (1 - m2)
    for q in e: w = np.clip(13.5 - abs(q), 0, 1)[..., None]; f = f * (1 - w) + 255 * w
    f = np.clip(f, 0, 255).astype(np.uint8); blend(f, turn(words('MOVE LIKE', 150, (255, 255, 255), (36, 20, 90), ew=.13, ft='Baloo2'), 4), 560, 815); blend(f, turn(words('ANIMALS!', 225, ((255, 240, 90), (255, 140, 20)), (36, 20, 90), ew=.11, rim=(255, 255, 255), rw=.045, ft='Baloo2'), 4), 690, 960); save('move', f); [cv2.imwrite(f'out/thumb_new_mv{q}.jpg', cv2.resize(f, (1280, 720))) for q in range(3)]
for k in K: globals()[k]()
I = [cv2.resize(cv2.imread(f'out/thumb_new_{k}.jpg'), (960, 540)) for k in K]; I += [I[0] * 0] * (len(I) % 2); cv2.imwrite('/tmp/thx.jpg', np.vstack([np.hstack(I[i:i + 2]) for i in range(0, len(I), 2)]))
