"""Dinosaur Surprise Eggs: Lulo in Dinosaur Valley opens 11 eggs and finds out who the big shadow is (T-Rex). Used through dino_story_tl.py
   python3 dino_story.py voices | jobs | prev [names]"""
import sys, os, json, subprocess, math, numpy as np, cv2, soundfile as sf
import moon as M; from moon import *
import music2
AP = M.AP; R = AP.R; SR = R.SR; VD = 'voice_dino'; os.makedirs(VD, exist_ok=True); os.makedirs('three/dinos', exist_ok=True); M.L3 = 1; W, H = 1920, 1080; CX = 1230
nm = lambda z: ''.join(c for c in z.lower() if c.isalpha())
SAY = {'t-rex': 'tee rex'}
def voice(k, r, x):
    f = f'{VD}/{k}.wav'
    if not os.path.exists(f):
        y = x.replace('T-Rex', 'Tee Rex').replace('t-rex', 'tee rex'); best = None
        for sp in ((.92, .88, 1.0) if r == 'a' else (1.0, .92, .85, 1.08)):
            try: a = AP.level_voice(AP.say(y, sp)) if r == 'a' else AP.kid(y, sp)
            except IndexError: continue
            h = AP.heard(a); best = best or (a, h)
            if nm(h) in (nm(x), nm(y)): best = (a, h); break
        sf.write(f, best[0], 24000); print('OK ' if nm(best[1]) in (nm(x), nm(y)) else 'CHECK', k, x, '|', best[1], flush=True)
    return sf.read(f)[0].astype(np.float32)
def pitch(a, k): x = np.arange(0, len(a) - 1, k); return np.interp(x, np.arange(len(a)), a).astype(np.float32)
def roar(k=1.0, v=.5, n=2, d=1.6): a = pitch(real(f'd_roar{n}', 1), k)[:int(d * SR)].copy(); m = int(.3 * SR); a[-m:] *= np.linspace(1, 0, m); a[:400] *= np.linspace(0, 1, 400); return a * v
def thud(v=.5): n = int(.35 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * (75 * t - 60 * t * t)) * np.exp(-t * 11) * v).astype(np.float32)
def honk(v=.3): return pitch(real('e_trumpet1', 1, .9), .8) * v
num = lambda j: sf.read(f'voice_veh/vn{j}.wav')[0].astype(np.float32); flap = lambda: real('d_flap', .5, .5); click = lambda: np.concatenate([music2.wood(1500), np.zeros(int(.05 * SR)), music2.wood(1900)]).astype(np.float32) * .7
# key, word, narrator, clue, fact, do, move, count, sound, roar pitch, board text
D12 = [('triceratops', 'Triceratops', None, "I see three horns!", "It has a big, strong head!", "Stomp, stomp, stomp!", 'walk', 0, thud, 1.25, 'Tricera- tops'),
 ('stegosaurus', 'Stegosaurus', "Another egg! It is moving!", "I see pointy plates!", "It has a long row of plates!", "Shake, shake, shake!", 'shake', 1, click, 1.4, 'Stego- saurus'),
 ('parasaurolophus', 'Parasaurolophus', "Listen! Toot, toot!", "It has a long, funny hat!", "It can sing like a trumpet!", "Toot, toot, toot!", 'munch', 1, honk, 0, 'Parasauro- lophus'),
 ('pteranodon', 'Pteranodon', "Look up! What can it be?", "I see two big wings!", "It is a flying reptile!", "Flap, flap, flap!", 'fly', 1, flap, 2.0, 'Ptera- nodon'),
 ('brachiosaurus', 'Brachiosaurus', "Wow! This one is tall!", "What a long neck!", "It eats leaves from tall trees!", "Munch, munch, munch!", 'munch', 1, click, 1.05, 'Brachio- saurus'),
 ('ankylosaurus', 'Ankylosaurus', None, "I see a big round tail!", "Its tail is like a hammer!", "Swing, swing, swing!", 'swing', 0, sfx_whoosh, 1.3, 'Ankylo- saurus'),
 ('velociraptor', 'Velociraptor', "This egg cannot wait!", "I see pretty feathers!", "It can run very fast!", "Run, run, run!", 'run', 1, sfx_whoosh, 1.9, 'Veloci- raptor'),
 ('plesiosaurus', 'Plesiosaurus', "Splash! An egg in the water!", "I see four flippers!", "It swims in the sea!", "Swim, swim, swim!", 'swim', 1, lambda: real('splash', .2, .7), 1.6, 'Plesio- saurus'),
 ('pachycephalosaurus', 'Pachycephalosaurus', "Knock, knock! Who is there?", "What a round head!", "Its head is very hard!", "Bonk, bonk, bonk!", 'bonk', 1, lambda: music2.wood(700) * 1.2, 1.5, 'Pachycephalo- saurus'),
 ('diplodocus', 'Diplodocus', "This one is very, very long!", "What a long tail!", "It is as long as two buses!", "Walk, walk, walk!", 'walk', 1, thud, 1.0, 'Diplo- docus'),
 ('spinosaurus', 'Spinosaurus', "One more egg! Be brave, Lulo!", "Look! A big sail!", "It loves to eat fish!", "Snap, snap, snap!", 'hop', 1, click, 1.1, 'Spino- saurus')]
COL = [['#ff4d8d', '#ffd93d', '#8a5bff'], ['#ffb52e', '#ffffff', '#1fa9e8'], ['#37c871', '#fff3b0', '#ff6b4a'], ['#3ec6ff', '#ffd93d', '#ff4d6d'], ['#a46bff', '#ffffff', '#ff9ad5'], ['#ff7a3d', '#ffe680', '#2fb89a']]
tl = AP.TL(); tl.chapters = []; SC = tl.scenes; JOBS = []; fx = lambda a, at, v=1: tl.clip(a, at=at, vol=v, kind='sfx')
class Sc3:
    def draw(s, fr, t): im, p = s.c.at(t); fr[:] = im; overlay(fr, s, t + s.t0, p)
def scene(name, kind, body):
    s = Sc3(); s.t0 = tl.t; s.L = []; s.name = name; s.kind = kind
    def ln(k, r, x, gap=.25): a = voice(name + '_' + k, r, x); tl.clip(a, at=tl.t); s.L.append((tl.t, tl.t + len(a) / SR, r, x, a)); at = tl.t; tl.t += len(a) / SR + gap; return at
    s.ln = ln; s.o = lambda x: round(x - s.t0, 3); args = body(s); s.t1 = tl.t; d = s.t1 - s.t0; env = np.zeros(int(d * 30) + 14)
    for a, b, r, x, w in s.L:
        if r == 'k':
            for i in range(int(len(w) / SR * 30)):
                j = int((a - s.t0) * 30) + i
                if j < len(env): env[j] = np.sqrt(np.mean(w[int(i * SR / 30):int((i + 1) * SR / 30)] ** 2))
    m = np.percentile(env[env > .01], 85) if (env > .01).any() else 1; env = np.convolve(np.clip(env / m, 0, 1), [.25, .5, .25], 'same'); s.c = AP.Clip3D(f'three/dinos/{name}.mp4'); JOBS.append(dict(kind=kind, args=[args], env=[round(float(q), 2) for q in env], p3=1, dur=round(d + .5, 2), out=f'dinos/{name}.mp4')); SC.append(s); return s
def stomps(a, b, v=.8): [fx(thud(), x, v) for x in np.arange(a, b, .45)]
EGGS = [[-1.9, 3.2, .62, COL[0]], [.3, 3.7, .52, COL[3]], [2.5, 3.3, .6, COL[5]]]
def cold(s):
    stomps(s.t0, s.t0 + 4.6); fx(roar(.9, .45), s.t0 + .05); tl.t += .55; s.ln('whoa', 'k', "Whoa! Who is that?"); b = s.ln('goal', 'a', "Open the dinosaur eggs to find out!", .4); return dict(seq=[[0, 'surprised'], [s.o(b), 'excited']], dur=round(tl.t - s.t0, 2), i=0, to=-1.5, eggs=EGGS, roar=[.05], **{'from': 9.5})
def tease(n, L):
    def f(s):
        stomps(s.t0, s.t0 + 4); fx(roar(.85, .4), s.t0 + .1); tl.t += .7; T_ = [s.ln(f'l{j}', r, x, .3) for j, (r, x) in enumerate(L)]; tl.t += .3; s.q = T_[1]; return dict(seq=[[0, 'surprised'], [s.o(T_[1]), 'thinking'], [s.o(T_[2]), 'excited']], to=3.0, dur=4, ease=1, i=[3, 1][n], roar=[.1], **{'from': 12})
    return f
def animal(i, r):
    key, word, nar, clue, fact, do, mv, count, snd, rp, bd = r
    def f(s):
        o = s.o; s.word = bd; s.i = i; drop = i % 3 != 0; fx(sfx_whoosh(), s.t0, .4); shk = [s.t0 + (.95 if drop else .25)]
        if drop: fx(real('e_boing1', .25, .5), s.t0 + .33, .8)
        fx(real('rustle', .35, .8), shk[0]); tl.t += .55 if drop else .3
        if nar: s.ln('nar', 'a', nar)
        a = s.ln('clue', 'k', clue, .3); shk.append(tl.t - .3); fx(real('rustle', .3, .6), tl.t - .3); s.n = []
        if count:
            for j in range(3): s.n.append(tl.t + j); tl.clip(num(j + 1), at=tl.t + j); fx(real('e_crack1', .35)[int(.9 * SR):], tl.t + j + .1)
            tl.t += 3; shk += s.n
        else: tl.t += .45; fx(real('d_crack1', .4)[int(.4 * SR):], tl.t - .7); shk.append(tl.t - .75)
        s.tb = tl.t; fx(real('d_crack1', .6)[int(.38 * SR):], s.tb - .05); fx(real('sparkle', .35), s.tb + .1); fx(sfx_pop(), s.tb, .8); tl.t += .25; ro = []
        if rp: fx(roar(rp, .42 if rp < 1.5 else .3, 2, 1.1 if rp < 1.5 else .8), s.tb + .15); ro.append(o(s.tb + .15)); tl.t += .9
        else: fx(honk(), s.tb + .15); fx(honk(.25), s.tb + .6); ro.append(o(s.tb + .15)); tl.t += .9
        rv = s.ln('rev', 'a', "Wow! It's a parasaurolophus!" if i == 2 else f"It's {'an' if word[0] in 'AEIOU' else 'a'} {word.lower()}!"); h = s.ln('hello', 'k', f"Hello, {word.lower()}!", .35); w = s.ln('say', 'a', f"Say it with me... {word.lower()}!", .2); s.tw = w; s.ln('rep', 'k', f"{word}!", .5); s.te = tl.t; fc = s.ln('fact', 'a', fact, .15); dn = s.ln('do', 'k', do, .2); [fx(snd(), dn + .1 + q * .45, 1) for q in range(3)]
        fx(real('high_cheer', .3, 1.6, .5), tl.t - .3); tl.t += .75
        return dict(key=key, i=[0, 1, 0, 2, 3, 1, 0, 2, 3, 0, 2][i], cols=COL[i % 6], drop=drop, ta=o(a) - .2, n=[o(x) for x in s.n], shk=[o(x) for x in shk], tb=o(s.tb), roar=ro, seq=[[0, 'look' if count else 'surprised'], [o(a), 'thinking'], *([[o(s.n[0]), 'excited']] if s.n else []), [o(s.tb), 'surprised'], [o(h), 'wave'], [o(w), 'happy'], [o(fc), 'idle'], [o(dn), 'dance'], [o(tl.t - .9), ('love', 'proud', 'excited')[i % 3]]], sing=[[o(h) - .05, o(h) + 1.0]], act=[o(dn), o(tl.t)], mv=mv)
    return f
WD = {r[0]: r[1] for r in D12}; WD['trex'] = 'T-Rex'
def recap(ks, ln, i):
    def f(s):
        s.names = [WD[k] for k in ks]; fx(real('p_horn', .3), s.t0 + .05); tl.t += .2; a = s.ln('go', 'a', ln, .35); s.at = []
        for k in ks: v = voice(f'{k}_rep', 'k', WD[k] + '!'); tl.clip(v, at=tl.t); s.L.append((tl.t, tl.t + len(v) / SR, 'K', '', v)); s.at.append(tl.t); fx(sfx_pop(), tl.t - .05, .6); tl.t += max(1.2, len(v) / SR + .4)
        e = s.ln('yay', 'a', "Great job, Lulo!", .5); fx(real('high_cheer', .35, 2, .5), e); tl.t += .4; P = [[-1.75, 3.75, -.2], [1.75, 3.75, -.2], [5.25, 3.75, -.2], [0, .95, .5], [3.6, .95, .5]]
        return dict(i=i, ks=ks, P=P, h=2.15, w=3.0, t=[s.o(x) for x in s.at], on=[[s.o(x), s.o(x) + 1.0, j] for j, x in enumerate(s.at)], end=s.o(e), cf=[s.o(e)], seq=[[0, 'wave'], [s.o(s.at[0]), 'happy'], [s.o(e), 'dance']])
    return f
def find(ks, j, i):
    def f(s):
        s.names = [WD[k] for k in ks]; s.at = [1e9] * 3; tl.t += .25; s.ln('ask', 'a', f"Find the {WD[ks[j]].lower()}!", .2); s.find = WD[ks[j]]; fx(real('p_clock', .2, 2.4, .3), tl.t); tl.t += 2.6; b = s.ln('here', 'k', "Here it is!", .15); fx(real('correct', .3), b); s.tb = b; v = voice(f'{ks[j]}_rep', 'k', WD[ks[j]] + '!'); tl.clip(v, at=tl.t); s.L.append((tl.t, tl.t + len(v) / SR, 'K', '', v)); tl.t += len(v) / SR + .6; s.at[j] = b
        return dict(i=i, ks=ks, P=[[-1.6, 1.75, .2], [1.75, 1.75, .2], [5.1, 1.75, .2]], h=2.6, w=3.0, t=[-1, -1, -1], on=[[s.o(b), 99, j]], dim=s.o(b), end=999, cf=[s.o(b)], seq=[[0, 'look'], [s.o(tl.t) - 3.5, 'thinking'], [s.o(b), 'excited']])
    return f
def ride(ks, ln, i):
    def f(s):
        stomps(s.t0 + .2, s.t0 + 4, .35); tl.t += .35; [s.ln(f'l{j}', r, x, .3) for j, (r, x) in enumerate(ln)]; tl.t = max(tl.t + .4, s.t0 + 4.4); return dict(i=i, ks=ks, d=round(tl.t - s.t0, 2), seq=[[0, 'happy']])
    return f
def final(s):
    stomps(s.t0, s.t0 + 3.6); fx(roar(.85, .4), s.t0 + .1); tl.t += .7; s.ln('back', 'k', "The big shadow is here!"); b = s.ln('cnt', 'a', "Count with Lulo!", .25); s.n = []
    for j in range(3): s.n.append(tl.t + j); tl.clip(num(j + 1), at=tl.t + j)
    tl.t += 3; s.tb = tl.t; r1 = s.tb + .1; fx(roar(.95, .6, 1, 1.8), r1); fx(real('sparkle', .4), s.tb + .1); fx(real('p_boom1', .35), s.tb); fx(real('high_cheer', .4, 2.4, .6), s.tb + 1.2); tl.t += 1.9; s.ln('rev', 'a', "It's a T-Rex!"); h = s.ln('hello', 'k', "Wow! Hello, T-Rex!", .35); w = s.ln('say', 'a', "Say it with me... T-Rex!", .2); s.tw = w; voice('trex_rep', 'k', "T-Rex!"); s.ln('rep', 'k', "T-Rex!", .5); s.te = tl.t; c = s.ln('fact', 'a', "T-Rex has big teeth and tiny arms!", .2); g = s.ln('song', 'k', "Let's roar together!", .15); q = tl.t; fx(roar(.95, .55, 1, 1.9), q); tl.t += 1.9; n = s.ln('nice', 'k', "You are so friendly!", .5); tl.t += .6; s.word = 'T-Rex'; s.i = 2
    return dict(seq=[[0, 'surprised'], [s.o(b), 'thinking'], [s.o(s.n[0]), 'excited'], [s.o(s.tb), 'surprised'], [s.o(h), 'wave'], [s.o(w), 'happy'], [s.o(c), 'excited'], [s.o(q), 'roar'], [s.o(n), 'love']], sing=[[s.o(h), s.o(h) + 1.2]], to=2.4, dur=3.6, ease=1, i=0, tb=s.o(s.tb), roar=[.1, s.o(r1), s.o(q)], dance=[[s.o(n), 99]], **{'from': 12})
def party(s):
    ks = ['pteranodon', 'parasaurolophus', 'velociraptor', 'plesiosaurus', 'stegosaurus', 'pachycephalosaurus', 'spinosaurus', 'ankylosaurus', 'triceratops', 'brachiosaurus', 'diplodocus', 'trex']; fx(real('p_horn', .35), s.t0 + .05); tl.t += .25; a = s.ln('all', 'a', "You found all the dinosaur friends!", .35); b = s.ln('fun', 'k', "I love dinosaurs!", 1.2); c = s.ln('bye', 'a', "Thank you for playing, everyone!", .3); d = s.ln('bye2', 'k', "Bye-bye! See you soon!", 1.6); [fx(real('high_cheer', .35, 2.2, .5), x) for x in (a, d)]; fx(roar(1.1, .3), b + 1.4); s.tb = d; s.party = 1
    P = [[x, 4.3, -1.2] for x in (-4.9, -1.65, 1.65, 4.9)] + [[x, 2.2, -.4] for x in (-5.5, -3.05, 3.05, 5.5)] + [[x, .08, 1.0] for x in (-5.1, -2.75, 2.75, 5.1)]
    return dict(i=0, ks=ks, P=P, h=1.5, w=2.1, K=.42, x0=0, t=[round(.1 + .1 * j, 2) for j in range(12)], on=[], end=.1, roar=[s.o(b) + 1.4], cf=[.2, s.o(b), s.o(d)], seq=[[0, 'excited'], [s.o(b), 'love'], [s.o(c), 'dance'], [s.o(d), 'wave']])
def build():
    ch = lambda n: tl.chapters.append((tl.t, n)); ch('The Big Shadow'); scene('cold', 'dinoGiant', cold); K = [r[0] for r in D12]
    RD = {1: (['triceratops', 'stegosaurus'][:1], "Giddy up, triceratops!", "Let's find the next egg!", 0), 5: (['brachiosaurus', 'parasaurolophus', 'pteranodon'], "Wow! I am so high up!", "Look! More eggs over there!", 1), 8: (['triceratops', 'ankylosaurus', 'velociraptor'], "Come on, dinosaur friends!", "Keep looking, Lulo!", 0), 10: (['diplodocus', 'pachycephalosaurus'], "Almost there!", "One last egg, and then the big one!", 3)}
    for i, r in enumerate(D12):
        if i == 3: scene('tease0', 'dinoGiant', tease(0, [('k', "Oh! The big shadow is back!"), ('a', "It has very tiny arms!"), ('k', "Who can it be?")]))
        if i == 7: scene('tease1', 'dinoGiant', tease(1, [('k', "Listen! What a loud roar!"), ('a', "It has very big teeth!"), ('k', "I think I know!")]))
        if i in RD: k, x, y, b = RD[i]; scene(f'ride{i}', 'dinoRide', ride(k, [('k', x), ('a', y)], b))
        ch(r[1]); scene(r[0], 'dinoEgg', animal(i, r))
        if i in (4, 9):
            ch('Say Them All!'); k5 = K[i - 4:i + 1]; scene(f'recap{i}', 'dinoRow', recap(k5, "Let's say them all!", 2 if i == 4 else 0)); G = [([k5[0], k5[3], k5[1]], 1), ([k5[2], k5[4], k5[0]], 2), ([k5[4], k5[1], k5[3]], 0)]
            for n, (g, j) in enumerate(G): scene(f'find{i}{n}', 'dinoRow', find(g, j, (i + n) % 4))
    ch('T-Rex!'); scene('trex', 'dinoGiant', final); scene('party', 'dinoRow', party); print('dur', round(tl.t, 1), len(SC), flush=True)
FRM = ['tv_red', 'chalkboard', 'cloud_sky', 'notebook_pencil', 'sticky_pink', 'book_open', 'wood_sign']
def overlay(fr, s, T, p):
    C5 = [(211, 47, 47), (46, 125, 50), (57, 73, 171), (230, 81, 0), (0, 121, 107)]
    if s.kind == 'dinoGiant':
        if s.name == 'cold': blend(fr, scl(fword_spr('DINOSAUR EGGS!', 150, 3), pop(T, s.t0 + .2, .3) * (1 + .015 * math.sin(T * 9))), 960, 120)
        elif hasattr(s, 'q') and T > s.q: blend(fr, scl(fword_spr('?', 330, 1), pop(T, s.q, .4) * (1 + .04 * math.sin(T * 6))), 1250, 480)
    if getattr(s, 'n', None):
        cur = max([j for j, x in enumerate(s.n) if T >= x], default=-1)
        if cur >= 0 and T < s.tb: blend(fr, scl(R.circle_spr(92, NUMCOL[cur * 3], str(cur + 1)), pop(T, s.n[cur], .3)), CX if s.kind == 'dinoEgg' else 700, 125)
    if hasattr(s, 'tw') and s.tw - .1 <= T < s.te + .3: k = FRM[s.i % 7]; f = M.F3D[k].shape; M.word_frame(fr, k, s.word, s.i, CX if s.kind == 'dinoEgg' else 560, 150, min(700, 345 * f[1] / f[0]), pop(T, s.tw - .1), 1 if T < s.te else 1 - (T - s.te) / .3)
    if s.kind == 'dinoRow' and not hasattr(s, 'party'):
        for j, w in enumerate(s.names):
            if T >= s.at[j]: x, y = p[2 + j]; blend(fr, scl(badge(w, C5[j], 48 if hasattr(s, 'find') else 40), pop(T, s.at[j], .3)), x * W, y * H)
        if hasattr(s, 'find'): blend(fr, scl(badge(f'Find the {s.find if s.find == "T-Rex" else s.find.lower()}!', (211, 47, 47), 76), pop(T, s.L[0][0], .3)), CX, 105)
    if hasattr(s, 'party'): blend(fr, scl(fword_spr('BYE-BYE!' if T >= s.tb else 'GREAT JOB!', 105, 3), 1 + .03 * math.sin(T * 11)), 960, 75)
    l = next((l for l in s.L if l[0] <= T < l[1] + .22), None)
    if not l or l[2] == 'K' or (hasattr(s, 'tw') and s.tw <= T < s.te) or (hasattr(s, 'find') and l[2] == 'a'): return
    if l[2] == 'a': blend(fr, scl(badge(l[3], (57, 73, 171), 58), pop(T, l[0], .25)), 960, 1005); return
    x, y = p[0][0] * W, p[0][1] * H; b = speech_bubble(l[3], (38, 166, 154), 50, tail='left'); hw, hh = b.shape[1] / 2, b.shape[0] / 2
    if hasattr(s, 'party'): blend(fr, scl(b, pop(T, l[0], .25)), 960, 1080 - hh - 15); return
    blend(fr, scl(b, pop(T, l[0], .25)), hw + 20 if s.kind == 'dinoGiant' else min(max(hw + 20, min(x + hw * .5, (880 if s.name == 'pachycephalosaurus' else 1000) - hw if s.kind == 'dinoEgg' and hw < 480 else W)), W - hw - 20), max(y - hh, hh + 15))
class CT: MUSIC = 'happy'; MUSIC_VOL = .18
AP.E._M.MUSIC = 'happy'; AP.E._M.MUSIC_VOL = .18; R.CUR_T = CT; build()
if __name__ == '__main__':
    md = sys.argv[1]; J = dict(tex='tex_dn', w=2560, h=1440, max=3); print([(f'{int(t + .5) // 60}:{int(t + .5) % 60:02d}', n) for t, n in tl.chapters])
    if md == 'jobs': json.dump(dict(J, jobs=JOBS), open('three/dino_jobs.json', 'w')); print(len(JOBS), sum(j['dur'] for j in JOBS) * 30)
    if md == 'prev':
        only = sys.argv[2].split(',') if len(sys.argv) > 2 else None; S2 = []; J2 = []
        for j, s in zip(JOBS, SC):
            if only and s.name not in only and s.kind not in only: continue
            d = s.t1 - s.t0; q = dict(j); q['prev'] = [round(x - s.t0, 2) for x in (s.L[1 if len(s.L) > 7 else 0][0] + .5, s.tb - .3, s.tw + .9, s.L[-1][0] + .5)] if s.kind == 'dinoEgg' else [round(d * .2, 2), round(d * .55, 2), round(d * .9, 2)]; J2.append(q); S2.append(s)
        json.dump(dict(J, w=1280, h=720, max=999, jobs=J2), open('three/dino_p.json', 'w')); subprocess.run('node cap3d.mjs dino_p.json', shell=True, cwd='three'); i = 0; fs = []; PJ = json.load(open('three/prev/pos.json')) if os.path.exists('three/prev/pos.json') else None
        for j, s in zip(J2, S2):
            for q in j['prev']: fr = cv2.resize(cv2.imread(f'three/prev/{i:02d}.jpg'), (W, H)); overlay(fr, s, s.t0 + q, PJ[i]); i += 1; fs.append(cv2.resize(fr, (853, 480)))
        fs += [fs[0] * 0] * (-len(fs) % 3); cv2.imwrite('/tmp/dino_p.jpg', np.vstack([np.hstack(fs[a:a + 3]) for a in range(0, len(fs), 3)]))
