"""Demo of the ocean video (Lulo in an air bubble guesses dark shapes). sea_demo.py prev | full"""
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
tl = AP.TL(); fx = lambda a, at, v=1: tl.clip(a, at=at, vol=v, kind='sfx'); JOBS = []; SC = []; num = lambda j: sf.read(f'voice_veh/vn{j}.wav')[0].astype(np.float32)
class Sc3: pass
def scene(name, kind, body):
    s = Sc3(); s.t0 = tl.t; s.L = []; s.name = name; s.kind = kind
    def ln(k, r, x, gap=.25): a = voice(name + '_' + k, r, x); tl.clip(a, at=tl.t); s.L.append((tl.t, tl.t + len(a) / SR, r, x, a)); at = tl.t; tl.t += len(a) / SR + gap; return at
    s.ln = ln; args = body(s); s.t1 = tl.t; d = s.t1 - s.t0; env = np.zeros(int(d * 30) + 14)
    for a, b, r, x, w in s.L:
        if r == 'k':
            for i in range(int(len(w) / SR * 30)): env[int((a - s.t0) * 30) + i] = np.sqrt(np.mean(w[int(i * SR / 30):int((i + 1) * SR / 30)] ** 2))
    env = np.convolve(np.clip(env / np.percentile(env[env > .01], 85), 0, 1), [.25, .5, .25], 'same'); s.out = f'sea/{name}.mp4'; s.E = args; JOBS.append(dict(kind=kind, args=[args], env=[round(float(q), 2) for q in env], p3=1, dur=round(d + .3, 2), out=s.out)); SC.append(s); return s
def cold(s):
    o = lambda x: round(x - s.t0, 3); fx(whale_song(3.2), s.t0 + .05, 1.1); fx(blub(9, 2, seed=3), s.t0 + .2, .7); tl.t += .55; a = s.ln('whoa', 'k', "Whoa! It is so big!"); b = s.ln('goal', 'a', "Let's find the biggest animal in the sea!", .5); return {'seq': [[0, 'surprised'], [o(b), 'excited']], 'sing': [], 'from': 10.5, 'to': -4.5, 'dur': round(tl.t - s.t0, 2), 'i': 3, 'x': -4.9}
def tease(s):
    o = lambda x: round(x - s.t0, 3); fx(whale_song(3.0), s.t0 + .1, 1.1); fx(blub(9, 2, seed=5), s.t0 + .2, .7); tl.t += .6; a = s.ln('back', 'k', "Oh! The big shadow is back!"); b = s.ln('who', 'a', "Maybe it's a shark. Maybe it's a whale!"); c = s.ln('go', 'k', "Let's go and see!", .7); return {'seq': [[0, 'surprised'], [o(b), 'thinking'], [o(c), 'excited']], 'sing': [], 'from': 9.5, 'to': .2, 'dur': 4.5, 'ease': 1, 'i': 1, 'x': -4.9}
def animal(key, clue, nar, count, word, art, hello, fact, do, mv, y, k, i, snd):
    def f(s):
        o = lambda x: round(x - s.t0, 3); s.word = word; s.i = i; fx(sfx_whoosh(), s.t0, .4); fx(blub(6, .8, seed=i), s.t0 + .1, .6); tl.t += .35
        if nar: s.ln('nar', 'a', nar)
        a = s.ln('clue', 'k', clue, .3); s.n = []
        if count:
            for j in range(3): s.n.append(tl.t + j); tl.clip(num(j + 1), at=tl.t + j)
            tl.t += 3
        else: tl.t += .25
        s.tb = tl.t; fx(blub(16, 1.0, v=.16, seed=20 + i), s.tb, 1); fx(real('sparkle', .35), s.tb + .1); fx(sfx_pop(), s.tb, .8); tl.t += .3; r = s.ln('rev', 'a', f"It's {art} {word.lower()}!"); h = s.ln('hello', 'k', hello, .35); w = s.ln('say', 'a', f"Say it with me... {word.lower()}!", .2); s.tw = w; rp = s.ln('rep', 'k', f"{word}!", .5); s.te = tl.t; fc = s.ln('fact', 'a', fact, .15); dn = s.ln('do', 'k', do, .2); [fx(snd(), dn + .1 + q * .42, 1) for q in range(3) if snd]; fx(real('high_cheer', .3, 1.6, .5), tl.t - .3); tl.t += .75; s.pill = fact; s.fc = fc
        return dict(key=key, i=i, y=y, k=k, tb=o(s.tb), seq=[[0, 'look' if count else 'surprised'], [o(a), 'thinking'], *([[o(s.n[0]), 'excited']] if s.n else []), [o(s.tb), 'surprised'], [o(h), 'wave'], [o(w), 'happy'], [o(fc), 'idle'], [o(dn), 'dance'], [o(tl.t - .9), 'love']], sing=[[o(h) - .05, o(h) + 1.0]], tw=[o(w), o(s.te)], act=[o(dn), o(tl.t)], mv=mv)
    return f
click = lambda: np.concatenate([music2.wood(1500), np.zeros(int(.05 * SR)), music2.wood(1900)]).astype(np.float32) * .7
scene('cold', 'giant', cold)
scene('crab', 'dive', animal('crab', "I see two big claws!", None, 0, 'Crab', 'a', "Hello, crab! Snip, snip!", "The crab walks sideways!", "Side, side, side!", 'side', 2.4, 1.05, 0, click))
scene('octopus', 'dive', animal('octopus', "Wow! So many arms!", "Something is hiding here!", 1, 'Octopus', 'an', "Hello, octopus!", "The octopus has eight arms!", "Wiggle, wiggle, wiggle!", 'wiggle', 2.9, 1.1, 1, None))
scene('turtle', 'dive', animal('turtle', "I see a big round shell!", "Look! Another friend!", 1, 'Turtle', 'a', "Hello, turtle!", "The turtle swims slowly!", "Swim, swim, swim!", 'wiggle', 2.9, 1.1, 2, None))
scene('tease', 'giant', tease); print('dur', round(tl.t, 1), [(s.name, round(s.t1 - s.t0, 1)) for s in SC], flush=True)
def overlay(fr, s, T, p):
    if s.kind == 'giant':
        if s.name == 'cold': blend(fr, scl(fword_spr('SEA ANIMALS!', 150, 3), pop(T, s.t0 + .2, .3) * (1 + .015 * math.sin(T * 9))), 960, 120)
        elif T > s.L[1][0]: blend(fr, scl(fword_spr('?', 330, 1), pop(T, s.L[1][0], .4) * (1 + .04 * math.sin(T * 6))), 1180, 400)
    else:
        cur = max([j for j, x in enumerate(s.n) if T >= x], default=-1)
        if cur >= 0 and T < s.tb: blend(fr, scl(R.circle_spr(92, NUMCOL[cur * 3], str(cur + 1)), pop(T, s.n[cur], .3)), CX, 125)
        if s.tw - .1 <= T < s.te + .3: M.word_frame(fr, ['tv_red', 'chalkboard', 'cloud_sky'][s.i % 3], s.word, s.i, CX, 150, {0: 480, 1: 520, 2: 500}[s.i % 3], pop(T, s.tw - .1), 1 if T < s.te else 1 - (T - s.te) / .3)
    l = next((l for l in s.L if l[0] <= T < l[1] + .22), None)
    if not l or (s.kind == 'dive' and s.tw <= T < s.te): return
    if l[2] == 'a': blend(fr, scl(badge(l[3], (57, 73, 171), 58), pop(T, l[0], .25)), 960, 1005); return
    x, y = p[0][0] * W, p[0][1] * H; b = speech_bubble(l[3], (38, 166, 154), 50, tail='left'); hw, hh = b.shape[1] / 2, b.shape[0] / 2; blend(fr, scl(b, pop(T, l[0], .25)), max(hw + 20, min(x + hw * .5, 1120 - hw if s.kind == 'dive' and hw < 500 else W)), max(y - hh, hh + 15))
md = sys.argv[1]; J = dict(tex='tex_party', w=W, h=H)
if md == 'prev':
    for j, s in zip(JOBS, SC): d = s.t1 - s.t0; j['prev'] = [round(d * q, 2) for q in (.25, .5, .8)] if s.kind == 'giant' else [round(x - s.t0, 2) for x in (s.tb - .4, s.L[-5][0] + .6, s.tw + .9, s.L[-1][0] + .5)]
    json.dump(dict(J, jobs=JOBS), open('three/sea_p.json', 'w')); subprocess.run('node cap3d.mjs sea_p.json', shell=True, cwd='three'); i = 0; fs = []
    for j, s in zip(JOBS, SC):
        for q in j['prev']: fr = cv2.imread(f'three/prev/{i:02d}.jpg'); i += 1; overlay(fr, s, s.t0 + q, [[.2, .2 if s.kind == 'dive' else .5]]); fs.append(cv2.resize(fr, (860, 484)))
    fs += [fs[0] * 0] * (-len(fs) % 3); cv2.imwrite('/tmp/sea_p.jpg', np.vstack([np.hstack(fs[a:a + 3]) for a in range(0, len(fs), 3)])); sys.exit()
if md == 'full':
    json.dump(dict(J, jobs=JOBS, max=99), open('three/sea_f.json', 'w')); subprocess.run('seq 1 2 | xargs -P 2 -I{} node cap3d.mjs sea_f.json', shell=True, cwd='three')
    class CT: MUSIC = 'happy'; MUSIC_VOL = .17
    R.CUR_T = CT; R.mix(tl, 'out/sea.wav', 31); pr = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', 'out/sea.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-ar', '48000', '-movflags', '+faststart', '-shortest', 'out/Demo_Dong_Vat_Bien.mp4'], stdin=subprocess.PIPE)
    for s in SC: s.c = AP.Clip3D('three/' + s.out)
    for f in range(int(tl.t * 30)):
        T = f / 30; s = next((q for q in SC if T < q.t1), SC[-1]); im, p = s.c.at(T - s.t0); fr = im.copy(); overlay(fr, s, T, p); pr.stdin.write(fr.tobytes())
    pr.stdin.close(); pr.wait(); print('DONE')
