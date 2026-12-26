"""replace a painted checkerboard sky with a drawn blue sky. usage: fix_sky.py src out"""
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1])[..., :3]; H, W = im.shape[:2]
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); V = hsv[..., 2]
chk = ((hsv[..., 1] < 22) & (V > 180)).astype(np.uint8)
nb, lab, st, cen = cv2.connectedComponentsWithStats(chk)
sky = np.zeros((H, W), np.uint8); grey = (V >= 190) & (V <= 225)
for i in range(1, nb):
    if st[i, 4] < 60 or cen[i, 1] > H * .7: continue
    m = lab == i; gf = grey[m].mean()
    if .2 < gf < .85: sky[m] = 1
sky = cv2.morphologyEx(sky, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); sky = cv2.dilate(sky, np.ones((3, 3), np.uint8))
y = np.linspace(0, 1, H)[:, None, None]
g = (np.array([235, 190, 110], np.float32) * (1 - y) + np.array([250, 235, 200], np.float32) * y) * np.ones((1, W, 1), np.float32)
cl = np.zeros((H, W), np.float32)
ys, xs = np.where(sky > 0); rng = np.random.default_rng(4)
for _ in range(5):
    k = rng.integers(len(xs)); cx, cy, s = xs[k], ys[k], rng.uniform(.6, 1.0)
    if cy > H * .45: continue
    for dx, dy, r in [(-60, 10, 45), (0, -10, 60), (60, 8, 48), (-20, 25, 50), (35, 25, 50)]:
        cv2.circle(cl, (int(cx + dx * s * 1.4), int(cy + dy * s * 1.4)), int(r * s * 1.4), 1, -1, cv2.LINE_AA)
cl = cv2.GaussianBlur(cl, (0, 0), 3)[..., None]; g = g * (1 - cl) + 255 * cl
m = cv2.GaussianBlur(sky.astype(np.float32), (0, 0), 1.2)[..., None]
out = cv2.resize((im * (1 - m) + g * m).astype(np.uint8), (1920, 1080), interpolation=cv2.INTER_CUBIC)
cv2.imwrite(sys.argv[2], out, [cv2.IMWRITE_JPEG_QUALITY, 93]); print(sys.argv[2], 'sky', round(float(sky.mean()), 3))
