"""Doctor Lulo: 8 animals come to the clinic with a sore nose, ear, neck ... Lulo makes them well, then the friends help Lulo. Used through doctor_story_tl.py
   python3 doctor_story.py voices | jobs | prev [names]"""
import sys, os, json, subprocess, math, numpy as np, cv2, soundfile as sf
import moon as M; from moon import *
import music2
AP = M.AP; R = AP.R; SR = R.SR; VD = 'voice_doctor'; os.makedirs(VD, exist_ok=True); os.makedirs('three/doctor', exist_ok=True); M.L3 = 1; W, H = 1920, 1080; CX = 1230
nm = lambda z: ''.join(c for c in z.lower() if c.isalpha())
SAY = {'t-rex': 'tee rex'}
def pitch(a, k): x = np.arange(0, len(a) - 1, k); return np.interp(x, np.arange(len(a)), a).astype(np.float32)
VP = {}          # pitch of the animal that speaks (scene name -> factor)
def voice(k, r, x):
    """a = narrator, k = Lulo, m = an animal (the child's voice, higher or deeper)"""; pf = VP.get(k.split('_')[0], .8)
    f = f'{VD}/{k}.wav'
    if not os.path.exists(f):
        best = None
        for sp in ((.92, .88, 1.0) if r == 'a' else (1.0, .92, .85, 1.08) if r == 'k' else (1.0 / pf, .94 / pf, 1.06 / pf)):
            try: a = AP.level_voice(AP.say(x, sp)) if r == 'a' else AP.kid(x, sp) if r == 'k' else pitch(AP.kid(x, sp), pf)
            except IndexError: continue
            h = AP.heard(a); best = best or (a, h)
            if nm(h) == nm(x): best = (a, h); break
        sf.write(f, best[0], 24000); print('OK ' if nm(best[1]) == nm(x) else 'CHECK', k, x, '|', best[1], flush=True)
    return sf.read(f)[0].astype(np.float32)
click = lambda: np.concatenate([music2.wood(1500), np.zeros(int(.05 * SR)), music2.wood(1900)]).astype(np.float32) * .7
num = lambda j: sf.read(f'voice_veh/vn{j}.wav')[0].astype(np.float32)
import story as ST, eat
def brushing(d=1.5): rg = np.random.default_rng(4); n = int(d * SR); x = rg.standard_normal(n); x = x - np.convolve(x, np.ones(6) / 6, 'same'); t = np.arange(n) / SR; return (x * np.abs(np.sin(t * 17)) ** 1.5 * .11).astype(np.float32)
# key, animal, part, narrator, clue, count, ouch, treatment (narrator), tool, pitch of the voice
P8 = [('elephant', 'Elephant', 'Nose', None, "I see two big ears!", 0, "Ouch! My nose hurts!", "Put on a bandage!", 'bandage', .76),
 ('rabbit', 'Rabbit', 'Ear', "Ding-dong! Here is a new friend!", "It has long ears!", 1, "Ouch! My ear hurts!", "Put on a bandage!", 'bandage', 1.13),
 ('giraffe', 'Giraffe', 'Neck', None, "It has two little horns!", 1, "Oh no! My neck hurts!", "Put on a bandage!", 'bandage', .95),
 ('crocodile', 'Crocodile', 'Tooth', "Be brave, Doctor Lulo!", "I see a long green tail!", 1, "Ouch! My tooth hurts!", "Brush, brush, brush!", 'brush', .8),
 ('bear', 'Bear', 'Tummy', None, "It has two round ears!", 1, "Oh no! My tummy hurts!", "Something warm will help!", 'bottle', .72),
 ('monkey', 'Monkey', 'Hand', "Ding-dong! Who can it be?", "I see a curly tail!", 1, "Ouch! My hand hurts!", "Put on a bandage!", 'bandage', 1.08),
 ('penguin', 'Penguin', 'Foot', None, "It stands on one leg!", 1, "Ouch! My foot hurts!", "Put on a bandage!", 'bandage', 1.18),
 ('hippo', 'Hippo', 'Head', "One more friend is here!", "I see a bump on its head!", 1, "Oh no! My head hurts!", "Something cold will help!", 'ice', .78)]
VP.update({r[0]: r[9] for r in P8}); VP['help'] = 1.08; PART = {r[0]: r[2] for r in P8}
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
    m = np.percentile(env[env > .01], 85) if (env > .01).any() else 1; env = np.convolve(np.clip(env / m, 0, 1), [.25, .5, .25], 'same'); s.c = AP.Clip3D(f'three/doctor/{name}.mp4'); JOBS.append(dict(kind=kind, args=[args], env=[round(float(q), 2) for q in env], p3=1, dur=round(d + .5, 2), out=f'doctor/{name}.mp4')); SC.append(s); return s
def cold(s):
    fx(ST.sfx_ding_dong(), s.t0 + .05, .55); tl.t += .55; a = s.ln('oh', 'k', "Oh no! My friends are not well!"); b = s.ln('goal', 'a', "Doctor Lulo can help them all!", .35); o = s.o; fx(real('rustle', .3, .8), s.t0 + 1.0)
    return dict(i=0, K=.4, **{'as': [dict(k='rabbit', h=3.6, x=-4.1 * .95, y=.15, z=-.3, dark=1), dict(k='bear', h=3.6, x=0, y=.15, z=-.3, dark=1), dict(k='giraffe', h=3.7, x=4.1 * .95, y=.15, z=-.3, dark=1)]}, cus=[[-4.1, 3.7], [0, 3.7], [4.1, 3.7]], way=[[0, -9, 2.0], [.05, -2.05, 2.0], [o(b) - .1, 2.05, 2.0]], seq=[[0, 'surprised'], [o(a), 'worry'], [o(b), 'excited']])
LAY = [(2.7, (-4.1, .6), (-1.7, 1.2), (-.45, 1.5), (-2.6, 1.6)), (-2.7, (4.1, .6), (1.7, 1.2), (.45, 1.5), (2.6, 1.6)), (0, (-4.9, .6), (-4.0, 1.2), (3.15, 1.5), (4.2, 1.5)), (0, (4.9, .6), (4.0, 1.2), (-3.15, 1.5), (-4.2, 1.5))]
def patient(i, r):
    key, word, part, nar, clue, count, ouch, treat, tool, pf = r
    def f(s):
        o = s.o; s.word = part; s.i = i; s.key = key
        if i % 2: fx(ST.sfx_ding_dong(), s.t0 + .02, .45)
        tl.t += .3
        if nar: s.ln('nar', 'a', nar)
        fx(real('rustle', .3, .7), tl.t); a = s.ln('clue', 'k', clue, .3); s.n = []
        if count:
            for j in range(3): s.n.append(tl.t + j); tl.clip(num(j + 1), at=tl.t + j)
            tl.t += 3
        else: tl.t += .2
        s.tb = tl.t; fx(sfx_whoosh(), s.tb, 1); fx(real('sparkle', .35), s.tb + .1); tl.t += .3; rv = s.ln('rev', 'a', f"It's {'an' if word[0] in 'AEIOU' else 'a'} {word.lower()}!"); u = s.ln('ouch', 'm', ouch, .3); w = s.ln('say', 'a', f"Say it with me... {part.lower()}!", .2); s.tw = w; s.ln('rep', 'k', f"{part}!", .4); s.te = tl.t; h = s.ln('help', 'k', ("I can help you!", "Do not worry!", "Let me help you!")[i % 3], .15); g = s.ln('treat', 'a', treat, .1); s.tt = g + .35; fx(sfx_whoosh(), s.tt, .8); fx(sfx_pop(), s.tt + .6, .9)
        if tool == 'brush': fx(brushing(1.7), s.tt + .6); tl.t = max(tl.t, s.tt + 2.3)
        else: tl.t = max(tl.t, s.tt + 1.6)
        s.tc = tl.t; fx(real('magic_dust', .4, 1.6), s.tc); fx(real('high_cheer', .33, 1.9, .5), s.tc + .2); tl.t += .4; y = s.ln('better', 'a', "All better!", .2); q = s.ln('thx', 'm', "Thank you, Doctor Lulo!", .3); z = s.ln('touch', 'a', f"Touch your {part.lower()}!", .15); v = s.ln('mine', 'k', f"This is my {part.lower()}!", .35); tl.t += .3
        cx, h0, h1, h2, h3 = LAY[[0, 1, 2, 1, 3, 0, 2, 1][i]]; sd = -9 if h0[0] < 0 else 9
        return dict(i=i % 4, key=key, cx=cx, tool=tool, tb=o(s.tb), ts=o(u) + .1, tt=o(s.tt), tc=o(s.tc), end=99, mtalk=[[o(x[0]), o(x[1])] for x in s.L if x[2] == 'm'], way=[[0, sd if i % 2 else h0[0] * .6, h0[1]], [.05, *h0], [o(a) - .15, *h1], [o(s.tb), *h0], [o(h) - .1, *h2], [o(z) - .2, *h3]], seq=[[0, 'look'], [o(a), 'thinking'], *([[o(s.n[0]), 'excited']] if s.n else []), [o(s.tb), 'surprised'], [o(u), 'worry'], [o(w), 'idle'], [o(h), 'give'], [o(s.tc), 'excited'], [o(q), 'love'], [o(z), 'wiggle'], [o(v), 'dance']])
    return f
P4 = [[-1.0, 3.95, -.2], [3.4, 3.95, -.2], [-1.0, 1.1, .5], [3.4, 1.1, .5]]; P3 = [[-1.6, 1.6, .2], [1.75, 1.6, .2], [5.1, 1.6, .2]]
side = lambda P: [[-x, y, z] for x, y, z in P]
def recap(ks, ln, i, rt=0):
    def f(s):
        s.names = [PART[k] for k in ks]; fx(real('p_horn', .3), s.t0 + .05); tl.t += .2; s.ln('go', 'a', ln, .35); s.at = []
        for k in ks: v = voice(f'{k}_rep', 'k', PART[k] + '!'); tl.clip(v, at=tl.t); s.L.append((tl.t, tl.t + len(v) / SR, 'K', '', v)); s.at.append(tl.t); fx(sfx_pop(), tl.t - .05, .6); tl.t += max(1.15, len(v) / SR + .4)
        e = s.ln('yay', 'a', "Great job, Doctor Lulo!", .5); fx(real('high_cheer', .35, 2, .5), e); tl.t += .4; X = 4.95 if rt else -4.95; PP = side([P4[1], P4[0], P4[3], P4[2]]) if rt else P4
        return dict(i=i, ks=ks, P=PP, h=2.05, w=3.0, t=[s.o(x) for x in s.at], on=[[s.o(x), s.o(x) + 1.0, j] for j, x in enumerate(s.at)], end=s.o(e), cf=[s.o(e)], way=[[0, 9 if rt else -9, .9], [.05, X, .9], [s.o(s.at[1]), X * .84, 2.0], [s.o(s.at[3]), X, .9], [s.o(e) + .1, X * .82, 1.8]], seq=[[0, 'wave'], [s.o(s.at[0]), 'happy'], [s.o(e), 'dance']])
    return f
def find(ks, j, i, rt=0):
    def f(s):
        p = PART[ks[j]]; s.names = [PART[k] for k in ks]; s.at = [1e9] * 3; s.find = f"the sore {p.lower()}"; s.rt = rt; tl.t += .25; s.ln('ask', 'a', f"Find the sore {p.lower()}!", .2); fx(real('p_clock', .2, 2.4, .3), tl.t); tl.t += 2.6; b = s.ln('here', 'k', "Here it is!", .15); fx(real('correct', .3), b); s.tb = b; v = voice(f'{ks[j]}_rep', 'k', p + '!'); tl.clip(v, at=tl.t); s.L.append((tl.t, tl.t + len(v) / SR, 'K', '', v)); tl.t += len(v) / SR + .6; s.at[j] = b; X = 4.95 if rt else -4.95
        return dict(i=i, ks=ks, find=1, P=side(P3[::-1]) if rt else P3, h=3.0, w=3.0, t=[-1] * 3, on=[[s.o(b), 99, j]], dim=s.o(b), end=999, cf=[s.o(b)], way=[[0, 9 if rt else -9, .9], [.05, X, .9], [s.o(b) - 1.3, X * .84, 1.8], [s.o(b) + .1, X, .9]], seq=[[0, 'look'], [s.o(tl.t) - 3.5, 'thinking'], [s.o(b), 'excited']])
    return f
def sick(s):
    o = s.o; tl.t += .3; a = s.ln('tired', 'k', "I am so tired!", .3); b = s.ln('sneeze', 'k', "Achoo!", .3); fx(sfx_whoosh(), b + .3, 1.1); fx(real('e_boing1', .25, .5), b + .35); c = s.ln('oh', 'a', "Oh no! Now Doctor Lulo is sick!", .25); k = tl.t; fx(ST.sfx_ding_dong(), k, .4); tl.t += .5; d = s.ln('friends', 'm', "We can help you, Lulo!", .3); e = s.ln('hug', 'a', "A big, warm hug for Lulo!", .3); fx(real('sparkle', .4), e + .5); fx(real('high_cheer', .35, 2.2, .5), e + .8); tl.t += .6; g = s.ln('great', 'k', "I feel great! Thank you, friends!", .5); tl.t += .5
    return dict(i=2, K=.52, **{'as': [dict(k='monkey', h=3.5, x=-2.75, y=.05, z=.9, **{'from': -9}, t=o(k)), dict(k='bear', h=3.5, x=2.75, y=.05, z=.9, **{'from': 9}, t=o(k) + .1), dict(k='rabbit', h=3.3, x=-4.85, y=.05, z=-.2, **{'from': -11}, t=o(k) + .35), dict(k='penguin', h=3.2, x=4.85, y=.05, z=-.2, **{'from': 11}, t=o(k) + .45)]}, way=[[0, -1.5, 1.4], [.05, 0, 1.4]], seq=[[0, 'sleepy'], [o(b), 'oops'], [o(c), 'dizzy'], [o(d), 'surprised'], [o(e), 'love'], [o(g), 'dance']], on=[[o(d), o(d) + 1.6, 0], [o(e) + .4, 99, -1]], talk=1, hearts=[[o(e) + .2, 99]], sneeze=o(b) + .35, cf=[o(e) + .6], mh=[-2.0, 3.5])
def touch(s):
    o = s.o; ks = [r[0] for r in P8]; fx(real('p_horn', .35), s.t0 + .05); tl.t += .2; s.ln('go', 'a', "Dance with Doctor Lulo!", .35); s.cue = []
    for k in ks: a = voice(f'{k}_touch', 'a', f"Touch your {PART[k].lower()}!"); tl.clip(a, at=tl.t); s.L.append((tl.t, tl.t + len(a) / SR, 'K', '', a)); s.cue.append((tl.t, PART[k])); fx(sfx_pop(), tl.t, .5); tl.t += max(1.95, len(a) / SR + .7)
    s.ce = tl.t; c = s.ln('bye', 'a', "Thank you for playing, everyone!", .3); d = s.ln('bye2', 'k', "Bye-bye! Stay healthy!", 1.5); [fx(real('high_cheer', .35, 2.2, .5), x) for x in (c, d)]; s.tb = d; s.party = 1
    P = [[-4.6, 3.0, -.8], [-2.2, 3.0, -.8], [2.2, 3.0, -.8], [4.6, 3.0, -.8], [-5.0, .05, .9], [-2.85, .05, .9], [2.85, .05, .9], [5.0, .05, .9]]; M_ = ['wiggle', 'hop', 'dance', 'happy', 'wiggle', 'wave', 'hop', 'dance']
    return dict(i=1, K=.46, led=[[-3.4, 3.0, 4.9, -.8], [3.4, 3.0, 4.9, -.8]], **{'as': [dict(k=k, h=min(2.35, 2.35 / .95 * min(1, .95)), x=P[j][0], y=P[j][1], z=P[j][2], t=round(.1 + .1 * j, 2)) for j, k in enumerate(ks)]}, way=[[0, 0, 1.4], *[[o(s.cue[j][0]) - .1, (-.45, .45)[j % 2], 1.4 + .3 * (j % 3)] for j in range(8)], [o(c), 0, 1.6]], on=[[o(t), o(t) + 1.7, j] for j, (t, _) in enumerate(s.cue)] + [[o(c), 99, -1]], cf=[.2, o(c), o(d)], seq=[[0, 'excited'], *[[o(t), M_[j]] for j, (t, _) in enumerate(s.cue)], [o(c), 'love'], [o(d), 'wave']])
def build():
    ch = lambda n: tl.chapters.append((tl.t, n)); ch('The Animal Clinic'); scene('cold', 'dGroup', cold); K = [r[0] for r in P8]
    for i, r in enumerate(P8):
        ch(f'{r[1]} - {r[2]}'); scene(r[0], 'dRoom', patient(i, r))
        if i in (3, 7): ch('Say Them All!'); k4 = K[i - 3:i + 1]; rt = i == 7; scene(f'recap{i}', 'dRow', recap(k4, "Let's say them all!", 1 if rt else 0, rt)); G = [([k4[1], k4[3], k4[0]], 1, 2), ([k4[2], k4[0], k4[1]], 0, 3), ([k4[3], k4[2], k4[1]], 2, 1)]; [scene(f'find{i}{n}', 'dRow', find(*g, rt=(n + rt) % 2)) for n, g in enumerate(G)]
    ch('Lulo Is Sick!'); scene('help', 'dGroup', sick); ch('Touch Your Nose!'); scene('touch', 'dGroup', touch); print('dur', round(tl.t, 1), len(SC), flush=True)
FRM = ['tv_red', 'chalkboard', 'cloud_sky', 'notebook_pencil', 'sticky_pink', 'book_open', 'wood_sign']
def overlay(fr, s, T, p):
    C5 = [(211, 47, 47), (46, 125, 50), (57, 73, 171), (230, 81, 0), (0, 121, 107)]; rm = s.kind == 'dRoom'
    if s.name == 'cold': blend(fr, scl(fword_spr('DOCTOR LULO!', 135, 3), pop(T, s.t0 + .15, .3) * (1 + .015 * math.sin(T * 9))), 960, 95)
    bxx = min(max(p[2][0] * W, 370), W - 370) if rm else 800
    if getattr(s, 'n', None):
        cur = max([j for j, x in enumerate(s.n) if T >= x], default=-1)
        if cur >= 0 and T < s.tb: blend(fr, scl(R.circle_spr(88, NUMCOL[cur * 3], str(cur + 1)), pop(T, s.n[cur], .3)), bxx, 110)
    if hasattr(s, 'tw') and s.tw - .1 <= T < s.te + .2: k = FRM[s.i % 7]; f = M.F3D[k].shape; M.word_frame(fr, k, s.word, s.i, bxx, 150, min(640, 320 * f[1] / f[0]), pop(T, s.tw - .1), 1 if T < s.te else 1 - (T - s.te) / .2)
    if s.kind == 'dRow':
        for j, w in enumerate(s.names):
            if T >= s.at[j]: x, y = p[2 + j]; blend(fr, scl(badge(w, C5[j], 50), pop(T, s.at[j], .3)), x * W, y * H)
        if hasattr(s, 'find'): blend(fr, scl(badge(f'Find {s.find}!', (211, 47, 47), 76), pop(T, s.L[0][0], .3)), 690 if s.rt else 1230, 105)
    if hasattr(s, 'party'):
        cu = next((c for c in s.cue[::-1] if T >= c[0]), None)
        if cu and T < s.ce: blend(fr, scl(fword_spr(f'{cu[1].upper()}!', 150, 3), pop(T, cu[0], .25) * (1 + .03 * math.sin(T * 11))), 960, 100)
        else: blend(fr, scl(fword_spr('BYE-BYE!' if T >= s.tb else 'HOORAY!' if T >= s.ce else "LET'S DANCE!", 120, 3), 1 + .03 * math.sin(T * 11)), 960, 90)
    l = next((l for l in s.L if l[0] <= T < l[1] + .22), None)
    if not l or l[2] == 'K' or (hasattr(s, 'tw') and s.tw <= T < s.te) or (hasattr(s, 'find') and l[2] == 'a'): return
    if l[2] == 'a': blend(fr, scl(badge(l[3], (57, 73, 171), 58), pop(T, l[0], .25)), 960, 1005); return
    if l[2] == 'm': left = rm and p[0][0] < p[1][0]; x, y = p[1][0] * W, p[1][1] * H; b = speech_bubble(l[3], (230, 126, 34), 50, tail='right' if left else 'left'); hw, hh = b.shape[1] / 2, b.shape[0] / 2; blend(fr, scl(b, pop(T, l[0], .25)), min(max(x + hw * (-.75 if left else .75), hw + 20), W - hw - 20), max(y - hh * 1.15, hh + 15)); return
    x, y = p[0][0] * W, p[0][1] * H; b = speech_bubble(l[3], (38, 166, 154), 50, tail='left'); hw, hh = b.shape[1] / 2, b.shape[0] / 2; cen = rm and p[2][0] * W > x
    blend(fr, scl(b, pop(T, l[0], .25)), min(max(hw + 20, x + hw * (.05 if cen else .5)), W - hw - 20), max(y - hh, hh + (165 if s.name == 'cold' or hasattr(s, 'party') else 15)))
class CT: MUSIC = 'happy'; MUSIC_VOL = .18
AP.E._M.MUSIC = 'happy'; AP.E._M.MUSIC_VOL = .18; R.CUR_T = CT; build()
if __name__ == '__main__':
    md = sys.argv[1]; J = dict(tex='tex_doc', w=2560, h=1440, max=3); print([(f'{int(t + .5) // 60}:{int(t + .5) % 60:02d}', n) for t, n in tl.chapters])
    if md == 'jobs': json.dump(dict(J, jobs=JOBS), open('three/doctor_jobs.json', 'w')); print(len(JOBS), sum(j['dur'] for j in JOBS) * 30)
    if md == 'prev':
        only = sys.argv[2].split(',') if len(sys.argv) > 2 else None; S2 = []; J2 = []
        for j, s in zip(JOBS, SC):
            if only and s.name not in only and s.kind not in only: continue
            d = s.t1 - s.t0; q = dict(j); q['prev'] = [round(x - s.t0, 2) for x in (s.tb - .4, s.tb + 2.6, s.tw + .9, s.tt + 1.2, s.tc + 1.6, s.L[-1][0] + .5)] if s.kind == 'dRoom' else [round(d * .2, 2), round(d * .55, 2), round(d * .9, 2)]; J2.append(q); S2.append(s)
        json.dump(dict(J, w=1280, h=720, max=999, jobs=J2), open('three/doctor_p.json', 'w')); subprocess.run('node cap3d.mjs doctor_p.json', shell=True, cwd='three'); i = 0; fs = []; PJ = json.load(open('three/prev/pos.json')) if os.path.exists('three/prev/pos.json') else None
        for j, s in zip(J2, S2):
            for q in j['prev']: fr = cv2.resize(cv2.imread(f'three/prev/{i:02d}.jpg'), (W, H)); overlay(fr, s, s.t0 + q, PJ[i]); i += 1; fs.append(cv2.resize(fr, (853, 480)))
        fs += [fs[0] * 0] * (-len(fs) % 3); cv2.imwrite('/tmp/doctor_p.jpg', np.vstack([np.hstack(fs[a:a + 3]) for a in range(0, len(fs), 3)]))
