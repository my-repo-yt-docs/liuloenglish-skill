"""Thumbnail v2 for Monkey's Party: 3 elements only - big Monkey, giant shadow with ?, two words; pink party stage instead of the green jungle"""
from animal_party import *
import animal_party as AP, party
from thumb_moon_full import outl
def tx(n, h): s = cv2.imread(f'three/tex_full/{n}.png', -1); return cv2.resize(s, None, fx=h / s.shape[0], fy=h / s.shape[0], interpolation=cv2.INTER_AREA if h < s.shape[0] else cv2.INTER_CUBIC)
yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32); cx, cy = 1330, 560; a = np.arctan2(yy - cy, xx - cx); r = np.hypot(xx - cx, yy - cy)
ray = (np.sin(a * 14) > 0).astype(np.float32); ray = cv2.GaussianBlur(ray, (0, 0), 2)[..., None]
A, B = np.array([170, 70, 250.]), np.array([200, 110, 255.]); fr = A * (1 - ray) + B * ray; g = np.clip(1 - r / 900, 0, 1)[..., None]; fr = fr * (1 - g * .8) + np.array([190, 245, 255.]) * g * .8
fr = np.clip(fr, 0, 255).astype(np.uint8)
cv2.ellipse(fr, (960, 1180), (1300, 250), 0, 0, 360, (205, 80, 125), -1, cv2.LINE_AA); cv2.ellipse(fr, (960, 1200), (1300, 250), 0, 0, 360, (225, 105, 150), -1, cv2.LINE_AA)
rn = np.random.default_rng(4); C6 = [(60, 210, 255), (255, 190, 60), (110, 220, 90), (255, 255, 255), (235, 90, 160)]
for i in range(70):
    x, y = int(rn.integers(0, 1920)), int(rn.integers(0, 900)); M_ = cv2.boxPoints(((x, y), (int(rn.integers(14, 30)), int(rn.integers(8, 16))), float(rn.integers(0, 180)))).astype(int); cv2.fillPoly(fr, [M_], C6[i % 5], cv2.LINE_AA)
def balloon(x, y, k, c):
    cv2.line(fr, (x, y + int(100 * k)), (x + int(20 * k), y + int(260 * k)), (255, 255, 255), 4, cv2.LINE_AA); cv2.ellipse(fr, (x, y), (int(80 * k), int(98 * k)), 0, 0, 360, c, -1, cv2.LINE_AA); cv2.ellipse(fr, (x - int(28 * k), y - int(38 * k)), (int(16 * k), int(26 * k)), 25, 0, 360, (255, 255, 255), -1, cv2.LINE_AA)
for q in ((1815, 170, 1.15, (60, 200, 255)), (1690, 330, .7, (235, 150, 40)), (1850, 450, .8, (90, 200, 80))): balloon(*q)
e = tx('elephant', 760); s = np.zeros_like(e); s[..., :3] = (78, 30, 52); s[..., 3] = e[..., 3]; blend(fr, outl(s, 13, (60, 225, 255)), 1300, 640)
q = text_spr('?', 520, color=(255, 214, 0), sw=44); blend(fr, q, 1340, 620)
blend(fr, outl(tx('monkey_call', 790), 13), 470, 665)
def line(txt, col, w, x, y):
    t = outl(text_spr(txt, 250, color=col, sw=1), 20, (110, 25, 70)); k = np.where(t[..., 3].max(1) > 0)[0]; t = t[k.min():k.max() + 1]; blend(fr, scl(t, w / t.shape[1]), x, y)
line("MONKEY'S PARTY!", (255, 255, 255), 1520, 800, 118)
cv2.imwrite('out/thumbnail_monkey_party_v2.jpg', cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
A_ = [cv2.imread(f'out/{n}.jpg') for n in ('thumbnail_peekaboo_v2', 'thumbnail_monkey_party', 'thumbnail_monkey_party_v2')]
big = cv2.resize(A_[2], (960, 540), interpolation=cv2.INTER_AREA); row = np.hstack([cv2.resize(i, (320, 180), interpolation=cv2.INTER_AREA) for i in A_]); cv2.imwrite('scratch/fx/t.jpg', np.vstack([big, row]))
