"""three/tex_party: the friends (standing + calling), foods and cake at the size needed for 1440p"""
import cv2, json, os, glob, importlib; T = importlib.import_module('topics.lulo_party_full'); O = 'three/tex_party/'; os.makedirs(O, exist_ok=True); dim = {}
def put(n, f, h):
    im = cv2.imread(f, -1); k = min(1, h / im.shape[0]); im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); cv2.imwrite(O + n + '.png', im); dim[n] = im.shape[1] / im.shape[0]
def src(n):
    for d in ('wild_hd', 'farm_hd'):
        if os.path.exists(f'assets/{d}/{n}.png'): return f'assets/{d}/{n}.png'
for r in T.ROUNDS:
    k = r['key']; b = src(k) or src(k + '_call') or f'assets/food_hd/{k}_eat.png'; put(k, b, 800); c = src(k + '_call')
    if c and c != b: put(k + '_call', c, 800); r['call2'] = 1
    for x in ('food', 'wrong'):
        if r[x]: put('F_' + r[x], f"assets/food_hd/{r[x]}.png", 420)
put('PT_cake', 'assets/party_hd/cake.png', 600); json.dump(dim, open(O + 'dim.json', 'w')); print(len(dim))
