"""Reusable transparent pictures: assets/frames3d/*.png (+ rect.json = writing area) and assets/lulo3d/*.png"""
import json, os, subprocess, cv2, numpy as np
FR = dict(notebook_pencil='note', book_open='book', sticky_pink='sticky', tv_red='tv', cloud_sky='cloud', wood_sign='wood', chalkboard='chalk'); FE = dict(cool=1, sleepy=2.6, happy=2.45, love=1.1, surprised=.6, shy=1, excited=1.12, sad=2, angry=1.05, dizzy=.4, thinking=1, idea=3.2, proud=1.2)
W, H = 1920, 1280; J = [dict(kind='shot', args=[dict(frame=v, bg=b)], prev=[0]) for v in FR.values() for b in ('#000000', '#ffffff')] + [dict(kind='shot', args=[dict(feel='thinking' if k == 'idea' else k, bg=b)], prev=[t]) for k, t in FE.items() for b in ('#000000', '#ffffff')]
json.dump(dict(tex='tex_lulo', w=W, h=H, ss=1.5, jobs=J), open('three/sh.json', 'w')); subprocess.run('mkdir -p prev; rm -f prev/*; node cap3d.mjs sh.json', shell=True, cwd='three', check=True)
os.makedirs('assets/frames3d', exist_ok=True); os.makedirs('assets/lulo3d', exist_ok=True); rect = {}; px = W / 10.8
for i, n in enumerate(list(FR) + list(FE)):
    k, w = [cv2.imread(f'three/prev/{2 * i + j:02d}.jpg').astype(np.float32) for j in (0, 1)]; a = np.clip(1 - (w - k).mean(2) / 255, 0, 1); a = np.where(a < .03, 0, np.where(a > .97, 1, a)); c = np.clip(k / np.maximum(a, .02)[..., None], 0, 255); o = np.dstack([c, a * 255]).round().astype(np.uint8); y, x = np.where(a > .1); y0, x0 = max(0, y.min() - 3), max(0, x.min() - 3); o = o[y0:y.max() + 4, x0:x.max() + 4]
    if n in FR: q = dict(tv_red=(4.75, 2.95), wood_sign=(5.5, 2.8), cloud_sky=(5.4, 2.5)).get(n, (5.3, 2.75)); rect[n] = [W / 2 - q[0] / 2 * px - x0, H / 2 - q[1] / 2 * px - y0, W / 2 + q[0] / 2 * px - x0, H / 2 + q[1] / 2 * px - y0]
    cv2.imwrite(('assets/frames3d/' if n in FR else 'assets/lulo3d/') + n + '.png', o)
json.dump(rect, open('assets/frames3d/rect.json', 'w'))
