"""Doctor Lulo thumbnail: big sad elephant with a red glowing nose, Lulo in his white coat with a giant bandage"""
import sys, json, subprocess; from animal_party import *
from thumb_moon_full import outl
E = dict()
if 'keep' not in sys.argv: json.dump(dict(tex='tex_doc', w=1920, h=1080, jobs=[dict(kind='tdoc', args=[dict(E, layer=i)], prev=[0]) for i in range(3)]), open('three/td.json', 'w')); subprocess.run('node cap3d_d.mjs td.json', shell=True, cwd='three')
bg, k0, k1 = [cv2.imread(f'three/prevd/{i:02d}.jpg').astype(np.float32) for i in range(3)]; fr = cv2.GaussianBlur(bg, (0, 0), 3)
al = np.clip(1 - (k1 - k0).mean(2, keepdims=True) / 255, 0, 1); al = np.clip((al - .06) / .88, 0, 1); col = np.clip(k0 / np.maximum(al, .05), 0, 255); m = al[..., 0]
halo = cv2.GaussianBlur(cv2.dilate(m, np.ones((21, 21))), (0, 0), 3)[..., None]; sh = cv2.GaussianBlur(m, (0, 0), 22)[..., None] * .28; fr = fr * (1 - sh); fr = fr * (1 - halo) + 255 * halo; fr = np.clip(fr * (1 - al) + col * al, 0, 255).astype(np.uint8).copy()
e = cv2.imread('three/tex_doc/pa_elephant_0.png', -1); z = 1010 / e.shape[1]; e = cv2.resize(e, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC); ex, ey = 1400, 480; x0, y0 = ex - e.shape[1] / 2, ey - e.shape[0] / 2
base = np.clip(cv2.GaussianBlur(bg, (0, 0), 3), 0, 255).astype(np.uint8).copy(); blend(base, outl(e, 12), ex, ey); nx, ny = int(x0 + .615 * e.shape[1]), int(y0 + .562 * e.shape[0]); g = np.zeros((1080, 1920), np.float32); cv2.circle(g, (nx, ny), 62, 1, -1); g = cv2.GaussianBlur(g, (0, 0), 30)[..., None] * .55; base = (base * (1 - g) + np.array([60, 60, 255.]) * g).astype(np.uint8).copy()
[cv2.circle(base, (nx, ny), r, c, w, cv2.LINE_AA) for r, c, w in ((92, (255, 255, 255), 16), (92, (70, 60, 245), 9), (132, (255, 255, 255), 13), (132, (70, 60, 245), 7))]
fr = base * (1 - sh); fr = fr * (1 - halo) + 255 * halo; fr = np.clip(fr * (1 - al) + col * al, 0, 255).astype(np.uint8).copy()
w = fword_spr('DOCTOR LULO!', 215, 3).copy(); z = (w[..., :3].max(2) > 120) & (w[..., 3] > 0); w[z, :3] = (70, 235, 255); blend(fr, w, 960, 965)
h = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV).astype(np.float32); h[..., 1] = np.clip(h[..., 1] * 1.14, 0, 255); fr = cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR); cv2.imwrite('out/thumbnail_doctor_lulo.jpg', cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 94])
