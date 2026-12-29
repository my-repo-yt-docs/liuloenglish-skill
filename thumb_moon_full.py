"""Thumbnail 'Monkey's Trip to the Moon': night space, giant moon on the right, huge rocket with Monkey crossing the picture, short title at the left, vehicles below."""
from animal_party import *
import animal_party as AP, party
import sys
def tx(n, h): s = cv2.imread(f'three/tex_moon/{n}.png', -1); return cv2.resize(s, None, fx=h / s.shape[0], fy=h / s.shape[0], interpolation=cv2.INTER_AREA)
def outl(s, w=9, c=(255, 255, 255)):
    p = cv2.copyMakeBorder(s, w * 2, w * 2, w * 2, w * 2, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); a = cv2.dilate(p[..., 3], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * w + 1,) * 2)); o = np.zeros_like(p); o[..., :3] = c; o[..., 3] = a; k = p[..., 3:] / 255.; o[..., :3] = (o[..., :3] * (1 - k) + p[..., :3] * k).astype(np.uint8); return o
yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32); u = (yy / 1080)[..., None]; fr = np.array([110, 24, 40]) * (1 - u) + np.array([215, 70, 150]) * u
d = np.hypot(xx - 1500, yy - 430); fr = fr + np.array([120, 190, 230]) * (np.clip(1 - (d - 430) / 520, 0, 1) ** 2 * .75)[..., None]; fr = np.clip(fr, 0, 255).astype(np.uint8)
rn = np.random.default_rng(5)
for _ in range(90): cv2.circle(fr, (int(rn.integers(0, 1920)), int(rn.integers(0, 1000))), int(rn.integers(2, 6)), (255, 250, 235), -1, cv2.LINE_AA)
cv2.circle(fr, (1500, 430), 470, (150, 235, 255), -1, cv2.LINE_AA)
for x, y, r in ((1720, 250, 70), (1800, 520, 90), (1330, 170, 48), (1640, 740, 75), (1240, 640, 55), (1510, 60, 40), (1880, 330, 40)):
    cv2.circle(fr, (x, y), r, (105, 200, 235), -1, cv2.LINE_AA); cv2.circle(fr, (x + r // 9, y + r // 9), int(r * .86), (125, 215, 246), -1, cv2.LINE_AA)
m = tx('rocket_m', 940); print(m.shape); blend(fr, outl(m, 12), 1130, 520)
blend(fr, outl(tx('L_cheer', 290), 8), 1740, 590)
for n, h, x, y in (('fire_truck', 270, 225, 915), ('police_car', 235, 580, 935), ('helicopter', 210, 1440, 935)): blend(fr, outl(tx(n, h), 9), x, y)
for w, y, W_ in (("TO THE", 135, 640), ("MOON!", 390, 800)):
    t = fword_spr(w, 220, 1) if y < 200 else text_spr(w, 300, color=(255, 214, 0), sw=34); blend(fr, scl(t, W_ / t.shape[1]), 60 + W_ // 2, y)
b = party.badge('15 VEHICLES', (211, 47, 47), 78); blend(fr, b, 70 + b.shape[1] // 2, 635)
cv2.imwrite('out/thumbnail_moon.jpg', cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
