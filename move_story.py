"""Move Like the Animals: eight friends, eight action words. A dark shape moves, the light goes on, Lulo copies the move three times; freeze dance at the end. Used through move_story_tl.py
   python3 move_story.py voices | jobs | prev [names]"""
import sys, os, json, subprocess, math, numpy as np, cv2, soundfile as sf
import moon as M; from moon import *
import music2
AP = M.AP; R = AP.R; SR = R.SR; VD = 'voice_move'; os.makedirs(VD, exist_ok=True); os.makedirs('three/movs', exist_ok=True); M.L3 = 1; W, H = 1920, 1080; BEAT = 60 / 138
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

def water(d=1.7, v=.12): n = int(d * SR); rg = np.random.default_rng(12); t = np.arange(n) / SR; x = lowp(rg.standard_normal(n), 3) * (1 + .5 * np.sin(t * 31) * np.sin(t * 17)); return (x * np.minimum(1, np.minimum(t / .25, (d - t) / .3)) * v).astype(np.float32)
def grow(d=1.0, v=.16): n = int(d * SR); t = np.arange(n) / SR; f = 260 + 620 * (t / d) ** 1.5; ph = 2 * np.pi * np.cumsum(f * (1 + .03 * np.sin(t * 50))) / SR; return (np.sin(ph) * np.sin(np.pi * t / d) ** .6 * v).astype(np.float32)
def creak(d=.75, v=.16): n = int(d * SR); t = np.arange(n) / SR; f = 130 + 130 * np.sin(np.pi * t / d); ph = 2 * np.pi * np.cumsum(f) / SR; return (np.tanh(2.2 * np.sin(ph) + .8 * np.sin(2 * ph)) * (.6 + .4 * np.sin(t * 120)) * np.sin(np.pi * t / d) * v * .6).astype(np.float32)
def pop_big(v=.5): d = .5; t = np.arange(int(d * SR)) / SR; rg = np.random.default_rng(1); return ((np.sin(2 * np.pi * (120 * t + 700 * t * t)) * np.exp(-t * 11) + .5 * rg.standard_normal(len(t)) * np.exp(-t * 45)) * v).astype(np.float32)

def splash(d=.45, v=.2): n = int(d * SR); rg = np.random.default_rng(5); t = np.arange(n) / SR; return (lowp(rg.standard_normal(n), 4) * np.exp(-t * 8) * (1 + .6 * np.sin(t * 90)) * v * 1.6).astype(np.float32)
def clop(v=.3): d = .07; t = np.arange(int(d * SR)) / SR; x = (np.sin(2 * np.pi * 820 * t) + .5 * np.sin(2 * np.pi * 1310 * t)) * np.exp(-t * 75) * v; return np.concatenate([x, np.zeros(int(.06 * SR)), x * .7]).astype(np.float32)
def stomp(v=.6): return drum(v, 62, .5)
def flap(v=.16): d = .24; n = int(d * SR); rg = np.random.default_rng(7); t = np.arange(n) / SR; return (lowp(rg.standard_normal(n), 12) * np.sin(np.pi * t / d) ** 2 * v * 3).astype(np.float32)
def squeak(v=.14, f=900): d = .13; t = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * (f * t + 1700 * t * t)) * np.sin(np.pi * t / d) * v).astype(np.float32)
def snore(v=.12): d = .95; n = int(d * SR); t = np.arange(n) / SR; rg = np.random.default_rng(3); return (lowp(rg.standard_normal(n), 10) * (1 + np.sin(2 * np.pi * 28 * t)) * np.sin(np.pi * t / d) ** 1.5 * v * 2).astype(np.float32)
def rustle(v=.16): return scrape(.4, v)
# friend, action, doing, side (1 = friend on the left), what the friend says at the end
P8 = [('frog', 'jump', 'jumping', 1, "Wow! So high!"), ('horse', 'run', 'running', -1, "Wow! So fast!"), ('elephant', 'stomp', 'stomping', 1, "Ha ha! So strong!"), ('duck', 'swim', 'swimming', -1, "Great swimming!"),
 ('monkey', 'climb', 'climbing', 1, "Hooray! You can climb!"), ('parrot', 'fly', 'flying', -1, "Look! We can fly!"), ('penguin', 'waddle', 'waddling', 1, "Ha ha! So funny!"), ('bear', 'sleep', 'sleeping', -1, "Good morning, Lulo!")]
cap = lambda k: k.capitalize(); WD = {r[0]: cap(r[1]) for r in P8}; AC = {r[0]: r[1] for r in P8}; DO = {r[0]: r[2] for r in P8}; ORDER = [r[0] for r in P8]; AN = lambda k: ('an ' if k[0] in 'aeiou' else 'a ') + k
BG = dict(frog=(60, 160, 60), horse=(40, 110, 200), elephant=(225, 140, 50), duck=(30, 150, 240), monkey=(50, 100, 160), parrot=(60, 50, 235), penguin=(160, 80, 50), bear=(150, 70, 120))
def beat_fx(k, t, v=1):
    """the sound of one move"""
    if k == 'frog': fx(real('e_boing1', .3, .45), t + .15, v); fx(plop(.4), t + .82, v)
    if k == 'horse': [fx(clop(.3), t + q, v) for q in (0, .33, .66)]
    if k == 'elephant': fx(stomp(.75), t + .66, v)
    if k == 'duck': fx(splash(.4, .2), t + .05, v); fx(splash(.35, .14), t + .55, v)
    if k == 'monkey': fx(rustle(.22), t, v); fx(rustle(.18), t + .5, v)
    if k == 'parrot': [fx(flap(.2), t + q, v) for q in (0, .45)]
    if k == 'penguin': fx(squeak(.16, 820), t + .12, v); fx(squeak(.16, 1000), t + .62, v)
    if k == 'bear': fx(snore(.13), t, v)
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
    m = np.percentile(env[env > .01], 85) if (env > .01).any() else 1; env = np.convolve(np.clip(env / m, 0, 1), [.25, .5, .25], 'same'); s.c = AP.Clip3D(f'three/movs/{name}.mp4'); JOBS.append(dict(kind=kind, args=[args], env=[round(float(q), 2) for q in env], p3=1, dur=round(d + .5, 2), out=f'movs/{name}.mp4')); SC.append(s); return s
def cold(s):
    o = s.o; fx(real('p_horn', .28), s.t0); tl.t += .15; a = s.ln('can', 'a', "Can you move like the animals?", .2); T0 = [99] * 8
    for q, k in enumerate(('frog', 'horse', 'parrot', 'elephant', 'penguin', 'duck', 'monkey', 'bear')): T0[SK.index(k)] = o(a) - .1 + .28 * q; fx(plop(.3), a - .1 + .28 * q)
    b = s.ln('jump', 'k', "Jump! Run! Stomp! Fly!", .2); c = s.ln('go', 'k', "Let's move!", .45); fx(real('high_cheer', .35, 1.6, .5), c); tl.t += .1
    return dict(t0=[round(x, 2) for x in T0], own=1, cf=[o(c)], way=[[0, -8.5, 1.85], [.05, -2.3, 1.75], [o(a) + 1.1, 2.3, 1.75], [o(b) - .1, -1.6, 2.15], [o(c) - .1, .3, 1.85]], seq=[[0, 'surprised'], [o(a) + 1.0, 'excited'], [o(b), 'dance'], [o(c), 'excited']])
SK = ['elephant', 'horse', 'bear', 'monkey', 'frog', 'duck', 'penguin', 'parrot']
def serve(i, r):
    k, act, ing, sd, end = r
    def f(s):
        o = s.o; w = WD[k]; s.word = w; s.i = i; s.col = k; tl.t += .3; z8 = k == 'bear'; h = s.ln('who', 'a', (f"Look! Who is {ing}?", f"Guess! Who is {ing}?")[i % 2], .15); [beat_fx(k, s.t0 + .2 + q, .45) for q in range(3)]; fx(real('p_clock', .2, 2.0, .3), tl.t); g = tl.t + .9; tl.t = g; s.ln('is', 'k', (f"Is it {AN(k)}?", f"I think it's {AN(k)}!")[i % 2], .2); s.n = []
        tfi = tl.t; s.tb = 0; fx(pop_big(.4), tfi); fx(real('p_ding', .3), tfi + .1); tl.t += .4; rv = s.ln('rev', 'a', f"Yes! It's {AN(k)}!", .2); fx(real('sparkle', .35), rv); q = s.ln('can', f'm:{k}', f"I can {act}!", .3); talk = [[o(q), o(tl.t) - .25]]; y = s.ln('say', 'a', f"Say it with me... {act}!", .2); s.tw = y; s.ln('rep', 'k', f"{w}!", .4); s.te = tl.t; tl.t += .1
        m = s.ln('now', 'a', f"Shh! Sleep like {AN(k)}!" if z8 else (f"Now, {act} like {AN(k)}!", f"Let's {act} like {AN(k)}!")[i % 2], .35); s.cn = tl.t
        for j in range(3): s.n.append(tl.t + j); tl.clip(num(j + 1), at=tl.t + j, vol=.6 if z8 else 1); beat_fx(k, tl.t + j)
        tl.t += 3.15; s.ce = tl.t; te = tl.t; e = s.ln('end', f'm:{k}', end, .3); talk.append([o(e), o(tl.t) - .25]); fx(real('high_cheer', .33, 1.8, .5), e); tl.t += .25; X = 4.9 * sd
        return dict(i=i, key=k, side=sd, ta=o(h), tf=o(tfi), n=[o(x) for x in s.n], te=o(te), talk=talk, cf=[o(tfi), o(te)], way=[[0, -9 * sd, 2.7], [.05, X, .9], [o(g) - .6, .9 * sd, 1.9], [o(tfi) + .1, X, .7], [o(y) - .1, 1.7 * sd, 2.1], [o(m) - .1, 2.75 * sd, .9], [o(te) + .05, -2.9 * sd, -1.5], [o(te) + 1.2, -5.5 * sd, 1.1]], seq=[[0, 'look'], [o(h) + .8, 'thinking'], [o(tfi), 'surprised'], [o(q), 'happy'], [o(m), 'excited'], [o(te), ('dance', 'love')[i % 2]]])
    return f
side = lambda P: [[-x, y, z] for x, y, z in P]
P4 = [[-1.0, 3.95, -.2], [3.4, 3.95, -.2], [-1.0, .75, .5], [3.4, .75, .5]]; P3 = [[-1.6, 1.15, .2], [1.7, 1.15, .2], [5.0, 1.15, .2]]
def rep(k, s): v = voice(f'{k}_rep', 'k', WD[k] + '!'); tl.clip(v, at=tl.t); s.L.append((tl.t, tl.t + len(v) / SR, 'K', '', v)); return len(v) / SR
def recap(ks, ln, i, rt=0):
    def f(s):
        s.names = [WD[k] for k in ks]; s.cols = ks; fx(real('p_horn', .3), s.t0 + .05); tl.t += .2; s.ln('go', 'a', ln, .35); s.at = []
        for k in ks: s.at.append(tl.t); d = rep(k, s); beat_fx(k, tl.t, .6); tl.t += max(1.35, d + .5)
        e = s.ln('yay', 'a', "Great job, everyone!", .5); fx(real('high_cheer', .35, 2, .5), e); tl.t += .4; X = 4.95 if rt else -4.95; PP = side([P4[1], P4[0], P4[3], P4[2]]) if rt else P4
        return dict(i=i, ks=ks, rt=rt, P=PP, w=2.4, h=1.85, t=[s.o(x) for x in s.at], on=[[s.o(x), s.o(x) + 1.3, j] for j, x in enumerate(s.at)], end=s.o(e), cf=[s.o(e)], way=[[0, -9 if rt else 9, 2.7], [.05, X, .9], [s.o(s.at[1]), X * .84, 2.2], [s.o(s.at[3]), X, .8], [s.o(e) + .1, -X * .25, 2.9]], seq=[[0, 'wave'], [s.o(s.at[0]), 'happy'], [s.o(e), 'dance']])
    return f
def find(ks, j, i, rt=0):
    def f(s):
        s.names = [WD[k] for k in ks]; s.cols = ks; s.at = [1e9] * 3; s.find = DO[ks[j]]; s.rt = rt; tl.t += .25; s.ln('ask', 'a', f"Who is {DO[ks[j]]}?", .2); fx(real('p_clock', .2, 2.4, .3), tl.t); tl.t += 2.6; b = s.ln('here', 'k', f"The {ks[j]}!", .15); fx(real('correct', .3), b); s.tb = b; tl.t += rep(ks[j], s) + .65; s.at[j] = b; X = 4.95 if rt else -4.95
        return dict(i=i, find=1, ks=ks, rt=rt, P=side(P3[::-1]) if rt else P3, w=2.5, h=2.75, t=[-1] * 3, on=[[s.o(b), 99, j]], dim=s.o(b), end=999, cf=[s.o(b)], way=[[0, -9 if rt else 9, 2.7], [.05, X, .9], [s.o(b) - 1.5, X * .8, 2.2], [s.o(b) + .1, (side(P3[::-1]) if rt else P3)[j][0] + (2.3 if rt else -2.3), 1.1]], seq=[[0, 'look'], [s.o(tl.t) - 3.5, 'thinking'], [s.o(b), 'excited']])
    return f
def parade(s):
    o = s.o; fx(jingle(26, .07, .2), s.t0 + .1); tl.t += .5; a = s.ln('come', 'k', "Follow me, everyone!", .4); b = s.ln('see', 'a', "Run, run, run! What a fun parade!", .4); tl.t = max(tl.t, s.t0 + 6.0); [fx(clop(.14), s.t0 + .33 * q) for q in range(17)]; return dict(i=1, d=round(tl.t - s.t0, 2), sp=1.5, fr=['horse', 'duck', 'elephant', 'parrot', 'penguin'], seq=[[0, 'happy'], [o(a), 'excited'], [o(b), 'happy']])
def real_tv(ks, ln, end, i, side):
    def f(s):
        o = s.o; fx(sfx_whoosh(), s.t0 + .05, .5); tl.t += .15; a = s.ln('look', *ln, .25); s.tv = []; s.side = side
        for j, (k, r, x, lab) in enumerate(ks): t = tl.t; s.tv.append((t, k, lab)); fx(sfx_pop(), t, .7); s.ln(k, r, x, 0); tl.t = max(tl.t + .25, t + 2.2)
        s.tve = tl.t; b = s.ln('end', 'k', end, .35); fx(real('high_cheer', .3, 1.7, .5), b); tl.t += .2; X = -4.5 * side
        return dict(i=i, side=side, way=[[0, -X * 2, 2.7], [.05, X, 1.0], [o(s.tv[1][0]) - .1, X * 1.1, 2.0], [o(s.tv[2][0]) - .1, X, .8], [o(s.tve), -X * .2, 2.9]], point=[[o(a), o(s.tv[0][0]) + .9], [o(s.tv[1][0]), o(s.tv[1][0]) + 1.0], [o(s.tv[2][0]), o(s.tv[2][0]) + 1.0]], cf=[o(b)], seq=[[0, 'excited'], [o(s.tv[0][0]), 'happy'], [o(s.tv[1][0]), 'surprised'], [o(s.tv[2][0]), 'love'], [o(b), 'dance']])
    return f
def freeze(s):
    """freeze dance: move, move ... and stop"""
    o = s.o; fx(real('p_horn', .35), s.t0 + .05); tl.t += .2; s.ln('go', 'a', "It's time for freeze dance!", .2); s.ln('rule', 'k', "When I say freeze, don't move!", .3); mv = []; fz = []; s.fz = []; s.mv = []
    for j, (k, r, x) in enumerate((('jump', 'a', "Everybody, jump!"), ('stomp', 'a', "Everybody, stomp!"), ('fly', 'a', "Everybody, fly!"))):
        t0 = tl.t; s.ln(k, r, x, .1); [fx(dict(jump=plop(.35), stomp=stomp(.5), fly=flap(.25))[k], t0 + .3 + q * dict(jump=.62, stomp=.45, fly=.5)[k]) for q in range(6)]; tl.t = max(tl.t, t0 + 3.6); t1 = tl.t; mv.append([o(t0), 999, k]); s.mv.append((t0, t1, k)); fx(real('p_ding', .4), t1); s.ln(f'fr{j}', 'k', "Freeze!", 0); t2 = t1 + 2.3; tl.clip(np.full(int(2.2 * SR), 1e-5, np.float32), at=t1, kind='inst'); tl.t = t2; fz.append([o(t1), o(t2)]); s.fz.append((t1, t2))
    b = s.ln('wow', 'a', "Wow! You are a dance star!", .5); fx(real('high_cheer', .4, 2.4, .6), b); tl.t += .4; mv.append([o(b) - .05, 999, None])
    return dict(mv=mv, fz=fz, cf=[o(b)], way=[[0, -8.5, 1.85], [.05, 0, 1.75], [o(s.mv[0][0]) - .1, -2.4, 1.85], [o(s.mv[1][0]) - 2.4, 2.4, 1.85], [o(s.mv[2][0]) - 4.7, -1.2, 2.05], [o(b) - 7.0, 0, 2.05]], seq=[[0, 'excited'], [3.0, 'happy']])
def party(s):
    o = s.o; fx(real('p_horn', .35), s.t0 + .05); tl.t += .25; s.ln('say', 'a', "Say all the actions!", .4); s.hot = []
    for k in ORDER: s.hot.append((tl.t, k)); d = rep(k, s); beat_fx(k, tl.t, .5); tl.t += max(1.0, d + .3)
    s.he = tl.t; b = s.ln('wow', 'a', "Wow! You know eight actions!", .5); fx(real('high_cheer', .4, 2.4, .6), b); [fx(real(f'p_boom{1 + q % 2}', .2), b + .4 + q * .7) for q in range(3)]; tl.t += .5; s.pt = 'DANCE PARTY!'; s.tb = 1e9
    return dict(own=1, cf=[o(b)], way=[[0, 0, 1.45]] + [[o(s.hot[q][0]) - .05, x, 1.85] for q, x in ((0, -2.4), (2, 2.4), (4, -2.0), (6, 2.0))] + [[o(b) - .1, 0, 1.85]], seq=[[0, 'excited'], [o(s.hot[0][0]), 'dance'], [o(b), 'love']])
def bye(s):
    o = s.o; fx(jingle(16, .05, .22), s.t0 + .2); tl.t += .25; b = s.ln('fun', 'k', "I love to move! Hooray!", .5); k = s.ln('love', 'a', "Which animal do you like best?", .6); c = s.ln('thx', 'a', "Thank you for playing, everyone!", .3); d = s.ln('bye', 'k', "Bye-bye! See you soon!", 1.5); [fx(real('high_cheer', .35, 2.2, .5), x) for x in (b, d)]; s.tb = d; s.pt = 'HOORAY!'
    return dict(cf=[.2, o(c), o(d)], way=[[0, 0, 1.55], [o(k) - .1, -2.4, 1.85], [o(c), 2.4, 1.85], [o(d) - .1, 0, 2.15]], seq=[[0, 'excited'], [o(k), 'love'], [o(c), 'dance'], [o(d), 'wave']])
def build():
    ch = lambda n: tl.chapters.append((tl.t, n)); ch('Open'); scene('cold', 'yStage', cold); K = ORDER
    for i, r in enumerate(P8):
        if i == 6: scene('parade', 'yParade', parade)
        ch(WD[r[0]]); scene(r[0], 'yMove', serve(i, r))
        if i == 3:
            ch('Say them'); k4 = K[:4]; scene('recap3', 'yRow', recap(k4, "Let's say the actions!", 0)); [scene(f'find3{n}', 'yRow', find(g, j, [2, 1][n], n)) for n, (g, j) in enumerate([([k4[1], k4[0], k4[2]], 1), ([k4[2], k4[3], k4[1]], 2)])]
            scene('tv0', 'yTV', real_tv(TV0, ('a', "Look! Real animals!"), "So cute!", 3, 1))
        if i == 6: scene('tv1', 'yTV', real_tv(TV1, ('k', "More real animals!"), "I love them!", 6, -1))
    [scene(f'find7{n}', 'yRow', find(g, j, [4, 6][n], n)) for n, (g, j) in enumerate([([K[6], K[4], K[5]], 2), ([K[5], K[6], K[4]], 1)])]
    ch('Freeze'); scene('freeze', 'yStage', freeze); ch('Party'); scene('party', 'yStage', party); scene('bye', 'yStage', bye); print('dur', round(tl.t, 1), len(SC), flush=True)
TV0 = [('m_frog', 'k', "A green frog!", 'Frog'), ('m_horse', 'a', "The horse can run!", 'Run'), ('m_duck', 'k', "Ducks can swim!", 'Swim')]
TV1 = [('m_monkey', 'a', "The monkey can climb!", 'Climb'), ('m_parrot', 'k', "A pretty parrot!", 'Parrot'), ('m_penguin', 'a', "Penguins waddle!", 'Waddle')]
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
    C5 = [(211, 47, 47), (46, 125, 50), (57, 73, 171), (230, 81, 0), (0, 121, 107)]; rm = s.kind == 'yMove'
    if s.name == 'cold': blend(fr, scl(title('MOVE WITH ME!', 130), pop(T, s.t0 + .1, .3) * (1 + .015 * math.sin(T * 9))), 960, 95)
    if s.kind == 'yTV':
        x0, y0, x1, y1 = int(p[2][0] * W) - 3, int(p[2][1] * H) - 8, int(p[3][0] * W) + 9, int(p[3][1] * H) + 2; j = max([j for j, q in enumerate(s.tv) if T >= q[0]], default=-1)
        reg = fr[y0:y1, x0:x1]; m = cv2.GaussianBlur((reg.max(2) < 45).astype(np.float32), (3, 3), 0)[..., None]      # only the dark screen: the star of the pointer stays in front
        im = real_frame(s.tv[max(j, 0)][1], (T - s.tv[j][0]) if j >= 0 else 0, (x1 - x0, y1 - y0)).astype(np.float32)
        if j < 0: q = pop(T, s.t0 + .1, .4); im = np.full_like(im, (200, 110, 40))
        fl = max(0, 1 - (T - s.tv[j][0]) / .22) if j >= 0 else 0; im = im * (1 - fl) + 255 * fl; fr[y0:y1, x0:x1] = (reg * (1 - m) + im * m).astype(np.uint8)
        if j < 0: blend(fr, scl(title('REAL ANIMALS!', 88), q), (x0 + x1) / 2, (y0 + y1) / 2)
        elif T < s.tve: k = s.tv[j][1]; blend(fr, scl(badge(s.tv[j][2], C5[j], 70), pop(T, s.tv[j][0] + .1, .3)), (x0 + x1) / 2, y1 + 8)
    bxx = 960
    if getattr(s, 'n', None):
        cur = max([j for j, x in enumerate(s.n) if T >= x], default=-1)
        if cur >= 0 and T < s.ce: blend(fr, scl(R.circle_spr(88, NUMCOL[cur * 3], str(cur + 1)), pop(T, s.n[cur], .3)), bxx, 110)
    if hasattr(s, 'tw') and s.tw - .1 <= T < s.te + .15: k = FRM[s.i % 7]; f = M.F3D[k].shape; M.word_frame(fr, k, s.word, s.i, bxx, 150, min(640, 320 * f[1] / f[0]), pop(T, s.tw - .1), 1 if T < s.te else 1 - (T - s.te) / .15)
    if s.name == 'freeze':
        for (t0, t1, k) in s.mv:
            if t0 + .1 <= T < t1: blend(fr, scl(title(k.upper() + '!', 190), pop(T, t0 + .1, .25) * (1 + .03 * math.sin(T * 12))), 960, 140)
        for (t1, t2) in s.fz:
            if t1 <= T < t2: g_ = cv2.addWeighted(fr, .80, np.full_like(fr, (255, 225, 170)), .20, 0); fr[:] = g_; blend(fr, scl(title('FREEZE!', 230), pop(T, t1, .18)), 960, 160)
    if s.name == 'party':
        j = max([j for j, x in enumerate(s.hot) if T >= x[0]], default=-1)
        if j >= 0 and T < s.hot[j][0] + .98: blend(fr, scl(badge(WD[s.hot[j][1]], BG[s.hot[j][1]], 110), pop(T, s.hot[j][0], .25)), 960, 975)
    if s.kind == 'yRow' and not hasattr(s, 'pt'):
        for j, w in enumerate(s.names):
            if T >= s.at[j]: x, y = p[2 + j]; blend(fr, scl(badge(w, BG[s.cols[j]], 50), pop(T, s.at[j], .3)), x * W, y * H)
        if hasattr(s, 'find'): blend(fr, scl(badge(f'Who is {s.find}?', (211, 47, 47), 76), pop(T, s.L[0][0], .3)), 690 if s.rt else 1230, 105)
    if hasattr(s, 'pt'): q_ = title('BYE-BYE!' if T >= s.tb else s.pt, 104); q_ = scl(q_, min(1, 810 / q_.shape[1])); blend(fr, scl(q_, 1 + .02 * math.sin(T * 11)), 860 - q_.shape[1] / 2, 85)
    l = next((l for l in s.L if l[0] <= T < l[1] + .22), None)
    if not l or l[2] in ('K', 'k!') or (hasattr(s, 'tw') and s.tw <= T < s.te) or (hasattr(s, 'find') and l[2] == 'a') or (s.kind == 'yTV' and T >= s.tv[0][0] and T < s.tve) or (s.kind == 'yTV' and l[2] == 'a'): return
    if l[2] == 'a': blend(fr, scl(badge(l[3], (57, 73, 171), 58), pop(T, l[0], .25)), 960, 75 if s.name.startswith('recap') else 1005); return
    if l[2][0] == 'm': x, y = p[1][0] * W, p[1][1] * H; b = speech_bubble(l[3], (230, 126, 34), 54, tail='left'); hw, hh = b.shape[1] / 2, b.shape[0] / 2; blend(fr, scl(b, pop(T, l[0], .25)), min(x + hw * .6, W - hw - 20), max(y - hh * 1.1, hh + 170)); return
    x, y = p[0][0] * W, p[0][1] * H; b = speech_bubble(l[3], (38, 166, 154), 50, tail='left'); hw, hh = b.shape[1] / 2, b.shape[0] / 2; cen = rm and p[2][0] * W > x
    if hasattr(s, 'pt'): q_ = title('BYE-BYE!' if T >= s.tb else s.pt, 104); q_ = scl(q_, min(1, 810 / q_.shape[1])); blend(fr, scl(q_, 1 + .02 * math.sin(T * 11)), 860 - q_.shape[1] / 2, 85)
    top = 165 if s.name == 'cold' else 15
    blend(fr, scl(b, pop(T, l[0], .25)), min(max(hw + 20, x + hw * (.05 if cen else .5)), W - hw - 20), max(y - hh, hh + top))
class CT: MUSIC = 'happy'; MUSIC_VOL = .18
AP.E._M.MUSIC = 'happy'; AP.E._M.MUSIC_VOL = .18; R.CUR_T = CT; build()
if __name__ == '__main__':
    md = sys.argv[1]; J = dict(tex='tex_mov', w=2560, h=1440, max=3); print([(f'{int(t + .5) // 60}:{int(t + .5) % 60:02d}', n) for t, n in tl.chapters])
    if md == 'jobs': json.dump(dict(J, jobs=JOBS), open('three/mov_jobs.json', 'w')); print(len(JOBS), sum(j['dur'] for j in JOBS) * 30)
    if md == 'prev':
        only = sys.argv[2].split(',') if len(sys.argv) > 2 else None; S2 = []; J2 = []
        for j, s in zip(JOBS, SC):
            if only and s.name not in only and s.kind not in only: continue
            d = s.t1 - s.t0; q = dict(j); q['prev'] = [round(x - s.t0, 2) for x in (s.t0 + 1.5, s.tw - .9, s.n[1] + .4, s.ce + .6)] if s.kind == 'yMove' else ([.8, round(s.tv[0][0] - s.t0 + .7, 2), round(s.tv[1][0] - s.t0 + .6, 2), round(s.tv[2][0] - s.t0 + 1.2, 2), round(d - .7, 2)] if s.kind == 'yTV' else [round(x, 2) for x in (1.9, 3.2, 4.6, d - .6)] if s.kind == 'cWork' else [round(d * .2, 2), round(d * .45, 2), round(d * .7, 2), round(d * .92, 2)]); J2.append(q); S2.append(s)
        json.dump(dict(J, w=1280, h=720, max=999, jobs=J2), open('three/mov_p.json', 'w')); subprocess.run('node cap3d.mjs mov_p.json', shell=True, cwd='three'); i = 0; fs = []; PJ = json.load(open('three/prev/pos.json')) if os.path.exists('three/prev/pos.json') else None
        for j, s in zip(J2, S2):
            for q in j['prev']: fr = cv2.resize(cv2.imread(f'three/prev/{i:02d}.jpg'), (W, H)); overlay(fr, s, s.t0 + q, PJ[i]); i += 1; fs.append(cv2.resize(fr, (853, 480)))
        fs += [fs[0] * 0] * (-len(fs) % 3); cv2.imwrite('/tmp/mov_p.jpg', np.vstack([np.hstack(fs[a:a + 3]) for a in range(0, len(fs), 3)]))

