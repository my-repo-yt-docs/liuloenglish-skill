"""Hungry Monster thumbnail: big monster with a wide open mouth, half white half rainbow, fruit flying in, amazed Lulo"""
import sys, json, subprocess; from animal_party import *
from thumb_moon_full import outl
E = dict(a=None, b='rainbow', k=.36)
if 'keep' not in sys.argv: json.dump(dict(tex='tex_fr', w=1920, h=1080, jobs=[dict(kind='tfruit', args=[dict(E, layer=i)], prev=[0]) for i in range(3)]), open('three/td.json', 'w')); subprocess.run('node cap3d_d.mjs td.json', shell=True, cwd='three')
bg, k0, k1 = [cv2.imread(f'three/prevd/{i:02d}.jpg').astype(np.float32) for i in range(3)]; fr = cv2.GaussianBlur(bg, (0, 0), 3)
al = np.clip(1 - (k1 - k0).mean(2, keepdims=True) / 255, 0, 1); al = np.clip((al - .06) / .88, 0, 1); col = np.clip(k0 / np.maximum(al, .05), 0, 255); m = al[..., 0]
halo = cv2.GaussianBlur(cv2.dilate(m, np.ones((21, 21))), (0, 0), 3)[..., None]; sh = cv2.GaussianBlur(m, (0, 0), 22)[..., None] * .28; fr = fr * (1 - sh); fr = fr * (1 - halo) + 255 * halo; fr = np.clip(fr * (1 - al) + col * al, 0, 255).astype(np.uint8).copy()
def put(k, w, x, y, r):
    t = cv2.imread(f'three/tex_fr/pf_{k}.png', -1); z = w / max(t.shape[:2]); blend(fr, rot(outl(cv2.resize(t, None, fx=z, fy=z, interpolation=cv2.INTER_AREA), 9), r, pivot_top=False), x, y)
put('banana', 330, 800, 210, 18); put('strawberry', 265, 890, 560, -12); put('apple', 250, 590, 150, -14)
w = fword_spr('HUNGRY MONSTER!', 190, 3).copy(); z = (w[..., :3].max(2) > 120) & (w[..., 3] > 0); w[z, :3] = (70, 235, 255); blend(fr, w, 960, 965)
h = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV).astype(np.float32); h[..., 1] = np.clip(h[..., 1] * 1.14, 0, 255); fr = cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR); cv2.imwrite('out/thumbnail_hungry_monster.jpg', cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 94])
