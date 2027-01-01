"""Monkey's Trip to the Moon. python3 moon.py topics.moon_demo out/name jobs|prev t,t|full"""
import sys, os, math, json, subprocess, importlib, numpy as np, cv2, soundfile as sf
from animal_party import *
import animal_party as AP, lib_vehicle as LVE
from lib_instr import xylo, _place
VS = {}
def vsound(k, long=False):
    if k == 'ice_cream_truck': m = [0, 4, 7, 4, 9, 7, 4, 7, 12] if long else [0, 4, 7, 4, 9, 7]; x = _place([(i * .24, xylo(12 + n) + 0) for i, n in enumerate(m)])
    elif k == 'submarine':
        n = 3 if long else 2; x = np.zeros(int((n * 1.05 + .5) * SR)); t = np.arange(int(1.2 * SR)) / SR; p = (np.sin(2 * np.pi * 1180 * t) + .35 * np.sin(2 * np.pi * 2360 * t)) * np.exp(-t * 3.6) * np.minimum(1, t / .004)
        for i in range(n): a = int(i * 1.05 * SR); q = p[:len(x) - a]; x[a:a + len(q)] += q; b = a + int(.16 * SR); q = p[:max(0, len(x) - b)] * .35; x[b:b + len(q)] += q
    elif k == 'rocket':
        d = 5.0 if long else 2.3; t = np.arange(int(d * SR)) / SR; r = np.random.default_rng(4).normal(size=len(t)); lo = np.convolve(r, np.ones(60) / 60, 'same') * 7; hi = (r - np.convolve(r, np.ones(5) / 5, 'same')) * .5; sw = np.sin(np.pi * np.clip(t / d, 0, 1)) ** .5; x = (lo * .75 + hi * (.25 + .5 * t / d) + .5 * np.sin(2 * np.pi * (55 + 40 * t / d) * t)) * sw
    elif k == 'bicycle':
        t = np.arange(int(.7 * SR)) / SR; q = (np.sin(2 * np.pi * 2350 * t) + .6 * np.sin(2 * np.pi * 3130 * t) + .3 * np.sin(2 * np.pi * 4700 * t)) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 17 * t))) * np.exp(-t * 3.2); x = np.tile(q, 3 if long else 2)
    elif k == 'car': q = LVE.samp('car_horn', 0, 3.4); a = int(np.argmax(np.abs(q) > .15 * np.abs(q).max())); q = q[a:a + int(1.6 * SR)]; x = np.concatenate([q, np.zeros(int(.1 * SR))])
    elif k == 'bus':
        t = np.arange(int(.42 * SR)) / SR; q = sum(np.tanh(2.2 * np.sin(2 * np.pi * f * t)) for f in (294, 370, 440)) * np.minimum(1, t / .02) * np.minimum(1, (.42 - t) / .05); g = np.zeros(int(.13 * SR)); x = np.concatenate([q, g, q, g] + ([q] if long else []))
    elif k in ('motorcycle', 'tractor'):
        d = 3.4 if long else 2.0; t = np.arange(int(d * SR)) / SR; rn = np.random.default_rng(7).normal(size=len(t)); nz = np.convolve(rn, np.ones(9) / 9, 'same'); env = np.minimum(1, t / .05) * np.minimum(1, (d - t) / .2)
        if k == 'motorcycle': u = (t % (d / 2)) / (d / 2); f = 42 + 95 * np.sin(np.pi * u) ** 1.4; ph = np.cumsum(f) / SR; x = np.tanh(2.5 * (2 * (ph % 1) - 1 + .5 * (2 * ((ph * 2) % 1) - 1) + nz * .8 * (ph % 1 < .3))) * env
        else: ph = (t * 6.6) % 1; x = (np.sin(2 * np.pi * 78 * t) * 1.2 + nz * 2.2 + .5 * np.sin(2 * np.pi * 156 * t)) * np.exp(-ph * 6.5) * env
    elif k == 'police_car': x = LVE.siren(3.6 if long else 2.3, 620, 1450, 1.7)
    elif k == 'ambulance': d = 3.6 if long else 2.4; t = np.arange(int(d * SR)) / SR; ph = 2 * np.pi * np.cumsum(np.where((t % 1.2) < .6, 960, 760)) / SR; x = (np.sin(ph) + .35 * np.sin(2 * ph) + .2 * np.sin(3 * ph)) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .15)
    elif k == 'fire_truck': x = LVE.siren(4.0 if long else 2.6)
    elif k in ('train', 'airplane'): x = LVE.sound(k, long)
    elif k == 'boat':
        t = np.arange(int(.85 * SR)) / SR; q = sum(np.sin(2 * np.pi * f * h * t) / h ** 1.2 for f in (174, 220, 261) for h in (1, 2, 3, 4)) * np.minimum(1, t / .06) * np.minimum(1, (.85 - t) / .14); g = np.zeros(int(.2 * SR)); x = np.concatenate([q, g, q] + ([g, q] if long else []))
    elif k == 'helicopter': d = 3.6 if long else 2.2; t = np.arange(int(d * SR)) / SR; rn = np.random.default_rng(9).normal(size=len(t)); ph = (t * 11.5) % 1; x = (np.convolve(rn, np.ones(25) / 25, 'same') * 4 + .8 * np.sin(2 * np.pi * 95 * t)) * (np.exp(-ph * 5) + .12) * np.minimum(1, t / .15) * np.minimum(1, (d - t) / .25)
    return np.asarray(x).astype(np.float32)
HKF = json.load(open('three/hk.json'))
from frames import IMG_FRAMES
import glob
F3D = {os.path.basename(f)[:-4]: cv2.imread(f, -1) for f in glob.glob('assets/frames3d/*.png')}; RECT3 = json.load(open('assets/frames3d/rect.json')) if F3D else {}
def tight(q):
    y, x = np.where(q[..., 3] > 60); return q[y.min():y.max() + 1, x.min():x.max() + 1]
def word_frame(fr, kind, word, ci, cx, cy, fw, sc=1., alpha=1.):
    """user's frame with the word as large as possible; long names go on two lines"""
    if fw * sc < 80 or alpha <= .01: return
    f = F3D[kind] if L3 else SPR['FR_' + kind]; k = fw * sc / f.shape[1]; fs = cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); cy = max(cy, f.shape[0] * fw / f.shape[1] / 2 + 10); blend(fr, fs, cx, cy, alpha)
    x0, y0, x1, y1 = RECT3[kind] if L3 else IMG_FRAMES[kind]; bw, bh = (x1 - x0) * k * 1.04, (y1 - y0) * k * .86; mx = cx - fs.shape[1] / 2 + (x0 + x1) / 2 * k; my = cy - fs.shape[0] / 2 + (y0 + y1) / 2 * k; ws = word.split(); best = None
    for n in range(1, min(2, len(ws)) + 1):
        for c in ([len(ws)] if n == 1 else range(1, len(ws))):
            L = [' '.join(ws[:c])] + ([' '.join(ws[c:])] if n == 2 else []); S = [tight(fword_spr(l, 200, ci + j * 3)) for j, l in enumerate(L)]; z = min(bw / max(q.shape[1] for q in S), bh / (sum(q.shape[0] for q in S) * (1.06 if n == 2 else 1)), 1.6)
            if best is None or z > best[0]: best = (z, S)
    z, S = best; H_ = [q.shape[0] * z * (1.05 if len(S) == 2 else 1) for q in S]; y = my - sum(H_) / 2
    for q, h in zip(S, H_): blend(fr, cv2.resize(q, None, fx=z, fy=z, interpolation=cv2.INTER_AREA), mx, y + h / 2, alpha); y += h
L3 = 0; ROLE = {}; TEXT = {}; HOST = 'a'       # HOST: which voice is Lulo ('k' = child's voice; then 'a' is the narrator)
#       # L3: the real 3D Lulo leads the video (topics.lulo_moon); ROLE: who says which line
def envelope(s):
    n = int((s.t1 - s.t0 + .5) * 30); e = np.zeros(n)
    for l in list(s.L) + getattr(s, 'xl', []):
        a = R.VOICE.get(TEXT.get((l[2], l[3])))
        if l[2] != HOST or a is None: continue
        for i in range(int(len(a) / SR * 30)):
            j = int((l[0] - s.t0) * 30) + i
            if j < n: e[j] = float(np.sqrt(np.mean(a[int(i * SR / 30):int((i + 1) * SR / 30)] ** 2)))
    m = np.percentile(e[e > .01], 85) if (e > .01).any() else 1; e = np.convolve(np.clip(e / m, 0, 1), [.25, .5, .25], 'same'); return [round(float(x), 2) for x in e]
class S3(AS):
    """a three.js scene with 2D speech bubbles on top"""
    def go(s, kind, E, name):
        s.t1 = s.tl.t
        if L3: s.l3 = 1; s.host = HOST; E.update(l3=1, env=envelope(s))
        s.c = AP.job(kind, [E], s.t1 - s.t0, name)
    def rel(s, *a): return [round(x - s.t0, 3) for x in a]
    def says(s): return [[*s.rel(l[0], l[1]), ('a' if l[2] == HOST else 'k')] for l in s.L]
    def draw(s, fr, t): im, p = s.c.at(t); fr[:] = im; s.over(fr, t + s.t0); bub3(s, fr, t + s.t0, p)
    def over(s, fr, T): pass
class MCold(S3):
    def __init__(s, tl, T):
        super().__init__(tl); tl.clip(real('p_horn', .3), at=.05, kind='sfx'); [s.line(k, r, x, .25) for k, r, x in T.COLD]; tl.wait(.4); s.go('moonCold', dict(say=s.says()), 'cold')
class MTease(S3):
    """0-3 s: the launch itself (footage of ride_rocket) + the wish, so the goal is clear at once"""
    def __init__(s, tl, T, off=3.55, d=3.3):
        super().__init__(tl); s.off = off; s.c = AP.Clip3D(AP.DIR3 + 'ride_rocket.mp4'); tl.clip(LI.level(vsound('rocket', True), .13), at=0, kind='sfx'); tl.clip(real('p_horn', .3), at=.02, kind='sfx'); tl.t = .35; s.line('m0', T.COLD[0][1], T.COLD[0][2], 0, False); tl.t = max(tl.t, d); s.t1 = tl.t
    def draw(s, fr, t):
        im, _ = s.c.at(t + s.off); fr[:] = im
        blend(fr, scl(fword_spr('TO THE MOON!', 130, 1), min(1, .75 + t * 1.6)), 1230, 985)
class MEgg(S3):
    def __init__(s, tl, r, i, n, tot):
        super().__init__(tl); s.r, s.i, s.n, s.tot = r, i, n, tot; k = r['key']; L = r['lines']; q = lambda a, ro, gap, b=True: s.line(f'{k}_{a}', ROLE.get(a, ro), L[a], gap, b); fx = lambda a, at, v=1: tl.clip(a, at=at, vol=v, kind='sfx')
        s.fast = f = r.get('fast', 0)
        [fx(real('e_boing1', g), s.t0 + d) for d, g in ((.38, .5), (.78, .3), (.96, .2))]
        if f == 1: s.quick(tl, r, q, fx, k); s.finish(r, k); return
        tl.wait(.55 if f else 1.0); q('ask', 'a', .1); snd = LI.level(vsound(k)); hint = LI.muffled(vsound(k), times=1); s.th = tl.clip(hint, .2, kind='inst'); s.hd = len(hint) / SR
        q('guess', 'k', .1); tl.wait(.1 if f else .4); c0 = tl.t; s.tn = [c0 + j for j in range(3)]; [tl.clip(V(f'vn{j+1}'), at=x) for j, x in enumerate(s.tn)]; [fx(real('e_crack2', .35 + .1 * j, .5), x + .42) for j, x in enumerate(s.tn)]
        s.tp = tl.t = c0 + 3; fx(real('e_crack1', .6, 1.2), s.tp); fx(sfx_pop(), s.tp + .15, .7); fx(real('kids_woah', .3, 1.5, .4), s.tp + .3); fx(real('sparkle', .3), s.tp + .4)
        q('rev', 'a', .7); s.tc = tl.clip(snd, .05, kind='inst'); s.sd = len(snd) / SR; q('wow', 'k', .05); s.ts = q('say', 'a', .35 if f else .6, False); q('rep', 'k', .5 if f else .8, False); q('rep2', 'k', .5 if f else .9, False); s.te = tl.t; tl.wait(.45); s.finish(r, k)
    def quick(s, tl, r, q, fx, k):
        """first egg: opens about 3 s after it lands, no counting"""
        tl.wait(.4); q('ask', 'a', 0); hint = LI.muffled(LI.level(vsound(k)), times=1)[:int(1.15 * SR)]; s.th = tl.clip(hint, .02, kind='inst'); s.hd = len(hint) / SR; s.tn = [s.th - .25 + .4 * j for j in range(3)]; [fx(real('e_crack2', .35 + .1 * j, .4), x + .42) for j, x in enumerate(s.tn)]
        s.tp = tl.t = s.th + 1.2; fx(real('e_crack1', .6, 1.2), s.tp); fx(sfx_pop(), s.tp + .15, .7); fx(real('kids_woah', .3, 1.5, .4), s.tp + .2); fx(real('sparkle', .3), s.tp + .3); snd = LI.level(vsound(k))
        q('rev', 'a', .4); s.tc = tl.clip(snd, .02, kind='inst'); s.sd = len(snd) / SR; q('wow', 'k', .02); s.ts = q('say', 'a', .3, False); q('rep', 'k', .45, False); q('rep2', 'k', .4, False); s.te = tl.t; tl.wait(.3)
    def finish(s, r, k):
        s.go('egg2' if 'theme' in r else 'egg', dict(key=k, lift=.12 if r['place'] == 'cloud' else 0, place=r['place'], cols=r['cols'], h=r['h'], snd=s.rel(s.th, s.th + s.hd), n=s.rel(*s.tn), pop=s.rel(s.tp)[0], calls=[s.rel(s.tc, s.tc + s.sd)], say=s.says()), f'egg_{k}')
    def over(s, fr, T):
        cur = max([j for j, x in enumerate(s.tn) if T >= x], default=-1)
        if cur >= 0 and T < s.tp and s.fast != 1: blend(fr, scl(R.circle_spr(88, NUMCOL[cur * 3], str(cur + 1)), pop(T, s.tn[cur], .3)), 960, 165)
        if s.tp <= T < s.tp + .7: blend(fr, scl(fword_spr('CRACK!', 150, 2), back(min(1, (T - s.tp) / .3))), 960, 170)
        e0 = T < (s.tp if s.fast == 1 else s.tn[0]); c = s.th if e0 else s.tc; d = s.hd if e0 else s.sd
        if c <= T < c + d: blend(fr, rot(scl(call_bubble(s.r['call'], NUMCOL[(s.i * 4) % 10], min(120, 1150 // len(s.r['call'])), s.i), back(min(1, (T - c) / .3)) * (1 + .04 * math.sin(T * 14))), 3 * math.sin(T * 10), pivot_top=False), 1250, 300)
        if s.ts <= T < s.te + .3: word_frame(fr, (('notebook_pencil', 'tv_red', 'cloud_sky', 'wood_sign', 'chalkboard', 'sticky_pink', 'book_open')[s.i % 7] if L3 else ('tv_red' if len(s.r['word']) <= 4 and s.i % 2 else ('notebook_pencil', 'wood_sign', 'chalkboard')[s.i % 3])), s.r['word'], s.i, 960, 195, 640, pop(T, s.ts), 1 if T < s.te else 1 - (T - s.te) / .3)
        blend(fr, badge(f'Egg {s.i + 1}/{s.tot}', (230, 81, 0), 44), 165, 72)
class MRide(S3):
    def __init__(s, tl, r, i):
        super().__init__(tl); s.r, s.i = r, i; s.avoid = 1; k = r['key']; L = r['lines']; s.bdy = -105 if k == 'ice_cream_truck' else 0; q = lambda a, ro, gap, b=True: s.line(f'{k}_{a}', ROLE.get(a, ro), L[a], gap, b); tl.clip(sfx_whoosh(), at=tl.t, vol=.4, kind='sfx'); E = dict(key=k)
        if r.get('mx') is not None and r['ride'] not in ('rideRocket', 'rideSea'): s.bdy = 0; E.update(theme=r['theme'], mx=r['mx'], hk=HKF.get(k + '_m', 1), **r['opt'])
        if r['ride'] == 'rideRocket':
            c0 = tl.t + .5; s.tn = [c0 + j for j in range(3)]; [tl.clip(V(v), at=x) for v, x in zip(('vn3', 'vn2', 'vn1'), s.tn)]; [tl.clip(sfx_tick(), at=x, vol=.6, kind='sfx') for x in s.tn]; s.tb = tl.t = c0 + 3; tl.clip(LI.level(vsound(k, True), .15), at=s.tb - .5, kind='sfx'); q('go', 'k', 0, False); tl.t = s.tb + 2.6; q('nope', 'k', 0); tl.wait(1.5); E['blast'] = s.rel(s.tb)[0]
        else:
            s.tn = []; tl.clip(LI.level(vsound(k, True), .12), at=tl.t + .1, kind='inst'); tl.wait(1.1); q('go', 'k', 0); tl.wait(.45); q('nope', 'k', 0); q('nxt', 'a', .25); tl.wait(.3)
        s.go(r['ride'], E, f'ride_{k}')
    def over(s, fr, T):
        for j, x in enumerate(s.tn):
            if x <= T < x + .95: blend(fr, scl(R.circle_spr(105, NUMCOL[j * 3], str(3 - j)), pop(T, x, .3)), 960, 180)
        if s.tn and s.tb <= T < s.tb + 1.5: blend(fr, scl(fword_spr('BLAST OFF!', 160, 1), back(min(1, (T - s.tb) / .3))), 960, 170)
class MParade(S3):
    def __init__(s, tl, rs, p, pg):
        super().__init__(tl); s.rs = rs; tl.clip(real('p_horn', .3), at=tl.t + .05, kind='sfx'); s.line(p[0], p[1], p[2], .3); tl.wait(.3); s.ts = []
        for r in rs: x = tl.clip(V(r['key'] + '_rep'), .1); s.xl = getattr(s, 'xl', []) + ([(x, x + 1, 'k', r['lines']['rep'])] if HOST == 'k' else []); s.ts.append(x); tl.clip(sfx_pop(), at=x, vol=.5, kind='sfx'); tl.t = max(tl.t, x + 1.25)
        s.txt = pg[2]; s.tg = s.line(*pg, .1, False); tl.clip(real('high_cheer', .4, 2, .5), at=s.tg, kind='sfx'); tl.wait(.6); s.go('parade', dict(place=p[3], ks=[r['key'] for r in rs], t=s.rel(*s.ts), end=s.rel(s.tg)[0]), p[0])
    def over(s, fr, T):
        _, p = s.c.at(T - s.t0); C6 = [(211, 47, 47), (46, 125, 50), (57, 73, 171), (230, 81, 0), (0, 121, 107)]
        for j, r in enumerate(s.rs):
            if T >= s.ts[j]: x, y = p[2 + j]; blend(fr, scl(badge(r['word'], C6[j], 46), pop(T, s.ts[j], .3)), x * W, y * H)
        if T >= s.tg: blend(fr, scl(badge(s.txt, (38, 166, 154), 58), pop(T, s.tg, .3)), 960, 1000)
class MEnd(S3):
    def __init__(s, tl, T):
        super().__init__(tl); tl.wait(.9); tl.clip(real('sparkle', .4), at=tl.t, kind='sfx'); s.a = s.line(*T.END[0], .2); tl.clip(real('high_cheer', .4, 2.5, .6), at=s.a + .3, kind='sfx'); [s.line(*q, .7) for q in T.END[1:]]; tl.wait(1.5); s.go('moonEnd', dict(key='rocket'), 'end')
    def over(s, fr, T):
        if T >= s.a: blend(fr, scl(fword_spr('HELLO, MOON!', 135, 4), back(min(1, (T - s.a) / .35))), 1290 if L3 else 960, 130)
def voices(T, vd='voice_moon'):
    os.makedirs(vd, exist_ok=True); A = [*T.COLD, *T.END, *getattr(T, 'PG', []), *[p[:3] for p in getattr(T, 'PARADE', {}).values()]]; ro = {k: 'k' for k in ('guess', 'wow', 'rep', 'rep2', 'go', 'nope')}; ro.update(ROLE); nm = lambda z: ''.join(c for c in z.lower() if c.isalpha())
    for r in T.R3: A += [(f"{r['key']}_{a}", ro.get(a, 'a'), x) for a, x in r['lines'].items() if x]
    for j in range(3): R.VOICE[f'vn{j+1}'] = sf.read(f'voice_veh/vn{j+1}.wav')[0].astype(np.float32)
    for k, r, x in A:
        f = f'{vd}/{k}.wav'
        if not os.path.exists(f):
            best = None
            for sp in ((.92,) if r == 'a' else (1.0, .92, .85, 1.08)):
                a = level_voice(say(x, sp)) if r == 'a' else kid(x, sp); h = heard(a); best = best if best is not None else (a, h)
                if nm(h) == nm(x): best = (a, h); break
            sf.write(f, best[0], 24000); print('OK ' if nm(best[1]) == nm(x) else 'CHECK', k, x, '|', best[1], flush=True)
        R.VOICE[k] = sf.read(f)[0].astype(np.float32); TEXT[(r, x)] = k
def build(T, out=''):
    global L3, HOST; L3 = getattr(T, 'L3', 0); HOST = getattr(T, 'HOST', 'a'); ROLE.clear(); ROLE.update(getattr(T, 'ROLE', {}))
    full = hasattr(T, 'PARADE')
    os.environ['EGG_DEMO'] = '1'; E.build(importlib.import_module('topics.egg_story')); voices(T, getattr(T, 'VDIR', 'voice_moon')); SPR['I_blank'] = np.zeros((40, 2, 4), np.uint8); E._M.MUSIC = getattr(T, 'MUSIC', 'party'); E._M.MUSIC_VOL = getattr(T, 'MUSIC_VOL', E._M.MUSIC_VOL); AP.JOBS.clear(); AP.DIR3 = getattr(T, 'DIR3', 'three/moon_full/' if full else 'three/moon/')
    tl = TL(); tl.chapters = [(0, 'To the Moon!')]; tl.scenes.append((MTease if full else MCold)(tl, T)); n = len(T.R3)
    for i, r in enumerate(T.R3):
        if full and i in T.PARADE: tl.chapters.append((tl.t, 'Say them all!')); tl.scenes.append(MParade(tl, T.R3[i - 5:i], T.PARADE[i], T.PG[i // 5 - 1]))
        tl.chapters.append((tl.t, r['word'])); tl.scenes.append(MEgg(tl, r, i, n, n)); tl.scenes.append(MRide(tl, r, i))
    tl.chapters.append((tl.t, 'On the moon!')); tl.scenes.append(MEnd(tl, T)); return tl
if __name__ == '__main__':
    T = importlib.import_module(sys.argv[1]); out = sys.argv[2]; tl = build(T, out); R.CUR_T = E._M; mode = sys.argv[3]; h = int(os.environ.get('H3', 720)); print('duration', round(tl.t, 1), [(type(x).__name__, round(x.t0, 1)) for x in tl.scenes])
    for j in AP.JOBS: j['out'] = j['out'].replace('party/', AP.DIR3[6:])
    if mode == 'jobs': json.dump(dict(tex='tex_lulo' if L3 else 'tex_moon', w=h * 16 // 9, h=h, jobs=AP.JOBS), open(os.environ.get('JOBS', 'three/moon_jobs.json'), 'w')); sys.exit()
    if mode == 'prev': R.render(tl, out, [float(x) for x in sys.argv[4].split(',')]); sys.exit()
    R.mix(tl, out + '.wav', 31); R.render(tl, out); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.video.mp4', '-i', out + '.wav', '-vf', 'scale=-2:720:flags=lanczos', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + '_720p.mp4'], check=True); print('ALLDONE')
