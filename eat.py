"""What Does It Eat? – matching-game format. LULO_FPS=60 python3 eat.py topics.eat_story out/name [--preview t,t]"""
import sys, os, math, subprocess, random
import numpy as np, cv2, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import sprite, blend, pop, word_spr, pill_spr, text_spr, lulo_draw, TL, V, SPR, load_rgba, W, H, ROOT
from lib_audio import *
from story2 import rot, alive, real, silhouette, check_spr, heart_spr
from farm import animal, bubble, farm_bg, item, draw_animal
from farm2 import confetti, sunburst, zoom_punch, pillc

# ---------------- sounds ----------------
def sfx_rumble(d=1.0, seed=3):
    """tummy rumble: low filtered noise with a wobbling growl"""
    rng = np.random.default_rng(seed); n = int(d * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n); y = np.zeros(n); acc = 0.0
    for i in range(n): acc += .012 * (x[i] - acc); y[i] = acc
    y = y / (np.abs(y).max() + 1e-9)
    f = 70 + 25 * np.sin(t * 9) + 15 * np.sin(t * 23); tone = np.sin(2 * np.pi * np.cumsum(f) / SR)
    am = .55 + .45 * np.sin(t * 2 * np.pi * 3.2 + 1) ** 2
    s = (0.6 * y + 0.5 * tone) * am * np.sin(np.pi * t / d) ** .6
    return (s / (np.abs(s).max() + 1e-9) * .8).astype(np.float32)

def sfx_chomp(n_=3, gap=.21, seed=5):
    """crunchy chomps: short bursts of bright noise with a low thump"""
    rng = np.random.default_rng(seed); out = np.zeros(int((n_ * gap + .2) * SR), np.float32)
    for k in range(n_):
        m = int(.11 * SR); t = np.arange(m) / SR
        nz = np.diff(rng.standard_normal(m + 1)) * np.exp(-t * 38) * (rng.random(m) > .35)
        th = np.sin(2 * np.pi * (140 - 400 * t) * t) * np.exp(-t * 30)
        s = int(k * gap * SR); out[s:s + m] += (0.45 * nz + 0.7 * th).astype(np.float32)
    return out / (np.abs(out).max() + 1e-9) * .7

def sfx_buzz():
    """friendly 'wah-wah' nope"""
    out = []
    for f0, d in ((330, .22), (247, .38)):
        n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 - .06 * t / d)
        ph = 2 * np.pi * np.cumsum(f) / SR; s = np.sign(np.sin(ph)) * .3 + np.sin(ph) * .4
        s *= np.minimum(1, t / .01) * np.minimum(1, (d - t) / .05); out.append(s)
    return (np.concatenate(out) * .5).astype(np.float32)

# ---------------- helpers ----------------
def food(k, h): return sprite('F_' + k, h)
def fitf(k, mw, mh):
    s = SPR['F_' + k]; hh, ww = s.shape[:2]; return food(k, min(mh, mw * hh / ww))
def red_x(fr, cx, cy, r, a=1.0):
    ov = fr.copy()
    for d in (1, -1): cv2.line(ov, (int(cx - r), int(cy - d * r)), (int(cx + r), int(cy + d * r)), (60, 60, 230), int(r * .32), cv2.LINE_AA)
    cv2.addWeighted(ov, a, fr, 1 - a, 0, dst=fr)
def lerp(a, b, u): return a + (b - a) * u
def ease(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)
def counter(fr, n, tot, bump=False):
    gs = pill_spr(f'Fed {n}/{tot}', 44, bg=(255, 241, 118, 245), fg=(170, 30, 30))
    if bump: gs = cv2.resize(gs, None, fx=1.15, fy=1.15)
    blend(fr, gs, 1720, 62)

CARD_Y = 840; CARD_X = [760, 1180, 1600]

class ColdOpen(R.Scene):
    """frame 1 = thumbnail: hungry dog, three foods orbiting a big '?', title"""
    def __init__(s, tl):
        super().__init__(tl.t); s.bg = farm_bg('meadow')
        tl.clip(sfx_rumble(1.0), at=tl.t, kind='sfx'); tl.clip(animal('dog', .9, 1.0), at=tl.t + .9, kind='sfx'); s.tw = tl.t + .9
        tl.wait(.35); s.l0 = tl.clip(V('cold0'), .3); s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.bg; T = t + s.t0
        wob = 4 * math.sin(T * 30) * max(0, 1 - T / 1.0)
        draw_animal(fr, 'dog', 500, 1180 + wob, 490, T, s.tw <= T < s.tw + 1.2, t_call=s.tw)
        blend(fr, bubble("I'm hungry!", 80), 1560, 300 + 6 * math.sin(T * 7))
        for j, k in enumerate(['bone', 'carrot', 'banana']):
            sc = pop(t, .1 + j * .12); px = [800, 1180, 1580][j]
            spr, off = alive(fitf(k, 300 * max(sc, .01), 200 * max(sc, .01)), T + j, amp=.03)
            blend(fr, spr, px, 900 + off - 25 * abs(math.sin(T * 3 + j)))
        blend(fr, text_spr('?', 200, color=(255, 152, 0), sw=14), 1600, 560 + 12 * math.sin(T * 3))
        lulo_draw(fr, t, 'wow' if T < s.l0 + .8 else 'excited', 330, 650, 500)
        sc = pop(t, 0, .4); blend(fr, cv2.resize(word_spr('What Does It Eat?', 120, 4), None, fx=max(sc, .01), fy=max(sc, .01)), 960, 100)

class FeedRound(R.Scene):
    """'What does the dog eat?': 3 food cards, one funny wrong try, then the right food is eaten"""
    def __init__(s, tl, rd, n, tot, mouth, bgname):
        _, k, w, ans, wrong, d2, sent, turn = rd
        super().__init__(tl.t); s.k, s.w, s.ans, s.wrong, s.n, s.tot = k, w, ans, wrong, n, tot
        s.cap_s = sent.split('.')[0] + '!'; t_ = turn.replace('Say, ', ''); s.cap_t = t_[:11] + t_[11:12].upper() + t_[12:]
        s.bg = farm_bg(bgname)
        s.foods = [d2, wrong, ans] if n % 4 == 2 else ([ans, d2, wrong] if n % 4 == 0 else [wrong, ans, d2])
        s.ia, s.iw = s.foods.index(ans), s.foods.index(wrong)
        s.ax, s.ay, s.ah = 1180, 420, 470
        mx, my = mouth.get(k, (0, -.15)); s.mx, s.my = s.ax + mx * s.ah, s.ay + my * s.ah
        has = os.path.exists(f'{ROOT}/assets/sfx_animals/{k}.wav')
        def call(at, vol=.8, d=1.0):
            if has: tl.clip(animal(k, vol, d), at=at, kind='sfx')
            else: tl.clip(real('boing', .5), at=at, kind='sfx')
        tl.clip(sfx_rumble(.9, n), at=tl.t, kind='sfx'); s.trum = tl.t; call(tl.t + .9, .6, .8); tl.wait(.5)
        s.tq = tl.clip(V(f'q_{k}'), .1); s.tcards = s.tq
        for j in range(3): tl.clip(sfx_pop(), at=s.tq + .2 + j * .15, vol=.5, kind='sfx')
        s.tcount = tl.t
        for j in range(3): tl.clip(real('desk_bell', .35, .5), at=tl.t + j * .7, kind='sfx')
        tl.wait(2.2)
        s.ttry = tl.clip(V(f'try_{wrong}'), .1); s.tfly1 = tl.t; tl.clip(sfx_whoosh(.4, 2), at=tl.t, vol=.5, kind='sfx'); tl.wait(.55)
        s.tno = tl.t; tl.clip(sfx_buzz(), at=tl.t, vol=.6, kind='sfx'); tl.clip(real('boing', .4), at=tl.t + .1, kind='sfx'); tl.wait(.3)
        tl.clip(V(f'not_{wrong}'), .25); s.tback = s.tno + .9; tl.t = max(tl.t, s.tback + .5)
        s.tyes = tl.clip(V(f'yes_{ans}'), 0); s.tfly2 = s.tyes + .5; tl.clip(sfx_whoosh(.4, 4), at=s.tfly2, vol=.5, kind='sfx')
        s.teat = s.tfly2 + .6; tl.t = max(tl.t, s.teat)
        tl.clip(sfx_chomp(3, .21, n), at=s.teat, kind='sfx'); tl.clip(real('correct_flourish', .55), at=s.teat + .1, kind='sfx')
        call(s.teat + .75); tl.clip(real('kids_woah', .4, 1.4, .4), at=s.teat + .3, kind='sfx')
        tl.wait(1.5)
        s.tword = tl.clip(V(f'{ans}_w'), .4); s.tsay = tl.clip(V(f'{ans}_say'), .9)
        s.tsent = tl.clip(V(f'{k}_s'), .3)
        s.tturn = tl.clip(V(f'{k}_turn'), 0)
        for j in range(2): tl.clip(sfx_tick(), at=tl.t + .6 + j * .7, vol=.45, kind='sfx')
        tl.wait(1.9); s.tgood = tl.clip(V(f'good{n % 4}'), .6)
        tl.clip(real(['cheer_applause', 'applause_small', 'high_cheer', 'clap_rhythm'][n % 4], .45, 2.0, .5), at=s.tgood, kind='sfx')
        s.t1 = tl.t

    def card_pos(s, j): return CARD_X[j], CARD_Y

    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg
        eaten = T >= s.teat; learn = T >= s.tword
        # ---- animal
        shake = 0
        if s.tno <= T < s.tno + .8: shake = 10 * math.sin((T - s.tno) * 40) * (1 - (T - s.tno) / .8)
        wob = 5 * math.sin(T * 30) * max(0, 1 - (T - s.trum) / .9) if T < s.trum + .9 else 0
        ax = s.ax - (260 if learn else 0); ah = s.ah * (1.15 if learn else 1)
        happy = eaten and T < s.teat + 1.5
        spr = item(s.k, ah * (1.06 if happy and T - s.teat < .3 else 1)); spr, off = alive(spr, T, amp=.02 if not happy else .04, speed=2 if not happy else 5)
        if shake: spr = rot(spr, shake, pivot_top=False)
        hop = 50 * abs(math.sin((T - s.teat) * 7)) if happy else 0
        blend(fr, spr, ax + wob, s.ay + (60 if learn else 0) + off - hop)
        if T < s.tq + .8: blend(fr, bubble("I'm hungry!", 76), s.ax + 370, 200 + 6 * math.sin(T * 7))
        if s.tno <= T < s.tno + 1.0: blend(fr, bubble('Yuck!', 90), s.ax + 330, 210)
        if eaten and T < s.teat + 1.4: blend(fr, bubble('Yum yum!', 86), s.ax + 360, 200 + 6 * math.sin(T * 9))
        if happy:
            for j in range(4):
                ph = (T - s.teat) * .9 + j / 4
                if ph % 1 < .95: blend(fr, heart_spr(46 + 30 * (ph % 1)), s.ax - 200 + j * 140, 260 - (ph % 1) * 180, 1 - ph % 1)
        # ---- cards
        if not learn:
            opened = T >= s.tyes
            for j, fk in enumerate(s.foods):
                bx, by = s.card_pos(j); sc = pop(T - s.tcards, .2 + j * .15)
                ok = opened and j == s.ia; dim = opened and j != s.ia
                card = R.card_spr(340, 300, outline=(102, 187, 106) if ok else ((80, 80, 230) if (j == s.iw and s.tno <= T) else (255, 255, 255)))
                blend(fr, cv2.resize(card, None, fx=max(sc, .01), fy=max(sc, .01)), bx, by, .5 if dim else 1)
                fx, fy, fs = bx, by, 1.0
                if j == s.iw and s.tfly1 <= T < s.tback + .5:      # wrong food goes to the mouth and comes back
                    u = ease((T - s.tfly1) / .5) if T < s.tback else 1 - ease((T - s.tback) / .5)
                    fx = lerp(bx, s.mx - 120, u); fy = lerp(by, s.my + 40, u) - 120 * math.sin(math.pi * u); fs = 1 - .25 * u
                if j == s.ia and T >= s.tfly2:
                    u = ease((T - s.tfly2) / .6); fx = lerp(bx, s.mx, u); fy = lerp(by, s.my, u) - 160 * math.sin(math.pi * u); fs = 1 - .85 * u
                    if u >= 1: continue
                f = fitf(fk, 280 * max(sc, .01) * fs, 230 * max(sc, .01) * fs)
                f, off = alive(f, T + j, amp=.02)
                blend(fr, f, fx, fy + off, .45 if dim else 1)
                if ok and T < s.tfly2: blend(fr, check_spr(90), bx + 140, by - 130)
            if s.tno <= T < s.tno + 1.2: red_x(fr, CARD_X[s.iw], CARD_Y, 70, min(1, (T - s.tno) / .15))
            if s.tcount <= T < s.ttry:
                c = 3 - int((T - s.tcount) / .7)
                if c >= 1: blend(fr, R.circle_spr(70, (255, 112, 67), str(c)), 960 + 600, 430)
            blend(fr, pillc(f'What does the {s.w.lower()} eat?'), 960, 70)
        else:
            sc = pop(T - s.tword, 0, .45)
            f, off = alive(fitf(s.ans, 500 * max(sc, .01), 400 * max(sc, .01)), T, amp=.03)
            blend(fr, f, 1480, 580 + off)
            ts = pop(T - s.tword + .1, 0); blend(fr, cv2.resize(word_spr(s.ans.title(), 190, 2), None, fx=max(ts, .01), fy=max(ts, .01)), 1480, 170)
            if T >= s.tsay and T < s.tsent: blend(fr, pill_spr('Say it with me!', 52, bg=(102, 187, 106, 245), fg=(255, 255, 255), pad=(30, 14)), 330, 330)
            if T >= s.tsent:
                cap = s.cap_s if T < s.tturn else (s.cap_t if T < s.tgood else ['Great job!', 'Awesome!', 'Well done!', 'Super!'][s.n % 4])
                blend(fr, pillc(cap, (70, 45, 25), 62), 1180, 980)
        # ---- Lulo
        if T < s.tcount: lk = 'worried'
        elif T < s.ttry: lk = 'think2'
        elif T < s.tno: lk = 'idea2'
        elif T < s.tyes: lk = 'shock2'
        elif T < s.tword: lk = 'cheer'
        elif T < s.tturn: lk = 'excited'
        elif T < s.tgood: lk = 'hi'
        else: lk = 'thumbs_up'
        lulo_draw(fr, t, lk, 260, 700 if not learn else 640, 460)
        confetti(fr, T - s.teat, 90 + s.n, s.ax); confetti(fr, T - s.tgood, 95 + s.n, 400, 50)
        zoom_punch(fr, T - s.teat, .04); zoom_punch(fr, T - s.tno, .025, .25)
        counter(fr, s.n + (1 if T >= s.teat + .6 else 0), s.tot, s.teat + .6 <= T < s.teat + 1.0)

class Teaser(R.Scene):
    def __init__(s, tl, key, n, tot, bgname):
        super().__init__(tl.t); s.key, s.n, s.tot = key, n, tot; s.bg = farm_bg(bgname)
        tl.clip(sfx_rumble(.9, 9 + n), at=tl.t + .1, kind='sfx'); s.tt = tl.clip(V('next'), .5); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg; peek = ease(t / .7)
        wob = 6 * math.sin(T * 30) * (1 if .1 < t < 1.0 else 0)
        blend(fr, rot(silhouette(sprite(s.key, 520), (70, 45, 100)), -10, pivot_top=False), W + 220 - peek * 560 + wob, 620)
        blend(fr, pillc('Who is hungry next?'), 960, 90)
        blend(fr, text_spr('?', 200, color=(255, 152, 0), sw=14), 1180, 420 + 10 * math.sin(T * 3))
        lulo_draw(fr, t, 'peek', 420, 690, 520); counter(fr, s.n, s.tot)

class WhoRound(R.Scene):
    """'Who eats bamboo?': food shown big, three animal shadows; the right one comes alive and munches"""
    def __init__(s, tl, rd, n, tot, bgname):
        _, ans, w, food_k, others, q, sent, act, bub, so = rd
        super().__init__(tl.t); s.f, s.ans, s.n, s.tot, s.w, s.bub = food_k, ans, n, tot, w, bub
        a = ans.split('_')[0]; s.q = q
        s.cap_s = sent.split('.')[0] + '!'; s.cap_a = act.split('!')[0] + '!'; b0 = bub.rstrip('!'); s.cap_t = f'Your turn! {b0}, {b0.lower()}!'
        s.bg = farm_bg(bgname); s.opts = list(others); s.ia = [1, 2, 0][n % 3]; s.opts.insert(s.ia, ans)
        s.tq = tl.clip(V(f'q_{food_k}'), .1)
        for j in range(3): tl.clip(sfx_pop(), at=s.tq + .3 + j * .15, vol=.5, kind='sfx')
        s.tcount = tl.t
        for j in range(3): tl.clip(real('desk_bell', .35, .5), at=tl.t + j * .7, kind='sfx')
        tl.wait(2.2)
        s.trev = tl.t; tl.clip(real('magic_dust', .8), at=tl.t, kind='sfx'); tl.clip(real('kids_woah', .5, 1.5, .4), at=tl.t + .15, kind='sfx')
        if so: tl.clip(animal(so, .8, 1.2), at=tl.t + .3, kind='sfx')
        tl.wait(.2); tl.clip(V(f'{a}_rev'), .5)
        s.tmunch = tl.t; tl.clip(sfx_chomp(4, .24, 7 + n), at=tl.t, kind='sfx'); tl.clip(real('correct_flourish', .5), at=tl.t + .1, kind='sfx')
        tl.wait(1.3)
        s.tword = tl.clip(V(f'{food_k}_w'), .4); s.tsay = tl.clip(V(f'{food_k}_say'), .9)
        s.tsent = tl.clip(V(f'{a}_s'), .2); tl.clip(sfx_chomp(2, .24, 8 + n), at=s.tsent + 1.6, vol=.8, kind='sfx')
        s.tact = tl.clip(V(f'{a}_a'), .2)
        for j in range(3): tl.clip(sfx_chomp(1, .2, 10 + j + n), at=s.tact + 1.3 + j * .35, vol=.6, kind='sfx')
        s.tturn = tl.clip(V('turn'), 0)
        for j in range(2): tl.clip(sfx_tick(), at=tl.t + .6 + j * .7, vol=.45, kind='sfx')
        tl.wait(1.9); s.tgood = tl.clip(V(f'good{n % 4}'), .6)
        tl.clip(real(['cheer_applause', 'applause_small', 'high_cheer', 'clap_rhythm'][n % 4], .45, 2.0, .5), at=s.tgood, kind='sfx')
        s.t1 = tl.t

    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg
        if T < s.tmunch:
            opened = T >= s.trev; sc0 = pop(t, 0, .4)
            f, off = alive(fitf(s.f, 520 * max(sc0, .01), 330 * max(sc0, .01)), T, amp=.03)
            blend(fr, f, 1100, 330 + off)
            for j, ak in enumerate(s.opts):
                bx = [680, 1130, 1580][j]; by = 800; sc = pop(T - s.tq, .3 + j * .15); ok = opened and j == s.ia
                card = R.card_spr(400, 400, outline=(102, 187, 106) if ok else (255, 255, 255))
                blend(fr, cv2.resize(card, None, fx=max(sc, .01), fy=max(sc, .01)), bx, by, .5 if opened and not ok else 1)
                spr = fitf(ak, 360 * max(sc, .01), 360 * max(sc, .01))
                if not ok: spr = silhouette(spr, (70, 45, 100))
                spr, off = alive(spr, T + j, amp=.03 if ok else .015)
                blend(fr, spr, bx, by + off, .4 if opened and not ok else 1)
                if ok: blend(fr, check_spr(100), bx + 160, by - 170)
            if s.tcount <= T < s.trev:
                c = 3 - int((T - s.tcount) / .7)
                if c >= 1: blend(fr, R.circle_spr(70, (255, 112, 67), str(c)), 1650, 330)
            blend(fr, pillc(s.q), 960, 70)
            sunburst(fr, T - s.trev, [680, 1130, 1580][s.ia], 800)
            lulo_draw(fr, t, 'think2' if T < s.trev else 'wow', 230, 520, 400)
        else:
            e = T - s.tmunch; learn = T >= s.tword
            munch = (e < 1.2) or (s.tsent + 1.5 <= T < s.tsent + 2.2) or (s.tact + 1.2 <= T < s.tact + 2.4)
            sq = .05 * abs(math.sin(T * 14)) if munch else 0
            spr = sprite('F_' + s.ans, 680 * (1 + sq)); spr, off = alive(spr, T, amp=.02)
            ax = 1220 if not learn else 980
            blend(fr, spr, ax, 590 + off)
            if munch: blend(fr, bubble(s.bub, 80), ax + 380, 230 + 6 * math.sin(T * 9))
            if learn:
                ts = pop(T - s.tword + .1, 0); blend(fr, cv2.resize(word_spr(s.f.title(), 180, 5), None, fx=max(ts, .01), fy=max(ts, .01)), 1500, 150)
                f, off2 = alive(fitf(s.f, 400, 320), T + 1, amp=.03); blend(fr, f, 1560, 560 + off2)
                if s.tsay <= T < s.tsent: blend(fr, pill_spr('Say it with me!', 52, bg=(102, 187, 106, 245), fg=(255, 255, 255), pad=(30, 14)), 330, 330)
                if T >= s.tsent:
                    cap = s.cap_s if T < s.tact else (s.cap_a if T < s.tturn else (s.cap_t if T < s.tgood else ['Great job!', 'Awesome!', 'Well done!', 'Super!'][s.n % 4]))
                    blend(fr, pillc(cap, (70, 45, 25), 62), 1100, 990)
            lk = 'laugh' if not learn else ('excited' if T < s.tact else ('cheer' if T < s.tturn else ('hi' if T < s.tgood else 'thumbs_up')))
            lulo_draw(fr, t, lk, 260 + (18 * math.sin(T * 12) if s.tact <= T < s.tturn else 0), 690, 470)
        confetti(fr, T - s.trev, 120 + s.n, [680, 1130, 1580][s.ia]); confetti(fr, T - s.tgood, 125 + s.n, 400, 50)
        zoom_punch(fr, T - s.trev, .04)
        counter(fr, s.n + (1 if T >= s.tmunch + .5 else 0), s.tot, s.tmunch + .5 <= T < s.tmunch + .9)

class Review(R.Scene):
    def __init__(s, tl, T):
        super().__init__(tl.t); s.bg = farm_bg('meadow'); s.T = T
        tl.clip(real('victory_whoop', .4), at=tl.t, kind='sfx'); s.tr = tl.clip(V('review'), .4); s.ts = []
        for r in T.ROUNDS: s.ts.append(tl.t); tl.clip(real('sparkle', .3), at=tl.t, kind='sfx'); tl.clip(V(f'{r[3]}_w'), .7)
        s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.bg; T = t + s.t0; cur = max([i for i, x in enumerate(s.ts) if T >= x], default=-1)
        if cur >= 0:
            r = s.T.ROUNDS[cur]; sc = pop(T - s.ts[cur], 0)
            akey = ('I_' if r[0] == 'F' else 'F_') + r[1]
            spr, off = alive(sprite(akey, 420 * max(sc, .01)), T, amp=.03); blend(fr, spr, 880, 600 + off)
            f, off2 = alive(fitf(r[3], 440 * max(sc, .01), 360 * max(sc, .01)), T + 1, amp=.03); blend(fr, f, 1420, 600 + off2)
            blend(fr, word_spr(r[3].title(), 160, cur), 1150, 150)
            for j in range(cur): blend(fr, fitf(s.T.ROUNDS[j][3], 110, 100), 90 + j * 125, 1010)
        else: blend(fr, pillc("Let's say all the foods!", (46, 125, 50), 80), 1100, 300)
        lulo_draw(fr, t, 'cheer' if cur >= 0 else 'excited', 300, 620, 460); counter(fr, 15, 15)

class Outro(R.Scene):
    def __init__(s, tl, T):
        super().__init__(tl.t); s.bg = farm_bg('farm'); s.T = T
        tl.clip(real('applause_small', .45), at=tl.t, kind='sfx'); s.e0 = tl.clip(V('end0'), .4); s.e1 = tl.clip(V('end1'), 1.5); s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.bg; T = t + s.t0
        for j, r in enumerate(s.T.ROUNDS):
            x = 200 + (j % 8) * 225; y = 560 + (j // 8) * 300; sc = pop(t, .05 + j * .06)
            spr, off = alive(fitf(r[3], 210 * max(sc, .01), 190 * max(sc, .01)), T + j, amp=.04, speed=3)
            blend(fr, spr, x, y + off - abs(math.sin(T * 4 + j)) * 25)
        lulo_draw(fr, t, 'party', 960, 280, 300)
        blend(fr, pillc('Thank you!' if T < s.e1 else 'Bye bye!', (200, 40, 40), 84), 960, 80)

F_BG = ['farm', 'meadow', 'fence']; W_BG = ['forest', 'rainbow', 'lotus']
def build(T):
    for f in os.listdir('voice_eat'): R.VOICE[f[:-4]] = sf.read(f'voice_eat/{f}')[0].astype(np.float32)
    for f in os.listdir(f'{ROOT}/assets/farm_hd'): SPR['I_' + f[:-4]] = load_rgba(f'{ROOT}/assets/farm_hd/{f}')
    for f in os.listdir(f'{ROOT}/assets/food_hd'): SPR['F_' + f[:-4]] = load_rgba(f'{ROOT}/assets/food_hd/{f}')
    for d_ in ('lulo', 'lulo2'):
        for f in os.listdir(f'{ROOT}/assets/{d_}'): SPR['L_' + f[:-4]] = load_rgba(f'{ROOT}/assets/{d_}/{f}')
    tl = TL(); tot = len(T.ROUNDS); tl.chapters = [(0, 'What does it eat?')]
    tl.scenes.append(ColdOpen(tl))
    CYC = ['rainbow', 'forest', 'fence', 'meadow', 'lotus', 'farm']
    def bg(i): return CYC[i % 6]
    for i, r in enumerate(T.ROUNDS):
        if i > 0: tl.scenes.append(Teaser(tl, ('I_' if r[0] == 'F' else 'F_') + r[1], i, tot, bg(i)))
        tl.chapters.append((tl.t, f"{r[2]} - {r[3]}"))
        tl.scenes.append(FeedRound(tl, r, i, tot, T.MOUTH, bg(i)) if r[0] == 'F' else WhoRound(tl, r, i, tot, bg(i)))
    tl.chapters.append((tl.t, 'Say all the foods!')); tl.scenes.append(Review(tl, T))
    tl.chapters.append((tl.t, 'Bye bye!')); tl.scenes.append(Outro(tl, T))
    return tl

class _M: DAY = 28; MUSIC = 'farm'; MUSIC_VOL = 0.10
if __name__ == '__main__':
    import importlib
    T = importlib.import_module(sys.argv[1]); out = sys.argv[2]; tl = build(T); R.CUR_T = _M
    print('duration', round(tl.t, 1)); [print(f'{int(c)//60}:{int(c)%60:02d} {nm}') for c, nm in tl.chapters]
    if len(sys.argv) > 3 and sys.argv[3] == '--preview':
        R.render(tl, out, [float(x) for x in sys.argv[4].split(',')])
    else:
        R.mix(tl, out + '.wav', 28); R.render(tl, out)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.video.mp4', '-i', out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + '_1080p.mp4'], check=True)
        print('done')
