"""Guess the Animal Sound – full video. LULO_FPS=60 python3 farm2.py topics.farm_story out/name [--preview t,t]"""
import sys, os, math, subprocess, importlib, random
import numpy as np, cv2, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import sprite, blend, pop, word_spr, pill_spr, text_spr, lulo_draw, TL, V, SPR, load_rgba, W, H, ROOT
from lib_audio import *
from story2 import rot, alive, real, silhouette, check_spr, heart_spr
from farm import animal, bubble, farm_bg, item, draw_animal
from story import sfx_snow


CONF_COLS = [(66, 165, 245), (255, 202, 40), (239, 83, 80), (102, 187, 106), (171, 71, 188), (255, 138, 101)]
_CONF = {}
def confetti(fr, e, seed=0, cx=W / 2, n=70, dur=2.2):
    """procedural confetti burst: pieces shoot up from cx then fall with spin"""
    if not (0 <= e < dur): return
    if seed not in _CONF:
        r = np.random.default_rng(seed); _CONF[seed] = r.uniform(0, 1, (n, 6))
    for (a, b, c, d, f_, g) in _CONF[seed]:
        vx = (a - .5) * 1400; vy = -500 - 450 * b; x = cx + vx * e; y = 540 + vy * e + 1300 * e * e
        if y > H + 40: continue
        ang = (c * 6 + e * (4 + 8 * d)); w_, h_ = 14 + 10 * f_, 8 + 6 * f_
        ca, sa = math.cos(ang), math.sin(ang) * abs(math.sin(e * 6 + g * 6))
        pts = np.array([[x + ca * w_ - sa * h_, y + sa * w_ + ca * h_], [x - ca * w_ - sa * h_, y - sa * w_ + ca * h_],
                        [x - ca * w_ + sa * h_, y - sa * w_ - ca * h_], [x + ca * w_ + sa * h_, y + sa * w_ - ca * h_]], np.int32)
        cv2.fillPoly(fr, [pts], CONF_COLS[int(g * 6) % 6], cv2.LINE_AA)

def sunburst(fr, e, cx, cy, dur=1.4, r=520):
    if not (0 <= e < dur): return
    a = min(1, e / .2) * (1 - max(0, e - dur + .4) / .4); ov = fr.copy()
    for k in range(12):
        t0 = k * math.pi / 6 + e * .8
        pts = np.array([[cx, cy], [cx + r * math.cos(t0), cy + r * math.sin(t0)], [cx + r * math.cos(t0 + .18), cy + r * math.sin(t0 + .18)]], np.int32)
        cv2.fillPoly(ov, [pts], (120, 235, 255), cv2.LINE_AA)
    cv2.addWeighted(ov, .35 * a, fr, 1 - .35 * a, 0, dst=fr)

def zoom_punch(fr, e, amp=.06, dur=.35):
    if not (0 <= e < dur): return
    z = 1 + amp * math.sin(e / dur * math.pi)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z); fr[:] = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

GOOD = ['thumbs_up', 'cheer', 'laugh', 'excited']
MX, MY = 1150, 610

def snd(src, vol=1.0, dur=1.6):
    if src.startswith('real:'): return animal(src[5:], vol, dur)
    if src == 'tts': return None
    return None

def pillc(txt, col=(230, 81, 0), size=66): return pill_spr(txt, size, bg=(255, 255, 255, 240), fg=col, pad=(40, 18))

class ColdOpen(R.Scene):
    def __init__(s, tl):
        super().__init__(tl.t); s.bg = farm_bg('farm')
        tl.clip(animal('cow', 1.0, 1.6), at=tl.t + .05, kind='sfx'); s.tm = tl.t + .05
        tl.wait(1.1); s.l0 = tl.clip(V('cold0'), .25); s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.bg; T = t + s.t0; calling = s.tm <= T < s.tm + 1.4
        draw_animal(fr, 'cow', 640, 1180, 600, T, calling, t_call=s.tm)
        if calling: blend(fr, bubble('MOO!', 120), 1600, 330 + 6 * math.sin(T * 9))
        lulo_draw(fr, t, 'wow' if T < s.l0 else 'excited', 380, 650, 520)
        sc = pop(t, 0, .4); blend(fr, cv2.resize(word_spr('Guess the Sound!', 120, 3), None, fx=max(sc, .01), fy=max(sc, .01)), 960, 110)
        confetti(fr, T - s.tm, 1, 1180); zoom_punch(fr, T - s.tm)

class Travel(R.Scene):
    def __init__(s, tl, li, T):
        super().__init__(tl.t); s.lab = T.LOCS[li][2]
        a = farm_bg(T.LOCS[max(0, li - 1)][1]); b = farm_bg(T.LOCS[li][1]); s.pan = np.hstack([a, b])
        tl.clip(sfx_whoosh(.7, li), at=tl.t + .1, vol=.6, kind='sfx'); s.tl_ = tl.clip(V(f'loc{li}'), .3); s.t1 = tl.t; s.d = s.t1 - s.t0
    def draw(s, fr, t):
        u = min(1, t / max(.1, s.d - .3)); e = u * u * (3 - 2 * u); x0 = int(e * W); fr[:] = s.pan[:, x0:x0 + W]
        spr = rot(sprite('L_excited', 420), -12, pivot_top=False); blend(fr, spr, 420 + u * 1000, 440 + 40 * math.sin(t * 6))
        sc = pop(t, .15); blend(fr, cv2.resize(pill_spr(s.lab, 90, bg=(255, 255, 255, 240), fg=(46, 125, 50), pad=(54, 24)), None, fx=max(sc, .01), fy=max(sc, .01)), 960, 150)

class Animal(R.Scene):
    def __init__(s, tl, T, wi, n, words):
        k, w, stext, sent, act, guess, game, li, src = T.WORDS[wi]
        super().__init__(tl.t); s.k, s.w, s.stext, s.guess, s.game, s.wi, s.n = k, w, stext, guess, game, wi, n
        s.bg = farm_bg(T.LOCS[li][1]); s.bg2 = farm_bg('meadow' if T.LOCS[li][1] != 'meadow' else 'farm')
        s.src = src; prev = [x[0] for x in words[:wi]]; pool = prev if len(prev) >= 2 else [x[0] for x in words if x[0] != k]
        rng = random.Random(wi * 11 + 5); s.d1, s.d2 = rng.sample(pool, 2)
        def play(vol=1.0, dur=1.6):
            a = snd(src, vol, dur) if src.startswith('real') else (animal(k, vol, dur) if src == 'tts' else None)
            if a is not None: tl.clip(a, at=tl.t, kind='sfx'); return len(a) / SR
            return 0
        s.snd = []
        # ---- guess
        if guess == 'sound':
            s.snd.append(tl.t); d = play(1.0, 1.5); tl.wait(min(.4, d)); s.tq = tl.clip(V('listen'), .2)
            s.snd.append(tl.t); d = play(.9, 1.5); tl.wait(max(1.2, d))
        elif guess == 'shadow':
            s.tq = tl.clip(V('shadowq'), .2); s.snd.append(tl.t); d = play(.9, 1.6); tl.wait(max(1.3, d))
        else:   # peek
            s.tq = tl.clip(V('peekq'), .3)
            for j in range(3): tl.clip(real('boing', .4), at=tl.t + j * .45, kind='sfx')
            tl.wait(1.5)
        for j in range(2): tl.clip(sfx_tick(), at=tl.t + j * .6, vol=.4, kind='sfx')
        tl.wait(1.2)
        s.trev = tl.t; tl.clip(real('magic_dust', .8), at=tl.t, kind='sfx'); tl.clip(real('kids_woah', .5, 1.5, .4), at=tl.t + .15, kind='sfx')
        tl.wait(.25); s.trv = tl.clip(V(f'{k}_reveal'), .3); s.tw = tl.clip(V(f'{k}_w'), .5); s.tsay = tl.clip(V(f'{k}_say'), 1.1)
        # ---- scene: animal speaks, action, your turn
        s.tsc = tl.t; s.ts = tl.clip(V(f'{k}_s'), .1); s.tm1 = tl.t
        if src == 'none':
            for j in range(3): tl.clip(real('boing', .5), at=tl.t + j * .45, kind='sfx')
            tl.wait(1.4)
        else: d = play(1.0, 1.5); tl.wait(max(1.2, d) + .2)
        s.ta = tl.clip(V(f'{k}_a'), .3); s.ta_end = tl.t
        s.tturn = tl.clip(V('turn'), 0)
        for j in range(2): tl.clip(sfx_tick(), at=tl.t + .8 + j * .8, vol=.45, kind='sfx')
        tl.wait(2.2); s.tgood = tl.clip(V(f'good{wi % 4}'), .5)
        tl.clip(real(['cheer_applause', 'applause_small', 'high_cheer', 'clap_rhythm'][wi % 4], .45, 2.0, .5), at=s.tgood, kind='sfx')
        # ---- game
        s.tg = tl.t
        if game == 'missing':
            s.tcover = tl.t + .9; tl.clip(sfx_snow(), at=s.tcover, kind='sfx'); tl.clip(sfx_whoosh(.4, 5), at=s.tcover, vol=.5, kind='sfx'); tl.wait(1.8)
        s.tgq = tl.clip(V(f'{k}_q'), .2)
        if game == 'count':
            s.tcount = tl.clip(V('count'), .3)
            for j in range(4): tl.clip(real('desk_bell', .45, .6), at=s.tcount + .1 + j * .62, kind='sfx')
            s.topen = tl.t - .2
        else:
            for j in range(3): tl.clip(sfx_tick(), at=tl.t + .1 + j * .7, vol=.45, kind='sfx')
            tl.wait(2.2); s.topen = tl.t; tl.clip(real('correct_flourish', .6), at=tl.t, kind='sfx')
            if src != 'none': tl.wait(.2); play(.7, 1.0)
            tl.wait(.3); tl.clip(V('here'), .2)
        s.tw3 = tl.clip(V(f'{k}_w'), .4)
        s.tcol = tl.t; tl.clip(sfx_whoosh(.4, 3), at=tl.t, vol=.5, kind='sfx'); tl.clip(real('sparkle', .7), at=tl.t + .7, kind='sfx'); tl.clip(real('victory_whoop', .3, 1.2, .3), at=tl.t + .75, kind='sfx')
        tl.wait(1.3); s.t1 = tl.t

    def anim_on(s, fr, T, h=640, x=MX, y=MY, calling=False, tc=None):
        if s.k == 'rabbit':   # hops instead of calling
            hop = abs(math.sin((T - (tc or 0)) * 6)) * 120 if calling else 0
            draw_animal(fr, s.k, h, x, y - hop + 10, T); return
        draw_animal(fr, s.k, h, x, y, T, calling, t_call=tc)

    def draw(s, fr, t):
        T = t + s.t0; found = s.wi + (1 if T >= s.tcol + .7 else 0)
        fr[:] = s.bg if T < s.tg else s.bg2
        if T < s.trev:
            if s.guess == 'peek':
                e = T - s.tq; up = 230 * abs(math.sin(e * 3.2))
                blend(fr, item(s.k, 560), MX, MY + 330 - up)
                cv2.ellipse(fr, (MX, MY + 330), (520, 230), 0, 180, 360, (40, 140, 55), -1, cv2.LINE_AA)
                cv2.ellipse(fr, (MX, MY + 345), (500, 215), 0, 180, 360, (60, 175, 75), -1, cv2.LINE_AA)
                cv2.rectangle(fr, (0, MY + 330), (W, H), (60, 175, 75), -1); cv2.ellipse(fr, (MX, MY + 340), (W, 60), 0, 180, 360, (60, 175, 75), -1, cv2.LINE_AA)
                rng_ = np.random.default_rng(7)
                for j in range(70):
                    gx = int(MX - 500 + j * 14.5); gh = int(40 + 50 * rng_.random()); base = int(MY + 330 - 200 * math.sqrt(max(0, 1 - ((gx - MX) / 520) ** 2)) + 25)
                    sway = int(8 * math.sin(T * 3 + j))
                    cv2.line(fr, (gx, base), (gx + sway, base - gh), (50 + (j % 3) * 20, 160 + (j % 4) * 12, 60), 6, cv2.LINE_AA)
                for j in range(5):
                    cv2.circle(fr, (int(MX - 380 + j * 190), int(MY + 250 + (j % 2) * 30)), 14, (120, 200, 255) if j % 2 else (200, 150, 255), -1, cv2.LINE_AA)
                blend(fr, pillc('Who is hiding?'), 1060, 110)
            else:
                hit = [d for d in s.snd if 0 <= T - d < 1.3]
                sil = silhouette(item(s.k, 600), (70, 45, 100))
                if hit:
                    e = T - hit[-1]; sil = rot(sil, 6 * math.sin(e * 25) * max(0, 1 - e / 1.3), pivot_top=False)
                    for r in range(3):
                        rr = int(140 + 200 * e + r * 60); cv2.ellipse(fr, (MX + 230, MY - 140), (rr, rr), 0, -60, 30, (60, 200, 255), 8, cv2.LINE_AA)
                blend(fr, sil, MX, MY)
                blend(fr, pillc('Who says that?' if s.guess == 'sound' else 'Whose shadow?'), 1060, 110)
            blend(fr, text_spr('?', 230, color=(255, 152, 0), sw=14), MX + 430, MY - 220 + 10 * math.sin(T * 3))
            lulo_draw(fr, t, 'think2' if s.guess != 'peek' else 'peek', 330, 690, 520)
        elif T < s.tsc:
            sunburst(fr, T - s.trev, MX, MY - 20); sc = pop(T - s.trev, 0, .45); draw_animal(fr, s.k, 640 * max(sc, .01), MX, MY + 10, T)
            if T - s.trev < .7:
                for j in range(12):
                    a = j * .52; d = 220 + (T - s.trev) * 520
                    cv2.circle(fr, (int(MX + math.cos(a) * d), int(MY + math.sin(a) * d)), 10, (80, 220, 255), -1, cv2.LINE_AA)
            if T >= s.tw - .1:
                ts = pop(T - s.tw + .1, 0); blend(fr, cv2.resize(word_spr(s.w, 190, s.wi), None, fx=max(ts, .01), fy=max(ts, .01)), MX, 140)
            if T >= s.tsay: blend(fr, pill_spr('Say it with me!', 52, bg=(102, 187, 106, 245), fg=(255, 255, 255), pad=(30, 14)), 330, 380)
            lulo_draw(fr, t, 'wow' if T < s.tw else ('excited' if T < s.tsay else 'cheer'), 330, 690, 520)
        elif T < s.tg:
            calling = (s.tm1 <= T < s.ta) or (s.ta + 1.0 <= T < s.ta_end)
            s.anim_on(fr, T, 640, MX, MY + 10, calling, s.tm1 if T < s.ta else s.ta + 1.0)
            if calling:
                bs = 110 if len(s.stext) < 8 else 70
                blend(fr, bubble(s.stext, bs), MX + 330, 230 + 6 * math.sin(T * 9))
            if T < s.ta: cap = s.w + ' says ' + s.stext.lower().rstrip('!') + '!' if s.k != 'rabbit' else 'The rabbit hops!'
            elif T < s.tturn: cap = 'Do it with Lulo!'
            elif T < s.tgood: cap = 'Your turn! ' + s.stext.title()
            else: cap = ['Great job!', 'Well done!', 'Awesome!', 'Super!'][s.wi % 4]
            blend(fr, pillc(cap, (70, 45, 25)), 1060, 110)
            lk = 'happy_flowers' if T < s.ta else ('cheer' if T < s.tturn else ('hi' if T < s.tgood else GOOD[s.wi % 4]))
            lulo_draw(fr, t, lk, 300 + (20 * math.sin(T * 9) if s.ta <= T < s.tturn else 0), 690, 540)
            if T >= s.tgood:
                for j in range(4):
                    ph = (T - s.tgood) * .8 + j / 4
                    if ph % 1 < .95: blend(fr, heart_spr(50 + 30 * (ph % 1)), 300 + 220 * math.cos(j * 1.6), 380 - (ph % 1) * 200, 1 - ph % 1)
        elif T < s.tcol:
            s.draw_game(fr, t, T)
        else:
            e = T - s.tcol; u = min(1, e / .7)
            x = MX + (1720 - MX) * u; y = 620 + (62 - 620) * u - 200 * math.sin(math.pi * u)
            if u < 1: blend(fr, item(s.k, 400 * (1 - .8 * u)), x, y)
            blend(fr, word_spr(s.w, 200, s.wi), MX, 430)
            lulo_draw(fr, t, 'party', 330, 690, 560)
        confetti(fr, T - s.trev, 10 + s.wi, MX); confetti(fr, T - s.tgood, 40 + s.wi, 400, 50); confetti(fr, T - s.topen, 70 + s.wi, 1010, 50)
        zoom_punch(fr, T - s.trev); zoom_punch(fr, T - s.tm1, .035, .3)
        gs = pill_spr(f'Found {found}/{s.n}', 44, bg=(255, 241, 118, 245), fg=(170, 30, 30))
        if s.tcol + .7 <= T < s.tcol + 1.2: gs = cv2.resize(gs, None, fx=1.15, fy=1.15)
        blend(fr, gs, 1720, 62)

    def draw_game(s, fr, t, T):
        opened = T >= s.topen; g = s.game; xs = [560, 1010, 1460]; ans = [1, 0, 2][s.wi % 3]
        keys = [s.d1, s.d2]; keys.insert(ans, s.k)
        if g in ('where', 'shadowgame'):
            blend(fr, pillc(f'Where is the {s.w.lower()}?' if g == 'where' else 'Which shadow?'), 1060, 110)
            if g == 'shadowgame': blend(fr, item(s.k, 220), 190, 420)
            for j, bx in enumerate(xs):
                sc = pop(T - s.tg, .05 + j * .1); ok = opened and j == ans
                card = R.card_spr(400, 480, outline=(102, 187, 106) if ok else (255, 255, 255))
                blend(fr, cv2.resize(card, None, fx=max(sc, .01), fy=max(sc, .01)), bx, 610, 1 if (not opened or ok) else .5)
                spr = item(keys[j] + ('_call' if ok and ('I_' + keys[j] + '_call') in SPR else ''), 360 * max(sc, .01))
                if g == 'shadowgame' and not ok: spr = silhouette(spr, (70, 45, 100))
                spr, off = alive(spr, T + j, amp=.03 if ok else .015)
                blend(fr, spr, bx, 620 + off, 1 if (not opened or ok) else .4)
                if ok: blend(fr, check_spr(110), bx + 160, 400)
        elif g == 'missing':
            blend(fr, pillc('Who is missing?'), 1060, 110)
            for j, bx in enumerate(xs):
                gone = (j == ans) and (T >= s.tcover + .45) and not opened
                if gone: blend(fr, text_spr('?', 260, color=(255, 152, 0), sw=14), bx, 600 + 12 * math.sin(T * 4))
                else:
                    sc = pop(T - (s.topen if (opened and j == ans) else s.tg), .05 + (0 if opened else j * .1))
                    spr, off = alive(item(keys[j], 400 * max(sc, .01)), T + j, amp=.02); blend(fr, spr, bx, 600 + off)
            if s.tcover <= T < s.tcover + .9:
                q = (T - s.tcover) / .9; a = math.sin(q * math.pi)
                for j in range(14): cv2.circle(fr, (int(400 + j * 95), int(600 + 90 * math.sin(j * 1.7))), int(150 * a), (255, 255, 255), -1, cv2.LINE_AA)
        elif g == 'count':
            blend(fr, pillc('How many chicks?'), 1060, 110)
            for j in range(4):
                x = 520 + j * 330; sc = pop(T - s.tg, .1 + j * .1); hit = T >= s.tcount + .1 + j * .62
                spr, off = alive(item(s.k, 300 * max(sc, .01) * (1.12 if hit else 1)), T + j, amp=.03)
                blend(fr, spr, x, 620 + off)
                if hit: blend(fr, R.circle_spr(52, (255, 112, 67), str(j + 1)), x, 380)
        lulo_draw(fr, t, 'think' if not opened else 'excited', 180, 830, 340)

class Teaser(R.Scene):
    def __init__(s, tl, T, wi):
        k, w, stext, sent, act, guess, game, li, src = T.WORDS[wi]
        super().__init__(tl.t); s.k = k; s.bg = farm_bg(T.LOCS[T.WORDS[wi - 1][7]][1])
        if src.startswith('real') or src == 'tts':
            a = snd(src, .8, 1.2) if src.startswith('real') else animal(k, .8, 1.2); tl.clip(a, at=tl.t + .1, kind='sfx')
        s.tt = tl.clip(V('next' if guess == 'sound' else 'nextshadow'), .4); s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.bg; peek = min(1, t / .7)
        blend(fr, rot(silhouette(item(s.k, 520), (70, 45, 100)), -12, pivot_top=False), W + 200 - peek * 480, 640)
        blend(fr, pillc("Who's next?"), 960, 110)
        lulo_draw(fr, t, 'peek', 420, 690, 520)

class Review(R.Scene):
    def __init__(s, tl, T):
        super().__init__(tl.t); s.bg = farm_bg('meadow'); s.T = T
        s.tr = tl.clip(V('review'), .4); s.ts = []
        for k, w, *_ in T.WORDS: s.ts.append(tl.t); tl.clip(real('sparkle', .35), at=tl.t, kind='sfx'); tl.clip(V(f'{k}_w'), .75)
        s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.bg; T = t + s.t0; cur = max([i for i, x in enumerate(s.ts) if T >= x], default=-1)
        if cur >= 0:
            k, w = s.T.WORDS[cur][0], s.T.WORDS[cur][1]; sc = pop(T - s.ts[cur], 0)
            draw_animal(fr, k, 600 * max(sc, .01), 1130, 610, T)
            blend(fr, word_spr(w, 160, cur), 1130, 150)
            for j in range(cur): blend(fr, item(s.T.WORDS[j][0], 110), 90 + j * 125, 1010)
        else: blend(fr, pillc("Let's say them all!", (46, 125, 50), 80), 960, 300)
        lulo_draw(fr, t, 'cheer' if cur >= 0 else 'excited', 330, 650, 520)

class Outro(R.Scene):
    def __init__(s, tl, T):
        super().__init__(tl.t); s.bg = farm_bg('farm'); s.T = T
        tl.clip(real('victory_whoop', .5), at=tl.t, kind='sfx'); s.e0 = tl.clip(V('end0'), .4)
        tl.clip(real('applause_small', .45), at=tl.t, kind='sfx'); s.e1 = tl.clip(V('end1'), 1.5); s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.bg; T = t + s.t0
        ks = [w[0] for w in s.T.WORDS]
        for j, k in enumerate(ks):
            x = 200 + (j % 8) * 225; y = 520 + (j // 8) * 330; sc = pop(t, .05 + j * .06)
            spr, off = alive(item(k, 250 * max(sc, .01)), T + j, amp=.04, speed=3)
            blend(fr, spr, x, y + off - abs(math.sin(T * 4 + j)) * 25)
        lulo_draw(fr, t, 'party', 960, 260, 300)
        blend(fr, pillc('Thank you!' if T < s.e1 else 'Bye bye!', (200, 40, 40), 84), 960, 80)

def build(T):
    for f in os.listdir('voice_farm2'): R.VOICE[f[:-4]] = sf.read(f'voice_farm2/{f}')[0].astype(np.float32)
    for f in os.listdir(f'{ROOT}/assets/farm_hd'): SPR['I_' + f[:-4]] = load_rgba(f'{ROOT}/assets/farm_hd/{f}')
    SPR['I_duck'] = SPR.get('I_duck_call'); SPR['I_duckling'] = SPR.get('I_duckling_call')
    for d_ in ('lulo', 'lulo2'):
        for f in os.listdir(f'{ROOT}/assets/{d_}'): SPR['L_' + f[:-4]] = load_rgba(f'{ROOT}/assets/{d_}/{f}')
    tl = TL(); tl.chapters = [(0, 'Guess the sound!')]; n = len(T.WORDS)
    tl.scenes.append(ColdOpen(tl)); last = 0
    for i, wd in enumerate(T.WORDS):
        if wd[7] != last:
            last = wd[7]; tl.chapters.append((tl.t, T.LOCS[last][2])); tl.scenes.append(Travel(tl, last, T))
        elif i > 0: tl.scenes.append(Teaser(tl, T, i))
        tl.chapters.append((tl.t, wd[1])); tl.scenes.append(Animal(tl, T, i, n, T.WORDS))
    tl.chapters.append((tl.t, 'Say them all!')); tl.scenes.append(Review(tl, T))
    tl.chapters.append((tl.t, 'Bye bye!')); tl.scenes.append(Outro(tl, T))
    return tl

class _M: DAY = 27; MUSIC = 'farm'; MUSIC_VOL = 0.12
if __name__ == '__main__':
    T = importlib.import_module(sys.argv[1]); out = sys.argv[2]; tl = build(T); R.CUR_T = _M
    print('duration', round(tl.t, 1)); [print(f'{int(c)//60}:{int(c)%60:02d} {nm}') for c, nm in tl.chapters]
    if len(sys.argv) > 3 and sys.argv[3] == '--preview':
        R.render(tl, out, [float(x) for x in sys.argv[4].split(',')])
    else:
        R.mix(tl, out + '.wav', 27); R.render(tl, out)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.video.mp4', '-i', out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + '_1080p.mp4'], check=True)
        print('done')
