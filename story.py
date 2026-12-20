"""Lulo's Adventure format (Dec 20): story-driven, no spelling, varied guess + scene + mini game per word.
Sample: python3 story.py out/story_sample [--preview t1,t2]"""
import sys, os, math, random, subprocess
import numpy as np, cv2, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import sprite, blend, pop, word_spr, pill_spr, text_spr, lulo_draw, TL, V, SPR, load_rgba, W, H, FPS, ROOT
from lib_audio import *

# ---------- sounds ----------
def sfx_bell(f0=880, d=1.6, amp=0.5):
    t = np.arange(int(d * SR)) / SR; s = np.zeros_like(t)
    for r, a, dec in [(0.5, .5, 1.2), (1, 1, 2.2), (1.19, .45, 3), (1.56, .35, 3.5), (2, .5, 4), (2.74, .25, 6), (3.0, .2, 7)]:
        s += a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t * dec)
    s *= np.minimum(1, t / 0.002); return (s / np.max(np.abs(s)) * amp).astype(np.float32)
def sfx_ding_dong(): a = sfx_bell(988, 1.2); b = sfx_bell(784, 1.6); out = np.zeros(int(2.2 * SR), np.float32); out[:len(a)] += a; out[int(.55 * SR):int(.55 * SR) + len(b)] += b; return out
def sfx_snow(): n = int(.5 * SR); z = np.random.default_rng(3).standard_normal(n) * np.exp(-np.arange(n) / (.12 * SR)); return (np.convolve(z, np.ones(30) / 30, 'same') * .6).astype(np.float32)


def rot(spr, ang, pivot_top=True):
    """rotate without clipping corners (pads canvas)"""
    h, w = spr.shape[:2]; p = int(math.hypot(w, h) / 2) + 4
    big = cv2.copyMakeBorder(spr, p, p, p, p, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    c = (big.shape[1] / 2, p + 20 if pivot_top else big.shape[0] / 2)
    M = cv2.getRotationMatrix2D(c, ang, 1)
    out = cv2.warpAffine(big, M, (big.shape[1], big.shape[0]), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
    ys, xs = np.where(out[..., 3] > 0)
    if len(ys) == 0: return spr
    # keep the sprite centre where it was: crop symmetric around original centre
    return out

# ---------- winter backgrounds ----------
def snow_ground(img, seed, trees=(), houses=()):
    rng = np.random.default_rng(seed); h, w = img.shape[:2]
    for layer, (base, amp, col) in enumerate([(0.70, 50, (238, 226, 214)), (0.80, 40, (250, 244, 236)), (0.90, 30, (255, 253, 250))]):
        xs = np.arange(0, w + 40, 40); ph = rng.uniform(0, 6, 3)
        ys = base * h + amp * (np.sin(xs / 260 + ph[0]) + .5 * np.sin(xs / 113 + ph[1]))
        pts = np.array([[0, h]] + [[x, y] for x, y in zip(xs, ys)] + [[w, h]], np.int32)
        cv2.fillPoly(img, [pts], col, cv2.LINE_AA)
        if layer == 0:
            for (k, x, hh) in list(trees) + list(houses):
                y = int(base * h + amp * (np.sin(x / 260 + ph[0]) + .5 * np.sin(x / 113 + ph[1]))) + 10
                spr = sprite(k, hh); blend(img, spr, x, y - spr.shape[0] // 2)
    return img

def make_bg(name, seed, width=W, trees=(), houses=()):
    bg = cv2.imread(f'{ROOT}/assets/bgs/{name}.jpg'); bg = cv2.resize(bg, (width, H))
    return snow_ground(bg, seed, trees, houses)

FLAKES = np.random.default_rng(5).uniform(0, 1, (110, 4))
def draw_snow(fr, t):
    for x, y, s, ph in FLAKES:
        r = 2 + s * 4; yy = (y * H + t * (40 + 60 * s)) % (H + 20) - 10; xx = (x * W + 25 * math.sin(t * .8 + ph * 6)) % W
        cv2.circle(fr, (int(xx), int(yy)), int(r), (255, 255, 255), -1, cv2.LINE_AA)

def gift_counter(n, tot): return pill_spr(f'Gifts {n}/{tot}', 44, bg=(255, 241, 118, 245), fg=(170, 30, 30))

# ---------- scenes ----------
class StoryHook(R.Scene):
    def __init__(s, tl, n):
        super().__init__(tl.t); s.n = n
        s.bg = make_bg('night', 1, trees=[('I_tree', 300, 230), ('I_tree', 1650, 260)])
        tl.clip(sfx_bell(1175, 1.0, .35), at=tl.t + .1, kind='sfx')
        s.l0 = tl.clip(V('hook0'), .2)
        s.tdrop = s.l0 - .2
        for i in range(4): tl.clip(sfx_pop(), at=s.tdrop + 1.0 + i * .25, vol=.5, kind='sfx')
        s.l1 = tl.clip(V('hook1'), .25); s.l2 = tl.clip(V('hook2'), .2); s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.bg; T = t + s.t0
        # sleigh flies across, gifts fall
        u = (T - s.t0 - .2) / 4.5
        if 0 <= u <= 1.2:
            x = -300 + u * 2500; y = 260 - 80 * math.sin(u * 3)
            blend(fr, sprite('I_sleigh', 420), x, y)
        for i, k in enumerate(['I_gift', 'I_bell', 'I_star', 'I_candy_cane']):
            td = s.tdrop + 1.0 + i * .25 - s.t0
            if t > td - .6:
                xs = -300 + ((td - .2) / 4.5) * 2500
                fall = min(1, max(0, (t - td + .6) / 1.0)); y = 280 + fall * 520 + (0 if fall < 1 else 0)
                if fall < 1 or t < s.l2 - s.t0: blend(fr, sprite(k, 230), xs + i * 60, y)
        key = 'shock2' if t < s.l1 - s.t0 else ('worried' if t < s.l2 - s.t0 else 'determined')
        lulo_draw(fr, t, key, 960, 640, 560)
        txt = 'Oh no! A hole in the sack!' if t < s.l2 - s.t0 else "Let's find the gifts!"
        blend(fr, pill_spr(txt, 66, bg=(255, 255, 255, 240), fg=(200, 40, 40), pad=(40, 18)), 960, 110)
        blend(fr, gift_counter(0, s.n), 1720, 62)
        draw_snow(fr, t)

class Travel(R.Scene):
    def __init__(s, tl, bgname, seed, dur=2.6, trees=(), houses=()):
        super().__init__(tl.t); s.pan = make_bg(bgname, seed, width=W * 2, trees=trees, houses=houses)
        tl.clip(sfx_whoosh(.6, seed), at=tl.t + .1, vol=.6, kind='sfx'); tl.wait(dur); s.t1 = tl.t; s.d = dur
    def draw(s, fr, t):
        u = min(1, t / s.d); e = u * u * (3 - 2 * u); x0 = int(e * W)
        fr[:] = s.pan[:, x0:x0 + W]
        spr = rot(sprite('L_excited', 440), -12, pivot_top=False)
        blend(fr, spr, 500 + 700 * math.sin(math.pi * u) * .6 + u * 300, 420 + 40 * math.sin(t * 6))
        draw_snow(fr, t)

class StoryWord(R.Scene):
    """guess by sound -> reveal -> word x4 -> animated sentence -> action + your turn -> hide-in-boxes game -> collect"""
    def __init__(s, tl, k, word, bgname, seed, idx, n, trees=()):
        super().__init__(tl.t); s.k, s.word, s.idx, s.n = k, word, idx, n
        s.bg = make_bg(bgname, seed, trees=trees)
        tl.wait(.3)
        s.tl_ = tl.clip(V('listen'), .2)
        s.dings = []
        for j in range(2): s.dings.append(tl.t); tl.clip(sfx_bell(1046, 1.2, .45), at=tl.t, kind='sfx'); tl.wait(.7)
        tl.wait(1.6)                                   # thinking pause
        s.trev = tl.t; tl.clip(sfx_correct(), at=tl.t, vol=.5, kind='sfx'); tl.clip(sfx_snow(), at=tl.t, kind='sfx')
        tl.wait(.3); s.trv = tl.clip(V(f'{k}_reveal'), .35)
        s.tw = tl.clip(V(f'{k}_w'), .6); s.tsay = tl.clip(V(f'{k}_say'), 1.3)
        # sentence scene
        s.tscene = tl.t; tl.clip(sfx_ding_dong(), at=tl.t + .1, vol=.8, kind='sfx'); tl.wait(.3)
        s.ts = tl.clip(V(f'{k}_s'), .2); tl.wait(1.2)
        # action + your turn
        s.ta = tl.clip(V(f'{k}_a'), .3)
        for j in range(3): tl.clip(sfx_bell(1318, .6, .25), at=s.ta + .9 + j * .45, kind='sfx')
        s.tturn = tl.clip(V('turn'), 0)
        for j in range(2): tl.clip(sfx_tick(), at=tl.t + .8 + j * .8, vol=.45, kind='sfx')
        tl.wait(2.3); s.tgood = tl.clip(V(f'good{idx % 4}'), .6); tl.clip(sfx_correct(), at=s.tgood, vol=.4, kind='sfx')
        # mini game: which box?
        s.tg = tl.t; s.tgq = tl.clip(V(f'game_{k}'), .2)
        for j in range(3): tl.clip(sfx_tick(), at=tl.t + .1 + j * .8, vol=.45, kind='sfx')
        tl.wait(2.5); s.topen = tl.t; tl.clip(sfx_pop(), at=tl.t, kind='sfx'); tl.clip(sfx_correct(), at=tl.t + .2, vol=.5, kind='sfx')
        tl.wait(.3); s.there = tl.clip(V('here'), .2); s.tw3 = tl.clip(V(f'{k}_w'), .5)
        # collect
        s.tcol = tl.t; tl.clip(sfx_whoosh(.4, 3), at=tl.t, vol=.5, kind='sfx'); tl.clip(sfx_ding(), at=tl.t + .8, vol=.6, kind='sfx')
        s.tfound = tl.clip(V('found1'), .6); s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.bg; T = t + s.t0; k = 'I_' + s.k
        rel = lambda x: x - s.t0
        mx, my = 1120, 560   # stage spot
        found = s.idx + (1 if T >= s.tcol + .8 else 0)
        if T < s.trev:      # snow mound with peeking top + sound waves
            wig0 = 12 * math.sin(T * 20) if any(0 <= T - d < .7 for d in s.dings) else 0
            blend(fr, rot(sprite(k, 440), wig0), mx, my + 130)
            cv2.ellipse(fr, (mx, my + 340), (560, 230), 0, 180, 360, (252, 248, 244), -1, cv2.LINE_AA)
            cv2.rectangle(fr, (mx - 560, my + 340), (mx + 560, H), (252, 248, 244), -1)
            cv2.ellipse(fr, (mx, my + 340), (560, 230), 0, 200, 340, (228, 218, 208), 4, cv2.LINE_AA)
            for d0 in s.dings:
                e = T - d0
                if 0 <= e < 1.2:
                    for r in range(3):
                        rr = int(120 + 160 * e + r * 50); a = max(0, 1 - e / 1.2)
                        cv2.ellipse(fr, (mx, my + 60), (rr, rr), 0, 210, 330, (255, 200, 80), 6, cv2.LINE_AA)
            wig = 8 * math.sin(T * 18) if any(0 <= T - d < .6 for d in s.dings) else 0
            blend(fr, text_spr('?', 220, color=(255, 152, 0), sw=14), mx + 380 + wig, my - 150 + 10 * math.sin(T * 3))
            blend(fr, pill_spr('What is that sound?', 70, bg=(255, 255, 255, 240), fg=(230, 81, 0), pad=(40, 18)), 960, 120)
            lulo_draw(fr, t, 'peek' if T < s.dings[0] else 'think2', 300, 690, 520)
        elif T < s.tscene:  # reveal & name
            sc = pop(t, rel(s.trev), .45); sw = 10 * math.sin((T - s.trev) * 6) * math.exp(-(T - s.trev) * .8)
            blend(fr, rot(sprite(k, 640 * max(sc, .01)), sw), mx, my + 20 - 30 * sc)
            if T >= s.tw - .1:
                ts = pop(t, rel(s.tw) - .1); blend(fr, cv2.resize(word_spr(s.word, 200, s.idx), None, fx=max(ts, .01), fy=max(ts, .01)), mx, 150)
            if T >= s.tsay:
                blend(fr, pill_spr('Say it with me!', 52, bg=(102, 187, 106, 245), fg=(255, 255, 255), pad=(30, 14)), 300, 380)
            lulo_draw(fr, t, 'wow' if T < s.tw else ('excited' if T < s.tsay else 'cheer'), 300, 690, 520)
        elif T < s.tg:      # animated sentence + action
            e = T - s.tscene; sw = 22 * math.sin(e * 5.5)
            blend(fr, rot(sprite(k, 620), sw), mx, my - 10)
            for r in range(3):
                ph = (e * 1.3 + r / 3) % 1; rr = int(330 + 220 * ph)
                col = (80, 200, 255)
                cv2.ellipse(fr, (mx, my - 10), (rr, rr), 0, -40, 40, col, max(1, int(8 * (1 - ph))), cv2.LINE_AA)
                cv2.ellipse(fr, (mx, my - 10), (rr, rr), 0, 140, 220, col, max(1, int(8 * (1 - ph))), cv2.LINE_AA)
            if T < s.ta: cap = 'The bell goes ding dong!'
            elif T < s.tturn: cap = 'Ring, ring, ring!'
            else: cap = 'Your turn!' if T < s.tgood else 'Great job!'
            blend(fr, pill_spr(cap, 66, bg=(255, 255, 255, 240), fg=(70, 45, 25), pad=(40, 18)), 960, 120)
            if T < s.ta: lk = 'happy_flowers'
            elif T < s.tturn: lk = 'cheer'
            elif T < s.tgood: lk = 'hi'
            else: lk = 'thumbs_up'
            bx = 330 + (25 * math.sin(T * 9) if s.ta <= T < s.tturn else 0)
            lulo_draw(fr, t, lk, bx - 30, 690, 540)
        elif T < s.tcol:    # boxes game
            e = T - s.tg; opened = T >= s.topen
            blend(fr, pill_spr('Which box has the bell?', 66, bg=(255, 255, 255, 240), fg=(230, 81, 0), pad=(40, 18)), 960, 120)
            for j, bxx in enumerate([600, 1080, 1560]):
                sc = pop(e, .05 + j * .1); jig = 6 * math.sin(T * 10 + j) if not opened else 0
                if j == 1 and opened:
                    o = T - s.topen; blend(fr, sprite('I_gift', 380), bxx, 620 - 500 * min(1, o / .5), max(0, 1 - o / .6))
                    blend(fr, sprite(k, 460 * pop(o, 0)), bxx, 610)
                else:
                    blend(fr, sprite('I_gift', 380 * max(sc, .01)), bxx + jig, 620, .45 if opened else 1)
                blend(fr, R.circle_spr(48, (66, 165, 245), 'ABC'[j]), bxx, 360)
            if not opened:
                for j in range(3):
                    on = e >= .1 + j * .8
                    cv2.circle(fr, (1060 + j * 60, 930), 18, (255, 167, 38) if on else (220, 220, 220), -1, cv2.LINE_AA)
            lulo_draw(fr, t, 'think' if not opened else 'excited', 200, 800, 380)
        else:               # collect into sack
            e = T - s.tcol; u = min(1, e / .8)
            x = 1120 + (1720 - 1120) * u; y = 610 + (62 - 610) * u - 200 * math.sin(math.pi * u)
            if u < 1: blend(fr, sprite(k, 460 * (1 - .8 * u)), x, y)
            blend(fr, word_spr(s.word, 220, s.idx), 1120, 420)
            lulo_draw(fr, t, 'party', 330, 690, 560)
        gs = gift_counter(found, s.n)
        if T >= s.tcol + .8 and T < s.tcol + 1.3: gs = cv2.resize(gs, None, fx=1.15, fy=1.15)
        blend(fr, gs, 1720, 62)
        blend(fr, pill_spr("Lulo's Christmas Adventure", 34, bg=(255, 255, 255, 220), fg=(170, 30, 30), pad=(22, 10)), 230, 40)
        draw_snow(fr, t)

def build_sample():
    for f in os.listdir('voice_story'): R.VOICE[f[:-4]] = sf.read(f'voice_story/{f}')[0].astype(np.float32)
    for k in ('bell', 'gift', 'sleigh', 'tree', 'star', 'candy_cane', 'gingerbread_house'): SPR['I_' + k] = load_rgba(f'{ROOT}/assets/christmas/{k}.png')
    for d_ in ('lulo', 'lulo2'):
        for f in os.listdir(f'{ROOT}/assets/{d_}'): SPR['L_' + f[:-4]] = load_rgba(f'{ROOT}/assets/{d_}/{f}')
    tl = TL(); n = 15
    tl.scenes.append(StoryHook(tl, n))
    tl.scenes.append(Travel(tl, 'night', 2, trees=[('I_tree', x, 200) for x in (400, 1300, 2300, 3300)]))
    tl.scenes.append(StoryWord(tl, 'bell', 'Bell', 'night', 3, 0, n, trees=[("I_tree", 1840, 260), ("I_gingerbread_house", 110, 210)]))
    return tl

class _T: DAY = 25; MUSIC = 'jingle'; MUSIC_VOL = 0.13
if __name__ == '__main__':
    out = sys.argv[1]; tl = build_sample(); R.CUR_T = _T
    print('duration', round(tl.t, 1), [(type(s).__name__, round(s.t0, 1)) for s in tl.scenes], flush=True)
    if len(sys.argv) > 2 and sys.argv[2] == '--preview':
        R.render(tl, out, [float(x) for x in sys.argv[3].split(',')])
    else:
        R.mix(tl, out + '.wav', 25); R.render(tl, out)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.video.mp4', '-i', out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + '_1080p.mp4'], check=True)
        print('done')
