"""cut a user PNG (already transparent) into assets/wild_hd/<name>.png. usage: cut_wild.py <upload> <name> ..."""
import sys, cv2, numpy as np
for src, name in zip(sys.argv[1::2], sys.argv[2::2]):
    o = cv2.imread(src, -1)
    if o.shape[2] == 3: raise SystemExit(f'{src} has no alpha')
    a = np.clip((o[..., 3].astype(np.float32) - 110) / 120, 0, 1)
    nb, lab, st, _ = cv2.connectedComponentsWithStats((a > .5).astype(np.uint8))
    big = st[1:, 4].max(); keep = np.isin(lab, [i for i in range(1, nb) if st[i, 4] > big * .03]).astype(np.uint8)
    a *= cv2.dilate(keep, np.ones((7, 7), np.uint8)); o[..., 3] = (a * 255).astype(np.uint8)
    ys, xs = np.where(o[..., 3] > 20); o = o[max(0, ys.min() - 6):ys.max() + 7, max(0, xs.min() - 6):xs.max() + 7]
    cv2.imwrite(f'assets/wild_hd/{name}.png', o); print(name, o.shape[:2], 'components kept', int(keep.max()) and len(np.unique(lab[keep > 0])))
