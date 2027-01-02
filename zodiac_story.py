"""The Great Animal Race (Lunar New Year 2027, Year of the Goat): 12 zodiac animals jump out of red envelopes and race in 7 new places. Used through zodiac_story_tl.py
   python3 zodiac_story.py voices | jobs | prev [names]"""
import sys, os, json, subprocess, math, numpy as np, cv2, soundfile as sf
import moon as M; from moon import *
import music2
AP = M.AP; R = AP.R; SR = R.SR; VD = 'voice_zodiac'; os.makedirs(VD, exist_ok=True); os.makedirs('three/zod', exist_ok=True); M.L3 = 1; W, H = 1920, 1080; BEAT = 60 / 138
nm = lambda z: ''.join(c for c in z.lower() if c.isalpha())
VM = dict(rat=('af_sky', 1.2), goat=('am_puck', 1.14))      # clean voices of the animals that speak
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
num = lambda j: sf.read(f'voice_veh/vn{j}.wav')[0].astype(np.float32) if j < 4 else voice(f'n{j}', 'k', NUM[j - 1] + '!')
def pitch(a, k): x = np.arange(0, len(a) - 1, k); return np.interp(x, np.arange(len(a)), a).astype(np.float32)
def animal_snd(k, d=1.3, rms=.1):
    """the real sound of the animal, short and level"""
    if k == 'rat': a = np.concatenate([pitch(real('blink_squeak', 1, .5), 1.25), np.zeros(1500, np.float32), pitch(real('blink_squeak', 1, .5), 1.4)])
    elif k == 'rabbit': a = np.concatenate([real('e_boing1', .6, .4), real('e_boing1', .6, .4)])
    elif k == 'dragon': a = pitch(real('d_roar2', 1), 1.35)
    else:
        a, sr = sf.read(f"assets/sfx_animals/{dict(ox='cow').get(k, k)}.wav"); a = a.mean(1) if a.ndim > 1 else a; a = np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a).astype(np.float32); on = np.argmax(np.abs(a) > .1 * np.abs(a).max()); a = a[max(0, on - 400):]
    a = a[:int(d * SR)].copy(); m = min(len(a) // 2, int(.25 * SR)); a[-m:] *= np.linspace(1, 0, m); act = a[np.abs(a) > .03 * np.abs(a).max()]; return np.clip(a * rms / np.sqrt((act ** 2).mean()), -.8, .8).astype(np.float32)
def drum(v=.6, f=95, d=.45): n = int(d * SR); t = np.arange(n) / SR; rg = np.random.default_rng(3); return ((np.sin(2 * np.pi * (f * t + 9 * (1 - np.exp(-t * 28)))) * np.exp(-t * 9) + .25 * rg.standard_normal(n) * np.exp(-t * 90)) * v).astype(np.float32)
def rim(v=.35): return music2.wood(1100) * v
def cymbal(v=.16, d=.5): n = int(d * SR); t = np.arange(n) / SR; rg = np.random.default_rng(5); x = rg.standard_normal(n); x = np.diff(x, prepend=0); return (x * np.exp(-t * 7) * v + sum(np.sin(2 * np.pi * q * t) for q in (2130, 3170, 4390)) * np.exp(-t * 8) * v * .22).astype(np.float32)
def drums(a, b, v=1):
    """lion dance drums on the beat of the music (138 bpm)"""; j = math.ceil(a / BEAT - .02)
    while j * BEAT < b: t = j * BEAT; q = j % 4; fx(drum(.5 if q in (0, 2) else .36, 92 if q in (0, 1) else 120), t, v); q == 1 and fx(drum(.3, 125), t + BEAT / 2, v); q in (1, 3) and fx(cymbal(), t, v); q == 3 and fx(rim(), t + BEAT / 2, v); j += 1
def gallop(a, n=4, v=.8): [fx(drum(.16, 150, .12) + np.pad(rim(.12)[:int(.12 * SR)], (0, max(0, int(.12 * SR) - len(rim(.12)[:int(.12 * SR)]))))[:int(.12 * SR)], a + q * .16, v) for q in range(n * 2)]
# key, word, narrator, clue, count, run line, place, side (1 = envelope on the right)
Z12 = [('rat', 'Rat', "Who is in the red envelope?", "It is small, with a long tail!", 0, "Run, rat, run!", 0, 1),
 ('ox', 'Ox', None, "I see two big horns!", 1, "Go, ox, go!", 3, -1),
 ('tiger', 'Tiger', "Listen! What a big roar!", "I see black stripes!", 1, "Run, tiger, run!", 4, 1),
 ('rabbit', 'Rabbit', None, "It has long ears!", 0, "Hop, rabbit, hop!", 1, -1),
 ('dragon', 'Dragon', "Wow! This envelope is hot!", "It can fly in the sky!", 1, "Fly, dragon, fly!", 5, 1),
 ('snake', 'Snake', "Shh! Can you hear it?", "It has no legs!", 0, "Slide, snake, slide!", 4, -1),
 ('horse', 'Horse', None, "It runs very, very fast!", 1, "Run, horse, run!", 3, 1),
 ('goat', 'Goat', "Someone special is here!", "It has a little beard!", 1, "Jump, goat, jump!", 2, -1),
 ('monkey', 'Monkey', None, "It loves bananas!", 0, "Climb, monkey, climb!", 1, 1),
 ('rooster', 'Rooster', "Wake up, everyone!", "Look at the pretty tail!", 1, "Run, rooster, run!", 0, -1),
 ('dog', 'Dog', None, "It wags its tail!", 0, "Run, dog, run!", 2, 1),
 ('pig', 'Pig', "The last red envelope!", "It has a round, pink nose!", 1, "Hurry, pig, hurry!", 5, -1)]
WD = {r[0]: r[1] for r in Z12}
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
    m = np.percentile(env[env > .01], 85) if (env > .01).any() else 1; env = np.convolve(np.clip(env / m, 0, 1), [.25, .5, .25], 'same'); s.c = AP.Clip3D(f'three/zod/{name}.mp4'); JOBS.append(dict(kind=kind, args=[args], env=[round(float(q), 2) for q in env], p3=1, dur=round(d + .5, 2), out=f'zod/{name}.mp4')); SC.append(s); return s
def cold(s):
    o = s.o; fx(cymbal(.2), s.t0 + .02); fx(real('p_horn', .3), s.t0 + .05); tl.t += .25; a = s.ln('race', 'a', "The Great Animal Race!", .15); s.n3 = b = s.ln('go', 'k', "Ready, steady, go!", .1); g = tl.t - .55; gallop(g, 7); fx(real('high_cheer', .35, 2, .5), g); tl.t += 1.25; return dict(i=0, ks=['rat', 'dragon', 'horse', 'rooster', 'pig'], go=o(g), way=[[0, -3.9, 2.0], [o(b) - .1, -4.2, 2.1]], seq=[[0, 'happy'], [o(b), 'excited']])
def animal(i, r):
    key, word, nar, clue, count, go, pl, sd = r
    def f(s):
        o = s.o; s.word = word; s.i = i; s.num = i + 1; fx(sfx_whoosh(), s.t0, .4); fx(drum(.4, 80), s.t0 + .32); shk = []; tl.t += .6
        if nar: s.ln('nar', 'a', nar)
        if key in ('tiger', 'snake', 'rooster'): fx(animal_snd(key, 1.0, .07), tl.t); shk.append(tl.t); tl.t += .85
        a = s.ln('clue', 'k', clue, .3); shk.append(tl.t - .3); fx(real('rustle', .35, .6), tl.t - .3); s.n = []
        if count:
            for j in range(3): s.n.append(tl.t + j); tl.clip(num(j + 1), at=tl.t + j); fx(drum(.3, 110), tl.t + j)
            tl.t += 3; shk += s.n
        else: tl.t += .35
        s.tb = tl.t; fx(real('rustle', .5, .6), s.tb - .3); fx(real('sparkle', .4), s.tb + .05); fx(sfx_pop(), s.tb + .1, .8); fx(cymbal(.16), s.tb + .05); tl.t += .55; fx(animal_snd(key), tl.t); ro = [o(tl.t)]; tl.t += 1.05
        rv = s.ln('rev', 'a', f"It's {'an' if word[0] in 'AEIOU' else 'a'} {word.lower()}!"); h = s.ln('hello', 'k', f"Hello, {word.lower()}!", .35); w = s.ln('say', 'a', f"Say it with me... {word.lower()}!", .2); s.tw = w; s.ln('rep', 'k', f"{word}!", .5); s.te = tl.t
        c = s.ln('num', 'a', f"The {word.lower()} is number {NUM[i].lower()}!", .2); s.tn = c; g = s.ln('go', 'k', go, .05); tr = g + .55; s.tr = tr; gallop(tr + .3, 5); fx(sfx_whoosh(), tr + .3, .7); fx(real('high_cheer', .3, 1.7, .5), tr + .3); tl.t = max(tl.t, tr + 1.75)
        C_ = i in (3, 8) ; AX = 0 if C_ else 2.3 * sd; q = -sd; S0 = (4.7 if C_ else 4.2) * q; S1 = (4.2 if C_ else 1.45) * q
        return dict(i=pl, key=key, ax=AX if AX else -.01 * q, ta=o(a) - .2, tb=o(s.tb), tr=o(tr), shk=[o(x) for x in shk], roar=ro, sing=[[o(h) - .05, o(h) + 1.0]], way=[[0, S0, .6], [o(a) - .15, S1, 1.3], [o(s.tb) - .1, S0, .6], [o(w) - .1, -4.9 * q if C_ else S0 * .93, 1.0 if C_ else 1.7], [o(c) - .1, S0 if C_ else 4.5 * q, .6], [o(tr) + .75, (2.2 if C_ else .9) * q, 1.9]], seq=[[0, 'look'], [o(a), 'thinking'], *([[o(s.n[0]), 'excited']] if s.n else []), [o(s.tb), 'surprised'], [o(h), 'wave'], [o(w), 'happy'], [o(c), 'proud'], [o(g), 'excited'], [o(tr) + 1.0, 'dance']])
    return f
side = lambda P: [[-x, y, z] for x, y, z in P]
P4 = [[-1.0, 3.95, -.2], [3.4, 3.95, -.2], [-1.0, 1.1, .5], [3.4, 1.1, .5]]; P3 = [[-1.6, 1.6, .2], [1.75, 1.6, .2], [5.1, 1.6, .2]]
def rep(k, s): v = voice(f'{k}_rep', 'k', WD[k] + '!'); tl.clip(v, at=tl.t); s.L.append((tl.t, tl.t + len(v) / SR, 'K', '', v)); return len(v) / SR
def recap(ks, ln, i, rt=0, n0=0):
    def f(s):
        s.names = [WD[k] for k in ks]; fx(real('p_horn', .3), s.t0 + .05); tl.t += .2; s.ln('go', 'a', ln, .35); s.at = []
        for k in ks: s.at.append(tl.t); d = rep(k, s); fx(drum(.35, 110), tl.t - .05); tl.t += max(1.15, d + .4)
        e = s.ln('yay', 'a', ("Great job, Lulo!", "You are so good at this!", "Wonderful!")[n0], .5); fx(real('high_cheer', .35, 2, .5), e); tl.t += .4; X = 4.95 if rt else -4.95; PP = side([P4[1], P4[0], P4[3], P4[2]]) if rt else P4
        return dict(i=i, ks=ks, P=PP, h=2.05, w=3.0, t=[s.o(x) for x in s.at], on=[[s.o(x), s.o(x) + 1.0, j] for j, x in enumerate(s.at)], end=s.o(e), cf=[s.o(e)], way=[[0, 9 if rt else -9, .9], [.05, X, .9], [s.o(s.at[1]), X * .88, 1.8], [s.o(s.at[3]), X, .9], [s.o(e) + .1, X * .86, 1.7]], seq=[[0, 'wave'], [s.o(s.at[0]), 'happy'], [s.o(e), 'dance']])
    return f
def find(ks, j, i, rt=0):
    def f(s):
        s.names = [WD[k] for k in ks]; s.at = [1e9] * 3; s.find = WD[ks[j]].lower(); s.rt = rt; tl.t += .25; s.ln('ask', 'a', f"Find the {s.find}!", .2); fx(real('p_clock', .2, 2.4, .3), tl.t); tl.t += 2.6; b = s.ln('here', 'k', "Here it is!", .15); fx(real('correct', .3), b); s.tb = b; tl.t += rep(ks[j], s) + .6; s.at[j] = b; X = 4.95 if rt else -4.95
        return dict(i=i, ks=ks, P=side(P3[::-1]) if rt else P3, h=2.75, w=3.0, t=[-1] * 3, on=[[s.o(b), 99, j]], dim=s.o(b), end=999, cf=[s.o(b)], way=[[0, 9 if rt else -9, .9], [.05, X, .9], [s.o(b) - 1.3, X * .88, 1.7], [s.o(b) + .1, X, .9]], seq=[[0, 'look'], [s.o(tl.t) - 3.5, 'thinking'], [s.o(b), 'excited']])
    return f
def ride(ks, ln, i, m=1, rider=None):
    def f(s):
        o = s.o; gallop(s.t0 + .1, 13, .55); tl.t += .35; T_ = [s.ln(f'l{j}', r, x, .3) for j, (r, x) in enumerate(ln)]; tl.t = max(tl.t + .4, s.t0 + 4.4); e = dict(i=i, ks=ks, m=m, d=round(tl.t - s.t0, 2), seq=[[0, 'happy'], [o(T_[-1]), 'excited']])
        if rider: e.update(rider=rider, rsing=[[o(x[0]), o(x[1])] for x in s.L if x[2][0] == 'm'], way=[[0, -4.6 * m, 1.9], [o(T_[1]), -3.9 * m, 2.2], [o(T_[-1]) - .1, 4.2 * m, 2.1]])
        s.m = m; return e
    return f
def real_tv(ks, ln, end, i, side):
    """short real clips (about 2 s each) on the 3D screen, Lulo points at them"""
    def f(s):
        o = s.o; fx(sfx_whoosh(), s.t0 + .05, .5); tl.t += .15; a = s.ln('look', *ln, .25); s.tv = []; s.side = side
        for j, (k, r, x) in enumerate(ks): t = tl.t; s.tv.append((t, k)); fx(sfx_pop(), t, .7); fx(animal_snd(k, .9, .055), t + .95); s.ln(k, r, x, 0); tl.t = t + 2.1
        s.tve = tl.t; b = s.ln('end', 'k', end, .35); fx(real('high_cheer', .3, 1.7, .5), b); tl.t += .2; X = -4.5 * side
        return dict(i=i, side=side, way=[[0, X, 1.0], [o(s.tv[1][0]) - .1, X * 1.03, 1.35], [o(s.tv[2][0]) - .1, X, .9], [o(b), X * .97, 1.5]], point=[[o(a), o(s.tv[0][0]) + .9], [o(s.tv[1][0]), o(s.tv[1][0]) + 1.0], [o(s.tv[2][0]), o(s.tv[2][0]) + 1.0]], cf=[o(b)], seq=[[0, 'excited'], [o(s.tv[0][0]), 'happy'], [o(s.tv[1][0]), 'surprised'], [o(s.tv[2][0]), 'love'], [o(b), 'dance']])
    return f
def lion(s):
    o = s.o; drums(s.t0, s.t0 + 99 if 0 else s.t0 + 11.3); tl.t += .9; a = s.ln('look', 'a', "Look! It's a lion dance!", .5); b = s.ln('wow', 'k', "Wow! Dance with the lion!", .7); j1 = math.ceil((tl.t - s.t0) / BEAT) * BEAT; c = s.ln('boom', 'a', "Boom, boom, boom! Hear the drum!", 1.1); d = s.ln('fun', 'k', "This is so much fun!", .6); tl.t = s.t0 + math.ceil((tl.t - s.t0) / BEAT + 1) * BEAT; [fx(sfx_whoosh(), s.t0 + x, .8) for x in (j1, j1 + 8 * BEAT)]; fx(real('high_cheer', .33, 2, .5), d); fx(real('p_boom1', .2), s.t0 + 1.2)
    return dict(i=6, beat=BEAT, jump=[round(j1, 3), round(j1 + 8 * BEAT, 3)], fire=1, cf=[o(a), o(d)], way=[[0, -9, 1.8], [.3, -3.9, 1.8], [o(c) - .1, 3.9, 2.0], [o(d) - .2, -3.7, 1.8]], seq=[[0, 'surprised'], [o(a), 'excited'], [o(b), 'dance'], [o(c), 'happy'], [o(d), 'dance']])
def finish(s):
    o = s.o; fx(real('p_horn', .35), s.t0 + .05); tl.t += .25; s.ln('line', 'a', "Here they come! Count with Lulo!", .3); s.c12 = []; t0 = tl.t; gallop(t0 - 1, 40, .35)
    for j in range(12): v = num(j + 1); tl.clip(v, at=t0 + j); s.L.append((t0 + j, t0 + j + len(v) / SR, 'k!', '', v)); s.c12.append(t0 + j); fx(drum(.35, 105), t0 + j)
    tl.t = t0 + 12.1; s.ce = tl.t; e = s.ln('all', 'a', "Twelve animals! Hooray!", .5); fx(real('high_cheer', .4, 2.4, .6), e); tl.t += .5
    return dict(i=0, ks=[r[0] for r in Z12], t0=o(t0), end=o(e), way=[[0, -5.0, 1.9], [o(t0) + 6, -5.1, 1.9], [o(e) - .1, 0, 1.9]], seq=[[0, 'excited'], [o(t0), 'idle'], [o(t0) + 4, 'happy'], [o(e), 'dance']])
def year(s):
    o = s.o; fx(real('sparkle', .35), s.t0 + .1); gallop(s.t0 + .05, 3); tl.t += .9; a = s.ln('who', 'k', "Goat! You are the star!", .4); tc = tl.t + .7; fx(real('magic_dust', .4, 1.6), tl.t); fx(cymbal(.2, .8), tc); b = s.ln('year', 'a', "This is the Year of the Goat!", .4); s.ty = b; [fx(real(f'p_boom{1 + q % 2}', .3), b + .2 + q * .8) for q in range(7)]; c = s.ln('goat', 'm:goat', "Hooray! It is my year!", .4); fx(animal_snd('goat', 1.1, .08), tl.t - .1); tl.t += .8; d = s.ln('happy', 'k', "Happy Lunar New Year!", .5); s.th = d; fx(real('high_cheer', .4, 2.4, .6), d); tl.t += .7
    return dict(i=6, gx=1.5, tc=o(tc), fw=o(b), **{'in': 1}, sing=[[o(c), o(c) + 1.9], [o(d), o(d) + 1.2]], cf=[o(b), o(d)], way=[[0, -3.7, 1.0], [o(b) - .1, -2.9, 1.8], [o(d) - .15, -3.5, 1.4]], seq=[[0, 'wave'], [o(a), 'love'], [o(b) - .5, 'surprised'], [o(b) + .7, 'excited'], [o(c), 'happy'], [o(d), 'dance']])
def party(s):
    o = s.o; ks = [r[0] for r in Z12]; fx(real('p_horn', .35), s.t0 + .05); drums(s.t0 + .2, s.t0 + 9.5, .7); tl.t += .25; b = s.ln('wish', 'a', "Be happy and healthy this year!", .5); k = s.ln('fun', 'k', "I love my friends!", .8); c = s.ln('bye', 'a', "Thank you for playing, everyone!", .3); d = s.ln('bye2', 'k', "Bye-bye! Happy New Year!", 1.6); [fx(real('high_cheer', .35, 2.2, .5), x) for x in (b, d)]; [fx(real(f'p_boom{1 + q % 2}', .22), s.t0 + .6 + q * 1.1) for q in range(8)]; s.tb = d; s.party = 1
    P = [[x, 4.3, -1.2] for x in (-4.9, -1.65, 1.65, 4.9)] + [[x, 2.2, -.4] for x in (-5.5, -3.05, 3.05, 5.5)] + [[x, .08, 1.0] for x in (-5.1, -2.75, 2.75, 5.1)]
    return dict(i=6, ks=ks, P=P, h=1.5, w=2.1, K=.42, x0=0, fire=1, t=[round(.1 + .08 * j, 2) for j in range(12)], on=[], end=.1, cf=[.2, o(b), o(d)], way=[[0, 0, .9], [o(k), 0, 1.5]], seq=[[0, 'excited'], [o(k), 'love'], [o(c), 'dance'], [o(d), 'wave']])
def build():
    ch = lambda n: tl.chapters.append((tl.t, n)); ch('The Great Animal Race'); scene('cold', 'zOpen', cold); K = [r[0] for r in Z12]
    def beat(): tl.t = math.ceil(tl.t / BEAT / 4) * 4 * BEAT
    RD = {2: (['ox'], [('a', "The rat rides on the ox!"), ('m:rat', "Thank you, ox!"), ('k', "What a clever rat!")], 3, 1, 'rat'), 6: (['dragon', 'snake', 'rabbit'], [('k', "Whee! I am riding a dragon!"), ('a', "Go, go, go!")], 5, -1, None), 9: (['horse', 'goat', 'monkey'], [('k', "Giddy up, horse!"), ('a', "We are almost there!")], 2, 1, None)}
    for i, r in enumerate(Z12):
        if i in RD: ks, ln, pl, m, rd = RD[i]; scene(f'ride{i}', 'zRide', ride(ks, ln, pl, m, rd))
        ch(r[1]); scene(r[0], 'zEnv', animal(i, r))
        if i % 4 == 3:
            q = i // 4; ch('Say Them All!'); k4 = K[i - 3:i + 1]; scene(f'recap{i}', 'zRow', recap(k4, ("Let's say them all!", "Say them with Lulo!", "One more time!")[q], (2, 0, 1)[q], q % 2, q)); G = [([k4[1], k4[3], k4[0]], 1), ([k4[2], k4[0], k4[1]], 0)]; [scene(f'find{i}{n}', 'zRow', find(g, j, (q * 2 + n + 3) % 6, (q + n) % 2)) for n, (g, j) in enumerate(G)]
            if i == 3: scene('tv0', 'zTV', real_tv([('ox', 'k', "A real ox!"), ('tiger', 'a', "A real tiger!"), ('rabbit', 'k', "A real rabbit!")], ('a', "Look! Real animals!"), "So cute!", 1, 1))
            if i == 11: scene('tv1', 'zTV', real_tv([('monkey', 'a', "A real monkey!"), ('dog', 'k', "A real dog!"), ('pig', 'a', "A real pig!")], ('k', "More real animals!"), "I love animals!", 2, -1))
            if i == 7: beat(); ch('Lion Dance'); scene('lion', 'zLion', lion)
    ch('Count to 12'); scene('finish', 'zFinish', finish); ch('Year of the Goat'); scene('year', 'zGoat', year); scene('party', 'zRow', party); print('dur', round(tl.t, 1), len(SC), flush=True)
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
    C5 = [(211, 47, 47), (46, 125, 50), (57, 73, 171), (230, 81, 0), (0, 121, 107)]; rm = s.kind == 'zEnv'
    if s.name == 'cold': blend(fr, scl(title('GREAT ANIMAL RACE!', 125), pop(T, s.t0 + .1, .3) * (1 + .015 * math.sin(T * 9))), 960, 85)
    if s.kind == 'zTV':
        x0, y0, x1, y1 = int(p[2][0] * W) - 3, int(p[2][1] * H) - 8, int(p[3][0] * W) + 9, int(p[3][1] * H) + 2; j = max([j for j, q in enumerate(s.tv) if T >= q[0]], default=-1)
        reg = fr[y0:y1, x0:x1]; m = cv2.GaussianBlur((reg.max(2) < 45).astype(np.float32), (3, 3), 0)[..., None]      # only the dark screen: the star of the pointer stays in front
        im = real_frame(s.tv[max(j, 0)][1], (T - s.tv[j][0]) if j >= 0 else 0, (x1 - x0, y1 - y0)).astype(np.float32)
        if j < 0: q = pop(T, s.t0 + .1, .4); im = np.full_like(im, (60, 70, 200)) 
        fl = max(0, 1 - (T - s.tv[j][0]) / .22) if j >= 0 else 0; im = im * (1 - fl) + 255 * fl; fr[y0:y1, x0:x1] = (reg * (1 - m) + im * m).astype(np.uint8)
        if j < 0: blend(fr, scl(title('REAL ANIMALS!', 118), q), (x0 + x1) / 2, (y0 + y1) / 2)
        elif T < s.tve: k = s.tv[j][1]; blend(fr, scl(badge(k.capitalize(), C5[j], 70), pop(T, s.tv[j][0] + .1, .3)), (x0 + x1) / 2, y1 + 8)
    bxx = min(max(p[2][0] * W, 400), W - 400) if rm else 800
    if getattr(s, 'n', None):
        cur = max([j for j, x in enumerate(s.n) if T >= x], default=-1)
        if cur >= 0 and T < s.tb: blend(fr, scl(R.circle_spr(88, NUMCOL[cur * 3], str(cur + 1)), pop(T, s.n[cur], .3)), bxx, 110)
    if hasattr(s, 'tw') and s.tw - .1 <= T < s.te + .15: k = FRM[s.i % 7]; f = M.F3D[k].shape; M.word_frame(fr, k, s.word, s.i, bxx, 150, min(640, 320 * f[1] / f[0]), pop(T, s.tw - .1), 1 if T < s.te else 1 - (T - s.te) / .15)
    if hasattr(s, 'tn') and s.tn + .1 <= T < s.tr + .5: blend(fr, scl(R.circle_spr(100, NUMCOL[s.i % len(NUMCOL)], str(s.num)), pop(T, s.tn + .1, .35) * (1 + .03 * math.sin(T * 9))), bxx, 125)
    if s.name == 'finish':
        cur = max([j for j, x in enumerate(s.c12) if T >= x], default=-1)
        if cur >= 0 and T < s.ce + 2: blend(fr, scl(R.circle_spr(105, NUMCOL[cur % len(NUMCOL)], str(cur + 1)), pop(T, s.c12[cur], .3)), 235, 250)
    if s.name == 'year' and T > s.ty: a = T >= s.th; blend(fr, scl(title('HAPPY LUNAR NEW YEAR!' if a else 'YEAR OF THE GOAT!', 118), pop(T, s.th if a else s.ty, .3) * (1 + .015 * math.sin(T * 9))), 960, 80)
    if s.name == 'lion': blend(fr, scl(title('LION DANCE!', 125), pop(T, s.L[0][0], .3) * (1 + .02 * math.sin(T * 9))), 960, 90)
    if s.kind == 'zRow' and not hasattr(s, 'party'):
        for j, w in enumerate(s.names):
            if T >= s.at[j]: x, y = p[2 + j]; blend(fr, scl(badge(w, C5[j], 50), pop(T, s.at[j], .3)), x * W, y * H)
        if hasattr(s, 'find'): blend(fr, scl(badge(f'Find the {s.find}!', (211, 47, 47), 76), pop(T, s.L[0][0], .3)), 690 if s.rt else 1230, 105)
    if hasattr(s, 'party'): blend(fr, scl(title('BYE-BYE!' if T >= s.tb else 'HAPPY NEW YEAR!', 105), 1 + .03 * math.sin(T * 11)), 960, 75)
    l = next((l for l in s.L if l[0] <= T < l[1] + .22), None)
    if not l or l[2] in ('K', 'k!') or (hasattr(s, 'tw') and s.tw <= T < s.te) or (hasattr(s, 'find') and l[2] == 'a') or (s.kind == 'zTV' and T >= s.tv[0][0] and T < s.tve) or (s.kind == 'zTV' and l[2] == 'a'): return
    if l[2] == 'a': blend(fr, scl(badge(l[3], (57, 73, 171), 58), pop(T, l[0], .25)), 960, 1005); return
    if l[2][0] == 'm': x, y = (1230, 330) if s.name == 'year' else (1060, 330); b = speech_bubble(l[3], (230, 126, 34), 54, tail='left'); blend(fr, scl(b, pop(T, l[0], .25)), x + (260 if s.name == 'year' else 200), y - 40); return
    x, y = p[0][0] * W, p[0][1] * H; b = speech_bubble(l[3], (38, 166, 154), 50, tail='left'); hw, hh = b.shape[1] / 2, b.shape[0] / 2; cen = rm and p[2][0] * W > x
    if hasattr(s, 'party'): blend(fr, scl(b, pop(T, l[0], .25)), 960, 1080 - hh - 15); return
    top = 165 if s.name in ('cold', 'lion') or (s.name == 'year' and T > s.ty) else 15
    blend(fr, scl(b, pop(T, l[0], .25)), min(max(hw + 20, x + hw * (.05 if cen else .5)), W - hw - 20), max(y - hh, hh + top))
class CT: MUSIC = 'happy'; MUSIC_VOL = .18
AP.E._M.MUSIC = 'happy'; AP.E._M.MUSIC_VOL = .18; R.CUR_T = CT; build()
if __name__ == '__main__':
    md = sys.argv[1]; J = dict(tex='tex_zod', w=2560, h=1440, max=3); print([(f'{int(t + .5) // 60}:{int(t + .5) % 60:02d}', n) for t, n in tl.chapters])
    if md == 'jobs': json.dump(dict(J, jobs=JOBS), open('three/zodiac_jobs.json', 'w')); print(len(JOBS), sum(j['dur'] for j in JOBS) * 30)
    if md == 'prev':
        only = sys.argv[2].split(',') if len(sys.argv) > 2 else None; S2 = []; J2 = []
        for j, s in zip(JOBS, SC):
            if only and s.name not in only and s.kind not in only: continue
            d = s.t1 - s.t0; q = dict(j); q['prev'] = [round(x - s.t0, 2) for x in (s.tb - .4, s.tb + 2.6, s.tw + .9, s.tn + .6, s.tr + .9, s.L[-1][0] + .5)] if s.kind == 'zEnv' else ([.8, round(s.tv[0][0] - s.t0 + .7, 2), round(s.tv[1][0] - s.t0 + .6, 2), round(s.tv[2][0] - s.t0 + 1.2, 2), round(d - .7, 2)] if s.kind == 'zTV' else [round(d * .2, 2), round(d * .45, 2), round(d * .7, 2), round(d * .92, 2)]); J2.append(q); S2.append(s)
        json.dump(dict(J, w=1280, h=720, max=999, jobs=J2), open('three/zodiac_p.json', 'w')); subprocess.run('node cap3d.mjs zodiac_p.json', shell=True, cwd='three'); i = 0; fs = []; PJ = json.load(open('three/prev/pos.json')) if os.path.exists('three/prev/pos.json') else None
        for j, s in zip(J2, S2):
            for q in j['prev']: fr = cv2.resize(cv2.imread(f'three/prev/{i:02d}.jpg'), (W, H)); overlay(fr, s, s.t0 + q, PJ[i]); i += 1; fs.append(cv2.resize(fr, (853, 480)))
        fs += [fs[0] * 0] * (-len(fs) % 3); cv2.imwrite('/tmp/zodiac_p.jpg', np.vstack([np.hstack(fs[a:a + 3]) for a in range(0, len(fs), 3)]))

