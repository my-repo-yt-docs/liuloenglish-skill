"""farm friends (red scarves) -> puffy meshes three/tex_gar/pa_<name>_1.png + entries in three/doctor_rig.json (makeActor)"""
import json, shutil, numpy as np, cv2, puff_rig as PR
J = json.load(open('three/doctor_rig.json'))
for n in ['cow', 'pig', 'horse', 'sheep', 'goat', 'donkey', 'duck', 'bunny', 'dog', 'hen']:
    a = cv2.imread(f'three/tex_party/{"rabbit" if n == "bunny" else n}.png', -1); al = a[..., 3].astype(np.float32) / 255; ys, xs = np.where(al > .5); a = a[max(0, ys.min() - 4):ys.max() + 5, max(0, xs.min() - 4):xs.max() + 5]; al = a[..., 3].astype(np.float32) / 255; h, w = al.shape; hh = h - 8
    big = cv2.resize(a, None, fx=1.3, fy=1.3, interpolation=cv2.INTER_CUBIC); cv2.imwrite(f'three/tex_gar/pa_{n}_1.png', big)
    s = 400 / h; rgb = cv2.resize(a[..., :3], None, fx=s, fy=s, interpolation=cv2.INTER_AREA).astype(np.float32); A = cv2.resize(al, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); Z, X, Y, ny = PR.depth(rgb, A, 120)
    p = dict(nx=120, ny=ny, w=round(w / hh, 4), h=round(h / hh, 4), x=0.0, y=round((h / 2 - 4) / hh, 4), z=PR.b(Z)); J[n] = dict(sore=[0, .5], p=[p, p]); print(n, p['w'], ny)
json.dump(J, open('three/doctor_rig.json', 'w')); shutil.copy('three/tex_party/dim.json', 'three/tex_gar/dim.json')
