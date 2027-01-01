"""Sea animals thumbnails: A = dark giant with "?", B = the whale itself"""
import sys; from animal_party import *
def go(src, out, q):
    f = cv2.resize(cv2.imread(src), (1920, 1080))
    if q: m = fword_spr('?', 560, 1).copy(); z = (m[..., 1] > 110) & (m[..., 3] > 0); m[z, :3] = (40, 230, 255); blend(f, rot(m, -6, pivot_top=False), 1210, 400)
    w = fword_spr('SEA ANIMALS!', 235, 3).copy(); z = (w[..., :3].max(2) > 120) & (w[..., 3] > 0); w[z, :3] = (70, 235, 255); blend(f, w, 960, 955)
    h = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(np.float32); h[..., 1] = np.clip(h[..., 1] * 1.1, 0, 255); f = cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR); cv2.imwrite(out, cv2.resize(f, (1280, 720), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 94])
go('/tmp/ts0.jpg', 'out/thumbnail_sea_A.jpg', 1); go('/tmp/ts1.jpg', 'out/thumbnail_sea_B.jpg', 0)
