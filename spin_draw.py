"""the same moving parts for the 2D scenes: draw(key, angle) -> BGRA picture"""
import cv2, json, os, numpy as np
P = os.path.dirname(os.path.abspath(__file__)) + '/three/'; SP = json.load(open(P + 'spin.json')); C = {}
def rd(n, d='tex_spin/'): C.setdefault(n, cv2.imread(P + d + n + '.png', -1) if os.path.exists(P + d + n + '.png') else None); return C[n]
def lay(a, b):
    A = b[..., 3:].astype(np.float32) / 255; o = a[..., 3:].astype(np.float32) / 255; al = A + o * (1 - A); c = (b[..., :3] * A + a[..., :3] * o * (1 - A)) / np.maximum(al, 1e-4); return np.concatenate([c, al * 255], 2).round().clip(0, 255).astype(np.uint8)
def draw(k, ang):
    im = rd(k + '_base'); im = rd(k, 'tex_lulo/') if im is None else im
    if k not in SP: return im
    for s in SP[k]:
        a = -ang * s['sp']; t = rd(s['img']); R = t.shape[0] / 2; r = s.get('rot', 0); c, n = np.cos(a), np.sin(a); M = np.array([[np.cos(r), -np.sin(r)], [np.sin(r), np.cos(r)]]) @ np.diag([s['rx'] / R, s['ry'] / R]) @ np.array([[c, -n], [n, c]]); M = np.hstack([M, (np.array([[s['cx']], [s['cy']]]) - M @ np.array([[R], [R]]))]); im = lay(im, cv2.warpAffine(t, M, im.shape[1::-1], flags=cv2.INTER_AREA))
    o = rd(k + '_over'); return im if o is None else lay(im, o)
if __name__ == '__main__':
    T = []
    for k in SP:
        for a in (0, .35, .8):
            q = draw(k, a); A = q[..., 3:] / 255.; b = (q[..., :3] * A + np.array([200, 235, 205]) * (1 - A)).astype(np.uint8); T.append(cv2.resize(b, (480, int(480 * b.shape[0] / b.shape[1])), interpolation=cv2.INTER_AREA)[:360]); T[-1] = np.vstack([T[-1], np.zeros((360 - len(T[-1]), 480, 3), np.uint8)])
    cv2.imwrite('/tmp/sp.jpg', np.vstack([np.hstack(T[i:i + 6]) for i in range(0, len(T), 6)]))
