"""Vehicles thumbnail v2: natural 3D street, one huge egg bursting, the fire truck jumps out, Lulo is amazed"""
import sys, json, subprocess; from animal_party import *
from thumb_moon_full import outl
E = dict(place='town', cols=['#8a3ffc', '#ffd93d', '#ff4d8d'], ek=2.75, egg=[1.55, 2.55, 1.2], top=[1.42, .62, -1.0], tr=-.6, lk=.56, l=[-4.0, 1.0, 1.6])
if 'keep' not in sys.argv:
    json.dump(dict(tex='tex_lulo', w=1920, h=1080, jobs=[dict(kind='tveh', args=[dict(E, layer=i)], prev=[0]) for i in range(3)]), open('three/tv.json', 'w')); subprocess.run('node cap3d_t.mjs tv.json', shell=True, cwd='three')
bg, ft, mk = [cv2.imread(f'three/prev/{i:02d}.jpg') for i in range(3)]; fr = cv2.GaussianBlur(bg, (0, 0), 2.6)
yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32); g = np.clip(1 - np.hypot(xx - 1300, yy - 380) / 800, 0, 1)[..., None] ** 1.3 * .5; fr = np.clip(fr * (1 - g) + np.array([205, 250, 255.]) * g, 0, 255).astype(np.uint8).copy()
t = load_rgba('assets/vehicle_hd/fire_truck.png') if os.path.exists('assets/vehicle_hd/fire_truck.png') else None; a = t[..., 3] > 20; y, x = np.where(a); t = t[y.min():y.max() + 1, x.min():x.max() + 1]; k = 800 / t.shape[1]; t = cv2.resize(t, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); blend(fr, rot(outl(t, 12), 7, pivot_top=False), 1225, 395)
se = np.zeros((1080, 1920), np.float32); cv2.ellipse(se, (325, 868), (215, 26), 0, 0, 360, .45, -1); cv2.ellipse(se, (1225, 1062), (330, 24), 0, 0, 360, .5, -1); fr = fr * (1 - cv2.GaussianBlur(se, (0, 0), 9)[..., None])
k = cv2.GaussianBlur((cv2.cvtColor(mk, cv2.COLOR_BGR2GRAY) > 127).astype(np.float32), (0, 0), .8)[..., None]; sh = cv2.GaussianBlur(k[..., 0], (0, 0), 14)[..., None] * .3; fr = fr * (1 - sh * (1 - k)); fr = np.clip(fr * (1 - k) + ft * k, 0, 255).astype(np.uint8)
w = fword_spr('SURPRISE EGGS!', 205, 3).copy(); z = (w[..., :3].max(2) > 120) & (w[..., 3] > 0); w[z, :3] = (70, 235, 255); blend(fr, w, 960, 955)
h = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV).astype(np.float32); h[..., 1] = np.clip(h[..., 1] * 1.1, 0, 255); fr = cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR); cv2.imwrite('out/thumbnail_lulo_vehicles.jpg', cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 94])
