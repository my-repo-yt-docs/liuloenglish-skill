"""Lulo's Adventure engine v2: python3 story2.py topics.xmas_story out/name [--preview t,t]"""
import sys, os, math, random, subprocess, importlib
import numpy as np, cv2, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import sprite, blend, pop, word_spr, pill_spr, text_spr, lulo_draw, TL, V, SPR, load_rgba, W, H, ROOT
from lib_audio import *
from story import rot, make_bg, draw_snow, sfx_bell, sfx_ding_dong, sfx_snow

def sfx_fall():
    n = int(.8 * SR); t = np.arange(n) / SR; f = 1400 - 1000 * t / .8
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .25 * (1 - t / .8)).astype(np.float32)


_REAL = {}
def real(name, vol=1.0, dur=None, fade=.15):
    if name not in _REAL:
        import soundfile as sf_
        a, sr = sf_.read(f'{ROOT}/assets/sfx_real/{name}.wav', dtype='float32')
        if a.ndim > 1: a = a.mean(1)
        if sr != SR:
            x = np.arange(0, len(a), sr / SR); a = np.interp(x, np.arange(len(a)), a).astype(np.float32)
        a = a / (np.max(np.abs(a)) + 1e-9) * .6; _REAL[name] = a
    a = _REAL[name].copy()
    if dur: a = a[:int(dur * SR)]
    f = min(len(a), int(fade * SR)); a[-f:] *= np.linspace(1, 0, f)
    return a * vol
def sfx_sleighbells(d=1.6):
    out = np.zeros(int(d * SR), np.float32); j = real('keys_jingle')
    t = 0.0
    while t < d - .3:
        i = int(t * SR); seg = j[:len(out) - i]; out[i:i + len(seg)] += seg * .8; t += .35
    return out
def sfx_tap(): return real('hammer', .9)


def alive(spr, t, amp=0.025, speed=2.2, phase=0.0):
    """gentle squash & stretch so items never look frozen; caller keeps the bottom anchored"""
    h, w = spr.shape[:2]; k = math.sin(2 * math.pi * speed * t / 2 + phase)
    nh, nw = max(2, int(h * (1 + amp * k))), max(2, int(w * (1 - amp * .6 * k)))
    return cv2.resize(spr, (nw, nh), interpolation=cv2.INTER_LINEAR), (h - nh) / 2

def silhouette(spr, col=(60, 40, 90)):
    s = spr.copy(); s[..., 0], s[..., 1], s[..., 2] = col[2], col[1], col[0]; return s


_HEART = {}
def heart_spr(size, col=(255, 90, 120)):
    size = max(8, int(size)); key = (size, col)
    if key not in _HEART:
        from PIL import Image, ImageDraw
        import frames
        S = size * 4; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        frames.heart(d, S / 2, S / 2 - S * .05, S * .48, (255, 255, 255, 255)); frames.heart(d, S / 2, S / 2 - S * .05, S * .40, col + (255,))
        a = np.array(im.resize((size, size), Image.LANCZOS)); a[..., :3] = a[..., 2::-1][..., :3] if False else a[..., [2, 1, 0]]
        _HEART[key] = a
    return _HEART[key]
def check_spr(size):
    a = np.zeros((size, size, 4), np.uint8)
    cv2.circle(a, (size // 2, size // 2), size // 2 - 2, (71, 160, 67, 255), -1, cv2.LINE_AA)
    pts = np.array([[size * .27, size * .52], [size * .44, size * .68], [size * .74, size * .34]], np.int32)
    cv2.polylines(a, [pts], False, (255, 255, 255, 255), max(3, size // 9), cv2.LINE_AA); return a

def winterize(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); hsv[..., 1] = (hsv[..., 1] * .35).astype(np.uint8)
    out = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    tint = np.full_like(out, (250, 228, 214)); out = cv2.addWeighted(out, .68, tint, .32, 0)
    return out

GOOD_KEYS = ['thumbs_up', 'cheer', 'laugh', 'excited']
STAGE = (1120, 560)

class Story:
    def __init__(s, T):
        s.T = T; s.bgs = {}
        for i, (lk, bg, snow, line, lab) in enumerate(T.LOCS):
            props = []
            if lk == 'forest': props = [('I_tree', 1840, 300)]
            if lk == 'village': props = [('I_gingerbread_house', 1830, 280)]
            if lk == 'pole': props = [('I_snowman', 1830, 260)]
            if snow: s.bgs[i] = winterize(make_bg(bg, 10 + i, trees=props)) if bg != 'night' else make_bg(bg, 10 + i, trees=props)
            else:
                b = cv2.resize(cv2.imread(f'{ROOT}/assets/bgs/{bg}.jpg'), (W, H))
                blend(b, sprite('I_tree', 330), 1830, 900); blend(b, sprite('I_wreath', 190), 1640, 250); blend(b, sprite('I_stocking', 170), 1830, 520)
                s.bgs[i] = b
            s.bgs[(i, 'pan')] = (winterize if bg != 'night' else (lambda x: x))(make_bg(bg, 20 + i, width=W * 2, trees=[('I_tree', x, 220) for x in (500, 1500, 2600, 3500)])) if snow else cv2.resize(cv2.imread(f'{ROOT}/assets/bgs/{bg}.jpg'), (W * 2, H))

def item_h(k, base): return base if k in HDSET else base * .92

class Hook(R.Scene):
    def __init__(s, tl, st, n):
        super().__init__(tl.t); s.bg = make_bg('night', 1, trees=[('I_tree', 260, 280), ('I_gingerbread_house', 1700, 300)]); s.n = n
        tl.clip(sfx_sleighbells(3.0), at=tl.t, vol=.7, kind='sfx')
        s.l0 = tl.clip(V('hook0'), .2); s.l1 = tl.clip(V('hook1'), .25); s.l2 = tl.clip(V('hook2'), .25); s.l3 = tl.clip(V('hook3'), .2)
        s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.bg; T = t + s.t0
        u = t / 6.0
        if u < 1.3:
            x = -400 + u * 2700; y = 300 - 120 * math.sin(u * 3.2)
            spr = sprite('I_sleigh', 360)
            for j in range(8):   # sparkle trail
                tx = x - 180 - j * 55; ty = y + 40 + 6 * math.sin(t * 9 + j)
                cv2.circle(fr, (int(tx), int(ty)), max(2, 9 - j), (120, 230, 255), -1, cv2.LINE_AA)
            blend(fr, sprite('I_reindeer', 200), x + 260, y - 10)
            blend(fr, spr, x, y)
        key = 'wow' if T < s.l1 else ('excited' if T < s.l2 else ('determined' if T < s.l3 else 'hi_gift'))
        lulo_draw(fr, t, key, 960, 650, 560)
        txt = 'Ho, ho, ho!' if T < s.l1 else ("To the North Pole!" if T < s.l3 else 'Surprise gift at the end!')
        blend(fr, pill_spr(txt, 70, bg=(255, 255, 255, 240), fg=(200, 40, 40), pad=(44, 18)), 960, 110)
        draw_snow(fr, t)

class Travel(R.Scene):
    def __init__(s, tl, st, li):
        super().__init__(tl.t); s.pan = st.bgs[(li, 'pan')]; s.snow = st.T.LOCS[li][2]; s.lab = st.T.LOCS[li][4]
        tl.clip(sfx_whoosh(.7, li), at=tl.t + .1, vol=.6, kind='sfx'); s.tl_ = tl.clip(V(f'loc{li}'), .3); s.t1 = tl.t; s.d = s.t1 - s.t0
    def draw(s, fr, t):
        u = min(1, t / s.d); e = u * u * (3 - 2 * u); x0 = int(e * W); fr[:] = s.pan[:, x0:x0 + W]
        spr = rot(sprite('L_excited', 440), -12, pivot_top=False)
        blend(fr, spr, 450 + u * 900, 430 + 40 * math.sin(t * 6))
        sc = pop(t, .2); blend(fr, cv2.resize(pill_spr(s.lab, 84, bg=(255, 255, 255, 240), fg=(25, 118, 210), pad=(50, 22)), None, fx=max(sc, .01), fy=max(sc, .01)), 960, 140)
        if s.snow: draw_snow(fr, t)

class Word(R.Scene):
    def __init__(s, tl, st, wi, n):
        T = st.T; k, w, rev, sent, act, guess, anim, game, li = T.WORDS[wi]
        super().__init__(tl.t); s.k, s.w, s.wi, s.n, s.guess, s.anim, s.game = k, w, wi, n, guess, anim, game
        s.bg = st.bgs[li]; s.snow = T.LOCS[li][2]
        others = [x[0] for x in T.WORDS if x[0] != k]; rng = random.Random(wi * 7 + 3)
        prev = [x[0] for x in T.WORDS[:wi]]; pool = prev if len(prev) >= 2 else others
        s.d1, s.d2 = rng.sample(pool, 2)
        tl.wait(.3)
        # ---- guess
        if guess == 'sound':
            s.tq = tl.clip(V('listen'), .2); s.dings = []
            snd = T.SOUNDS.get(k, 'bell')
            for j in range(2 if snd != 'hohoho' else 1):
                s.dings.append(tl.t)
                if snd == 'bell': tl.clip(sfx_bell(1046, 1.2, .45), at=tl.t, kind='sfx'); tl.wait(.75)
                elif snd == 'tap': tl.clip(sfx_tap(), at=tl.t, kind='sfx'); tl.wait(1.3)
                elif snd == 'sleighbells': tl.clip(sfx_sleighbells(1.4), at=tl.t, vol=.8, kind='sfx'); tl.wait(1.5)
                else: tl.clip(V('hohoho'), .2)
        else:
            s.tq = tl.clip(V({'peek': 'peekq', 'shadow': 'shadowq', 'zoom': 'zoomq', 'fall': 'fallq'}[guess]), .2); s.dings = []
            if guess == 'fall': tl.clip(sfx_fall(), at=s.tq, vol=.6, kind='sfx')
        for j in range(2): tl.clip(sfx_tick(), at=tl.t + .3 + j * .7, vol=.4, kind='sfx')
        tl.wait(1.7)
        s.trev = tl.t; tl.clip(real('magic_dust', .8), at=tl.t, kind='sfx'); tl.clip(real('kids_woah', .55, 1.6, .4), at=tl.t + .15, kind='sfx')
        tl.wait(.3); s.trv = tl.clip(V(f'{k}_reveal'), .35)
        s.tw = tl.clip(V(f'{k}_w'), .6); s.tsay = tl.clip(V(f'{k}_say'), 1.3)
        # ---- animated sentence
        s.tscene = tl.t
        if anim == 'swing': tl.clip(sfx_ding_dong(), at=tl.t + .1, vol=.8, kind='sfx')
        elif anim == 'hop':
            for j in range(4): tl.clip(real('boing', .5), at=tl.t + .3 + j * .98, kind='sfx')
        elif anim in ('run', 'waddle'):
            tl.clip(real('snow_steps', .6), at=tl.t + .2, kind='sfx')
        elif anim == 'slide': tl.clip(sfx_sleighbells(2.0), at=tl.t, vol=.6, kind='sfx')
        elif anim in ('twinkle', 'fill', 'build'):
            for j in range(3): tl.clip(real(['twinkle', 'sparkle', 'twinkle'][j], .55), at=tl.t + .3 + j * .7, kind='sfx')
        elif anim in ('wave', 'bounce', 'shake'):
            tl.clip(real('giggle_duo', .5), at=tl.t + .4, kind='sfx')
        tl.wait(.4); s.ts = tl.clip(V(f'{k}_s'), .3)
        s.tw2 = tl.clip(V(f'{k}_w'), .6)
        # ---- action + your turn
        s.ta = tl.clip(V(f'{k}_a'), .3) if act else None
        s.tturn = tl.clip(V('turn'), 0)
        for j in range(2): tl.clip(sfx_tick(), at=tl.t + .8 + j * .8, vol=.45, kind='sfx')
        tl.wait(2.3); s.tgood = tl.clip(V(f'good{wi % 4}'), .6); tl.clip(real(['cheer_applause', 'applause_small', 'high_cheer', 'clap_rhythm'][wi % 4], .45, 2.0, .5), at=s.tgood, kind='sfx')
        # ---- mini game
        s.tg = tl.t
        if game == 'missing':   # show 3, cover, k vanishes
            s.tcover = tl.t + .9; tl.clip(sfx_snow(), at=s.tcover, kind='sfx'); tl.clip(sfx_whoosh(.4, 5), at=s.tcover, vol=.5, kind='sfx')
            tl.wait(1.9); s.tgq = tl.clip(V(f'{k}_q'), .2)
        else:
            s.tgq = tl.clip(V(f'{k}_q'), .2)
        if game == 'count':
            s.tcount = tl.clip(V('count'), .3)
            for j in range(4): tl.clip(real('desk_bell', .45, .6), at=s.tcount + .1 + j * .62, kind='sfx')
            s.topen = tl.t - .3
        else:
            for j in range(3): tl.clip(sfx_tick(), at=tl.t + .1 + j * .8, vol=.45, kind='sfx')
            tl.wait(2.5); s.topen = tl.t
            tl.clip(real('gift_alert', .7), at=tl.t, kind='sfx'); tl.clip(real('correct_flourish', .6), at=tl.t + .2, kind='sfx')
            tl.wait(.3); tl.clip(V('here'), .2)
        s.tw3 = tl.clip(V(f'{k}_w'), .5)
        # ---- collect
        s.tcol = tl.t; tl.clip(sfx_whoosh(.4, 3), at=tl.t, vol=.5, kind='sfx'); tl.clip(real('sparkle', .7), at=tl.t + .7, kind='sfx')
        s.tfound = tl.clip(V('found'), .5); s.t1 = tl.t

    # ---------- drawing helpers
    def item(s, h): return sprite('I_' + s.k, item_h(s.k, h))
    def caption(s, fr, txt, col=(70, 45, 25)):
        blend(fr, pill_spr(txt, 64, bg=(255, 255, 255, 240), fg=col, pad=(40, 18)), 1060, 110)

    def draw_guess(s, fr, t, T):
        mx, my = STAGE; e = T - s.tq
        if s.guess == 'sound':
            for d0 in s.dings:
                q = T - d0
                if 0 <= q < 1.3:
                    for r in range(3):
                        rr = int(120 + 170 * q + r * 55)
                        cv2.ellipse(fr, (mx, my), (rr, rr), 0, 205, 335, (255, 200, 80), 7, cv2.LINE_AA)
            g = sprite('I_gift', 420); jig = 10 * math.sin(T * 22) if any(0 <= T - d < .8 for d in s.dings) else 0
            blend(fr, rot(g, jig), mx, my + 80)
            self_q = text_spr('?', 220, color=(255, 152, 0), sw=14); blend(fr, self_q, mx + 380, my - 170 + 10 * math.sin(T * 3))
            s.caption(fr, 'What is that sound?', (230, 81, 0))
        elif s.guess == 'peek':
            peek = min(1, max(0, e / 1.2)); bob = 18 * math.sin(T * 4)
            blend(fr, s.item(560), mx, my + 300 - 170 * peek + bob)
            cv2.ellipse(fr, (mx, my + 360), (600, 250), 0, 180, 360, (252, 248, 244), -1, cv2.LINE_AA)
            cv2.rectangle(fr, (mx - 600, my + 360), (mx + 600, H), (252, 248, 244), -1)
            cv2.ellipse(fr, (mx, my + 360), (600, 250), 0, 200, 340, (228, 218, 208), 4, cv2.LINE_AA)
            blend(fr, text_spr('?', 220, color=(255, 152, 0), sw=14), mx + 430, my - 170 + 10 * math.sin(T * 3))
            s.caption(fr, 'Something is hiding!', (230, 81, 0))
        elif s.guess == 'shadow':
            sc = pop(e, 0); blend(fr, silhouette(s.item(600 * max(sc, .01))), mx, my + 10 + 8 * math.sin(T * 2.5))
            blend(fr, text_spr('?', 220, color=(255, 152, 0), sw=14), mx + 400, my - 170)
            s.caption(fr, 'Whose shadow is it?', (230, 81, 0))
        elif s.guess == 'zoom':
            spr = s.item(1700); h, w = spr.shape[:2]; cx, cy = w // 2 + int(80 * math.sin(T * .7)), int(h * .4)
            crop = spr[max(0, cy - 230):cy + 230, max(0, cx - 230):cx + 230]
            cv2.circle(fr, (mx, my), 262, (255, 255, 255), -1, cv2.LINE_AA)
            m = np.zeros((520, 520), np.uint8); cv2.circle(m, (260, 260), 250, 255, -1, cv2.LINE_AA)
            c = np.zeros((520, 520, 4), np.uint8); c[:crop.shape[0], :crop.shape[1]] = crop[:520, :520]
            c[..., 3] = np.minimum(c[..., 3], m); blend(fr, c, mx, my)
            cv2.circle(fr, (mx, my), 262, (60, 120, 220), 14, cv2.LINE_AA)
            cv2.line(fr, (mx + 185, my + 185), (mx + 330, my + 330), (90, 70, 50), 34, cv2.LINE_AA)
            s.caption(fr, 'Look closely... what is it?', (230, 81, 0))
        elif s.guess == 'fall':
            u = min(1, max(0, e / 1.0)); y = -200 + (my + 80 + 200) * (1 - (1 - u) ** 2)
            wob = 8 * math.sin(T * 14) if u >= 1 else 0
            blend(fr, rot(sprite('I_gift', 440), wob), mx, y)
            s.caption(fr, "What's inside the present?", (230, 81, 0))

    def draw_anim(s, fr, t, T):
        mx, my = STAGE; e = T - s.tscene; a = s.anim; base = 620
        if a == 'swing':
            blend(fr, rot(s.item(base), 22 * math.sin(e * 5.5)), mx, my - 10)
            for r in range(3):
                ph = (e * 1.3 + r / 3) % 1; rr = int(330 + 220 * ph); th = max(1, int(8 * (1 - ph)))
                for a0, a1 in ((-40, 40), (140, 220)): cv2.ellipse(fr, (mx, my - 10), (rr, rr), 0, a0, a1, (80, 200, 255), th, cv2.LINE_AA)
        elif a == 'hop':
            x = 650 + (e * 260) % 1100; y = my + 40 - abs(math.sin(e * 3.2)) * 260
            blend(fr, s.item(560), x, y)
        elif a == 'build':
            spr = s.item(base); h = spr.shape[0]; u = min(1, e / 2.2); cut = int(h * (1 - u))
            part = spr.copy(); part[:cut, :, 3] = 0; blend(fr, part, mx, my)
            for j in range(6):
                ang = j * 1.05 + e * 2; r_ = 120 + 30 * math.sin(e * 3 + j)
                cv2.circle(fr, (int(mx + math.cos(ang) * 300), int(my + h / 2 - u * h + math.sin(ang) * 40)), int(r_ / 6), (255, 255, 255), -1, cv2.LINE_AA)
        elif a == 'twinkle':
            sp_, off_ = alive(s.item(base), T); blend(fr, sp_, mx, my + off_)
            rng = np.random.default_rng(4)
            for j in range(26):
                px, py, ph = rng.uniform(-330, 330), rng.uniform(-330, 330), rng.uniform(0, 6)
                b = (math.sin(e * 5 + ph) + 1) / 2
                if b > .45:
                    r_ = int(6 + 14 * b); x_, y_ = int(mx + px), int(my + py)
                    cv2.line(fr, (x_ - r_, y_), (x_ + r_, y_), (180, 250, 255), 3, cv2.LINE_AA); cv2.line(fr, (x_, y_ - r_), (x_, y_ + r_), (180, 250, 255), 3, cv2.LINE_AA)
                    cv2.circle(fr, (x_, y_), 4, (255, 255, 255), -1, cv2.LINE_AA)
        elif a == 'run':
            x = 560 + (e * 330) % 1200; y = my + 20 - abs(math.sin(e * 7)) * 50
            blend(fr, rot(s.item(560), 8 * math.sin(e * 14), pivot_top=False), x, y)
            for j in range(3): cv2.line(fr, (int(x - 330 - j * 30), int(y - 60 + j * 60)), (int(x - 230 - j * 30), int(y - 60 + j * 60)), (255, 255, 255), 8, cv2.LINE_AA)
        elif a == 'smoke':
            sp_, off_ = alive(s.item(base), T); blend(fr, sp_, mx, my + off_)
            for j in range(5):
                ph = (e * .5 + j / 5) % 1; x_ = int(mx + 210 + 40 * math.sin(ph * 6 + j)); y_ = int(my - 290 - ph * 260)
                cv2.circle(fr, (x_, y_), int(30 + 40 * ph), (255, 255, 255), -1, cv2.LINE_AA)
        elif a == 'bounce':
            sq = 1 + .08 * math.sin(e * 8); spr = s.item(base)
            spr = cv2.resize(spr, None, fx=1 / sq, fy=sq); blend(fr, spr, mx, my - abs(math.sin(e * 4)) * 60)
            for j in range(4):
                ph = (e * .7 + j / 4) % 1; blend(fr, heart_spr(70 * (1 - ph) + 30), mx + 300 * math.cos(j * 1.6), my - 200 - ph * 200)
        elif a == 'fill':
            sp_, off_ = alive(s.item(base), T); blend(fr, sp_, mx, my + 20 + off_)
            for j, kk in enumerate(['I_candy_cane', 'I_gift', 'I_star', 'I_bell']):
                ph = (e * .6 - j * .3) % 1.6
                if ph < 1: blend(fr, sprite(kk, 150), mx - 60 + j * 40, -100 + ph * 420, 1 - max(0, ph - .8) * 5)
        elif a == 'wave':
            blend(fr, rot(s.item(base), 6 * math.sin(e * 4), pivot_top=False), mx, my + 10 * math.sin(e * 3))
            for j in range(3):
                ph = (e * .6 + j / 3) % 1; blend(fr, heart_spr(60 + 30 * ph), mx + 330, my - 240 - ph * 180, 1 - ph)
        elif a == 'shake':
            blend(fr, rot(s.item(560), 14 * math.sin(e * 16) * (1 if (e % 1.6) < .9 else .1)), mx, my + 20)
            for j in range(6):
                ang = j * 1.05 + e; cv2.circle(fr, (int(mx + math.cos(ang) * 360), int(my + math.sin(ang) * 300)), 10, (120, 230, 255), -1, cv2.LINE_AA)
        elif a == 'slide':
            x = 300 + (e * 420) % 1500; y = my + 30 + 20 * math.sin(e * 3)
            for j in range(4): cv2.line(fr, (int(x - 420 - j * 40), int(y - 80 + j * 50)), (int(x - 280 - j * 40), int(y - 80 + j * 50)), (255, 255, 255), 9, cv2.LINE_AA)
            blend(fr, s.item(440), x, y)
        elif a == 'waddle':
            x = 600 + (e * 180) % 1000; blend(fr, rot(s.item(560), 12 * math.sin(e * 7), pivot_top=False), x, my + 20)
        else: blend(fr, s.item(base), mx, my)

    def draw_game(s, fr, t, T):
        e = T - s.tg; opened = T >= s.topen; g = s.game; k = 'I_' + s.k
        xs = [560, 1010, 1460]; ans = 1 if s.wi % 2 else (2 if s.wi % 3 == 0 else 0)
        keys = [s.d1, s.d2]; keys.insert(ans, s.k)
        if g == 'boxes':
            s.caption(fr, 'Which box?', (230, 81, 0))
            for j, bx in enumerate(xs):
                sc = pop(e, .05 + j * .1); jig = 6 * math.sin(T * 10 + j) if not opened else 0
                if j == ans and opened:
                    o = T - s.topen; blend(fr, sprite('I_gift', 380), bx, 620 - 520 * min(1, o / .5), max(0, 1 - o / .6))
                    blend(fr, sprite(k, item_h(s.k, 470) * pop(o, 0)), bx, 600)
                else: blend(fr, sprite('I_gift', 380 * max(sc, .01)), bx + jig, 620, .45 if opened else 1)
                blend(fr, R.circle_spr(48, (66, 165, 245), 'ABC'[j]), bx, 360)
        elif g in ('where', 'shadowgame'):
            s.caption(fr, 'Where is it?' if g == 'where' else 'Which shadow?', (230, 81, 0))
            if g == 'shadowgame': blend(fr, sprite(k, item_h(s.k, 230)), 200, 420)
            for j, bx in enumerate(xs):
                sc = pop(e, .05 + j * .1); kk = 'I_' + keys[j]
                ok = opened and j == ans
                card = R.card_spr(400, 480, outline=(102, 187, 106) if ok else (255, 255, 255))
                blend(fr, cv2.resize(card, None, fx=max(sc, .01), fy=max(sc, .01)), bx, 610, 1 if (not opened or ok) else .5)
                spr = sprite(kk, item_h(keys[j], 380) * max(sc, .01) * (1 + .08 * math.sin(T * 8) if ok else 1))
                if g == 'shadowgame' and not ok: spr = silhouette(spr)
                blend(fr, spr, bx, 610, 1 if (not opened or ok) else .4)
                if ok: blend(fr, check_spr(110), bx + 160, 400)
        elif g == 'missing':
            s.caption(fr, "What's missing?", (230, 81, 0))
            items = keys; cover = s.tcover
            for j, bx in enumerate(xs):
                gone = (j == ans) and (T >= cover + .45) and not opened
                if gone:
                    blend(fr, text_spr('?', 260, color=(255, 152, 0), sw=14), bx, 600 + 12 * math.sin(T * 4))
                else:
                    sc = pop(T - (s.topen if (opened and j == ans) else s.tg), .05 + (0 if opened else j * .1))
                    blend(fr, sprite('I_' + items[j], item_h(items[j], 400) * max(sc, .01)), bx, 600)
            if cover <= T < cover + .9:
                q = (T - cover) / .9; a = math.sin(q * math.pi)
                for j in range(14):
                    cv2.circle(fr, (int(400 + j * 95), int(600 + 90 * math.sin(j * 1.7))), int(150 * a), (255, 255, 255), -1, cv2.LINE_AA)
        elif g == 'count':
            s.caption(fr, 'How many stars?', (230, 81, 0))
            for j in range(4):
                x = 520 + j * 330; sc = pop(e, .1 + j * .1)
                hit = T >= s.tcount + .1 + j * .62
                blend(fr, sprite(k, 300 * max(sc, .01) * (1.15 if hit else 1)), x, 600 + 15 * math.sin(T * 3 + j))
                if hit: blend(fr, R.circle_spr(52, (255, 112, 67), str(j + 1)), x, 360)
        luk = 'think' if not opened else 'excited'
        lulo_draw(fr, t, luk, 200 if g != 'shadowgame' else 170, 820, 360)

    def draw(s, fr, t):
        fr[:] = s.bg; T = t + s.t0; mx, my = STAGE
        found = s.wi + (1 if T >= s.tcol + .8 else 0)
        if T < s.trev:
            s.draw_guess(fr, t, T)
            lulo_draw(fr, t, 'think2' if s.guess != 'sound' else ('peek' if T < (s.dings[0] if s.dings else 1e9) else 'think2'), 300, 690, 520)
        elif T < s.tscene:
            sc = pop(t, s.trev - s.t0, .45); sw = 10 * math.sin((T - s.trev) * 6) * math.exp(-(T - s.trev) * .8)
            if s.guess == 'fall' and T < s.trev + .5:
                o = T - s.trev; blend(fr, sprite('I_gift', 440), mx, my + 80 - 600 * o / .5, max(0, 1 - o / .5))
            if s.guess == 'peek': pass
            sp_, off_ = alive(rot(s.item(640 * max(sc, .01)), sw), T); blend(fr, sp_, mx, my + 20 - 30 * sc + off_)
            for j in range(10):
                ang = j * .63; d = 200 + (T - s.trev) * 500
                if T - s.trev < .8: cv2.circle(fr, (int(mx + math.cos(ang) * d), int(my + math.sin(ang) * d)), 9, (80, 220, 255), -1, cv2.LINE_AA)
            if T >= s.tw - .1:
                ts = pop(t, s.tw - s.t0 - .1); blend(fr, cv2.resize(word_spr(s.w, 180 if len(s.w) < 12 else 140, s.wi), None, fx=max(ts, .01), fy=max(ts, .01)), mx, 150)
            if T >= s.tsay: blend(fr, pill_spr('Say it with me!', 52, bg=(102, 187, 106, 245), fg=(255, 255, 255), pad=(30, 14)), 300, 380)
            lulo_draw(fr, t, 'wow' if T < s.tw else ('excited' if T < s.tsay else 'cheer'), 300, 690, 520)
        elif T < s.tg:
            s.draw_anim(fr, t, T)
            if s.ta and s.ta <= T < s.tturn: cap = 'Do it with Lulo!'
            elif T >= s.tgood: cap = 'Great job!'
            elif T >= s.tturn: cap = 'Your turn!'
            else: cap = None
            if cap: s.caption(fr, cap)
            else: blend(fr, word_spr(s.w, 120 if len(s.w) < 12 else 96, s.wi), mx, 130)
            if T < (s.ta or s.tturn): lk = 'happy_flowers'
            elif T < s.tturn: lk = 'cheer'
            elif T < s.tgood: lk = 'hi'
            else: lk = GOOD_KEYS[s.wi % 4]
            bx = 300 + (25 * math.sin(T * 9) if s.ta and s.ta <= T < s.tturn else 0)
            lulo_draw(fr, t, lk, bx - 30, 690, 540)
        elif T < s.tcol:
            s.draw_game(fr, t, T)
        else:
            e = T - s.tcol; u = min(1, e / .8)
            x = mx + (1720 - mx) * u; y = 610 + (62 - 610) * u - 200 * math.sin(math.pi * u)
            if u < 1: blend(fr, sprite('I_' + s.k, item_h(s.k, 460) * (1 - .8 * u)), x, y)
            blend(fr, word_spr(s.w, 200 if len(s.w) < 12 else 150, s.wi), mx, 420)
            lulo_draw(fr, t, 'party', 330, 690, 560)
        gs = pill_spr(f'Found {found}/{s.n}', 44, bg=(255, 241, 118, 245), fg=(170, 30, 30))
        if s.tcol + .8 <= T < s.tcol + 1.3: gs = cv2.resize(gs, None, fx=1.15, fy=1.15)
        blend(fr, gs, 1720, 62)
        if s.snow: draw_snow(fr, t)

class Review(R.Scene):
    def __init__(s, tl, st):
        super().__init__(tl.t); s.bg = make_bg('night', 31); s.T = st.T
        s.tr = tl.clip(V('review'), .4); s.ts = []
        for k, w, *_ in st.T.WORDS:
            s.ts.append(tl.t); tl.clip(sfx_pop(), at=tl.t, vol=.4, kind='sfx'); tl.clip(V(f'{k}_w'), .9)
        s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.bg; T = t + s.t0
        cur = max([i for i, x in enumerate(s.ts) if T >= x], default=-1)
        for i, (k, w, *_) in enumerate(s.T.WORDS):
            if i >= cur and cur >= 0 and i != cur: continue
            if cur < 0: break
        if cur >= 0:
            k, w = s.T.WORDS[cur][0], s.T.WORDS[cur][1]; sc = pop(T - s.ts[cur], 0)
            blend(fr, sprite('I_' + k, item_h(k, 600) * max(sc, .01)), 1120, 600)
            blend(fr, word_spr(w, 150 if len(w) < 12 else 120, cur), 1120, 160)
            for j in range(cur):   # sticker strip
                kk = s.T.WORDS[j][0]; blend(fr, sprite('I_' + kk, 110), 90 + (j % 15) * 125, 1010)
        else:
            blend(fr, pill_spr("Let's say them all!", 80, bg=(255, 255, 255, 240), fg=(200, 40, 40), pad=(50, 22)), 960, 300)
        lulo_draw(fr, t, 'cheer' if cur >= 0 else 'excited', 330, 650, 520)
        draw_snow(fr, t)

class Outro(R.Scene):
    def __init__(s, tl, st):
        super().__init__(tl.t); s.bg = make_bg('night', 41, trees=[('I_tree', 240, 320), ('I_gingerbread_house', 1720, 320)])
        tl.clip(real('victory_whoop', .5), at=tl.t, kind='sfx'); s.e0 = tl.clip(V('end0'), .3); s.esanta = tl.clip(V('santa_mc'), .4); tl.clip(real('applause_small', .45), at=tl.t, kind='sfx'); s.e1 = tl.clip(V('end1'), .5)
        s.e2 = tl.clip(V('end2'), 1.5); s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.bg; T = t + s.t0
        blend(fr, sprite('I_santa', 620 * max(pop(t, .1), .01)), 1260, 560)
        lulo_draw(fr, t, 'gift' if T >= s.e1 else 'party', 620, 640, 560)
        txt = 'Thank you!' if T < s.e1 else ('Merry Christmas!' if T < s.e2 else 'Bye bye!')
        blend(fr, pill_spr(txt, 84, bg=(255, 255, 255, 240), fg=(200, 40, 40), pad=(50, 22)), 960, 120)
        if T >= s.e1:
            rng = np.random.default_rng(int(T * 10) % 7)
            for j in range(40):
                x = (j * 97 + T * 140) % W; y = (j * 53 + T * (200 + j * 7)) % H
                cv2.rectangle(fr, (int(x), int(y)), (int(x) + 14, int(y) + 22), [(66, 165, 245), (255, 202, 40), (239, 83, 80), (102, 187, 106)][j % 4], -1)
        draw_snow(fr, t)

def build(T):
    vd = 'voice_xs'
    for f in os.listdir(vd): R.VOICE[f[:-4]] = sf.read(f'{vd}/{f}')[0].astype(np.float32)
    global HDSET; HDSET = set(T.HD)
    names = set([w[0] for w in T.WORDS] + ['gift', 'wreath', 'tree', 'gingerbread_house', 'sleigh', 'reindeer', 'snowman', 'candy_cane', 'star', 'bell'])
    for k in names:
        p = f'{ROOT}/assets/christmas_hd/{k}.png'
        SPR['I_' + k] = load_rgba(p if os.path.exists(p) else f'{ROOT}/assets/christmas/{k}.png')
    for d_ in ('lulo', 'lulo2'):
        for f in os.listdir(f'{ROOT}/assets/{d_}'): SPR['L_' + f[:-4]] = load_rgba(f'{ROOT}/assets/{d_}/{f}')
    st = Story(T); tl = TL(); n = len(T.WORDS); tl.chapters = []
    tl.scenes.append(Hook(tl, st, n)); tl.chapters.append((0, 'Start'))
    last = -1
    for i, wd in enumerate(T.WORDS):
        if wd[8] != last:
            last = wd[8]; tl.chapters.append((tl.t, T.LOCS[last][4])); tl.scenes.append(Travel(tl, st, last))
        tl.chapters.append((tl.t, wd[1])); tl.scenes.append(Word(tl, st, i, n))
    tl.chapters.append((tl.t, 'Review')); tl.scenes.append(Review(tl, st))
    tl.chapters.append((tl.t, 'Merry Christmas!')); tl.scenes.append(Outro(tl, st))
    return tl

class _M: DAY = 25; MUSIC = 'jingle'; MUSIC_VOL = 0.12
HDSET = set()
if __name__ == '__main__':
    T = importlib.import_module(sys.argv[1]); out = sys.argv[2]; tl = build(T); R.CUR_T = _M
    print('duration', round(tl.t, 1)); [print(f'{int(c)//60}:{int(c)%60:02d} {n}') for c, n in tl.chapters]
    if len(sys.argv) > 3 and sys.argv[3] == '--preview':
        R.render(tl, out, [float(x) for x in sys.argv[4].split(',')])
    else:
        R.mix(tl, out + '.wav', 25); R.render(tl, out)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.video.mp4', '-i', out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + '_1080p.mp4'], check=True)
        print('done')
