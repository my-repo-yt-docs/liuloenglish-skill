"""What's That Sea Animal? Lulo in an air bubble guesses 15 sea animals and looks for the biggest one. Used through sea_story_tl.py
   python3 sea_story.py jobs | prev"""
import sys, os, json, subprocess, math, numpy as np, cv2, soundfile as sf
import moon as M; from moon import *
import music2
AP = M.AP; R = AP.R; SR = R.SR; VD = 'voice_sea'; os.makedirs(VD, exist_ok=True); os.makedirs('three/sea', exist_ok=True); M.L3 = 1; W, H = 1920, 1080; CX = 1255
nm = lambda z: ''.join(c for c in z.lower() if c.isalpha())
def voice(k, r, x):
    f = f'{VD}/{k}.wav'
    if not os.path.exists(f):
        best = None
        for sp in ((.92, .88, 1.0) if r == 'a' else (1.0, .92, .85, 1.08)):
            try: a = AP.level_voice(AP.say(x, sp)) if r == 'a' else AP.kid(x, sp)
            except IndexError: continue
            h = AP.heard(a); best = best or (a, h)
            if nm(h) == nm(x): best = (a, h); break
        sf.write(f, best[0], 24000); print('OK ' if nm(best[1]) == nm(x) else 'CHECK', k, x, '|', best[1], flush=True)
    return sf.read(f)[0].astype(np.float32)
def whale_song(d=2.6, v=.11):
    t = np.arange(int(d * SR)) / SR; f = 150 + 130 * np.sin(np.pi * t / d) ** 2 + 6 * np.sin(2 * np.pi * 5 * t); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(ph) + .45 * np.sin(2 * ph) + .2 * np.sin(3 * ph); x *= np.clip(t / .35, 0, 1) * np.clip((d - t) / .6, 0, 1); y = x.copy(); [y.__setitem__(slice(int(q * SR), None), y[int(q * SR):] + g * x[:len(x) - int(q * SR)]) for q, g in ((.17, .35), (.33, .2))]; return (y / np.abs(y).max() * v * 2).astype(np.float32)
def blub(n=7, d=.9, v=.1, seed=1):
    rg = np.random.default_rng(seed); o = np.zeros(int((d + .2) * SR), np.float32)
    for _ in range(n): a = int(rg.uniform(0, d) * SR); m = int(rg.uniform(.05, .1) * SR); t = np.arange(m) / SR; f0 = rg.uniform(350, 800); x = np.sin(2 * np.pi * (f0 * t + f0 * 5 * t * t)) * np.sin(np.pi * np.arange(m) / m); o[a:a + m] += x[:len(o) - a]
    return o / max(.01, np.abs(o).max()) * v * 2
click = lambda: np.concatenate([music2.wood(1500), np.zeros(int(.05 * SR)), music2.wood(1900)]).astype(np.float32) * .7
num = lambda j: sf.read(f'voice_veh/vn{j}.wav')[0].astype(np.float32)
# key, word, article, narrator, clue, hello, fact, do, move, y, k, count, sound of the move
A15 = [('crab', 'Crab', 'a', None, "I see two big claws!", "Hello, crab! Snip, snip!", "The crab walks sideways!", "Side, side, side!", 'side', 2.4, 1.05, 0, click),
 ('clownfish', 'Clownfish', 'a', "Something is hiding here!", "It has a little tail!", "Hello, clownfish!", "The clownfish has white stripes!", "Swish, swish, swish!", 'wiggle', 2.9, 1.15, 1, None),
 ('turtle', 'Turtle', 'a', "Look! Another friend!", "I see a big round shell!", "Hello, turtle!", "The turtle swims slowly!", "Swim, swim, swim!", 'wiggle', 2.9, 1.05, 1, None),
 ('octopus', 'Octopus', 'an', "Shh! Someone is behind the bubbles!", "Wow! So many arms!", "Hello, octopus!", "The octopus has eight arms!", "Wiggle, wiggle, wiggle!", 'wiggle', 2.9, 1.05, 1, None),
 ('starfish', 'Starfish', 'a', None, "It looks like a star!", "Hello, starfish!", "The starfish has five arms!", "Round and round!", 'roll', 2.8, 1.1, 0, None),
 ('jellyfish', 'Jellyfish', 'a', "Look up, Lulo!", "It looks like an umbrella!", "Hello, jellyfish!", "The jellyfish goes up and down!", "Up, down! Up, down!", 'updown', 3.0, 1.05, 1, None),
 ('seahorse', 'Seahorse', 'a', "Someone is very quiet.", "I see a curly tail!", "Hello, seahorse!", "The seahorse swims standing up!", "Bob, bob, bob!", 'updown', 2.75, .92, 1, None),
 ('pufferfish', 'Pufferfish', 'a', "Careful, Lulo!", "Ouch! It has little spikes!", "Hello, pufferfish!", "The pufferfish can get very big!", "Puff, puff, puff!", 'puff', 2.8, 1.05, 1, lambda: real('e_boing1', .25, .5)),
 ('stingray', 'Stingray', 'a', None, "It has big flat wings!", "Hello, stingray!", "The stingray flaps like a bird!", "Flap, flap, flap!", 'updown', 3.35, .88, 0, sfx_whoosh),
 ('squid', 'Squid', 'a', "Here comes a fast friend!", "So many arms again!", "Hello, squid!", "The squid has ten arms!", "Zoom, zoom, zoom!", 'updown', 2.9, .95, 1, sfx_whoosh),
 ('penguin', 'Penguin', 'a', "Brr! The water is cold here!", "I see two little feet!", "Hello, penguin!", "The penguin is a bird that swims!", "Waddle, waddle, waddle!", 'waddle', 2.65, 1.0, 1, None),
 ('seal', 'Seal', 'a', "Someone wants to play!", "I see two big flippers!", "Hello, seal!", "The seal loves to play!", "Play, play, play!", 'waddle', 2.75, 1.0, 1, None),
 ('dolphin', 'Dolphin', 'a', None, "Wow! It is so fast!", "Hello, dolphin!", "The dolphin jumps very high!", "Jump, jump, jump!", 'jump', 2.7, .92, 0, lambda: real('splash', .22, .8)),
 ('shark', 'Shark', 'a', "Be brave, Lulo!", "Oh no! I see a big fin!", "Hello, shark! Nice teeth!", "The shark has many teeth!", "Chomp, chomp, chomp!", 'wiggle', 2.75, .92, 1, click)]
tl = AP.TL(); tl.chapters = []; SC = tl.scenes; JOBS = []; fx = lambda a, at, v=1: tl.clip(a, at=at, vol=v, kind='sfx')
class Sc3:
    def draw(s, fr, t): im, p = s.c.at(t); fr[:] = im; overlay(fr, s, t + s.t0, p)
def scene(name, kind, body):
    s = Sc3(); s.t0 = tl.t; s.L = []; s.name = name; s.kind = kind
    def ln(k, r, x, gap=.25): a = voice(k if k.startswith('/') is False and os.path.exists(f'{VD}/{k}.wav') and k.startswith('w_') else name + '_' + k, r, x); tl.clip(a, at=tl.t); s.L.append((tl.t, tl.t + len(a) / SR, r, x, a)); at = tl.t; tl.t += len(a) / SR + gap; return at
    s.ln = ln; s.o = lambda x: round(x - s.t0, 3); args = body(s); s.t1 = tl.t; d = s.t1 - s.t0; env = np.zeros(int(d * 30) + 14)
    for a, b, r, x, w in s.L:
        if r == 'k':
            for i in range(int(len(w) / SR * 30)):
                j = int((a - s.t0) * 30) + i
                if j < len(env): env[j] = np.sqrt(np.mean(w[int(i * SR / 30):int((i + 1) * SR / 30)] ** 2))
    m = np.percentile(env[env > .01], 85) if (env > .01).any() else 1; env = np.convolve(np.clip(env / m, 0, 1), [.25, .5, .25], 'same'); s.c = AP.Clip3D(f'three/sea/{name}.mp4'); JOBS.append(dict(kind=kind, args=[args], env=[round(float(q), 2) for q in env], p3=1, dur=round(d + .5, 2), out=f'sea/{name}.mp4')); SC.append(s); return s
def cold(s):
    fx(whale_song(3.2), s.t0 + .05, 1.1); fx(blub(9, 2, seed=3), s.t0 + .2, .7); tl.t += .5; s.ln('whoa', 'k', "Whoa! It is so big!"); b = s.ln('goal', 'a', "Let's find the biggest animal in the sea!", .4); return {'seq': [[0, 'surprised'], [s.o(b), 'excited']], 'sing': [], 'from': 10.5, 'to': -4.5, 'dur': round(tl.t - s.t0, 2), 'i': 3, 'x': -4.9}
def tease(n, L):
    def f(s):
        fx(whale_song(3.0), s.t0 + .1, 1.1); fx(blub(9, 2, seed=5 + n), s.t0 + .2, .7); tl.t += .6; T_ = [s.ln(f'l{j}', r, x, .3) for j, (r, x) in enumerate(L)]; tl.t += .3; s.q = T_[1]; return {'seq': [[0, 'surprised'], [s.o(T_[1]), 'thinking'], [s.o(T_[2]), 'excited']], 'sing': [], 'from': [12, 14, 12][n], 'to': [3.0, 3.3, 3.0][n], 'dur': 4.5, 'ease': 1, 'i': [1, 0, 2][n], 'x': -4.9}
    return f
def animal(i, r):
    key, word, art, nar, clue, hello, fact, do, mv, y, k, count, snd = r
    def f(s):
        o = s.o; s.word = word; s.i = i; fx(sfx_whoosh(), s.t0, .4); fx(blub(6, .8, seed=i), s.t0 + .1, .6); tl.t += .3
        if nar: s.ln('nar', 'a', nar)
        a = s.ln('clue', 'k', clue, .3); s.n = []
        if count:
            for j in range(3): s.n.append(tl.t + j); tl.clip(num(j + 1), at=tl.t + j)
            tl.t += 3
        else: tl.t += .25
        s.tb = tl.t; fx(blub(16, 1.0, v=.16, seed=20 + i), s.tb, 1); fx(real('sparkle', .35), s.tb + .1); fx(sfx_pop(), s.tb, .8); tl.t += .3; s.ln('rev', 'a', f"It's {art} {word.lower()}!"); h = s.ln('hello', 'k', hello, .35); w = s.ln('say', 'a', f"Say it with me... {word.lower()}!", .2); s.tw = w; s.ln('rep', 'k', f"{word}!", .5); s.te = tl.t; fc = s.ln('fact', 'a', fact, .15); dn = s.ln('do', 'k', do, .2)
        if snd: [fx(snd(), dn + .1 + q * .45, 1) for q in range(3)]
        fx(real('high_cheer', .3, 1.6, .5), tl.t - .3); tl.t += .75
        return dict(key=key, i=i, y=y, k=k, tb=o(s.tb), seq=[[0, 'look' if count else 'surprised'], [o(a), 'thinking' if i != 13 else 'worry'], *([[o(s.n[0]), 'excited']] if s.n else []), [o(s.tb), 'surprised'], [o(h), 'wave'], [o(w), 'happy'], [o(fc), 'idle'], [o(dn), 'dance'], [o(tl.t - .9), ('love', 'proud', 'excited')[i % 3]]], sing=[[o(h) - .05, o(h) + 1.0]], tw=[o(w), o(s.te)], act=[o(dn), o(tl.t)], mv=mv)
    return f
WD = {r[0]: r[1] for r in A15}; WD['whale'] = 'Whale'
def word_of(k): return f'{k}_rep' if k != 'whale' else 'whale_rep'
def recap(ks, ln, i):
    def f(s):
        s.names = [WD[k] for k in ks]; fx(real('p_horn', .3), s.t0 + .05); tl.t += .2; a = s.ln('go', 'a', ln, .35); s.at = []
        for k in ks: v = voice(word_of(k), 'k', WD[k] + '!'); tl.clip(v, at=tl.t); s.L.append((tl.t, tl.t + len(v) / SR, 'K', '', v)); s.at.append(tl.t); fx(sfx_pop(), tl.t - .05, .6); tl.t += max(1.15, len(v) / SR + .4)
        e = s.ln('yay', 'a', "Great job, Lulo!", .5); fx(real('high_cheer', .35, 2, .5), e); tl.t += .4; P = [[-1.35, 4.55], [1.9, 4.55], [5.15, 4.55], [.3, 1.75], [3.6, 1.75]] if len(ks) == 5 else [[.1, 4.55], [3.8, 4.55], [.1, 1.75], [3.8, 1.75]]
        return dict(i=i, ks=ks, P=P, sc=.46, ly=1.28, t=[s.o(x) for x in s.at], on=[[s.o(x), s.o(x) + 1.0, j] for j, x in enumerate(s.at)], end=s.o(e), cf=[s.o(e)], seq=[[0, 'wave'], [s.o(s.at[0]), 'happy'], [s.o(e), 'dance']])
    return f
def find(ks, j, i, n):
    def f(s):
        s.names = [WD[k] for k in ks]; s.at = [1e9] * 3; tl.t += .25; a = s.ln('ask', 'a', f"Find the {WD[ks[j]].lower()}!", .2); s.find = WD[ks[j]]; fx(real('p_clock', .2, 2.4, .3), tl.t); tl.t += 2.6; b = s.ln('here', 'k', f"Here it is!", .15); fx(real('correct', .3), b); s.tb = b; v = voice(word_of(ks[j]), 'k', WD[ks[j]] + '!'); tl.clip(v, at=tl.t); s.L.append((tl.t, tl.t + len(v) / SR, 'K', '', v)); tl.t += len(v) / SR + .6; s.at[j] = b
        return dict(i=i, ks=ks, P=[[-1.5, 3.3], [1.65, 3.3], [4.8, 3.3]], sc=.62, ly=1.75, t=[-1, -1, -1], on=[[s.o(b), 99, j]], dim=s.o(b), end=999, cf=[s.o(b)], seq=[[0, 'look'], [s.o(tl.t) - 3.5, 'thinking'], [s.o(b), 'excited']])
    return f
def swim(ks, ln, i):
    def f(s):
        fx(blub(14, 3.2, seed=40 + i), s.t0 + .1, .7); tl.t += .35; T_ = [s.ln(f'l{j}', r, x, .3) for j, (r, x) in enumerate(ln)]; tl.t = max(tl.t + .4, s.t0 + 4.4); return dict(i=i, ks=ks, d=round(tl.t - s.t0, 2), seq=[[0, 'happy']])
    return f
def final(s):
    fx(whale_song(3.0), s.t0 + .05, 1.1); tl.t += .6; s.ln('back', 'k', "The big shadow is here!"); b = s.ln('cnt', 'a', "Count with Lulo!", .25); s.n = []
    for j in range(3): s.n.append(tl.t + j); tl.clip(num(j + 1), at=tl.t + j)
    tl.t += 3; s.tb = tl.t; fx(blub(20, 1.4, v=.16, seed=77), s.tb, 1); fx(real('sparkle', .4), s.tb + .1); fx(real('p_boom1', .35), s.tb); fx(real('high_cheer', .4, 2.4, .6), s.tb + .2); tl.t += .5; s.ln('rev', 'a', "It's a blue whale!"); h = s.ln('hello', 'k', "Wow! Hello, whale!", .35); w = s.ln('say', 'a', "Say it with me... whale!", .2); s.tw = w; s.ln('rep', 'k', "Whale!", .5); s.te = tl.t; c = s.ln('fact', 'a', "The blue whale is the biggest animal in the world!", .2); g = s.ln('song', 'k', "Sing with us, whale!", .15); q = tl.t; fx(whale_song(3.2, .14), q, 1.2); tl.t += 3.1; s.word = 'Blue Whale'; s.i = 2
    return {'seq': [[0, 'surprised'], [s.o(b), 'thinking'], [s.o(s.n[0]), 'excited'], [s.o(s.tb), 'surprised'], [s.o(h), 'wave'], [s.o(w), 'happy'], [s.o(c), 'excited'], [s.o(q), 'dance']], 'sing': [[s.o(h), s.o(h) + 1.2], [s.o(q), s.o(q) + 3]], 'from': 11, 'to': 3.5, 'dur': 4, 'ease': 1, 'i': 3, 'x': -4.9, 'tb': s.o(s.tb)}
def party(s):
    ks = [r[0] for r in A15]; fx(real('p_horn', .35), s.t0 + .05); tl.t += .25; a = s.ln('all', 'a', "You found all your sea friends!", .35); b = s.ln('fun', 'k', "I love the sea!", 1.2); c = s.ln('bye', 'a', "Thank you for playing, everyone!", .3); d = s.ln('bye2', 'k', "Bye-bye! See you soon!", 1.6); [fx(real('high_cheer', .35, 2.2, .5), x) for x in (a, d)]; s.tb = d; s.party = 1
    P = [[-6.65 + 1.9 * j, 5.1, -1.4] for j in range(8)] + [[x, 2.75, -1.0] for x in (-6.6, -4.75, -2.95, 2.95, 4.75, 6.6)]
    return dict(i=0, ks=ks, P=P, sc=.4, x0=0, t=[round(.1 + .12 * j, 2) for j in range(14)], on=[], end=.1, cf=[.2, s.o(b), s.o(d)], seq=[[0, 'excited'], [s.o(b), 'love'], [s.o(c), 'dance'], [s.o(d), 'wave']])
def build():
    ch = lambda n: tl.chapters.append((tl.t, n)); ch('The Big Shadow'); scene('cold', 'giant', cold); K = [r[0] for r in A15]
    SW = {1: ('k', "Let's go deeper!"), 4: ('k', "Come with me, friends!"), 7: ('k', "So many bubbles!"), 11: ('k', "The water is fun!"), 13: ('k', "Almost there!")}; NX = {1: "Swim, Lulo, swim!", 4: "Something is shining over there!", 7: "Keep looking, Lulo!", 11: "Six little flippers splash!", 13: "One more friend, and then the big one!"}
    NX[11] = "Another friend is near!"
    for i, r in enumerate(A15):
        if i in SW: scene(f'swim{i}', 'swim', swim(K[max(0, i - 3):i][::-1], [SW[i], ('a', NX[i])], (i + 1) % 4))
        if i == 3: scene('tease0', 'giant', tease(0, [('k', "Oh! The big shadow is back!"), ('a', "Maybe it's a shark. Maybe it's a whale!"), ('k', "Let's go and see!")]))
        if i == 8: scene('tease1', 'giant', tease(1, [('k', "Listen! It is singing!"), ('a', "We are getting closer!"), ('k', "Wait for me, big friend!")]))
        ch(r[1]); scene(r[0], 'dive', animal(i, r))
        if i == 13: scene('recap13', 'school', recap(K[10:14], "Let's say them again!", 1)); [scene(f'find13{n}', 'school', find(g, j, (n + 2) % 4, n)) for n, (g, j) in enumerate([(['dolphin', 'penguin', 'seal'], 1), (['seal', 'shark', 'dolphin'], 2)])]
        if i in (4, 9):
            ch('Say Them All!'); k5 = K[i - 4:i + 1]; scene(f'recap{i}', 'school', recap(k5, "Let's say them all!", (i + 2) % 4)); G = [([k5[0], k5[3], k5[1]], 1), ([k5[2], k5[4], k5[0]], 2), ([k5[4], k5[1], k5[3]], 0)][:3]
            for n, (g, j) in enumerate(G): scene(f'find{i}{n}', 'school', find(g, j, (i + n) % 4, n))
    ch('The Biggest Animal!'); scene('whale', 'giant', final); scene('party', 'school', party); print('dur', round(tl.t, 1), len(SC), flush=True)
FRM = ['tv_red', 'chalkboard', 'cloud_sky', 'notebook_pencil', 'sticky_pink', 'book_open', 'wood_sign']
def overlay(fr, s, T, p):
    C5 = [(211, 47, 47), (46, 125, 50), (57, 73, 171), (230, 81, 0), (0, 121, 107)]
    if s.kind == 'giant':
        if s.name == 'cold': blend(fr, scl(fword_spr('SEA ANIMALS!', 150, 3), pop(T, s.t0 + .2, .3) * (1 + .015 * math.sin(T * 9))), 960, 120)
        elif hasattr(s, 'q') and T > s.q: blend(fr, scl(fword_spr('?', 330, 1), pop(T, s.q, .4) * (1 + .04 * math.sin(T * 6))), 1180, 400)
    if getattr(s, 'n', None):
        cur = max([j for j, x in enumerate(s.n) if T >= x], default=-1)
        if cur >= 0 and T < s.tb: blend(fr, scl(R.circle_spr(92, NUMCOL[cur * 3], str(cur + 1)), pop(T, s.n[cur], .3)), CX, 125)
    if hasattr(s, 'tw') and s.tw - .1 <= T < s.te + .3: k = FRM[s.i % 7]; f = M.F3D[k].shape; M.word_frame(fr, k, s.word, s.i, CX if s.kind == 'dive' else 1560, 150, min(620, 345 * f[1] / f[0]), pop(T, s.tw - .1), 1 if T < s.te else 1 - (T - s.te) / .3)
    if s.kind == 'school' and not hasattr(s, 'party'):
        for j, w in enumerate(s.names):
            if T >= s.at[j]: x, y = p[2 + j]; blend(fr, scl(badge(w, C5[j], 54 if hasattr(s, 'find') else 46), pop(T, s.at[j], .3)), x * W, y * H)
        if hasattr(s, 'find'): blend(fr, scl(badge(f'Find the {s.find.lower()}!', (211, 47, 47), 80), pop(T, s.L[0][0], .3)), CX, 105)
    if hasattr(s, 'party'): blend(fr, scl(fword_spr('BYE-BYE!' if T >= s.tb else 'GREAT JOB!', 120, 3), 1 + .03 * math.sin(T * 11)), 960, 95)
    l = next((l for l in s.L if l[0] <= T < l[1] + .22), None)
    if not l or l[2] == 'K' or (hasattr(s, 'tw') and s.tw <= T < s.te) or (hasattr(s, 'find') and l[2] == 'a'): return
    if l[2] == 'a': blend(fr, scl(badge(l[3], (57, 73, 171), 58), pop(T, l[0], .25)), 960, 1005); return
    x, y = p[0][0] * W, p[0][1] * H; b = speech_bubble(l[3], (38, 166, 154), 50, tail='left'); hw, hh = b.shape[1] / 2, b.shape[0] / 2
    if hasattr(s, 'party'): blend(fr, scl(b, pop(T, l[0], .25)), x + hw + 250, y + 330); return
    blend(fr, scl(b, pop(T, l[0], .25)), hw + 20 if s.kind == 'giant' else min(max(hw + 20, min(x + hw * .5, 1060 - hw if s.kind == 'dive' and hw < 500 else W)), W - hw - 20), max(y - hh, hh + 15))
class CT: MUSIC = 'happy'; MUSIC_VOL = .18
AP.E._M.MUSIC = 'happy'; AP.E._M.MUSIC_VOL = .18; R.CUR_T = CT; build()
if __name__ == '__main__':
    md = sys.argv[1]; J = dict(tex='tex_party', w=2560, h=1440, max=3); print([(f'{int(t + .5) // 60}:{int(t + .5) % 60:02d}', n) for t, n in tl.chapters])
    if md == 'jobs': json.dump(dict(J, jobs=JOBS), open('three/sea_jobs.json', 'w')); print(len(JOBS), sum(j['dur'] for j in JOBS) * 30)
    if md == 'prev':
        only = sys.argv[2].split(',') if len(sys.argv) > 2 else None; S2 = []; J2 = []
        for j, s in zip(JOBS, SC):
            if only and s.name not in only and s.kind not in only: continue
            d = s.t1 - s.t0; q = dict(j); q['prev'] = [round(x - s.t0, 2) for x in (s.tb - .4, s.tw + .9, s.L[-1][0] + .5)] if s.kind == 'dive' else [round(d * .3, 2), round(d * .85, 2)] if s.kind != 'swim' else [round(d * .6, 2)]; J2.append(q); S2.append(s)
        json.dump(dict(J, w=1280, h=720, max=999, jobs=J2), open('three/sea_p.json', 'w')); subprocess.run('node cap3d.mjs sea_p.json', shell=True, cwd='three'); i = 0; fs = []
        import glob
        for j, s in zip(J2, S2):
            for q in j['prev']:
                fr = cv2.resize(cv2.imread(f'three/prev/{i:02d}.jpg'), (W, H)); i += 1; n = len(getattr(s, 'names', [])); P = [[-1.35, 4.55], [1.9, 4.55], [5.15, 4.55], [.3, 1.75], [3.6, 1.75]] if n == 5 else [[.1, 4.55], [3.8, 4.55], [.1, 1.75], [3.8, 1.75]] if n == 4 else [[-1.5, 3.3], [1.65, 3.3], [4.8, 3.3]]; ly = 1.28 if n > 3 else 1.75; pp = lambda x, y: [.5 + x / (12.1 * math.tan(math.radians(18)) * 2 * 16 / 9), .5 - (y - 3.0) / (12.1 * math.tan(math.radians(18)) * 2)]
                overlay(fr, s, s.t0 + q, [[.5 if hasattr(s, 'party') else .2 if s.kind != 'swim' else .42, .2 if s.kind == 'dive' else .45 if s.kind != 'party' else .5], [0, 0]] + [pp(a, b - ly) for a, b in P[:n]]); fs.append(cv2.resize(fr, (853, 480)))
        fs += [fs[0] * 0] * (-len(fs) % 3); cv2.imwrite('/tmp/sea_p.jpg', np.vstack([np.hstack(fs[a:a + 3]) for a in range(0, len(fs), 3)]))
