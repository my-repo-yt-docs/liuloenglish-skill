"""Lulo Builds a House! Eight construction machines come out of their garages and build a house for the little pig, step by step. Used through house_story_tl.py
   python3 house_story.py voices | jobs | prev [names]"""
import sys, os, json, subprocess, math, numpy as np, cv2, soundfile as sf
import moon as M; from moon import *
import music2
AP = M.AP; R = AP.R; SR = R.SR; VD = 'voice_house'; os.makedirs(VD, exist_ok=True); os.makedirs('three/hous', exist_ok=True); M.L3 = 1; W, H = 1920, 1080; BEAT = 60 / 138
nm = lambda z: ''.join(c for c in z.lower() if c.isalpha())
VM = dict(pig=('af_sky', 1.14))      # clean voices of the animals that speak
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
# key, narrator, clue, count, fact (narrator), do (Lulo), place, side (1 = garage on the right), garage colour
M8 = [('excavator', "Who is in the garage?", "I see a long arm!", 0, "The excavator digs a big hole!", "Scoop, scoop, scoop!", 0, 1, 0x5aa9e6),
 ('dump truck', None, "It can carry heavy rocks!", 1, "The dump truck tips the rocks!", "Tip, tip, tip!", 1, -1, 0x45c4a8),
 ('bulldozer', "Listen! A loud engine!", "It has a big, wide blade!", 1, "The bulldozer pushes the sand!", "Push, push, push!", 2, 1, 0x8e7bff),
 ('cement mixer', None, "Something goes round and round!", 0, "The cement mixer makes the floor!", "Spin, spin, spin!", 4, -1, 0xff8f7a),
 ('forklift', "This one is small and strong!", "I see two metal forks!", 1, "The forklift lifts the bricks!", "Lift, lift, lift!", 3, 1, 0xffc44d),
 ('crane', "Wow! This one is very tall!", "I see a big hook!", 1, "The crane brings the roof!", "Up, up, up!", 5, -1, 0x5aa9e6),
 ('road roller', None, "It has a big, heavy roller!", 0, "The road roller makes a road!", "Roll, roll, roll!", 1, 1, 0xff9ac0),
 ('tractor', "One more machine!", "It has two giant wheels!", 1, "The tractor brings the trees!", "Vroom, vroom, vroom!", 4, -1, 0x7fb8ff)]
cap = lambda k: k.capitalize(); WD = {r[0]: cap(r[0]) for r in M8}; fn = lambda k: k.replace(' ', '_')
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
    m = np.percentile(env[env > .01], 85) if (env > .01).any() else 1; env = np.convolve(np.clip(env / m, 0, 1), [.25, .5, .25], 'same'); s.c = AP.Clip3D(f'three/hous/{name}.mp4'); JOBS.append(dict(kind=kind, args=[args], env=[round(float(q), 2) for q in env], p3=1, dur=round(d + .5, 2), out=f'hous/{name}.mp4')); SC.append(s); return s
def cold(s):
    o = s.o; rain = lowp(np.random.default_rng(1).standard_normal(int(6.5 * SR)), 3) * .05; fx((rain * np.minimum(1, np.linspace(0, 20, len(rain))) * np.minimum(1, np.linspace(12, 0, len(rain)))).astype(np.float32), s.t0); fx(drum(.35, 50, .9), s.t0 + .05); tl.t += .25; a = s.ln('no', 'm:pig', "Oh no! I have no house!", .2); b = s.ln('can', 'k', "I can build a house!", .2); fx(real('sparkle', .35), b + .1); fx(sfx_pop(), b + .05, .8); c = s.ln('call', 'a', "Let's call the big machines!", .35); fx(horn(.14), c + .2); return dict(tp=o(b), sing=[[o(a), o(b) - .2], [o(c), o(c) + 1.2]], way=[[0, -9, .8], [.1, -4.1, .9], [o(b) - .1, -4.0, 1.5], [o(c), -3.6, 1.2]], seq=[[0, 'surprised'], [o(b), 'proud'], [o(c), 'excited']])
def guess(i, r):
    key, nar, clue, count, fact, do, pl, sd, col = r
    def f(s):
        o = s.o; w = WD[key]; s.word = w; s.i = i; shk = []; tl.t += .3; fx(engine(1.0, .08, 42), tl.t); shk.append(tl.t)
        if nar: s.ln('nar', 'a', nar)
        else: tl.t += .5
        a = s.ln('clue', 'k', clue, .3); fx(horn(.13, 300), tl.t - .2); shk.append(tl.t - .2); s.n = []
        if count:
            for j in range(3): s.n.append(tl.t + j); tl.clip(num(j + 1), at=tl.t + j); fx(drum(.3, 110), tl.t + j)
            tl.t += 3; shk += s.n
        else: tl.t += .4
        s.tb = tl.t; [fx(music2.wood(500 + 40 * q) * .5, s.tb + .07 * q, 1) for q in range(8)]; fx(scrape(.6, .1), s.tb); fx(engine(2.0, .13, 48, .5), s.tb + .35); fx(real('sparkle', .35), s.tb + .4); tl.t += 1.25; fx(horn(.2, 330 + 25 * (i % 4)), tl.t - .1); tl.t += .45
        rv = s.ln('rev', 'a', f"It's {'an' if key[0] in 'aeiou' else 'a'} {key}!"); h = s.ln('hello', 'k', f"Hello, {key}!", .35); q = s.ln('say', 'a', f"Say it with me... {key}!", .2); s.tw = q; s.ln('rep', 'k', f"{w}!", .45); s.te = tl.t; g = s.ln('go', 'k', ("Let's go!", "Come with me!", "To the new house!", "Let's build!")[i % 4], .1); tr = g + .45; fx(engine(1.5, .15, 52, .9), tr); fx(sfx_whoosh(), tr + .3, .6); tl.t = max(tl.t, tr + 1.25); AX = 2.45 * sd; d = -sd; P = {'excavator': dict(a1=.15, a2=.5), 'crane': dict(bo=.28, ext=0, rope=.55), 'forklift': {}}.get(key, {}); P2 = {'excavator': dict(a1=.5, a2=.1, a3=-.6), 'dump truck': dict(tip=.6), 'bulldozer': dict(bl=.5), 'forklift': dict(lift=.5), 'crane': dict(bo=.55, ext=.3, rope=.7)}.get(key, {})
        return dict(i=pl, key=key, ax=AX, c=col, ta=o(a) - .2, tb=o(s.tb), tr=o(tr), shk=[o(x) for x in shk], pose=P, pose2=P2, act=[[o(q), o(s.te)]], hop=[[o(h), o(h) + 1.0]], way=[[0, 4.6 * d, .6], [o(a) - .15, 1.9 * d, 1.5], [o(s.tb) - .1, 4.7 * d, .7], [o(q) - .1, 4.35 * d, 1.5], [o(g) - .05, 10 * d, .8]], seq=[[0, 'look'], [o(a), 'thinking'], *([[o(s.n[0]), 'excited']] if s.n else []), [o(s.tb), 'surprised'], [o(h), 'wave'], [o(q), 'happy'], [o(g), 'excited']])
    return f
TW = [1.3, 1.5, 1.4, 1.5, 1.4, 1.5, .5, .5]; GOOD = ["Good job!", "Good job!", "Nice and flat!", "The floor is ready!", "Look at the walls!", "Wow! A blue roof!", "What a nice road!", "It is beautiful!"]
def work(i, r):
    key, nar, clue, count, fact, do, pl, sd, col = r
    def f(s):
        o = s.o; fx(engine(1.3, .12, 50), s.t0); s.step = i
        if i in (1, 3): fx(beeps(3), s.t0 + .25)
        tl.t += .55; a = s.ln('fact', 'a', fact, .15); w0 = s.t0 + TW[i]; b = s.ln('do', 'k', do, .2); D = max(4.4, tl.t - w0 + .5); E_ = w0 + D; fx(engine(D, .08, 55), w0)
        if i == 0: [(fx(scrape(.5, .2), w0 + D / 3 * q + .4), fx(rocks(.5, .2), w0 + D / 3 * (q + .82))) for q in range(3)]
        if i == 1: fx(rocks(D - .9, .3), w0 + .5)
        if i == 2: fx(scrape(D * .8, .12), w0)
        if i == 3: [fx(gloop(.2), w0 + .4 + .28 * q) for q in range(int((D - .6) / .28))]
        if i == 4: [fx(music2.wood(620 + 50 * q) * .8, w0 + .7 + (D - 1.0) * (q + .8) / 9) for q in range(9)]
        if i == 5: fx(drum(.7, 75), w0 + D * .88); fx(real('correct', .25), w0 + D * .9)
        if i == 7: [fx(sfx_pop(), w0 + D * (.45 + .05 * q), .7) for q in range(8)]
        tl.t = max(tl.t, E_ - .25); g = s.ln('good', 'k' if i % 2 else 'a', GOOD[i], .3); fx(real('high_cheer', .33, 1.9, .5), g); fx(horn(.12, 340), g + .9); tl.t += .5
        return dict(st=i, key=key, tod=[0, 0, 1, 1, 1, 1, 2, 2][i], mir=i in (1, 3, 5), tw=TW[i], dw=round(E_ - w0, 2), cf=o(g), way=[[0, -5.0, .8], [o(b) - .1, -4.7, 2.2], [o(g) - .1, -4.9, 1.2]] if i < 6 else [[0, -4.9, -.9], [o(b) - .1, -4.3, -.9], [o(g) - .1, -2.2, .2]], seq=[[0, 'look'], [o(a), 'happy'], [o(b), ('dance', 'wiggle')[i % 2]], [o(g), 'excited']])
    return f
side = lambda P: [[-x, y, z] for x, y, z in P]
P4 = [[-1.0, 3.95, -.2], [3.4, 3.95, -.2], [-1.0, 1.1, .5], [3.4, 1.1, .5]]; P3 = [[-1.6, 1.6, .2], [1.75, 1.6, .2], [5.1, 1.6, .2]]
def rep(k, s): v = voice(f'{fn(k)}_rep', 'k', WD[k] + '!'); tl.clip(v, at=tl.t); s.L.append((tl.t, tl.t + len(v) / SR, 'K', '', v)); return len(v) / SR
def recap(ks, ln, i, rt=0, n0=0):
    def f(s):
        s.names = [WD[k] for k in ks]; fx(real('p_horn', .3), s.t0 + .05); tl.t += .2; s.ln('go', 'a', ln, .35); s.at = []
        for k in ks: s.at.append(tl.t); d = rep(k, s); fx(drum(.35, 110), tl.t - .05); fx(horn(.07, 360, 0), tl.t + d * .8); tl.t += max(1.2, d + .45)
        e = s.ln('yay', 'a', ("Great job, Lulo!", "You know all the machines!")[n0], .5); fx(real('high_cheer', .35, 2, .5), e); tl.t += .4; X = 4.95 if rt else -4.95; PP = side([P4[1], P4[0], P4[3], P4[2]]) if rt else P4
        return dict(i=i, mir=rt, ks=ks, P=PP, h=2.0, w=3.1, t=[s.o(x) for x in s.at], on=[[s.o(x), s.o(x) + 1.1, j] for j, x in enumerate(s.at)], end=s.o(e), cf=[s.o(e)], way=[[0, 9 if rt else -9, .9], [.05, X, .9], [s.o(s.at[1]), X * .88, 1.8], [s.o(s.at[3]), X, .9], [s.o(e) + .1, X * .86, 1.7]], seq=[[0, 'wave'], [s.o(s.at[0]), 'happy'], [s.o(e), 'dance']])
    return f
def find(ks, j, i, rt=0):
    def f(s):
        s.names = [WD[k] for k in ks]; s.at = [1e9] * 3; s.find = ks[j]; s.rt = rt; tl.t += .25; s.ln('ask', 'a', f"Find the {s.find}!", .2); fx(real('p_clock', .2, 2.4, .3), tl.t); tl.t += 2.6; b = s.ln('here', 'k', "Here it is!", .15); fx(real('correct', .3), b); s.tb = b; d = rep(ks[j], s); fx(horn(.13), tl.t + d); tl.t += d + .65; s.at[j] = b; X = 4.95 if rt else -4.95
        return dict(i=i, mir=rt, ks=ks, P=side(P3[::-1]) if rt else P3, h=2.6, w=3.15, t=[-1] * 3, on=[[s.o(b), 99, j]], dim=s.o(b), end=999, cf=[s.o(b)], way=[[0, 9 if rt else -9, .9], [.05, X, .9], [s.o(b) - 1.3, X * .88, 1.7], [s.o(b) + .1, X, .9]], seq=[[0, 'look'], [s.o(tl.t) - 3.5, 'thinking'], [s.o(b), 'excited']])
    return f
def ride(s):
    o = s.o; fx(engine(5, .13, 52), s.t0); tl.t += .35; a = s.ln('whee', 'k', "Whee! I am in a dump truck!", .3); b = s.ln('go', 'a', "Let's build the house!", .3); fx(horn(.18), b + 1.0); tl.t = max(tl.t + .4, s.t0 + 4.6); return dict(i=0, m=1, ks=['dump truck', 'excavator', 'bulldozer'], d=round(tl.t - s.t0, 2), seq=[[0, 'happy'], [o(b), 'excited']])
def hook(s):
    o = s.o; fx(engine(5.5, .1, 60, .4), s.t0); tl.t += .4; a = s.ln('up', 'k', "Up, up, up I go!", .35); b = s.ln('hold', 'a', "Hold on tight, Lulo!", .3); c = s.ln('fly', 'k', "I can see the house!", .5); fx(sfx_whoosh(), a + .2, .6); tl.t += .4; return dict(i=3, t0=o(a), seq=[[0, 'surprised'], [o(a), 'happy'], [o(b), 'excited'], [o(c), 'love']])
def real_tv(ks, ln, end, i, side):
    def f(s):
        o = s.o; fx(sfx_whoosh(), s.t0 + .05, .5); tl.t += .15; a = s.ln('look', *ln, .25); s.tv = []; s.side = side
        for j, (k, r, x) in enumerate(ks): t = tl.t; s.tv.append((t, fn(k), WD[k])); fx(sfx_pop(), t, .7); fx(engine(1.9, .1, 50 + 6 * j), t + .1); s.ln(fn(k), r, x, 0); tl.t = max(tl.t + .25, t + 2.1)
        s.tve = tl.t; b = s.ln('end', 'k', end, .35); fx(real('high_cheer', .3, 1.7, .5), b); tl.t += .2; X = -4.5 * side
        return dict(i=i, side=side, way=[[0, X, 1.0], [o(s.tv[1][0]) - .1, X * 1.03, 1.35], [o(s.tv[2][0]) - .1, X, .9], [o(b), X * .97, 1.5]], point=[[o(a), o(s.tv[0][0]) + .9], [o(s.tv[1][0]), o(s.tv[1][0]) + 1.0], [o(s.tv[2][0]), o(s.tv[2][0]) + 1.0]], cf=[o(b)], seq=[[0, 'excited'], [o(s.tv[0][0]), 'happy'], [o(s.tv[1][0]), 'surprised'], [o(s.tv[2][0]), 'love'], [o(b), 'dance']])
    return f
def ready(s):
    o = s.o; fx(real('p_horn', .35), s.t0 + .05); tl.t += .25; a = s.ln('done', 'a', "The new house is ready!", .3); d = tl.t; fx(scrape(.4, .08), d); fx(real('sparkle', .4), d); fx(real('high_cheer', .4, 2.2, .6), d + .2); tl.t += .55; b = s.ln('wow', 'm:pig', "Wow! My new house!", .3); c = s.ln('home', 'k', "Welcome home, little pig!", .3); e = s.ln('thx', 'm:pig', "Thank you, Lulo!", .5); fx(real('magic_dust', .35, 1.5), e); tl.t += .5; s.mm = 1
    return dict(door=o(d), pt=o(d) + .15, pw=[[0, 1.45, -.5], [o(d) + .3, .7, 1.3], [o(e) - .2, -.9, 1.5]], hop=[[o(b), o(b) + 1.6], [o(e), 99]], sing=[[o(b), o(b) + 1.5], [o(e), o(e) + 1.2]], hearts=[[o(e), 99]], cf=[o(d), o(e)], way=[[0, -3.6, 1.2], [o(d) - .1, -4.4, .9], [o(c) - .1, -3.7, 1.6]], seq=[[0, 'proud'], [o(d), 'surprised'], [o(b), 'happy'], [o(c), 'excited'], [o(e), 'love']])
def parade(s):
    o = s.o; fx(real('p_horn', .35), s.t0 + .05); tl.t += .25; s.ln('line', 'a', "Count the machines with Lulo!", .5); s.c12 = []; t0 = tl.t; fx(engine(9.5, .1, 50), t0 - 1)
    for j in range(8): v = num(j + 1); tl.clip(v, at=t0 + j); s.L.append((t0 + j, t0 + j + len(v) / SR, 'k!', '', v)); s.c12.append(t0 + j); fx(horn(.09, 300 + 22 * j, 0), t0 + j + .55)
    tl.t = t0 + 8.1; s.ce = tl.t; e = s.ln('all', 'a', "Eight big machines! Hooray!", .5); fx(real('high_cheer', .4, 2.4, .6), e); tl.t += .4
    return dict(ks=[r[0] for r in M8], t0=o(t0), end=o(e), way=[[0, 4.9, -.75], [o(t0) + 4, 5.2, -.8], [o(e) - .1, 0, 1.9]], seq=[[0, 'excited'], [o(t0), 'idle'], [o(t0) + 3, 'happy'], [o(e), 'dance']])
def bye(s):
    o = s.o; fx(real('p_horn', .3), s.t0 + .05); tl.t += .25; b = s.ln('great', 'a', "You are a great builder!", .4); k = s.ln('love', 'k', "I love big machines!", .6); c = s.ln('thx', 'a', "Thank you for playing, everyone!", .3); d = s.ln('bye', 'k', "Bye-bye! See you soon!", 1.5); [fx(real('high_cheer', .35, 2.2, .5), x) for x in (b, d)]; fx(horn(.15), k + 1.5); s.tb = d; s.party = 1
    return dict(hx=0, door=-2, pt=0, pw=[[0, 2.75, 1.0]], pm=1, hop=[[0, 99]], sing=[], fr=[['rabbit', -2.75, 1.0, .2], ['dog', 4.75, 1.2, .35], ['goat', -4.75, 1.2, .5]], mc=[['excavator', -5.3, -2.6, 1], ['tractor', 5.5, -2.6, -1]], hearts=[], cf=[.2, o(b), o(d)], way=[[0, -.3, 1.6], [o(k) - .1, 0, 2.2], [o(c), -.3, 1.5]], seq=[[0, 'excited'], [o(k), 'love'], [o(c), 'dance'], [o(d), 'wave']])
def build():
    ch = lambda n: tl.chapters.append((tl.t, n)); ch('No House!'); scene('cold', 'cOpen', cold); K = [r[0] for r in M8]
    for i, r in enumerate(M8):
        if i == 3: scene('ride', 'cRide', ride)
        if i == 6: scene('hook', 'cHook', hook)
        ch(WD[r[0]]); scene(fn(r[0]), 'cGuess', guess(i, r)); scene('w_' + fn(r[0]), 'cWork', work(i, r))
        if i % 4 == 3:
            q = i // 4; ch('Say Them All!'); k4 = K[i - 3:i + 1]; scene(f'recap{i}', 'cRow', recap(k4, ("Let's say them all!", "Say them with Lulo!")[q], (2, 5)[q], q, q)); G = [([k4[1], k4[3], k4[0]], 1), ([k4[2], k4[0], k4[1]], 0)]; [scene(f'find{i}{n}', 'cRow', find(g, j, [[3, 1], [0, 2]][q][n], (q + n) % 2)) for n, (g, j) in enumerate(G)]
            if i == 3: scene('tv0', 'cTV', real_tv([('excavator', 'k', "A real excavator!"), ('dump truck', 'a', "A real dump truck!"), ('cement mixer', 'k', "A real cement mixer!")], ('a', "Look! Real machines!"), "They are so big!", 4, 1))
            if i == 7: scene('tv1', 'cTV', real_tv([('crane', 'a', "A real crane!"), ('road roller', 'k', "A real road roller!"), ('tractor', 'a', "A real tractor!")], ('k', "More real machines!"), "So strong!", 1, -1))
    ch('The House Is Ready!'); scene('ready', 'cFinal', ready); ch('Count to 8'); scene('parade', 'cParade', parade); scene('bye', 'cFinal', bye); print('dur', round(tl.t, 1), len(SC), flush=True)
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
    C5 = [(211, 47, 47), (46, 125, 50), (57, 73, 171), (230, 81, 0), (0, 121, 107)]; rm = s.kind == 'cGuess'
    if s.name == 'cold': blend(fr, scl(title('BUILD A HOUSE!', 140), pop(T, s.t0 + .1, .3) * (1 + .015 * math.sin(T * 9))), 960, 85)
    if s.kind == 'cTV':
        x0, y0, x1, y1 = int(p[2][0] * W) - 3, int(p[2][1] * H) - 8, int(p[3][0] * W) + 9, int(p[3][1] * H) + 2; j = max([j for j, q in enumerate(s.tv) if T >= q[0]], default=-1)
        reg = fr[y0:y1, x0:x1]; m = cv2.GaussianBlur((reg.max(2) < 45).astype(np.float32), (3, 3), 0)[..., None]      # only the dark screen: the star of the pointer stays in front
        im = real_frame(s.tv[max(j, 0)][1], (T - s.tv[j][0]) if j >= 0 else 0, (x1 - x0, y1 - y0)).astype(np.float32)
        if j < 0: q = pop(T, s.t0 + .1, .4); im = np.full_like(im, (60, 70, 200)) 
        fl = max(0, 1 - (T - s.tv[j][0]) / .22) if j >= 0 else 0; im = im * (1 - fl) + 255 * fl; fr[y0:y1, x0:x1] = (reg * (1 - m) + im * m).astype(np.uint8)
        if j < 0: blend(fr, scl(title('REAL MACHINES!', 104), q), (x0 + x1) / 2, (y0 + y1) / 2)
        elif T < s.tve: k = s.tv[j][1]; blend(fr, scl(badge(s.tv[j][2], C5[j], 70), pop(T, s.tv[j][0] + .1, .3)), (x0 + x1) / 2, y1 + 8)
    bxx = min(max(p[2][0] * W, 400), W - 400) if rm else 800
    if getattr(s, 'n', None):
        cur = max([j for j, x in enumerate(s.n) if T >= x], default=-1)
        if cur >= 0 and T < s.tb: blend(fr, scl(R.circle_spr(88, NUMCOL[cur * 3], str(cur + 1)), pop(T, s.n[cur], .3)), bxx, 110)
    if hasattr(s, 'tw') and s.tw - .1 <= T < s.te + .15: k = FRM[s.i % 7]; f = M.F3D[k].shape; M.word_frame(fr, k, s.word, s.i, bxx, 150, min(640, 320 * f[1] / f[0]), pop(T, s.tw - .1), 1 if T < s.te else 1 - (T - s.te) / .15)
    if s.name == 'parade':
        cur = max([j for j, x in enumerate(s.c12) if T >= x], default=-1)
        if cur >= 0 and T < s.ce + 2: blend(fr, scl(R.circle_spr(105, NUMCOL[cur % len(NUMCOL)], str(cur + 1)), pop(T, s.c12[cur], .3)), 235, 200)
    if s.name == 'ready': blend(fr, scl(title('THE HOUSE IS READY!', 118), pop(T, s.L[0][0], .3) * (1 + .015 * math.sin(T * 9))), 960, 80)
    if s.kind == 'cRow' and not hasattr(s, 'party'):
        for j, w in enumerate(s.names):
            if T >= s.at[j]: x, y = p[2 + j]; blend(fr, scl(badge(w, C5[j], 46), pop(T, s.at[j], .3)), x * W, y * H)
        if hasattr(s, 'find'): blend(fr, scl(badge(f'Find the {s.find}!', (211, 47, 47), 76), pop(T, s.L[0][0], .3)), 690 if s.rt else 1230, 105)
    if hasattr(s, 'party'): blend(fr, scl(title('BYE-BYE!' if T >= s.tb else 'GREAT JOB!', 115), 1 + .03 * math.sin(T * 11)), 960, 75)
    l = next((l for l in s.L if l[0] <= T < l[1] + .22), None)
    if not l or l[2] in ('K', 'k!') or (hasattr(s, 'tw') and s.tw <= T < s.te) or (hasattr(s, 'find') and l[2] == 'a') or (s.kind == 'cTV' and T >= s.tv[0][0] and T < s.tve) or (s.kind == 'cTV' and l[2] == 'a'): return
    if l[2] == 'a': blend(fr, scl(badge(l[3], (57, 73, 171), 58), pop(T, l[0], .25)), 960, 1005); return
    if l[2][0] == 'm': x, y = p[1][0] * W, p[1][1] * H; b = speech_bubble(l[3], (230, 126, 34), 54, tail='left'); hw, hh = b.shape[1] / 2, b.shape[0] / 2; blend(fr, scl(b, pop(T, l[0], .25)), min(x + hw * .6, W - hw - 20), max(y - hh * 1.1, hh + 170)); return
    x, y = p[0][0] * W, p[0][1] * H; b = speech_bubble(l[3], (38, 166, 154), 50, tail='left'); hw, hh = b.shape[1] / 2, b.shape[0] / 2; cen = rm and p[2][0] * W > x
    if hasattr(s, 'party'): blend(fr, scl(b, pop(T, l[0], .25)), 960, 1080 - hh - 15); return
    top = 165 if s.name in ('cold', 'ready') else 15
    blend(fr, scl(b, pop(T, l[0], .25)), min(max(hw + 20, x + hw * (.05 if cen else .5)), W - hw - 20), max(y - hh, hh + top))
class CT: MUSIC = 'happy'; MUSIC_VOL = .18
AP.E._M.MUSIC = 'happy'; AP.E._M.MUSIC_VOL = .18; R.CUR_T = CT; build()
if __name__ == '__main__':
    md = sys.argv[1]; J = dict(tex='tex_zod', w=2560, h=1440, max=3); print([(f'{int(t + .5) // 60}:{int(t + .5) % 60:02d}', n) for t, n in tl.chapters])
    if md == 'jobs': json.dump(dict(J, jobs=JOBS), open('three/house_jobs.json', 'w')); print(len(JOBS), sum(j['dur'] for j in JOBS) * 30)
    if md == 'prev':
        only = sys.argv[2].split(',') if len(sys.argv) > 2 else None; S2 = []; J2 = []
        for j, s in zip(JOBS, SC):
            if only and s.name not in only and s.kind not in only: continue
            d = s.t1 - s.t0; q = dict(j); q['prev'] = [round(x - s.t0, 2) for x in (s.tb - .4, s.tb + 2.6, s.tw + .9, s.te + .5)] if s.kind == 'cGuess' else ([.8, round(s.tv[0][0] - s.t0 + .7, 2), round(s.tv[1][0] - s.t0 + .6, 2), round(s.tv[2][0] - s.t0 + 1.2, 2), round(d - .7, 2)] if s.kind == 'cTV' else [round(x, 2) for x in (1.9, 3.2, 4.6, d - .6)] if s.kind == 'cWork' else [round(d * .2, 2), round(d * .45, 2), round(d * .7, 2), round(d * .92, 2)]); J2.append(q); S2.append(s)
        json.dump(dict(J, w=1280, h=720, max=999, jobs=J2), open('three/house_p.json', 'w')); subprocess.run('node cap3d.mjs house_p.json', shell=True, cwd='three'); i = 0; fs = []; PJ = json.load(open('three/prev/pos.json')) if os.path.exists('three/prev/pos.json') else None
        for j, s in zip(J2, S2):
            for q in j['prev']: fr = cv2.resize(cv2.imread(f'three/prev/{i:02d}.jpg'), (W, H)); overlay(fr, s, s.t0 + q, PJ[i]); i += 1; fs.append(cv2.resize(fr, (853, 480)))
        fs += [fs[0] * 0] * (-len(fs) % 3); cv2.imwrite('/tmp/house_p.jpg', np.vstack([np.hstack(fs[a:a + 3]) for a in range(0, len(fs), 3)]))

