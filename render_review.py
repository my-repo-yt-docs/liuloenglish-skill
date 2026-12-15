import sys, os, math, random, importlib, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import *
import numpy as np, cv2, soundfile as sf

class TObj: pass

def silhouette(key, h, light=False):
    sk = ('SL_' if light else 'S_') + key
    if sk not in SPR:
        a = SPR['I_' + key].copy(); a[..., :3] = (235, 245, 250) if light else (90, 60, 60)
        SPR[sk] = a
    return sprite(sk, h)

class HookRev(Scene):
    def __init__(s, tl, keys):
        super().__init__(tl.t); s.base = make_base('rainbow', panel=False)
        rng = random.Random(5); s.keys = rng.sample(keys, 14)
        tl.wait(0.3); s.l0 = tl.clip(V('hook0'), 0.4); s.l1 = tl.clip(V('hook1'), 0.4); s.l2 = tl.clip(V('hook2'), 0.5)
        tl.clip(sfx_correct(), at=s.l2 + 1.0, vol=0.4, kind='sfx'); s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.base
        for i, k in enumerate(s.keys):
            ang = 2 * math.pi * i / len(s.keys) + t * 0.25
            cx = 960 + 790 * math.cos(ang); cy = 540 + 330 * math.sin(ang)
            sc = pop(t, 0.1 + i * 0.08, 0.3)
            if sc > 0.02: blend(fr, sprite('I_' + k, fit_h('I_' + k, 170, 150) * sc), cx, cy)
        key = 'wow' if t < s.l1 - s.t0 else ('party' if t < s.l2 - s.t0 else 'wink')
        lulo_draw(fr, t, key, 960, 540, 480, t_pop=0.0)
        txt = None
        for tt, l in [(s.l1, 'Big Review!'), (s.l2, "Ready? Let's go!")]:
            if t >= tt - s.t0: txt = l
        if txt: blend(fr, word_spr(txt, 100, 3), 960, 1010)

class TopicIntro(Scene):
    def __init__(s, tl, sd, title, keys, bg, idx, ntopics):
        super().__init__(tl.t); s.base = make_base(bg, panel=False); s.keys = keys[:5]; s.title = title; s.idx = idx; s.n = ntopics
        tl.clip(sfx_whoosh(seed=idx), at=tl.t, vol=0.5, kind='sfx'); tl.wait(0.3)
        s.tl_ = tl.clip(V(f'intro_{sd}'), 0.6); s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.base
        blend(fr, pill_spr(f'Topic {s.idx + 1} / {s.n}', 44, bg=(255, 255, 255, 235), fg=(239, 108, 0)), 960, 150)
        sc = pop(t, 0.05, 0.4)
        if sc > 0.02: blend(fr, cv2.resize(word_spr(s.title, 150, s.idx), None, fx=sc, fy=sc), 960, 330)
        for i, k in enumerate(s.keys):
            cx = 960 + (i - 2) * 330; cy = 680 + (20 if i % 2 else -20)
            sci = pop(t, 0.3 + i * 0.12, 0.35)
            if sci > 0.02: blend(fr, sprite('I_' + k, fit_h('I_' + k, 330, 300) * sci), cx, cy + 10 * math.sin(t * 3 + i))
        lulo_draw(fr, t, 'party', 1750, 900, 260)

class RevWord(Scene):
    def __init__(s, tl, key, word, num, total, bg, frame, seq, topic_title):
        super().__init__(tl.t); s.k = key; s.w = word; s.num = num; s.total = total; s.seq = seq
        fr = get_frame(frame); s.cb = fr[1]; s.lulo = fr[2]; s.dark = fr[3].endswith('_dark'); s.hud = fr[3].replace('_dark', '')
        s.base = make_base(bg, header=None, frame=fr)
        hdr = pill_spr(topic_title, 40, bg=(255, 255, 255, 230), fg=(239, 108, 0)); blend(s.base, hdr, 40 + hdr.shape[1] / 2, 62)
        s.cpos = (1700, 62) if s.hud == 'split' else (40 + 150, 140)
        s.reveal = 1.3
        tl.clip(sfx_tick(), at=tl.t + 0.15, vol=0.35, kind='sfx')
        tl.clip(sfx_pop(), at=tl.t + s.reveal, vol=0.7, kind='sfx'); tl.clip(sfx_ding(1318.5), at=tl.t + s.reveal + 0.05, vol=0.25, kind='sfx')
        tl.wait(s.reveal + 0.35)
        s.tw = tl.clip(V(f'{key}_w'), 1.1); s.tsay = tl.clip(V(f'{key}_say'), 0.7); s.t1 = tl.t
        x0, y0, x1, y1 = s.cb; s.cw, s.ch = x1 - x0, y1 - y0; s.cx = (x0 + x1) / 2
        s.ty = y0 + 0.10 * s.ch; s.iy = y0 + 0.57 * s.ch; s.by = y0 + 0.9 * s.ch
        s.item_h = fit_h('I_' + key, 0.82 * s.cw, 0.74 * s.ch)
        s.tsize = int(min(118 if len(word) < 12 else 92, 0.16 * s.ch))
    def draw(s, fr, t):
        fr[:] = s.base; T0 = s.t0
        bob = 0.01 * s.ch * math.sin(2 * math.pi * t / 1.6)
        if t < s.reveal:
            wob = 1 + 0.03 * math.sin(t * 9)
            blend(fr, silhouette(s.k, s.item_h * wob, s.dark), s.cx, s.iy + bob)
            q = text_spr('What is it?', int(min(80, 0.12 * s.ch)), color=(239, 108, 0), sw=10); blend(fr, q, s.cx, s.ty)
            qq = circle_spr(46, (255, 202, 40), '?', 70, (120, 60, 0)); blend(fr, qq, s.cx + s.item_h * 0.45, s.iy - s.item_h * 0.4 + 8 * math.sin(t * 6))
        else:
            sc = pop(t, s.reveal, 0.4)
            hh = s.item_h * sc * (1 + pulse(t, [s.tw - T0, s.tsay - T0]) + 0.015 * math.sin(2 * math.pi * t / 0.8))
            blend(fr, sprite('I_' + s.k, hh), s.cx, s.iy + bob)
            # sparkles
            st = t - s.reveal
            if st < 0.7:
                for j in range(8):
                    a = j * math.pi / 4; rr = s.item_h * (0.35 + st * 0.6)
                    blend(fr, circle_spr(10, (255, 235, 59)), s.cx + rr * math.cos(a), s.iy + rr * math.sin(a), max(0, 1 - st / 0.7))
            if t >= s.tw - T0 - 0.1:
                ws = word_spr(s.w, s.tsize, s.num); sc2 = pop(t, s.tw - T0 - 0.1, 0.3)
                if sc2 > 0.02: blend(fr, cv2.resize(ws, None, fx=sc2, fy=sc2), s.cx, s.ty)
            if s.tw - T0 + 0.6 <= t < s.tsay - T0:
                b = pill_spr('Say it!', 50, bg=(102, 187, 106, 250), fg=(255, 255, 255)); lx, ly, lh = s.lulo; blend(fr, b, lx, ly - lh / 2 - 50)
        key = s.seq[0] if t < s.reveal else (s.seq[1] if t < s.tsay - T0 else s.seq[2])
        lx, ly, lh = s.lulo; lulo_draw(fr, t, key, lx, ly, lh)
        blend(fr, pill_spr(f'{s.num}/{s.total}', 40, bg=(255, 241, 118, 245), fg=(120, 60, 0)), *s.cpos)

class OutroRev(Scene):
    def __init__(s, tl, keys):
        super().__init__(tl.t); s.base = make_base('meadow', panel=False); s.keys = random.Random(9).sample(keys, 20)
        tl.clip(sfx_correct(), at=tl.t, vol=0.5, kind='sfx'); tl.wait(0.3); tl.clip(V('bye'), 1.8); s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.base
        for i, k in enumerate(s.keys):
            row = i % 2; j = i // 2
            cx = 135 + j * 183 + 6 * math.sin(t * 1.3 + i); cy = (190 if row == 0 else 935) + 12 * math.sin(2 * math.pi * t / 1.2 + i)
            sc = pop(t, 0.05 + i * 0.04, 0.3)
            if sc > 0.02: blend(fr, sprite('I_' + k, fit_h('I_' + k, 150, 130) * sc), cx, cy)
        lulo_draw(fr, t, 'love' if t < 2.5 else 'party', 960, 560, 440, t_pop=0.0)

def build_review(T):
    for f in os.listdir(T.VOICE_DIR):
        if f.endswith('.wav'): VOICE[f[:-4]] = sf.read(f'{T.VOICE_DIR}/{f}')[0].astype(np.float32)
    for d_ in ('lulo', 'lulo2'):
        if os.path.isdir(f'{ROOT}/assets/{d_}'):
            for f in os.listdir(f'{ROOT}/assets/{d_}'): SPR['L_' + f[:-4]] = load_rgba(f'{ROOT}/assets/{d_}/{f}')
    allkeys = []; words = []
    for sd, _, items in T.SETS:
        for k, w in items:
            key = f'{sd}.{k}'; SPR['I_' + key] = load_rgba(f'{ROOT}/assets/review/{sd}/{k}.png'); allkeys.append(key); words.append((key, w, '', ''))
    G = TObj(); G.DAY = 0; G.TOPIC = 'Review'; G.WORDS = words
    tl = TL(); rng = random.Random(4242)
    tl.scenes.append(HookRev(tl, allkeys))
    bgs = ['study', 'meadow', 'fence', 'beach', 'bedroom', 'lotus', 'farm', 'rainbow', 'forest']
    frames = ALL_FRAMES[:]; num = 0; total = len(allkeys)
    TITLES = {'dino': 'Dinosaurs', 'space': 'Space', 'insects': 'Bugs', 'birds': 'Birds', 'food': 'Food', 'jobs': 'Jobs', 'feelings': 'Feelings', 'weather': 'Weather', 'actions': 'Actions'}
    for ti, (sd, iname, items) in enumerate(T.SETS):
        bg = bgs[ti % len(bgs)]; keys = [f'{sd}.{k}' for k, _ in items]
        tl.scenes.append(TopicIntro(tl, sd, TITLES[sd] + '!', keys, bg, ti, len(T.SETS)))
        rng.shuffle(frames); seqs = LULO_SEQ[:]; rng.shuffle(seqs)
        for i, (k, w) in enumerate(items):
            num += 1
            seq = (('think',) + seqs[i % len(seqs)][1:]) if i % 2 == 0 else ('shock',) + seqs[i % len(seqs)][1:]
            tl.scenes.append(RevWord(tl, f'{sd}.{k}', w, num, total, bgs[(ti + i // 4) % len(bgs)], frames[i % len(frames)], seq, TITLES[sd]))
        # game: 3 rounds
        pick = rng.sample(keys, 3); rounds = []
        for tk in pick:
            others = rng.sample([x for x in keys if x != tk], 2); opts = others + [tk]; rng.shuffle(opts); rounds.append((tk, opts))
        tl.scenes.append(GameScene(tl, G, rounds, bgs[(ti + 3) % len(bgs)], frame=['whiteboard', 'notebook', 'stage', 'tablet', 'window', 'candy'][ti % 6]))
        if sd in ('feelings', 'actions', 'weather'):
            for rr in tl.scenes[-1].r: rr['qtext'] = f"Find {rr['name'].lower()}!"
    tl.scenes.append(OutroRev(tl, allkeys))
    return tl

if __name__ == '__main__':
    T = importlib.import_module('topics.review1'); out = sys.argv[1]
    tl = build_review(T)
    print('duration', round(tl.t, 1), 'scenes', len(tl.scenes), flush=True)
    if len(sys.argv) > 2 and sys.argv[2] == '--preview':
        render(tl, out, [float(x) for x in sys.argv[3].split(',')])
    else:
        mix(tl, out + '.wav', 99); render(tl, out)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.video.mp4', '-i', out + '.wav', '-vf', 'scale=2560:1440:flags=lanczos', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + '_1440p.mp4'], check=True)
        print('done', flush=True)
