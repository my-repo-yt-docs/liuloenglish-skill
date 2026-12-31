import cv2, numpy as np
from thumb_moon_full import outl
def tx(n, h, a=0):
    s = cv2.imread(f'three/tex_full/{n}.png', -1); s = s[:, ::-1].copy() if n in ('cow', 'pig') else s; s = cv2.resize(s, None, fx=h / s.shape[0], fy=h / s.shape[0], interpolation=cv2.INTER_AREA if h < s.shape[0] else cv2.INTER_CUBIC)
    if a: H_, W_ = s.shape[:2]; d = int(np.hypot(H_, W_)) + 4; c = np.zeros((d, d, 4), np.uint8); y, x = (d - H_) // 2, (d - W_) // 2; c[y:y + H_, x:x + W_] = s; s = cv2.warpAffine(c, cv2.getRotationMatrix2D((d / 2, d / 2), a, 1), (d, d), flags=cv2.INTER_CUBIC)
    return outl(s, 11)
