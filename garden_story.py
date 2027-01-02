"""Lulo's Magic Garden: eight vegetables (pulled out or opening from a bud), eight farm friends, one giant carrot that only everybody together can pull out. Used through garden_story_tl.py
   python3 garden_story.py voices | jobs | prev [names]"""
import sys, os, json, subprocess, math, numpy as np, cv2, soundfile as sf
import moon as M; from moon import *
import music2
AP = M.AP; R = AP.R; SR = R.SR; VD = 'voice_gar'; os.makedirs(VD, exist_ok=True); os.makedirs('three/gars', exist_ok=True); M.L3 = 1; W, H = 1920, 1080; BEAT = 60 / 138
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
# vegetable, friend, pulled out?, place, side (1 = friend on the left), clue, the friend's answer
P8 = [('carrot', 'bunny', 1, 1, 1, "It is long and orange!", "I love carrots!"), ('tomato', 'pig', 0, 2, -1, "It is round and red!", "I love tomatoes!"), ('corn', 'duck', 0, 3, 1, "It is tall and yellow!", "I love corn!"), ('potato', 'cow', 1, 4, -1, "It is round and brown!", "I love potatoes!"),
 ('pumpkin', 'horse', 0, 5, 1, "It is big and orange!", "I love pumpkins!"), ('onion', 'donkey', 1, 2, -1, "It makes you cry!", "Boo hoo! I am crying!"), ('broccoli', 'goat', 0, 4, 1, "It looks like a little tree!", "I love broccoli!"), ('peas', 'sheep', 0, 1, -1, "Little green balls in a pod!", "I love peas!")]
cap = lambda k: k.capitalize(); WD = {r[0]: cap(r[0]) for r in P8}; WD['peas'] = 'Green Peas'; SP = lambda k: WD[k].lower(); IT = dict(corn="It's corn!", broccoli="It's broccoli!", peas="They are green peas!", onion="It's an onion!"); ORDER = [r[0] for r in P8]; FRIENDS = [r[1] for r in P8]
BG = dict(carrot=(30, 120, 245), tomato=(60, 50, 235), corn=(20, 165, 235), potato=(60, 110, 165), pumpkin=(30, 110, 240), onion=(185, 70, 175), broccoli=(70, 150, 45), peas=(60, 175, 90))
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
    m = np.percentile(env[env > .01], 85) if (env > .01).any() else 1; env = np.convolve(np.clip(env / m, 0, 1), [.25, .5, .25], 'same'); s.c = AP.Clip3D(f'three/gars/{name}.mp4'); JOBS.append(dict(kind=kind, args=[args], env=[round(float(q), 2) for q in env], p3=1, dur=round(d + .5, 2), out=f'gars/{name}.mp4')); SC.append(s); return s
def cold(s):
    o = s.o; fx(real('p_horn', .28), s.t0); tl.t += .2; a = s.ln('look', 'k', "Wow! A giant carrot!", .2); s.pl = []
    for j in range(2): s.pl.append(tl.t); fx(creak(), tl.t); s.ln(f'pull{j}', 'k', "Pull!", 0); tl.t = s.pl[-1] + 1.0
    ts = tl.t - .15; fx(real('e_boing1', .3, .5), ts); b = s.ln('big', 'k', "Oh no! It's too big!", .2); c = s.ln('help', 'a', "Let's find some friends to help!", .35); tl.t += .1
    return dict(fr=[], p=[o(x) for x in s.pl], r0=0, r1=.12, ts=o(ts), way=[[0, 1.2, .9], [o(a) + .5, 1.75, .9], [o(ts), .2, 1.4], [o(c) - .1, -1.2, 1.7]], seq=[[0, 'surprised'], [o(s.pl[0]) - .2, 'excited'], [o(ts), 'dizzy'], [o(c), 'thinking'], [o(c) + 1.2, 'happy']])
def team(i):
    """everybody pulls: 2, 4, 6 and 8 friends"""
    n = i + 1; q = n // 2
    def f(s):
        o = s.o; win = n == 8; tl.t += .15; fx(real('p_clop', .3, 1, .1) if 0 else sfx_whoosh(), s.t0 + .1, .5); a = s.ln('come', *(('a', "The friends want to help!"), ('k', "More friends! Hooray!"), ('a', "Six friends! Let's try again!"), ('k', "All my friends are here!"))[q - 1], .3); s.pl = []
        for j in range(3): s.pl.append(tl.t); fx(creak(.8, .16 + .03 * j), tl.t); s.ln(f'pull{j}', 'k' if j % 2 == 0 else 'a', "Pull!", 0); tl.t = s.pl[-1] + 1.0
        E = {}
        if win:
            tp = tl.t; E = dict(tp=o(tp)); fx(pop_big(), tp); fx(sfx_whoosh(), tp + .05, 1); fx(drum(.5), tp + .95); fx(rocks(1.0, .2), tp + .1); tl.t = tp + .85; b = s.ln('pop', 'k', "Pop! We did it!", .35); fx(real('high_cheer', .45, 2.6, .6), b); [fx(real(f'p_boom{1 + w % 2}', .2), b + .4 + w * .7) for w in range(3)]; c = s.ln('tog', 'a', "Together, we are strong!", .6); tl.t += .3; E['cf'] = [o(tp) + .9, o(c)]; end = b
        else:
            ts = tl.t - .1; E = dict(ts=o(ts)); fx(real('e_boing1', .28, .5), ts); b = s.ln('no', 'a' if q % 2 == 0 else 'k', ("It's still too big!", "It moved a little bit!", "Almost! We need more friends!")[q - 1], .4); tl.t += .1; end = ts
        s.big = s.pl[0]; s.win = end if win else None
        return dict(fr=FRIENDS[:n], join=1, p=[o(x) for x in s.pl], r0=.12 + .28 * (q - 1), r1=.12 + .28 * q, way=[[0, 1.5, 1.0], [o(s.pl[0]) - .35, 1.75, .9], [o(end), 1.1 if not win else -.6, 1.6]] + ([[o(c) - .1, .6, 2.0]] if win else []), seq=[[0, 'happy'], [o(s.pl[0]) - .2, 'excited'], [o(end), 'surprised'], [o(end) + 1.0, 'dance' if win else 'thinking']], **E)
    return f
def serve(i, r):
    vg, key, pull, pl, sd, clue, love = r
    def f(s):
        o = s.o; w = WD[vg]; s.word = w; s.i = i; s.col = vg; fx(real('desk_bell', .28, .9), s.t0 + .1); tl.t += .5; a = s.ln('ask', f'm:{key}', ("What is growing here?", "Hello! What is this?")[i % 2], .2); talk = [[o(a), o(tl.t) - .2]]; s.n = []
        h = s.ln('water', 'k' if i % 2 == 0 else 'a', ("Water, water, water!", "Give it some water!")[i % 2], .1); tw = h - .1; fx(water(2.1), tw + .4); td = tw + 2.3; fx(grow(), tw + .95); fx(real('sparkle', .25), tw + 1.7); tl.t = max(tl.t, td); q = s.ln('clue', 'a', clue, .15); s.ln('what', 'k', ("What is it?", "What can it be?")[i % 2], .25); tl.t += .2
        g = s.ln('pull', 'a', "Let's pull! Ready?" if pull else "Count with me!", .25)
        for j in range(3): s.n.append(tl.t + j); tl.clip(num(j + 1), at=tl.t + j); fx(creak(.6, .1), tl.t + j) if pull else fx(plop(.25), tl.t + j + .35)
        tl.t += 3; tfi = tl.t; s.tb = tfi; fx(pop_big(.45), tfi); fx(real('p_ding', .3), tfi + .1); fx(sfx_whoosh(), tfi, .6); tl.t += .55; rv = s.ln('rev', 'a', IT.get(vg, f"It's a {vg}!"), .3); fx(real('sparkle', .35), rv); y = s.ln('say', 'a', f"Say it with me... {SP(vg)}!", .2); s.tw = y; s.ln('rep', 'k', f"{w}!", .45); s.te = tl.t; tv = tl.t - .15; fx(sfx_whoosh(), tv, .7); tl.t += .55; te = tl.t; z = s.ln('yum', f'm:{key}', love, .35); talk.append([o(z), o(tl.t) - .3]); cry = vg == 'onion'
        if cry: s.ln('cry', 'k', "Me too!", .3)
        else: fx(real('high_cheer', .33, 1.8, .5), te)
        tl.t += .25; X = 4.7 * sd; P = 2.55 * sd
        return dict(i=pl, key=key, veg=vg, pull=pull, side=sd, ta=o(q), tw=o(tw), td=o(td), n=[o(x) for x in s.n], tf=o(tfi), tv=o(tv), te=o(te), talk=talk, cf=[] if cry else [o(te)], way=[[0, X, .7], [o(q) - .1, X * .96, 1.3], [o(g) - .1, P if pull else X * .9, .7], [o(tfi) + .1, X, .9], [o(y) - .1, X * .93, 1.5], [o(te), X, .8]], seq=[[0, 'happy'], [o(a), 'look'], [o(h), 'excited'], [o(q), 'thinking'], [o(g), 'happy'], [o(tfi), 'surprised'], [o(y), 'happy'], [o(te), 'sad' if cry else ('love', 'dance')[i % 2]]])
    return f
side = lambda P: [[-x, y, z] for x, y, z in P]
P4 = [[-1.0, 3.95, -.2], [3.4, 3.95, -.2], [-1.0, .75, .5], [3.4, .75, .5]]; P3 = [[-1.5, 1.35, .2], [1.75, 1.35, .2], [5.0, 1.35, .2]]
def rep(k, s): v = voice(f'{k}_rep', 'k', WD[k] + '!'); tl.clip(v, at=tl.t); s.L.append((tl.t, tl.t + len(v) / SR, 'K', '', v)); return len(v) / SR
def recap(ks, ln, i, rt=0, n0=0):
    def f(s):
        s.names = [WD[k] for k in ks]; s.cols = ks; fx(real('p_horn', .3), s.t0 + .05); tl.t += .2; s.ln('go', 'a', ln, .35); s.at = []
        for k in ks: s.at.append(tl.t); d = rep(k, s); fx(plop(.35), tl.t - .05); tl.t += max(1.15, d + .45)
        e = s.ln('yay', 'a', "Great job, Lulo!", .5); fx(real('high_cheer', .35, 2, .5), e); tl.t += .4; X = 4.95 if rt else -4.95; PP = side([P4[1], P4[0], P4[3], P4[2]]) if rt else P4
        return dict(i=i, ks=ks, P=PP, w=2.4, k=.6, t=[s.o(x) for x in s.at], on=[[s.o(x), s.o(x) + 1.05, j] for j, x in enumerate(s.at)], end=s.o(e), cf=[s.o(e)], way=[[0, 9 if rt else -9, .9], [.05, X, .9], [s.o(s.at[1]), X * .88, 1.8], [s.o(s.at[3]), X, .9], [s.o(e) + .1, X * .86, 1.7]], seq=[[0, 'wave'], [s.o(s.at[0]), 'happy'], [s.o(e), 'dance']])
    return f
def find(ks, j, i, rt=0):
    def f(s):
        s.names = [WD[k] for k in ks]; s.cols = ks; s.at = [1e9] * 3; s.find = SP(ks[j]); s.rt = rt; tl.t += .25; s.ln('ask', 'a', f"Find the {SP(ks[j])}!", .2); fx(real('p_clock', .2, 2.4, .3), tl.t); tl.t += 2.6; b = s.ln('here', 'k', "Here they are!" if ks[j] == 'peas' else "Here it is!", .15); fx(real('correct', .3), b); s.tb = b; tl.t += rep(ks[j], s) + .65; s.at[j] = b; X = 4.95 if rt else -4.95
        return dict(i=i, find=1, ks=ks, P=side(P3[::-1]) if rt else P3, w=2.6, k=.9, t=[-1] * 3, on=[[s.o(b), 99, j]], dim=s.o(b), end=999, cf=[s.o(b)], way=[[0, 9 if rt else -9, .9], [.05, X, .9], [s.o(b) - 1.3, X * .88, 1.7], [s.o(b) + .1, X, .9]], seq=[[0, 'look'], [s.o(tl.t) - 3.5, 'thinking'], [s.o(b), 'excited']])
    return f
def ride(s):
    o = s.o; fx(engine(5.0, .1, 60), s.t0); fx(horn(.14, 392), s.t0 + 1.0); tl.t += .55; a = s.ln('come', 'k', "Beep beep! Vegetables for everyone!", .35); b = s.ln('ding', 'a', "Here comes the tractor!", .4); tl.t = max(tl.t, s.t0 + 5.0); return dict(i=3, m=1, d=round(tl.t - s.t0, 2), fr=['goat', 'sheep', 'dog', 'hen'], seq=[[0, 'happy'], [o(a), 'excited'], [o(b), 'wave']])
def real_tv(ks, ln, end, i, side):
    def f(s):
        o = s.o; fx(sfx_whoosh(), s.t0 + .05, .5); tl.t += .15; a = s.ln('look', *ln, .25); s.tv = []; s.side = side
        for j, (k, r, x, lab) in enumerate(ks): t = tl.t; s.tv.append((t, k, lab)); fx(sfx_pop(), t, .7); s.ln(k, r, x, 0); tl.t = max(tl.t + .25, t + 2.1)
        s.tve = tl.t; b = s.ln('end', 'k', end, .35); fx(real('high_cheer', .3, 1.7, .5), b); tl.t += .2; X = -4.5 * side
        return dict(i=i, side=side, way=[[0, X, 1.0], [o(s.tv[1][0]) - .1, X * 1.03, 1.35], [o(s.tv[2][0]) - .1, X, .9], [o(b), X * .97, 1.5]], point=[[o(a), o(s.tv[0][0]) + .9], [o(s.tv[1][0]), o(s.tv[1][0]) + 1.0], [o(s.tv[2][0]), o(s.tv[2][0]) + 1.0]], cf=[o(b)], seq=[[0, 'excited'], [o(s.tv[0][0]), 'happy'], [o(s.tv[1][0]), 'surprised'], [o(s.tv[2][0]), 'love'], [o(b), 'dance']])
    return f
PK = ['carrot', 'tomato', 'corn', 'potato', 'pumpkin', 'onion', 'broccoli', 'peas']      # same order as the friends in PA
def party(s):
    o = s.o; fx(real('p_horn', .35), s.t0 + .05); tl.t += .25; a = s.ln('say', 'a', "Say all the vegetables!", .4); s.hot = []
    for j, k in enumerate(PK): s.hot.append(tl.t); d = rep(k, s); fx(plop(.3), tl.t); tl.t += max(1.0, d + .3)
    s.he = tl.t; b = s.ln('wow', 'a', "Wow! You know eight vegetables!", .5); fx(real('high_cheer', .4, 2.4, .6), b); [fx(real(f'p_boom{1 + q % 2}', .2), b + .4 + q * .7) for q in range(3)]; tl.t += .5; s.tb = 1e9; s.pt = 'GARDEN PARTY!'
    return dict(ks=PK, hot=[o(x) for x in s.hot], hd=1.0, cf=[o(b)], way=[[0, 2.5, 2.1], [o(s.hot[4]) - .15, -2.6, 2.1], [o(s.he) - .1, -2.2, 2.3]], seq=[[0, 'excited'], [o(s.hot[0]), 'happy'], [o(s.he), 'dance']])
def bye(s):
    o = s.o; fx(jingle(16, .05, .22), s.t0 + .2); tl.t += .25; b = s.ln('eat', 'k', "Eat your vegetables! Yummy!", .5); k = s.ln('love', 'a', "Vegetables make you strong!", .5); c = s.ln('thx', 'a', "Thank you for playing, everyone!", .3); d = s.ln('bye', 'k', "Bye-bye! See you soon!", 1.5); [fx(real('high_cheer', .35, 2.2, .5), x) for x in (b, d)]; s.tb = d; s.pt = 'YUMMY!'
    return dict(ks=PK, t0=-5, cf=[.2, o(k), o(d)], way=[[0, -2.3, 2.2], [o(k) - .1, 2.3, 2.1], [o(c), -2.3, 2.1], [o(d) - .1, 2.2, 2.3]], seq=[[0, 'excited'], [o(k), 'love'], [o(c), 'dance'], [o(d), 'wave']])
def build():
    ch = lambda n: tl.chapters.append((tl.t, n)); ch('Giant'); scene('cold', 'vPull', cold); K = ORDER
    for i, r in enumerate(P8):
        if i == 6: scene('ride', 'vRide', ride)
        ch(WD[r[0]]); scene(r[0], 'vGrow', serve(i, r))
        if i % 2 and i < 7: scene(f'team{i}', 'vPull', team(i))
        if i == 3:
            ch('Say them'); k4 = K[:4]; scene('recap3', 'vRow', recap(k4, "Let's say the vegetables!", 5, 0, 0)); [scene(f'find3{n}', 'vRow', find(g, j, [3, 2][n], n)) for n, (g, j) in enumerate([([k4[1], k4[3], k4[0]], 1), ([k4[2], k4[0], k4[1]], 0)])]
            scene('tv0', 'vTV', real_tv(TV0, ('a', "Look! Real vegetables!"), "So fresh!", 1, 1))
        if i == 6: scene('tv1', 'vTV', real_tv(TV1, ('k', "More real vegetables!"), "So yummy!", 4, -1))
    [scene(f'find7{n}', 'vRow', find(g, j, [5, 4][n], n)) for n, (g, j) in enumerate([([K[5], K[7], K[4]], 2), ([K[6], K[5], K[7]], 0)])]
    ch('Final'); scene('team7', 'vPull', team(7)); ch('Party'); scene('party', 'vParty', party); scene('bye', 'vParty', bye); print('dur', round(tl.t, 1), len(SC), flush=True)
TV0 = [('v_carrot', 'k', "Orange carrots!", 'Carrots'), ('v_tomato', 'a', "Red tomatoes!", 'Tomatoes'), ('v_corn', 'k', "Yellow corn!", 'Corn')]
TV1 = [('v_pumpkin', 'a', "Big pumpkins!", 'Pumpkins'), ('v_broccoli', 'k', "Green broccoli!", 'Broccoli'), ('v_pull', 'a', "Pull the carrots!", 'Pull!')]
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
    C5 = [(211, 47, 47), (46, 125, 50), (57, 73, 171), (230, 81, 0), (0, 121, 107)]; rm = s.kind == 'vGrow'
    if s.name == 'cold' and T < s.pl[0] - .1: blend(fr, scl(title('MAGIC GARDEN!', 130), pop(T, s.t0 + .1, .3) * (1 + .015 * math.sin(T * 9))), 760, 95)
    if s.kind == 'vTV':
        x0, y0, x1, y1 = int(p[2][0] * W) - 3, int(p[2][1] * H) - 8, int(p[3][0] * W) + 9, int(p[3][1] * H) + 2; j = max([j for j, q in enumerate(s.tv) if T >= q[0]], default=-1)
        reg = fr[y0:y1, x0:x1]; m = cv2.GaussianBlur((reg.max(2) < 45).astype(np.float32), (3, 3), 0)[..., None]      # only the dark screen: the star of the pointer stays in front
        im = real_frame(s.tv[max(j, 0)][1], (T - s.tv[j][0]) if j >= 0 else 0, (x1 - x0, y1 - y0)).astype(np.float32)
        if j < 0: q = pop(T, s.t0 + .1, .4); im = np.full_like(im, (70, 150, 60))
        fl = max(0, 1 - (T - s.tv[j][0]) / .22) if j >= 0 else 0; im = im * (1 - fl) + 255 * fl; fr[y0:y1, x0:x1] = (reg * (1 - m) + im * m).astype(np.uint8)
        if j < 0: blend(fr, scl(title('REAL VEGETABLES!', 88), q), (x0 + x1) / 2, (y0 + y1) / 2)
        elif T < s.tve: k = s.tv[j][1]; blend(fr, scl(badge(s.tv[j][2], C5[j], 70), pop(T, s.tv[j][0] + .1, .3)), (x0 + x1) / 2, y1 + 8)
    bxx = min(max(p[2][0] * W, 400), W - 400) if rm else 800
    if getattr(s, 'n', None):
        cur = max([j for j, x in enumerate(s.n) if T >= x], default=-1)
        if cur >= 0 and T < s.tb: blend(fr, scl(R.circle_spr(88, NUMCOL[cur * 3], str(cur + 1)), pop(T, s.n[cur], .3)), bxx, 110)
    if hasattr(s, 'tw') and s.tw - .1 <= T < s.te + .15: k = FRM[s.i % 7]; f = M.F3D[k].shape; M.word_frame(fr, k, s.word, s.i, bxx, 150, min(640, 320 * f[1] / f[0]), pop(T, s.tw - .1), 1 if T < s.te else 1 - (T - s.te) / .15)
    if s.kind == 'vPull':
        for x0 in s.pl:
            if x0 <= T < x0 + .9: blend(fr, scl(title('PULL!', 190), pop(T, x0, .22) * (1 + .03 * math.sin(T * 30))), 760, 150)
        if s.name == 'team7' and T >= s.win: q_ = title('WE DID IT!', 150); blend(fr, scl(q_, pop(T, s.win, .3) * (1 + .015 * math.sin(T * 9))), 620, 130)
    if s.kind == 'vParty' and hasattr(s, 'hot'):
        j = max([j for j, x in enumerate(s.hot) if T >= x], default=-1)
        if j >= 0 and T < s.hot[j] + 1.0: x, y = p[2 + j]; blend(fr, scl(badge(WD[PK[j]], BG[PK[j]], 74), pop(T, s.hot[j], .25)), min(max(x * W, 260), W - 260), y * H - 40)
    if s.kind == 'vRow' and not hasattr(s, 'pt'):
        for j, w in enumerate(s.names):
            if T >= s.at[j]: x, y = p[2 + j]; blend(fr, scl(badge(w, BG[s.cols[j]], 50), pop(T, s.at[j], .3)), x * W, y * H)
        if hasattr(s, 'find'): blend(fr, scl(badge(f'Find the {s.find}!', (211, 47, 47), 76), pop(T, s.L[0][0], .3)), 690 if s.rt else 1230, 105)
    if hasattr(s, 'pt'): q_ = title('BYE-BYE!' if T >= s.tb else s.pt, 104); q_ = scl(q_, min(1, 810 / q_.shape[1])); blend(fr, scl(q_, 1 + .02 * math.sin(T * 11)), 860 - q_.shape[1] / 2, 85)
    l = next((l for l in s.L if l[0] <= T < l[1] + .22), None)
    if not l or l[2] in ('K', 'k!') or (hasattr(s, 'tw') and s.tw <= T < s.te) or (hasattr(s, 'find') and l[2] == 'a') or (s.kind == 'vTV' and T >= s.tv[0][0] and T < s.tve) or (s.kind == 'vTV' and l[2] == 'a'): return
    if l[2] == 'a': blend(fr, scl(badge(l[3], (57, 73, 171), 58), pop(T, l[0], .25)), 960, 75 if s.name.startswith('recap') else 1005); return
    if l[2][0] == 'm': x, y = p[1][0] * W, p[1][1] * H; b = speech_bubble(l[3], (230, 126, 34), 54, tail='left'); hw, hh = b.shape[1] / 2, b.shape[0] / 2; blend(fr, scl(b, pop(T, l[0], .25)), min(x + hw * .6, W - hw - 20), max(y - hh * 1.1, hh + 170)); return
    x, y = p[0][0] * W, p[0][1] * H; b = speech_bubble(l[3], (38, 166, 154), 50, tail='left'); hw, hh = b.shape[1] / 2, b.shape[0] / 2; cen = rm and p[2][0] * W > x
    if hasattr(s, 'pt'): q_ = title('BYE-BYE!' if T >= s.tb else s.pt, 104); q_ = scl(q_, min(1, 810 / q_.shape[1])); blend(fr, scl(q_, 1 + .02 * math.sin(T * 11)), 860 - q_.shape[1] / 2, 85)
    top = 165 if s.name == 'cold' and T < s.pl[0] else 15
    blend(fr, scl(b, pop(T, l[0], .25)), min(max(hw + 20, x + hw * (.05 if cen else .5)), W - hw - 20), max(y - hh, hh + top))
class CT: MUSIC = 'happy'; MUSIC_VOL = .18
AP.E._M.MUSIC = 'happy'; AP.E._M.MUSIC_VOL = .18; R.CUR_T = CT; build()
if __name__ == '__main__':
    md = sys.argv[1]; J = dict(tex='tex_gar', w=2560, h=1440, max=3); print([(f'{int(t + .5) // 60}:{int(t + .5) % 60:02d}', n) for t, n in tl.chapters])
    if md == 'jobs': json.dump(dict(J, jobs=JOBS), open('three/gar_jobs.json', 'w')); print(len(JOBS), sum(j['dur'] for j in JOBS) * 30)
    if md == 'prev':
        only = sys.argv[2].split(',') if len(sys.argv) > 2 else None; S2 = []; J2 = []
        for j, s in zip(JOBS, SC):
            if only and s.name not in only and s.kind not in only: continue
            d = s.t1 - s.t0; q = dict(j); q['prev'] = [round(x - s.t0, 2) for x in (s.tb - .4, s.tb + 2.6, s.tw + .9, s.te + .5)] if s.kind == 'vGrow' else ([.8, round(s.tv[0][0] - s.t0 + .7, 2), round(s.tv[1][0] - s.t0 + .6, 2), round(s.tv[2][0] - s.t0 + 1.2, 2), round(d - .7, 2)] if s.kind == 'vTV' else [round(x, 2) for x in (1.9, 3.2, 4.6, d - .6)] if s.kind == 'cWork' else [round(d * .2, 2), round(d * .45, 2), round(d * .7, 2), round(d * .92, 2)]); J2.append(q); S2.append(s)
        json.dump(dict(J, w=1280, h=720, max=999, jobs=J2), open('three/gar_p.json', 'w')); subprocess.run('node cap3d.mjs gar_p.json', shell=True, cwd='three'); i = 0; fs = []; PJ = json.load(open('three/prev/pos.json')) if os.path.exists('three/prev/pos.json') else None
        for j, s in zip(J2, S2):
            for q in j['prev']: fr = cv2.resize(cv2.imread(f'three/prev/{i:02d}.jpg'), (W, H)); overlay(fr, s, s.t0 + q, PJ[i]); i += 1; fs.append(cv2.resize(fr, (853, 480)))
        fs += [fs[0] * 0] * (-len(fs) % 3); cv2.imwrite('/tmp/gar_p.jpg', np.vstack([np.hstack(fs[a:a + 3]) for a in range(0, len(fs), 3)]))

