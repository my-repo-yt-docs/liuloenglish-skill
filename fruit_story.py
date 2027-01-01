"""Hungry Monster: Lulo finds 12 fruits under a silver lid, the white monster eats them and takes their colour. Used through fruit_story_tl.py
   python3 fruit_story.py voices | jobs | prev [names]"""
import sys, os, json, subprocess, math, numpy as np, cv2, soundfile as sf
import moon as M; from moon import *
import music2
AP = M.AP; R = AP.R; SR = R.SR; VD = 'voice_fruit'; os.makedirs(VD, exist_ok=True); os.makedirs('three/fruits', exist_ok=True); M.L3 = 1; W, H = 1920, 1080; CX = 1230
nm = lambda z: ''.join(c for c in z.lower() if c.isalpha())
SAY = {'t-rex': 'tee rex'}
def pitch(a, k): x = np.arange(0, len(a) - 1, k); return np.interp(x, np.arange(len(a)), a).astype(np.float32)
def voice(k, r, x):
    """a = narrator, k = Lulo, m = monster (the child's voice, deeper)"""
    f = f'{VD}/{k}.wav'
    if not os.path.exists(f):
        best = None
        for sp in ((.92, .88, 1.0) if r == 'a' else (1.0, .92, .85, 1.08) if r == 'k' else (1.15, 1.08, 1.22)):
            try: a = AP.level_voice(AP.say(x, sp)) if r == 'a' else AP.kid(x, sp) if r == 'k' else pitch(AP.kid(x, sp), .8)
            except IndexError: continue
            h = AP.heard(a); best = best or (a, h)
            if nm(h) == nm(x): best = (a, h); break
        sf.write(f, best[0], 24000); print('OK ' if nm(best[1]) == nm(x) else 'CHECK', k, x, '|', best[1], flush=True)
    return sf.read(f)[0].astype(np.float32)
import eat
click = lambda: np.concatenate([music2.wood(1500), np.zeros(int(.05 * SR)), music2.wood(1900)]).astype(np.float32) * .7
num = lambda j: sf.read(f'voice_veh/vn{j}.wav')[0].astype(np.float32)
def burp(v=.5): n = int(.55 * SR); t = np.arange(n) / SR; f = 95 - 35 * t / .55 + 9 * np.sin(2 * np.pi * 17 * t); ph = 2 * np.pi * np.cumsum(f) / SR; x = (np.sin(ph) + .6 * np.sin(2 * ph) + .45 * np.sin(3 * ph) + .3 * np.sin(5 * ph)) * (.65 + .35 * np.sign(np.sin(2 * np.pi * 31 * t))) * np.sin(np.pi * t / .55) ** .5; return (x / np.abs(x).max() * v).astype(np.float32)
def gulp(v=.5): n = int(.16 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * (330 * t - 700 * t * t)) * np.sin(np.pi * t / .16) * v).astype(np.float32)
munch = lambda: np.concatenate([eat.sfx_chomp(5, .21)]) * .6
# key, word, narrator, clue, count, beg, narrator on the new look, monster, big word, its colour (BGR), background
F12 = [('apple', 'Apple', None, "It is round and crunchy!", 0, "Feed me, please!", "Look! He is red now!", "I am red!", 'RED!', (50, 50, 240), 'meadow3'),
 ('banana', 'Banana', "Here comes more food!", "It is long! Monkeys love it!", 1, "Yum! I want it!", "Look! He is yellow now!", "I am yellow!", 'YELLOW!', (40, 220, 255), 'jungle2'),
 ('orange', 'Orange', None, "It is round and juicy!", 1, "More, please!", "Wow! Now he is orange!", "I am orange!", 'ORANGE!', (30, 140, 255), 'beach3'),
 ('blueberry', 'Blueberry', "This one is a tiny berry!", "It is so little!", 1, "I am still hungry!", "Look! He is blue now!", "I am blue!", 'BLUE!', (255, 130, 50), 'rainbow'),
 ('strawberry', 'Strawberry', None, "It has a green hat!", 1, "It smells so good!", "Wow! Look at all the dots!", "I have dots!", 'DOTS!', (90, 60, 250), 'meadow3'),
 ('pear', 'Pear', "Here comes more food!", "It is big at the bottom!", 1, "Feed me, please!", "Look! He is green now!", "I am green!", 'GREEN!', (50, 200, 90), 'jungle2'),
 ('grapes', 'Grapes', None, "So many little balls!", 1, "I want them all!", "Wow! Now he is purple!", "I am purple!", 'PURPLE!', (240, 80, 160), 'rainbow'),
 ('dragonfruit', 'Dragon fruit', "This one looks like a dragon!", "It has funny green spikes!", 1, "More, please!", "Look! He is pink now!", "I am pink!", 'PINK!', (180, 90, 255), 'beach3'),
 ('watermelon', 'Watermelon', None, "It is very, very big!", 1, "Wow! So big!", "Look! Now he has stripes!", "I have stripes!", 'STRIPES!', (60, 190, 60), 'meadow3'),
 ('coconut', 'Coconut', "Knock, knock! This one is hard!", "It is brown and hairy!", 1, "I am still hungry!", "Wow! Now he is brown!", "I am brown!", 'BROWN!', (50, 100, 180), 'beach3'),
 ('pineapple', 'Pineapple', None, "It wears a leafy crown!", 1, "I want a crown, too!", "Wow! He has a crown!", "I am the king!", 'CROWN!', (40, 190, 255), 'jungle2')]
PAT = dict(apple='red', banana='yellow', orange='orange', blueberry='blue', strawberry='berry', pear='green', grapes='purple', dragonfruit='pink', watermelon='stripes', coconut='brown', pineapple='pine', salad='rainbow'); CW = {r[0]: r[8] for r in F12}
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
    m = np.percentile(env[env > .01], 85) if (env > .01).any() else 1; env = np.convolve(np.clip(env / m, 0, 1), [.25, .5, .25], 'same'); s.c = AP.Clip3D(f'three/fruits/{name}.mp4'); JOBS.append(dict(kind=kind, args=[args], env=[round(float(q), 2) for q in env], p3=1, dur=round(d + .5, 2), out=f'fruits/{name}.mp4')); SC.append(s); return s
def cold(s):
    fx(eat.sfx_rumble(1.5) * .7, s.t0 + .05); tl.t += .45; a = s.ln('hungry', 'm', "I am so hungry!"); b = s.ln('oh', 'k', "Oh no! A hungry monster!"); c = s.ln('goal', 'a', "Feed him fruit and watch his colors!", .3); o = s.o
    return dict(bg='meadow3', way=[[0, -9, .6], [o(b) - .9, -3.6, .6], [o(c) + .2, -2.5, 1.8], [o(c) + 1.9, -4.3, .6]], seq=[[0, 'surprised'], [o(b), 'worry'], [o(c), 'excited']], ms=[[0, 2, 'rumble'], [o(b), 1, 'rumble'], [o(c), 2, 'beg']], mtalk=[[o(a), o(b) - .25]])
LAY = [(-1.1, 3.75, (-4.9, .6), (-3.95, 1.0), (.5, 2.3)), (1.1, -3.75, (4.9, .6), (3.95, 1.0), (-.5, 2.3)), (-4.35, 3.3, (.0, .6), (-1.2, 1.0), (-.1, 1.6)), (4.35, -3.3, (.0, .6), (1.2, 1.0), (.1, 1.6)), (-4.4, .2, (4.7, .6), (3.4, 1.2), (4.3, 1.6)), (4.4, -.2, (-4.7, .6), (-3.4, 1.2), (-4.3, 1.6))]
def eatit(i, r):
    key, word, nar, clue, count, beg, look, me, big, bc, bg = r; last = F12[i - 1][0] if i else None
    def f(s):
        o = s.o; s.word = word; s.i = i; s.big = big; s.bc = bc; fx(sfx_whoosh(), s.t0, .4); tl.t += .2
        if nar: s.ln('nar', 'a', nar)
        fx(click(), tl.t, .7); s.tr = tl.t + .45; fx(sfx_whoosh(), s.tr, .9); fx(real('p_ding', .25, .8), s.tr + .05); tl.t = s.tr + .35; a = s.ln('clue', 'k', clue, .3); s.n = []
        if count:
            for j in range(3): s.n.append(tl.t + j); tl.clip(num(j + 1), at=tl.t + j)
            tl.t += 3
        else: tl.t += .2
        s.tb = tl.t; fx(real('sparkle', .4), s.tb); fx(sfx_pop(), s.tb, .9); tl.t += .25; art = 'an ' if word[0] in 'AEIOU' else '' if key == 'grapes' else 'a '; rv = s.ln('rev', 'a', f"They are {word.lower()}!" if key == 'grapes' else f"It's {art}{word.lower()}!"); w = s.ln('say', 'a', f"Say it with me... {word.lower()}!", .2); s.tw = w; s.ln('rep', 'k', f"{word}!", .4); s.te = tl.t; g = s.ln('beg', 'm', beg, .15); s.tf = tl.t; fx(sfx_whoosh(), s.tf, .9); fx(gulp(), s.tf + .6); fx(munch(), s.tf + .7); tl.t = s.tf + .62 + 1.25; s.tc = tl.t; fx(real('magic_dust', .4, 1.6), s.tc); fx(real('high_cheer', .33, 1.9, .5), s.tc + .3); tl.t += .45; lk = s.ln('look', 'a', look, .15); q = s.ln('me', 'm', me, .35); tl.t += .25
        if i in (4, 8): fx(burp(), tl.t); s.bp = tl.t; tl.t += .6; s.ln('burp', 'm', "Oops! Excuse me!", .4); ex = [[o(s.bp), 'surprised']]
        else: ex = []
        px, mx, h0, h1, h2 = LAY[[0, 2, 1, 4, 3, 0, 5, 1, 2, 4, 3, 0][i]]; sd = -9 if h0[0] < 0 else 9
        return dict(key=key, bg=bg, px=px, mx=mx, way=[[0, sd if i % 2 else h0[0] * .55, h0[1]], [.05, *h0], [o(a) - .15, *h1], [o(s.tb) + .1, *h0], [o(s.tc) + .25, *h2], [o(q) + 1.1, *h0]], **{'from': PAT[last] if last else None}, tr=o(s.tr), tb=o(s.tb), tf=o(s.tf), ask=o(g), tc=o(s.tc), jd=2.6, tw=[o(w), o(s.te)], mtalk=[[o(x[0]), o(x[1])] for x in s.L if x[2] == 'm'], wave=[[0, o(s.tr)], [o(q) + .6, 99]], seq=[[0, 'look'], [o(a), 'thinking'], *([[o(s.n[0]), 'excited']] if s.n else []), [o(s.tb), 'surprised'], [o(w), 'happy'], [o(g), 'give'], [o(s.tf) + .6, 'idle'], [o(s.tc), 'surprised'], [o(lk), 'excited'], [o(q), 'dance'], *ex])
    return f
WD = {r[0]: r[1] for r in F12}
P4 = [[-1.0, 3.9, -.2], [3.4, 3.9, -.2], [-1.0, 1.1, .5], [3.4, 1.1, .5]]; P3 = [[-1.6, 1.75, .2], [1.75, 1.75, .2], [5.1, 1.75, .2]]
def side(P, r): return [[-x, y, z] for x, y, z in P][::1] if r else P
def recap(ks, ln, bg, rt=0):
    def f(s):
        s.names = [WD[k] for k in ks]; fx(real('p_horn', .3), s.t0 + .05); tl.t += .2; s.ln('go', 'a', ln, .35); s.at = []
        for k in ks: v = voice(f'{k}_rep', 'k', WD[k] + '!'); tl.clip(v, at=tl.t); s.L.append((tl.t, tl.t + len(v) / SR, 'K', '', v)); s.at.append(tl.t); fx(sfx_pop(), tl.t - .05, .6); tl.t += max(1.15, len(v) / SR + .4)
        e = s.ln('yay', 'a', "Great job, Lulo!", .5); fx(real('high_cheer', .35, 2, .5), e); tl.t += .4
        PP = [P4[1], P4[0], P4[3], P4[2]]; X = 4.95 if rt else -4.95; return dict(way=[[0, 9 if rt else -9, .9], [.05, X, .9], [s.o(s.at[1]), X * .84, 2.0], [s.o(s.at[3]), X, .9], [s.o(e) + .1, X * .82, 1.8]], bg=bg, ks=ks, P=side(PP, 1) if rt else P4, h=2.1, w=2.7, t=[s.o(x) for x in s.at], on=[[s.o(x), s.o(x) + 1.0, j] for j, x in enumerate(s.at)], end=s.o(e), cf=[s.o(e)], seq=[[0, 'wave'], [s.o(s.at[0]), 'happy'], [s.o(e), 'dance']])
    return f
def find(ks, j, bg, mon=0, rt=0):
    def f(s):
        cw = lambda k: CW[k][:-1].capitalize(); s.names = [cw(k) if mon else WD[k] for k in ks]; s.at = [1e9] * 3; nx = {'berry': 'the monster with dots'}; what = f"the {cw(ks[j]).lower()} monster" if mon else f"the {WD[ks[j]].lower()}"; tl.t += .25; s.ln('ask', 'a', f"Find {what}!", .2); s.find = what; fx(real('p_clock', .2, 2.4, .3), tl.t); tl.t += 2.6; b = s.ln('here', 'k', "Here it is!", .15); fx(real('correct', .3), b); s.tb = b; w = (cw(ks[j]) if mon else WD[ks[j]]) + '!'; v = voice(f'col_{ks[j]}' if mon else f'{ks[j]}_rep', 'k', w); tl.clip(v, at=tl.t); s.L.append((tl.t, tl.t + len(v) / SR, 'K', '', v)); tl.t += len(v) / SR + .6; s.at[j] = b
        X = 4.95 if rt else -4.95; s.rt = rt; return dict(way=[[0, 9 if rt else -9, .9], [.05, X, .9], [s.o(b) - 1.3, X * .84, 1.8], [s.o(b) + .1, X, .9]], bg=bg, ks=ks, mon=mon, P=side(P3[::-1], 1) if rt else P3, h=2.7 if mon else 2.3, w=2.9, t=[-1] * 3, on=[[s.o(b), 99, j]], dim=s.o(b), end=999, cf=[s.o(b)], seq=[[0, 'look'], [s.o(tl.t) - 3.5, 'thinking'], [s.o(b), 'excited']])
    return f
def salad(s):
    r = ('salad', 'Fruit salad', "One more surprise! It is the biggest one!", "I see all the fruits together!", 1, "Oh, yes! Give it to me!", "Wow! He has every color!", "I am a rainbow!", 'RAINBOW!', None, 'rainbow'); return eatit(11, r)(s)
def party(s):
    ks = [r[0] for r in F12] + ['salad']; fx(real('p_horn', .35), s.t0 + .05); tl.t += .25; a = s.ln('all', 'a', "You fed the hungry monster!", .3); b = s.ln('full', 'm', "I am so full! Thank you!", .5); c = s.ln('fun', 'k', "I love fruit!", .9); d = s.ln('bye', 'a', "Thank you for playing, everyone!", .3); e = s.ln('bye2', 'k', "Bye-bye! See you soon!", 1.5); [fx(real('high_cheer', .35, 2.2, .5), x) for x in (a, e)]; s.tb = e; s.party = 1; o = s.o
    P = [[x, 4.1] for x in (-5.6, -3.75, -1.9, 1.9, 3.75, 5.6)] + [[-5.5, 2.2], [-3.7, 2.2], [3.7, 2.2], [5.5, 2.2], [-5.5, .25], [5.5, .25]]
    return dict(way=[[0, -2.1, 1.2], [o(b) - .1, -3.3, 1.6], [o(c) - .1, -1.9, 1.6], [o(d), 3.9, 1.8], [o(e) - .2, -2.1, 1.4]], bg='meadow3', ks=ks, P=P, led=[[-3.75, 4.1, 5.5], [3.75, 4.1, 5.5], [-4.6, 2.2, 3.7], [4.6, 2.2, 3.7]], fh=1.25, x0=-2.1, mx=1.35, mh=3.5, K=.42, lz=1.2, cyc=1.3, pats=['rainbow', 'red', 'yellow', 'green', 'blue', 'purple', 'pink', 'stripes', 'berry'], cf=[.2, o(b), o(e)], seq=[[0, 'excited'], [o(c), 'love'], [o(d), 'dance'], [o(e), 'wave']], ms=[[0, 4, 'dance'], [o(b), 1, 'wave'], [o(c), 4, 'dance'], [o(e), 1, 'wave']], mtalk=[[o(b), o(c) - .5]])
def build():
    ch = lambda n: tl.chapters.append((tl.t, n)); ch('The Hungry Monster'); scene('cold', 'mTalk', cold); K = [r[0] for r in F12]
    for i, r in enumerate(F12):
        ch(r[1]); scene(r[0], 'mEat', eatit(i, r))
        if i in (3, 7): ch('Say Them All!'); k4 = K[i - 3:i + 1]; scene(f'recap{i}', 'mRow', recap(k4, "Let's say them all!", 'rainbow' if i == 7 else 'meadow3', i == 7)); G = [([k4[0], k4[2], k4[1]], 1, 'beach3', 0), (k4[1:], 0 if i == 7 else 2, 'meadow3', 1), ([k4[3], k4[0], k4[2]], 0, 'jungle2', 0)]; [scene(f'find{i}{n}', 'mRow', find(*g, rt=(n + (i == 7)) % 2)) for n, g in enumerate(G)]
        if i == 10: scene('find100', 'mRow', find(['coconut', 'watermelon', 'pineapple'], 1, 'beach3', 0, 1))
    ch('Fruit Salad!'); scene('salad', 'mEat', salad); scene('party', 'mTalk', party); print('dur', round(tl.t, 1), len(SC), flush=True)
FRM = ['tv_red', 'chalkboard', 'cloud_sky', 'notebook_pencil', 'sticky_pink', 'book_open', 'wood_sign']
def colword(t, c, z=150):
    w = fword_spr(t, z, 3).copy()
    if c is not None: m = (w[..., :3].max(2) > 120) & (w[..., 3] > 0); w[m, :3] = c
    return w
def overlay(fr, s, T, p):
    C5 = [(211, 47, 47), (46, 125, 50), (57, 73, 171), (230, 81, 0), (0, 121, 107)]
    if s.name == 'cold': blend(fr, scl(fword_spr('HUNGRY MONSTER!', 125, 3), pop(T, s.t0 + .2, .3) * (1 + .015 * math.sin(T * 9))), 700, 100)
    bxx = min(max(p[2][0] * W, 370), W - 370) if s.kind == 'mEat' else 800
    if getattr(s, 'n', None):
        cur = max([j for j, x in enumerate(s.n) if T >= x], default=-1)
        if cur >= 0 and T < s.tb: blend(fr, scl(R.circle_spr(92, NUMCOL[cur * 3], str(cur + 1)), pop(T, s.n[cur], .3)), bxx, 125)
    if hasattr(s, 'tw') and s.tw - .1 <= T < s.te + .2: k = FRM[s.i % 7]; f = M.F3D[k].shape; M.word_frame(fr, k, s.word, s.i, bxx, 150, min(640, 330 * f[1] / f[0]), pop(T, s.tw - .1), 1 if T < s.te else 1 - (T - s.te) / .2)
    if hasattr(s, 'tc') and T > s.tc + .35: blend(fr, scl(colword(s.big, s.bc), pop(T, s.tc + .35, .35) * (1 + .02 * math.sin(T * 9))), 960 + (0 if abs(p[1][0] - .5) < .12 else 190 if p[1][0] < .5 else -190), 110)
    if s.kind == 'mRow':
        for j, w in enumerate(s.names):
            if T >= s.at[j]: x, y = p[2 + j]; blend(fr, scl(badge(w, C5[j], 50), pop(T, s.at[j], .3)), x * W, y * H)
        if hasattr(s, 'find'): blend(fr, scl(badge(f'Find {s.find}!', (211, 47, 47), 76), pop(T, s.L[0][0], .3)), 690 if getattr(s, 'rt', 0) else 1230, 105)
    if hasattr(s, 'party'): blend(fr, scl(fword_spr('BYE-BYE!' if T >= s.tb else 'YUMMY!', 105, 3), 1 + .03 * math.sin(T * 11)), 960, 75)
    l = next((l for l in s.L if l[0] <= T < l[1] + .22), None)
    if not l or l[2] == 'K' or (hasattr(s, 'tw') and s.tw <= T < s.te) or (hasattr(s, 'find') and l[2] == 'a'): return
    if l[2] == 'a': blend(fr, scl(badge(l[3], (57, 73, 171), 58), pop(T, l[0], .25)), 960, 1005); return
    if l[2] == 'm': x, y = p[1][0] * W, p[1][1] * H; b = speech_bubble(l[3], (142, 68, 173), 50, tail='right' if s.kind != 'mEat' or p[2][0] < p[1][0] else 'left'); hw, hh = b.shape[1] / 2, b.shape[0] / 2; blend(fr, scl(b, pop(T, l[0], .25)), min(max(x + hw * (-.75 if p[2][0] < p[1][0] else .75), hw + 20), W - hw - 20) if s.kind == 'mEat' else 1150, max(y - hh * .6, 330 if s.kind == 'mEat' else 300)); return
    x, y = p[0][0] * W, p[0][1] * H; b = speech_bubble(l[3], (38, 166, 154), 50, tail='left'); hw, hh = b.shape[1] / 2, b.shape[0] / 2
    blend(fr, scl(b, pop(T, l[0], .25)), min(max(hw + 20, x + hw * (.05 if s.kind == 'mEat' and p[2][0] * W > x else .5)), W - hw - 20), max(y - hh, hh + 15))
class CT: MUSIC = 'happy'; MUSIC_VOL = .18
AP.E._M.MUSIC = 'happy'; AP.E._M.MUSIC_VOL = .18; R.CUR_T = CT; build()
if __name__ == '__main__':
    md = sys.argv[1]; J = dict(tex='tex_fr', w=2560, h=1440, max=3); print([(f'{int(t + .5) // 60}:{int(t + .5) % 60:02d}', n) for t, n in tl.chapters])
    if md == 'jobs': json.dump(dict(J, jobs=JOBS), open('three/fruit_jobs.json', 'w')); print(len(JOBS), sum(j['dur'] for j in JOBS) * 30)
    if md == 'prev':
        only = sys.argv[2].split(',') if len(sys.argv) > 2 else None; S2 = []; J2 = []
        for j, s in zip(JOBS, SC):
            if only and s.name not in only and s.kind not in only: continue
            d = s.t1 - s.t0; q = dict(j); q['prev'] = [round(x - s.t0, 2) for x in (s.tr + .9, s.tw + .9, s.tf + .3, s.tf + 1.3, s.tc + .5, s.L[-1][0] + .5)] if s.kind == 'mEat' else [round(d * .2, 2), round(d * .55, 2), round(d * .9, 2)]; J2.append(q); S2.append(s)
        json.dump(dict(J, w=1280, h=720, max=999, jobs=J2), open('three/fruit_p.json', 'w')); subprocess.run('node cap3d.mjs fruit_p.json', shell=True, cwd='three'); i = 0; fs = []; PJ = json.load(open('three/prev/pos.json')) if os.path.exists('three/prev/pos.json') else None
        for j, s in zip(J2, S2):
            for q in j['prev']: fr = cv2.resize(cv2.imread(f'three/prev/{i:02d}.jpg'), (W, H)); overlay(fr, s, s.t0 + q, PJ[i]); i += 1; fs.append(cv2.resize(fr, (853, 480)))
        fs += [fs[0] * 0] * (-len(fs) % 3); cv2.imwrite('/tmp/fruit_p.jpg', np.vstack([np.hstack(fs[a:a + 3]) for a in range(0, len(fs), 3)]))
