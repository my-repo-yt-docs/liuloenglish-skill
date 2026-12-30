"""Vertical 3D Short 'Where is Monkey?' (shell game). short3d.py jobs | prev t,t | full"""
import sys, os, json, subprocess, numpy as np, cv2, soundfile as sf, importlib
import moon as M; from moon import *
AP = M.AP; R = AP.R; SR = R.SR; VD = 'voice_short'; os.makedirs(VD, exist_ok=True)
VO = [('hide', 'k', "I'm hiding! Find me!"), ('watch', 'a', "Watch the eggs!"), ('pick', 'a', "Pick an egg!"), ('cow', 'k', "Oh no! It's a cow!"), ('lion', 'k', "Oh no! It's a lion!"), ('last', 'a', "One more egg!"), ('boo', 'k', "Peekaboo! It's me!"), ('found', 'a', "You found Monkey!"), ('party', 'k', "Come to my party!")]
nm = lambda z: ''.join(c for c in z.lower() if c.isalpha()); D = {}
for k, r, x in VO:
    f = f'{VD}/{k}.wav'
    if not os.path.exists(f):
        best = None
        for sp in ((.95,) if r == 'a' else (1.0, .92, .85, 1.08)):
            a = AP.level_voice(AP.say(x, sp)) if r == 'a' else AP.kid(x, sp); h = AP.heard(a); best = best or (a, h)
            if nm(h) == nm(x): best = (a, h); break
        sf.write(f, best[0], 24000); print('OK ' if nm(best[1]) == nm(x) else 'CHECK', k, x, '|', best[1])
    D[k] = sf.read(f)[0].astype(np.float32)
CNT = [sf.read(f'voice_veh/vn{j}.wav')[0].astype(np.float32) for j in (3, 2, 1)]
F = importlib.import_module('topics.animal_party_full'); rd = {r['key']: r for r in F.ROUNDS}
tl = AP.TL(); fx = lambda a, at, v=1: tl.clip(a, at=at, vol=v, kind='sfx'); say_ = lambda k, at: (tl.clip(D[k], at=at), at + len(D[k]) / SR)[1]
fx(real('e_boing1', .5), .02); e = say_('hide', .15); close = e + .1; fx(sfx_pop(), close + .24)
tw = close + .4; e = say_('watch', tw); t = tw + .55; SW = []
for (a, b), d in zip([(1, 2), (0, 1), (0, 2), (1, 2), (0, 1), (0, 2), (1, 2), (0, 1)], (.72, .62, .55, .5, .45, .42, .4, .4)): SW.append(dict(a=a, b=b, t=t, d=d)); fx(sfx_whoosh(), t, .55); t += d + .03
p = [0, 1, 2]
for w in SW: i, j = p.index(w['a']), p.index(w['b']); p[i], p[j] = w['b'], w['a']
think = t + .1; e = say_('pick', think); c0 = e + .25
for j in range(3): tl.clip(CNT[j], at=c0 + j); fx(sfx_tick(), c0 + j, .8)
p1 = c0 + 3 + .35; fx(real('e_crack2', .4, .4), p1 - .8); fx(real('e_crack1', .6, 1.2), p1 - .05); fx(sfx_pop(), p1, .8); moo = AP.asound(rd['cow'], 1.25); tl.clip(moo, at=p1 + .1, kind='inst'); c1 = [p1 + .1, p1 + .1 + len(moo) / SR]
e = say_('cow', c1[1]); p2 = e + 1.0; fx(real('e_crack2', .4, .4), p2 - .8); fx(real('e_crack1', .6, 1.2), p2 - .05); fx(sfx_pop(), p2, .8); ro = AP.asound(rd['lion'], 1.25); tl.clip(ro, at=p2 + .1, kind='inst'); c2 = [p2 + .1, p2 + .1 + len(ro) / SR]
e = say_('lion', c2[1]); e = say_('last', e + .1); p3 = e + .55; fx(real('e_crack2', .4, .4), p3 - .8); fx(real('e_crack1', .6, 1.2), p3 - .05); fx(sfx_pop(), p3, 1); fx(real('p_horn', .35), p3 + .05); fx(real('kids_woah', .4, 1.5, .4), p3 + .1); fx(real('sparkle', .3), p3 + .2)
b0 = p3 + .2; e = say_('boo', b0); tf = e + .15; e = say_('found', tf); fx(real('cheer_applause', .35, 2.4, .5), tf); tp = e + .12; e = say_('party', tp); tl.t = e + .55; DUR = tl.t
wr = [i for i in range(3) if i != 1]; order = [*wr, 1]
Eg = dict(place='park', cols=['#ff4d8d', '#ffd93d', '#8a5bff'], swaps=SW, close=close, think=think, pop=[p1, p2, p3], order=order, wrong=[dict(key='cow', h=1.95, c=c1), dict(key='lion', h=2.15, c=c2)])
W_, H_ = 1080, 1920; R.W, R.H = W_, H_
FIN = {i: p[i] for i in range(3)}; print('dur', round(DUR, 2), 'pops', p1, p2, p3, 'monkey slot', p[1])
def two(l1, l2, z, seed=1): return [fword_spr(l1, z, seed), fword_spr(l2, z, seed + 3)]
TI = two('WHERE IS', 'MONKEY?', 165)
def over(fr, t):
    B = lambda s, x, y, t0, d=.3: blend(fr, scl(s, pop(t, t0, d)) if t < t0 + d else s, x, y)
    if t < p3:
        for j, s in enumerate(TI): blend(fr, s, 540, 255 + 150 * j)
    if tw <= t < think: B(badge('Watch the eggs!', (57, 73, 171), 74), 540, TOPY, tw)
    elif think <= t < p1:
        for j in range(3): B(badge(str(j + 1), ((211, 47, 47), (46, 125, 50), (57, 73, 171))[j], 84), NX[j], TOPY, think + .1 * j)
        if t >= c0 and int(t - c0) < 3: n = int(t - c0); u = t - c0 - n; B(scl(fword_spr(str(3 - n), 300, 2 - n), 1.0), 215, FOOT + 190, c0 + n, .22)
    for w, ok, c, x, col in ((c1, 'Cow', 'MOO!', 0, (211, 47, 47)), (c2, 'Lion', 'ROAR!', 1, (230, 81, 0))):
        if w[0] <= t < (p2 - .9 if x == 0 else p3 - 1.0):
            sx = NX[p[order[x]]]
            if t >= w[1]: B(badge(ok, col, 80), sx, TOPY + 25, w[1])
            if t < w[1]: s = AP.call_bubble(c, col, 150 if x == 0 else 130, 1, -1); blend(fr, scl(s, pop(t, w[0], .25)), min(max(sx, s.shape[1] / 2 + 20), W_ - s.shape[1] / 2 - 20), TOPY - 25)
    if t >= p3:
        B(fword_spr('PEEKABOO!' if t < tf else 'YOU FOUND ME!', 165 if t < tf else 118, 2), 540, 290, b0 if t < tf else tf)
        if t >= tp: B(badge("Come to Monkey's party!", (211, 47, 47), 70), 540, 440, tp)
def comp(im, t): fr = im.copy(); over(fr, t); return fr
# egg numbers sit above the three places (projection of x = -2.3, 0, 2.3)
def proj(x, y, z, c=(0, 5.6, 13.2), l=(0, 1.45, 0), f=50):
    c = np.array(c); d = np.array(l) - c; d = d / np.linalg.norm(d); rt = np.cross(d, [0, 1, 0]); rt /= np.linalg.norm(rt); u = np.cross(rt, d); v = np.array([x, y, z]) - c; k = 960 / math.tan(math.radians(f / 2)) / (v @ d); return 540 + (v @ rt) * k, 960 - (v @ u) * k
NX = [proj(x, 1.4, 0)[0] for x in (-2.3, 0, 2.3)]; TOPY = proj(0, 2.9, 0)[1] - 65; FOOT = proj(0, 0, .3)[1] + 55
if __name__ == '__main__':
    mode = sys.argv[1]; J = dict(kind='shell3', args=[Eg], out='short/monkey.mp4', dur=DUR)
    if mode == 'prev':
        ts = [float(x) for x in sys.argv[2].split(',')]; json.dump(dict(tex='tex_short', w=W_, h=H_, jobs=[dict(J, prev=ts)]), open('three/s1.json', 'w')); subprocess.run('rm -f prev/*; node cap3d.mjs s1.json', shell=True, cwd='three')
        o = [cv2.resize(comp(cv2.imread(f'three/prev/{i:02d}.jpg'), t), (360, 640), interpolation=cv2.INTER_AREA) for i, t in enumerate(ts)]
        while len(o) % 5: o.append(o[0] * 0)
        cv2.imwrite('scratch/fix/s.jpg', np.vstack([np.hstack(o[i:i + 5]) for i in range(0, len(o), 5)])); sys.exit()
    json.dump(dict(tex='tex_short', w=W_, h=H_, jobs=[J]), open('three/s1.json', 'w')); subprocess.run(['node', 'cap3d.mjs', 's1.json'], cwd='three', check=True)
    class CT: MUSIC = 'party'; MUSIC_VOL = .3
    R.CUR_T = CT; R.mix(tl, 'out/short.wav', 31); c = cv2.VideoCapture('three/short/monkey.mp4'); O = 'out/Short_Where_Is_Monkey.mp4'
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-', '-i', 'out/short.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-shortest', '-movflags', '+faststart', O], stdin=subprocess.PIPE); i = 0
    while True:
        ok, im = c.read()
        if not ok: break
        pr.stdin.write(comp(im, i / 30).tobytes()); i += 1
    pr.stdin.close(); assert pr.wait() == 0; print('DONE', i)
