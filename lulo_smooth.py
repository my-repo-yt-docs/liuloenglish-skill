"""Smooth 3x upscale for the small Lulo cut-outs: clean outline, no white dots. smooth(path) -> BGRA"""
import cv2, numpy as np
def bleed(rgb, m):
    c = rgb.astype(np.float32) * m[..., None]; w = m.astype(np.float32); out = rgb.astype(np.float32); done = m.astype(bool)
    for s in (3, 5, 9, 17, 33, 65):
        cc = cv2.blur(c, (s, s)); ww = cv2.blur(w, (s, s)); q = (~done) & (ww > 1e-4); out[q] = (cc / np.maximum(ww, 1e-6)[..., None])[q]; done |= q
    return np.clip(out, 0, 255).astype(np.uint8)
def smooth(p, size=1100, pad=16):
    i = cv2.imread(p, -1); i = cv2.copyMakeBorder(i, 6, 6, 6, 6, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); a = i[..., 3]
    core = cv2.erode((a > 235).astype(np.uint8), np.ones((3, 3), np.uint8)); rgb = bleed(i[..., :3], core)          # drop the contaminated edge pixels
    k = size / max(i.shape[:2]); big = cv2.resize(rgb, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4)
    big = cv2.bilateralFilter(big, 9, 28, 5); bl = cv2.GaussianBlur(big, (0, 0), 2.2); big = cv2.addWeighted(big, 1.45, bl, -.45, 0)
    al = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255; al = cv2.GaussianBlur(al, (0, 0), k * .95); al = np.clip((al - .5) / .22, 0, 1); al = al * al * (3 - 2 * al)
    o = np.dstack([big, (al * 255).astype(np.uint8)]); return cv2.copyMakeBorder(o, pad, pad, pad, pad, cv2.BORDER_REPLICATE) if False else o
