"""closes the engine of rocket_off (the flame was cut out): dark round opening with a metal rim"""
import cv2, numpy as np, math
P = 'three/tex_moon/rocket_off.png'; s = cv2.imread(P, -1); H, W = s.shape[:2]; Z = 4
A, B = np.array([352., 345.]), np.array([452., 543.]); c = (A + B) / 2; d = (B - A) / np.linalg.norm(B - A); n = np.array([d[1], -d[0]]); L = np.linalg.norm(B - A) / 2; ang = math.degrees(math.atan2(d[1], d[0]))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u = (xx - c[0]) * d[0] + (yy - c[1]) * d[1]; v = (xx - c[0]) * n[0] + (yy - c[1]) * n[1]   # v>0 = towards the body
def ell(a, b): m = np.zeros((H * Z, W * Z), np.uint8); cv2.ellipse(m, (int(c[0] * Z), int(c[1] * Z)), (int(a * Z), int(b * Z)), ang, 0, 360, 255, -1, cv2.LINE_AA); return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
near = (np.abs(u) < L + 14) & (v < 0) & (v > -120); f = s.astype(np.float32); f[near, 3] = 0
for a, b, col in ((L + 5, 52, (22, 18, 20)), (L - 2, 45, (196, 176, 168)), (L - 11, 37, (22, 18, 20)), (L - 15, 34, (66, 46, 44))):
    m = ell(a, b); f[..., :3] = f[..., :3] * (1 - m) + np.array(col, np.float32) * m; f[..., 3:] = np.maximum(f[..., 3:], m * 255)
out = np.clip(f, 0, 255).astype(np.uint8); cv2.imwrite(P, out)
ys, xs = np.where(out[..., 3] > 100); X = (xs - W / 2) / H; Y = (H - ys) / H; print('lowest after tilt', (X * math.sin(.92) + Y * math.cos(.92)).min(), 'centre x', ((X * math.cos(.92) - Y * math.sin(.92)).min() + (X * math.cos(.92) - Y * math.sin(.92)).max()) / 2)
a = out[..., 3:] / 255.; b = (out[..., :3] * a + np.array([200, 160, 160]) * (1 - a)).astype(np.uint8); cv2.imwrite('scratch/fix/ro.jpg', cv2.warpAffine(b, cv2.getRotationMatrix2D((550, 400), 52.7, .8), (1100, 727), borderValue=(200, 160, 160)))
