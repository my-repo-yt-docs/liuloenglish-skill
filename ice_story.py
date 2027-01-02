"""Lulo's Ice Cream Shop: eight friends want eight colours, half of them must be mixed; every colour adds a scoop to the giant rainbow tower. Used through ice_story_tl.py
   python3 ice_story.py voices | jobs | prev [names]"""
import sys, os, json, subprocess, math, numpy as np, cv2, soundfile as sf
import moon as M; from moon import *
import music2
AP = M.AP; R = AP.R; SR = R.SR; VD = 'voice_ice'; os.makedirs(VD, exist_ok=True); os.makedirs('three/ices', exist_ok=True); M.L3 = 1; W, H = 1920, 1080; BEAT = 60 / 138
nm = lambda z: ''.join(c for c in z.lower() if c.isalpha())
import animal_voices as AV; VM = AV.V      # clean voices of the animals that speak
def voice(k, r, x):
    """a = narrator, k = Lulo, m:<animal> = an animal"""
    f = f'{VD}/{k}.wav'
    if not os.path.exists(f):
        best = None
        for sp in ((.92, .88, 1.0) if r == 'a' else (1.0, .92, .85, 1.08)):
            try:
                if r[0] == 'm': import animal_voices as AV; a = AV.make(x, *VM[r[2:]], sp)
                else: a = AP.level_voice(AP.say(x, sp)) if r == 'a' else AP.kid(x, sp)
            except IndexError: continue
            h = AP.heard(a); best = best or (a, h)
            if nm(h) == nm(x): best = (a, h); break
        sf.write(f, best[0], 24000); print('OK ' if nm(best[1]) == nm(x) else 'CHECK', k, x, '|', best[1], flush=True)
    return sf.read(f)[0].astype(np.float32)
NUM = ['One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve']
num = lambda j: sf.read(f'voice_veh/vn{j}.wav')[0].astype(np.float32) if j < 4 else sf.read(f'voice_zodiac/n{j}.wav')[0].astype(np.float32)
def pitch(a, k): x = np.arange(0, len(a) - 1, k); return np.interp(x, np.arange(len(a)), a).astype(np.float32)
def drum(v=.6, f=95, d=.45): n = int(d * SR); t = np.arange(n) / SR; rg = np.random.default_rng(3); return ((np.sin(2 * np.pi * (f * t + 9 * (1 - np.exp(-t * 28)))) * np.exp(-t * 9) + .25 * rg.standard_normal(n) * np.exp(-t * 90)) * v).astype(np.float32)
def lowp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
def engine(d, v=.11, f=46, up=0):
    """soft diesel rumble"""
    n = int(d * SR); t = np.arange(n) / SR; rg = np.random.default_rng(int(f)); fr = f * (1 + up * t / d + .04 * np.sin(t * 5)); ph = 2 * np.pi * np.cumsum(fr) / SR; x = np.sin(ph) + .6 * np.sin(2 * ph + .5) + .35 * np.sin(3 * ph) + .5 * lowp(rg.standard_normal(n), 24) * (1 + np.sin(ph)); e = np.minimum(1, np.minimum(t / .25, (d - t) / .3)); return (np.tanh(x) * e * v).astype(np.float32)
def horn(v=.2, f=330, two=1):
    d = .22; n = int(d * SR); t = np.arange(n) / SR; x = sum(np.sin(2 * np.pi * f * k * q * t) / q for k in (1, 1.26) for q in (1, 2, 3)) * np.minimum(1, np.minimum(t / .02, (d - t) / .05)) * v / 3; g = np.zeros(int(.07 * SR)); return np.concatenate([x, g, x] if two else [x]).astype(np.float32)
def beeps(n=3, v=.1): d = .16; t = np.arange(int(d * SR)) / SR; x = np.sin(2 * np.pi * 1050 * t) * np.minimum(1, np.minimum(t / .01, (d - t) / .02)) * v; return np.concatenate([np.concatenate([x, np.zeros(int(.2 * SR))]) for _ in range(n)]).astype(np.float32)
def rocks(d=1.5, v=.22):
    n = int(d * SR); rg = np.random.default_rng(8); x = np.zeros(n + 4000)
    for a in np.sort(rg.random(int(d * 22))) * (n - 10): a = int(a); m = 2400; t = np.arange(m) / SR; f = rg.uniform(160, 520); x[a:a + m] += (np.sin(2 * np.pi * f * t) * .7 + rg.standard_normal(m) * .5) * np.exp(-t * 60) * rg.uniform(.4, 1)
    return (lowp(x, 3) * v).astype(np.float32)
def scrape(d=.5, v=.14): n = int(d * SR); rg = np.random.default_rng(2); t = np.arange(n) / SR; return (lowp(rg.standard_normal(n), 9) * np.sin(np.pi * t / d) * v * 2.2).astype(np.float32)
def gloop(v=.25): d = .2; t = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * (170 * t + 420 * t * t)) * np.sin(np.pi * t / d) * v).astype(np.float32)
def jingle(n=16, v=.07, sp=.2):
    """music box of the ice cream truck (own little tune)"""
    N = [72, 76, 79, 76, 81, 79, 76, 72, 74, 77, 81, 77, 79, 76, 74, 72]; x = np.zeros(int((n * sp + 1.2) * SR))
    for i in range(n): f = 440 * 2 ** ((N[i % 16] + 5 - 69) / 12); t = np.arange(int(.9 * SR)) / SR; a = int(i * sp * SR); x[a:a + len(t)] += (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 14) + .25 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 5.5) * v
    return x.astype(np.float32)
def swirl_s(d=1.4, v=.1): n = int(d * SR); rg = np.random.default_rng(4); t = np.arange(n) / SR; return ((lowp(rg.standard_normal(n), 14) * 1.6 + .5 * np.sin(2 * np.pi * np.cumsum(190 + 160 * t / d + 12 * np.sin(t * 40)) / SR)) * np.sin(np.pi * np.minimum(1, t / d)) ** .5 * v).astype(np.float32)
def whirr(d, v=.1): n = int(d * SR); t = np.arange(n) / SR; f = 130 + 190 * np.minimum(1, t / (d * .7)); ph = 2 * np.pi * np.cumsum(f) / SR; rg = np.random.default_rng(6); return ((np.sin(ph) + .5 * np.sin(2.01 * ph) + .5 * lowp(rg.standard_normal(n), 6)) * (1 + .4 * np.sin(t * 46)) * np.minimum(1, np.minimum(t / .15, (d - t) / .15)) * v * .55).astype(np.float32)
def plop(v=.45): d = .24; t = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * (420 * t - 900 * t * t)) * np.exp(-t * 15) * v).astype(np.float32)
# colour, friend, mix (two colours) or tubs + index, place, side (1 = friend on the left)
C8 = [('red', 'elephant', None, (['blue', 'red', 'yellow'], 1), 0, 1), ('yellow', 'giraffe', None, (['yellow', 'pink', 'green'], 0), 2, -1), ('orange', 'monkey', ('red', 'yellow'), None, 5, 1), ('blue', 'penguin', None, (['orange', 'white', 'blue'], 2), 3, -1),
 ('green', 'crocodile', ('yellow', 'blue'), None, 4, 1), ('purple', 'hippo', ('red', 'blue'), None, 5, -1), ('pink', 'rabbit', ('red', 'white'), None, 1, 1), ('brown', 'bear', None, (['purple', 'brown', 'pink'], 1), 2, -1)]
cap = lambda k: k.capitalize(); WD = {r[0]: cap(r[0]) for r in C8}; BG = dict(red=(60, 50, 235), orange=(30, 130, 255), yellow=(20, 170, 235), green=(70, 170, 60), blue=(235, 130, 50), purple=(235, 80, 140), pink=(180, 90, 245), brown=(50, 80, 135))
BGX = dict(BG, white=(150, 150, 150))
tl = AP.TL(); tl.chapters = []; SC = tl.scenes; JOBS = []; fx = lambda a, at, v=1: tl.clip(a, at=at, vol=v, kind='sfx')
class Sc3:
    def draw(s, fr, t): im, p = s.c.at(t); fr[:] = im; overlay(fr, s, t + s.t0, p)
def scene(name, kind, body):
    s = Sc3(); s.t0 = tl.t; s.L = []; s.name = name; s.kind = kind
    def ln(k, r, x, gap=.25): a = voice(name + '_' + k, r, x); tl.clip(a, at=tl.t); s.L.append((tl.t, tl.t + len(a) / SR, r, x, a)); at = tl.t; tl.t += len(a) / SR + gap; return at
    s.ln = ln; s.o = lambda x: round(x - s.t0, 3); args = body(s); s.t1 = tl.t; d = s.t1 - s.t0; env = np.zeros(int(d * 30) + 14)
    for a, b, r, x, w in s.L:
        if r in ('k', 'k!'):
            for i in range(int(len(w) / SR * 30)):
                j = int((a - s.t0) * 30) + i
                if j < len(env): env[j] = np.sqrt(np.mean(w[int(i * SR / 30):int((i + 1) * SR / 30)] ** 2))
    m = np.percentile(env[env > .01], 85) if (env > .01).any() else 1; env = np.convolve(np.clip(env / m, 0, 1), [.25, .5, .25], 'same'); s.c = AP.Clip3D(f'three/ices/{name}.mp4'); JOBS.append(dict(kind=kind, args=[args], env=[round(float(q), 2) for q in env], p3=1, dur=round(d + .5, 2), out=f'ices/{name}.mp4')); SC.append(s); return s
def cold(s):
    o = s.o; fx(jingle(8, .05, .16), s.t0); tl.t += .2; a = s.ln('look', 'k', "Look at my big ice cream!", .15); w = s.ln('whoa', 'k', "Whoa!", .0); tf = tl.t - .25; fx(sfx_whoosh(), tf, 1); [fx(plop(.4), tf + .55 + .09 * q) for q in range(8)]; fx(real('e_boing1', .25, .5), tf + .5); tl.t = tf + 1.35; b = s.ln('fell', 'a', "Oh no! It fell down!", .2); c = s.ln('new', 'k', "Let's make a new one!", .35); fx(real('sparkle', .35), c + .2); tl.t += .2
    return dict(tf=o(tf), way=[[0, -3.3, 1.2], [o(w) - .1, -4.0, 1.0], [o(c) - .1, -3.4, 1.7]], seq=[[0, 'proud'], [o(w), 'surprised'], [o(b), 'sad'], [o(c), 'excited']])
def serve(i, r):
    col, key, mix, tub, pl, sd = r
    def f(s):
        o = s.o; w = WD[col]; s.word = w; s.i = i; s.col = col; fx(real('desk_bell', .28, .9), s.t0 + .1); tl.t += .55; a = s.ln('ask', f'm:{key}', f"I want {'an' if col == 'orange' else 'a'} {col} ice cream, please!", .25); talk = [[o(a), o(tl.t) - .25]]; s.n = []; E = {}; s.mix = mix
        if mix:
            s.ln('no', 'k', (f"Oh no! No {col} ice cream!", f"Hmm! Where is {col}?")[i % 2], .2); m = s.ln('mix', 'a', f"Let's mix! {WD[mix[0]]} and {mix[1]} make...", .3); d0 = m + .9; d1 = d0 + .75; s.dr = (d0, d1); [fx(plop(.5), x + .5) for x in (d0, d1)]; tl.t = max(tl.t, d1 + .7); sh = tl.t - .1; fx(whirr(3.3, .13), sh)
            for j in range(3): s.n.append(tl.t + j); tl.clip(num(j + 1), at=tl.t + j)
            tl.t += 3; tfi = tl.t; fx(real('p_ding', .35), tfi); E = dict(mix=mix, drop=[o(d0), o(d1)], sh=o(sh)); q = m
        else:
            q = s.ln('find', 'a', f"Find the {col} ice cream!", .2); s.clk = tl.t; fx(real('p_clock', .2, 2.2, .3), tl.t); tl.t += 2.3; tfi = tl.t; h = s.ln('here', 'k', "Here it is!", .15); fx(real('correct', .3), h); E = dict(tubs=tub[0], hit=tub[1])
        s.tb = tfi; fx(swirl_s(1.5, .13), tfi + (.2 if mix else .85)); rv = s.ln('rev', 'a', f"It's {col}!", .3); fx(real('sparkle', .35), rv); y = s.ln('say', 'a', f"Say it with me... {col}!", .2); s.tw = y; s.ln('rep', 'k', f"{w}!", .45); s.te = tl.t; tv = tl.t - .15; fx(sfx_whoosh(), tv, .7); tl.t += .55; te = tl.t; z = s.ln('yum', f'm:{key}', ("Yummy! Thank you, Lulo!", "Mmm! I love it!", "Wow! So yummy!", "Thank you, Lulo!")[i % 4], .35); talk.append([o(z), o(tl.t) - .3]); fx(real('high_cheer', .33, 1.8, .5), te); tl.t += .25; X = 4.9 * sd
        return dict(i=pl, key=key, col=col, side=sd, flip=0, ta=o(q), tf=o(tfi), tv=o(tv), te=o(te), talk=talk, cf=[o(te)], way=[[0, X, .7], [o(q) - .1, X * .96, 1.3], [o(tfi) - .05, X, .8], [o(y) - .1, X * .93, 1.5], [o(te), X, .8]], seq=[[0, 'happy'], [o(a), 'look'], [o(a) + 1.3 if not mix else o(s.L[1][0]), 'thinking' if not mix else 'surprised'], [o(q) + .4, 'look' if not mix else 'excited'], [o(tfi), 'surprised'], [o(y), 'happy'], [o(te), ('love', 'dance')[i % 2]]], **E)
    return f
N8 = ["One scoop!", "Two scoops!", "Three scoops!", "Four scoops!", "Five scoops!", "Six scoops!", "Seven scoops!", "Eight scoops!"]
def add(i):
    def f(s):
        o = s.o; td = s.t0 + .25; fx(sfx_whoosh(), td - .1, .6); fx(plop(.6), td + .34); fx(real('e_boing1', .18, .4), td + .36); tl.t = td + .75; a = s.ln('n', 'k' if i % 2 == 0 else 'a', N8[i], .3); s.big = a; sd = 1 if i % 2 else -1
        if i in (3, 7): b = s.ln('m', 'a' if i % 2 == 0 else 'k', {3: "Half of the tower!", 7: "The tower is ready!"}[i], .3)
        tl.t += .25; return dict(i=[0, 2, 5, 3, 4, 1, 0, 6][i], n=i + 1, side=sd, td=o(td), cf=[o(a)] if i in (3, 7) else [], way=[[0, -3.4 * sd, .9], [o(a) - .1, -3.1 * sd, 1.6]], seq=[[0, 'look'], [o(td) + .35, 'surprised'], [o(a), ('excited', 'dance', 'happy', 'love')[i % 4]]])
    return f
side = lambda P: [[-x, y, z] for x, y, z in P]
P4 = [[-1.0, 3.95, -.2], [3.4, 3.95, -.2], [-1.0, .75, .5], [3.4, .75, .5]]; P3 = [[-1.5, 1.35, .2], [1.75, 1.35, .2], [5.0, 1.35, .2]]
def rep(k, s): v = voice(f'{k}_rep', 'k', WD[k] + '!'); tl.clip(v, at=tl.t); s.L.append((tl.t, tl.t + len(v) / SR, 'K', '', v)); return len(v) / SR
def recap(ks, ln, i, rt=0, n0=0):
    def f(s):
        s.names = [WD[k] for k in ks]; s.cols = ks; fx(real('p_horn', .3), s.t0 + .05); tl.t += .2; s.ln('go', 'a', ln, .35); s.at = []
        for k in ks: s.at.append(tl.t); d = rep(k, s); fx(plop(.35), tl.t - .05); tl.t += max(1.15, d + .45)
        e = s.ln('yay', 'a', ("Great job, Lulo!", "You know all the colors!")[n0], .5); fx(real('high_cheer', .35, 2, .5), e); tl.t += .4; X = 4.95 if rt else -4.95; PP = side([P4[1], P4[0], P4[3], P4[2]]) if rt else P4
        return dict(i=i, ks=ks, P=PP, w=2.4, k=.6, t=[s.o(x) for x in s.at], on=[[s.o(x), s.o(x) + 1.05, j] for j, x in enumerate(s.at)], end=s.o(e), cf=[s.o(e)], way=[[0, 9 if rt else -9, .9], [.05, X, .9], [s.o(s.at[1]), X * .88, 1.8], [s.o(s.at[3]), X, .9], [s.o(e) + .1, X * .86, 1.7]], seq=[[0, 'wave'], [s.o(s.at[0]), 'happy'], [s.o(e), 'dance']])
    return f
def find(ks, j, i, rt=0):
    def f(s):
        s.names = [WD[k] for k in ks]; s.cols = ks; s.at = [1e9] * 3; s.find = ks[j] + ' ice cream'; s.rt = rt; tl.t += .25; s.ln('ask', 'a', f"Find the {ks[j]} ice cream!", .2); fx(real('p_clock', .2, 2.4, .3), tl.t); tl.t += 2.6; b = s.ln('here', 'k', "Here it is!", .15); fx(real('correct', .3), b); s.tb = b; tl.t += rep(ks[j], s) + .65; s.at[j] = b; X = 4.95 if rt else -4.95
        return dict(i=i, find=1, ks=ks, P=side(P3[::-1]) if rt else P3, w=2.6, k=.98, t=[-1] * 3, on=[[s.o(b), 99, j]], dim=s.o(b), end=999, cf=[s.o(b)], way=[[0, 9 if rt else -9, .9], [.05, X, .9], [s.o(b) - 1.3, X * .88, 1.7], [s.o(b) + .1, X, .9]], seq=[[0, 'look'], [s.o(tl.t) - 3.5, 'thinking'], [s.o(b), 'excited']])
    return f
def ride(s):
    o = s.o; fx(engine(4.8, .06, 60), s.t0); fx(jingle(20, .075, .2), s.t0 + .1); tl.t += .55; a = s.ln('come', 'k', "Ice cream! Ice cream for everyone!", .35); b = s.ln('ding', 'a', "Here comes the ice cream truck!", .4); tl.t = max(tl.t, s.t0 + 4.9); return dict(i=4, m=1, d=round(tl.t - s.t0, 2), fr=['bear', 'rabbit', 'crocodile', 'hippo'], seq=[[0, 'happy'], [o(a), 'excited'], [o(b), 'wave']])
def real_tv(ks, ln, end, i, side):
    def f(s):
        o = s.o; fx(sfx_whoosh(), s.t0 + .05, .5); tl.t += .15; a = s.ln('look', *ln, .25); s.tv = []; s.side = side
        for j, (k, r, x, lab) in enumerate(ks): t = tl.t; s.tv.append((t, k, lab)); fx(sfx_pop(), t, .7); s.ln(k, r, x, 0); tl.t = max(tl.t + .25, t + 2.1)
        s.tve = tl.t; b = s.ln('end', 'k', end, .35); fx(real('high_cheer', .3, 1.7, .5), b); tl.t += .2; X = -4.5 * side
        return dict(i=i, side=side, way=[[0, X, 1.0], [o(s.tv[1][0]) - .1, X * 1.03, 1.35], [o(s.tv[2][0]) - .1, X, .9], [o(b), X * .97, 1.5]], point=[[o(a), o(s.tv[0][0]) + .9], [o(s.tv[1][0]), o(s.tv[1][0]) + 1.0], [o(s.tv[2][0]), o(s.tv[2][0]) + 1.0]], cf=[o(b)], seq=[[0, 'excited'], [o(s.tv[0][0]), 'happy'], [o(s.tv[1][0]), 'surprised'], [o(s.tv[2][0]), 'love'], [o(b), 'dance']])
    return f
def party(s):
    o = s.o; fx(real('p_horn', .35), s.t0 + .05); tl.t += .25; a = s.ln('say', 'a', "Say all the colors!", .4); s.hot = []
    for j, r in enumerate(C8): s.hot.append(tl.t); d = rep(r[0], s); fx(plop(.3), tl.t); tl.t += max(.95, d + .25)
    s.he = tl.t; c = s.ln('cherry', 'k', "And a cherry on top!", .25); fx(sfx_whoosh(), c + .6, .6); tc = c + .9; fx(plop(.5), tc + .35); fx(real('sparkle', .4), tc + .4); b = s.ln('wow', 'a', "Wow! A rainbow ice cream!", .5); fx(real('high_cheer', .4, 2.4, .6), b); [fx(real(f'p_boom{1 + q % 2}', .2), b + .4 + q * .7) for q in range(3)]; tl.t += .6; s.tb = 1e9; s.pt = 'RAINBOW TOWER!'
    return dict(fr=FR, hot=[o(x) for x in s.hot], hd=.95, tc=o(tc), cf=[o(b)], way=[[0, -3.0, 1.9], [o(s.hot[4]), 3.0, 1.9], [o(c) - .1, -2.9, 2.0]], seq=[[0, 'excited'], [o(s.hot[0]), 'happy'], [o(c), 'look'], [o(b), 'dance']])
FR = [['elephant', -5.4, -.9, 2.5], ['giraffe', -3.3, -1.5, 2.9], ['monkey', -4.5, 1.2, 2.0], ['penguin', -6.3, 1.3, 1.9], ['crocodile', 5.4, -.9, 2.5], ['bear', 3.3, -1.5, 2.6], ['rabbit', 4.4, 1.2, 2.1], ['hippo', 6.3, 1.3, 1.9]]
def bye(s):
    o = s.o; fx(jingle(16, .05, .22), s.t0 + .2); tl.t += .25; b = s.ln('eat', 'k', "Let's eat! Yummy, yummy!", .6); k = s.ln('love', 'a', "You are great at mixing colors!", .5); c = s.ln('thx', 'a', "Thank you for playing, everyone!", .3); d = s.ln('bye', 'k', "Bye-bye! See you soon!", 1.5); [fx(real('high_cheer', .35, 2.2, .5), x) for x in (b, d)]; s.tb = d; s.pt = 'YUMMY!'
    return dict(fr=FR, cones=1, tc=-5, t0=-5, cf=[.2, o(k), o(d)], way=[[0, -2.9, 2.1], [o(k) - .1, 2.9, 2.0], [o(c), -2.9, 2.0], [o(d) - .1, 2.9, 2.1]], seq=[[0, 'excited'], [o(k), 'love'], [o(c), 'dance'], [o(d), 'wave']])
def build():
    ch = lambda n: tl.chapters.append((tl.t, n)); ch('Oh No!'); scene('cold', 'iOpen', cold); K = [r[0] for r in C8]
    for i, r in enumerate(C8):
        if i == 5: scene('ride', 'iRide', ride)
        ch(WD[r[0]]); scene(r[0], 'iServe', serve(i, r)); scene(f'add{i}', 'iTower', add(i))
        if i == 3:
            ch('Say the Colors'); k4 = K[:4]; scene('recap3', 'iRow', recap(k4, "Let's say the colors!", 1, 0, 0)); [scene(f'find3{n}', 'iRow', find(g, j, [4, 0][n], n)) for n, (g, j) in enumerate([([k4[1], k4[3], k4[0]], 1), ([k4[2], k4[0], k4[1]], 0)])]
            scene('tv0', 'iTV', real_tv(TV0, ('a', "Look! Real ice cream!"), "I want some!", 2, 1))
        if i == 6: scene('tv1', 'iTV', real_tv(TV1, ('k', "More real ice cream!"), "So yummy!", 3, -1))
    ch('Rainbow Tower'); [scene(f'find7{n}', 'iRow', find(g, j, [1, 5][n], n)) for n, (g, j) in enumerate([([K[5], K[7], K[4]], 2), ([K[6], K[5], K[7]], 0)])]
    scene('party', 'iParty', party); scene('bye', 'iParty', bye); print('dur', round(tl.t, 1), len(SC), flush=True)
TV0 = [('scoop', 'k', "Scoop, scoop!", 'Scoop'), ('yellowcone', 'a', "A yellow ice cream!", 'Yellow'), ('cone', 'k', "A yummy cone!", 'Cone')]
TV1 = [('choco', 'a', "Brown chocolate!", 'Brown'), ('popsicle', 'k', "Cold popsicles!", 'Popsicle'), ('mixcol', 'a', "So many colors!", 'Colors')]
FRM = ['tv_red', 'chalkboard', 'cloud_sky', 'notebook_pencil', 'sticky_pink', 'book_open', 'wood_sign']
_RV = {}
def real_frame(k, t, wh):
    if k not in _RV: _RV.clear(); _RV[k] = cv2.VideoCapture(f'assets/real/{k}.mp4')
    c = _RV[k]; n = int(c.get(7)) - 1; i = max(0, int(t * 30)) % (2 * n); c.set(cv2.CAP_PROP_POS_FRAMES, i if i < n else 2 * n - i); return cv2.resize(c.read()[1], wh, interpolation=cv2.INTER_AREA)
_TT = {}
def title(t, sz):
    """rainbow letters with a wide white edge, readable on lanterns and night sky"""
    if (t, sz) not in _TT:
        a = np.pad(fword_spr(t, sz, 3), ((14, 14), (14, 14), (0, 0))).astype(np.float32); al = a[..., 3:] / 255; m = cv2.GaussianBlur(cv2.dilate(a[..., 3], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))), (3, 3), 0)[..., None] / 255; al = np.clip(al, 0, 1); o = np.zeros_like(a); o[..., 3:] = 255 * np.maximum(m, al); o[..., :3] = a[..., :3] * al + 255 * (1 - al); _TT[t, sz] = o.astype(np.uint8)
    return _TT[t, sz]
def overlay(fr, s, T, p):
    C5 = [(211, 47, 47), (46, 125, 50), (57, 73, 171), (230, 81, 0), (0, 121, 107)]; rm = s.kind == 'iServe'
    if s.name == 'cold': blend(fr, scl(title('ICE CREAM SHOP!', 130), pop(T, s.t0 + .1, .3) * (1 + .015 * math.sin(T * 9))), 960, 85)
    if s.kind == 'iTV':
        x0, y0, x1, y1 = int(p[2][0] * W) - 3, int(p[2][1] * H) - 8, int(p[3][0] * W) + 9, int(p[3][1] * H) + 2; j = max([j for j, q in enumerate(s.tv) if T >= q[0]], default=-1)
        reg = fr[y0:y1, x0:x1]; m = cv2.GaussianBlur((reg.max(2) < 45).astype(np.float32), (3, 3), 0)[..., None]      # only the dark screen: the star of the pointer stays in front
        im = real_frame(s.tv[max(j, 0)][1], (T - s.tv[j][0]) if j >= 0 else 0, (x1 - x0, y1 - y0)).astype(np.float32)
        if j < 0: q = pop(T, s.t0 + .1, .4); im = np.full_like(im, (60, 70, 200)) 
        fl = max(0, 1 - (T - s.tv[j][0]) / .22) if j >= 0 else 0; im = im * (1 - fl) + 255 * fl; fr[y0:y1, x0:x1] = (reg * (1 - m) + im * m).astype(np.uint8)
        if j < 0: blend(fr, scl(title('REAL ICE CREAM!', 100), q), (x0 + x1) / 2, (y0 + y1) / 2)
        elif T < s.tve: k = s.tv[j][1]; blend(fr, scl(badge(s.tv[j][2], C5[j], 70), pop(T, s.tv[j][0] + .1, .3)), (x0 + x1) / 2, y1 + 8)
    bxx = min(max(p[2][0] * W, 400), W - 400) if rm else 800
    if getattr(s, 'n', None):
        cur = max([j for j, x in enumerate(s.n) if T >= x], default=-1)
        if cur >= 0 and T < s.tb: blend(fr, scl(R.circle_spr(88, NUMCOL[cur * 3], str(cur + 1)), pop(T, s.n[cur], .3)), bxx, 110)
    if hasattr(s, 'tw') and s.tw - .1 <= T < s.te + .15: k = FRM[s.i % 7]; f = M.F3D[k].shape; M.word_frame(fr, k, s.word, s.i, bxx, 150, min(640, 320 * f[1] / f[0]), pop(T, s.tw - .1), 1 if T < s.te else 1 - (T - s.te) / .15)
    if s.kind == 'iServe' and s.mix and s.L[2][0] <= T < s.tb + .05:      # red + yellow = ?
        for q, (x, t0) in enumerate(((bxx - 330, s.dr[0]), (bxx + 330, s.dr[1]))):
            if T > t0: blend(fr, scl(badge(s.mix[q].capitalize(), BGX[s.mix[q]], 66), pop(T, t0, .3)), x, 110)
        if s.dr[1] < T < s.n[0]: blend(fr, scl(fword_spr('+', 110, 1), pop(T, s.dr[1], .3)), bxx, 110)
    if s.kind == 'iTower' and T >= s.big: q_ = title(N8[int(s.name[3:])].upper(), 108); blend(fr, scl(q_, pop(T, s.big, .3)), 960 - (925 - q_.shape[1] / 2) * (1 if int(s.name[3:]) % 2 else -1), 90)
    if s.kind == 'iRow' and not hasattr(s, 'pt'):
        for j, w in enumerate(s.names):
            if T >= s.at[j]: x, y = p[2 + j]; blend(fr, scl(badge(w, BG[s.cols[j]], 50), pop(T, s.at[j], .3)), x * W, y * H)
        if hasattr(s, 'find'): blend(fr, scl(badge(f'Find the {s.find}!', (211, 47, 47), 76), pop(T, s.L[0][0], .3)), 690 if s.rt else 1230, 105)
    if hasattr(s, 'pt'): q_ = title('BYE-BYE!' if T >= s.tb else s.pt, 104); q_ = scl(q_, min(1, 810 / q_.shape[1])); blend(fr, scl(q_, 1 + .02 * math.sin(T * 11)), 860 - q_.shape[1] / 2, 85)
    l = next((l for l in s.L if l[0] <= T < l[1] + .22), None)
    if not l or l[2] in ('K', 'k!') or (hasattr(s, 'tw') and s.tw <= T < s.te) or (hasattr(s, 'find') and l[2] == 'a') or (s.kind == 'iTV' and T >= s.tv[0][0] and T < s.tve) or (s.kind == 'iTV' and l[2] == 'a'): return
    if l[2] == 'a': blend(fr, scl(badge(l[3], (57, 73, 171), 58), pop(T, l[0], .25)), 960, 75 if s.name.startswith('recap') else 1005); return
    if l[2][0] == 'm': x, y = p[1][0] * W, p[1][1] * H; b = speech_bubble(l[3], (230, 126, 34), 54, tail='left'); hw, hh = b.shape[1] / 2, b.shape[0] / 2; blend(fr, scl(b, pop(T, l[0], .25)), min(x + hw * .6, W - hw - 20), max(y - hh * 1.1, hh + 170)); return
    x, y = p[0][0] * W, p[0][1] * H; b = speech_bubble(l[3], (38, 166, 154), 50, tail='left'); hw, hh = b.shape[1] / 2, b.shape[0] / 2; cen = rm and p[2][0] * W > x
    if hasattr(s, 'pt'): q_ = title('BYE-BYE!' if T >= s.tb else s.pt, 104); q_ = scl(q_, min(1, 810 / q_.shape[1])); blend(fr, scl(q_, 1 + .02 * math.sin(T * 11)), 860 - q_.shape[1] / 2, 85)
    top = 165 if s.name in ('cold', 'ready') else 15
    blend(fr, scl(b, pop(T, l[0], .25)), min(max(hw + 20, x + hw * (.05 if cen else .5)), W - hw - 20), max(y - hh, hh + top))
class CT: MUSIC = 'happy'; MUSIC_VOL = .18
AP.E._M.MUSIC = 'happy'; AP.E._M.MUSIC_VOL = .18; R.CUR_T = CT; build()
if __name__ == '__main__':
    md = sys.argv[1]; J = dict(tex='tex_ice', w=2560, h=1440, max=3); print([(f'{int(t + .5) // 60}:{int(t + .5) % 60:02d}', n) for t, n in tl.chapters])
    if md == 'jobs': json.dump(dict(J, jobs=JOBS), open('three/ice_jobs.json', 'w')); print(len(JOBS), sum(j['dur'] for j in JOBS) * 30)
    if md == 'prev':
        only = sys.argv[2].split(',') if len(sys.argv) > 2 else None; S2 = []; J2 = []
        for j, s in zip(JOBS, SC):
            if only and s.name not in only and s.kind not in only: continue
            d = s.t1 - s.t0; q = dict(j); q['prev'] = [round(x - s.t0, 2) for x in (s.tb - .4, s.tb + 2.6, s.tw + .9, s.te + .5)] if s.kind == 'iServe' else ([.8, round(s.tv[0][0] - s.t0 + .7, 2), round(s.tv[1][0] - s.t0 + .6, 2), round(s.tv[2][0] - s.t0 + 1.2, 2), round(d - .7, 2)] if s.kind == 'iTV' else [round(x, 2) for x in (1.9, 3.2, 4.6, d - .6)] if s.kind == 'cWork' else [round(d * .2, 2), round(d * .45, 2), round(d * .7, 2), round(d * .92, 2)]); J2.append(q); S2.append(s)
        json.dump(dict(J, w=1280, h=720, max=999, jobs=J2), open('three/ice_p.json', 'w')); subprocess.run('node cap3d.mjs ice_p.json', shell=True, cwd='three'); i = 0; fs = []; PJ = json.load(open('three/prev/pos.json')) if os.path.exists('three/prev/pos.json') else None
        for j, s in zip(J2, S2):
            for q in j['prev']: fr = cv2.resize(cv2.imread(f'three/prev/{i:02d}.jpg'), (W, H)); overlay(fr, s, s.t0 + q, PJ[i]); i += 1; fs.append(cv2.resize(fr, (853, 480)))
        fs += [fs[0] * 0] * (-len(fs) % 3); cv2.imwrite('/tmp/ice_p.jpg', np.vstack([np.hstack(fs[a:a + 3]) for a in range(0, len(fs), 3)]))

