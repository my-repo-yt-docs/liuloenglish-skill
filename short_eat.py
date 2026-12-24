"""Vertical Short (1080x1920) for What Does It Eat?  LULO_FPS=60 python3 short_eat.py out/name [--preview t,t]"""
import sys, os, math, subprocess
import numpy as np, cv2, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import sprite, blend, pop, word_spr, pill_spr, text_spr, lulo_draw, TL, V, SPR, load_rgba, ROOT
from lib_audio import *
from story2 import rot, alive, real, silhouette, check_spr, heart_spr
from farm import animal, bubble, item
from farm2 import pillc
from eat import sfx_rumble, sfx_chomp, sfx_buzz, fitf, red_x, ease, lerp

SW, SH = 1080, 1920
def vbg(name):
    b = cv2.imread(f'{ROOT}/assets/bgs/{name}.jpg'); h, w = b.shape[:2]
    s = SH / h; b = cv2.resize(b, (int(w * s) + 1, SH)); x0 = (b.shape[1] - SW) // 2
    return cv2.convertScaleAbs(b[:, x0:x0 + SW], alpha=1.05, beta=8)
def confetti(fr, e, seed=0, cx=540, n=80, dur=2.2):
    if e < 0 or e > dur: return
    rng = np.random.default_rng(seed); cols = [(82, 82, 255), (0, 171, 255), (80, 175, 76), (246, 182, 41), (188, 71, 171)]
    for i in range(n):
        vx = rng.uniform(-700, 700); vy = rng.uniform(-1500, -700); x = cx + vx * e; y = 900 + vy * e + 1300 * e * e
        if y > SH + 40: continue
        c = cols[i % 5]; a = rng.uniform(0, 6) + e * 8
        pts = np.array([[x + 14 * math.cos(a), y + 7 * math.sin(a)], [x - 14 * math.cos(a), y - 7 * math.sin(a)]], np.int32)
        cv2.line(fr, tuple(pts[0]), tuple(pts[1]), c, 9, cv2.LINE_AA)
def punch(fr, e, amt=.04, d=.3):
    if 0 <= e < d:
        z = 1 + amt * math.sin(math.pi * e / d); M = cv2.getRotationMatrix2D((SW / 2, SH / 2), 0, z)
        fr[:] = cv2.warpAffine(fr, M, (SW, SH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def bignum(fr, c, x, y):
    blend(fr, R.circle_spr(80, (255, 112, 67), str(c)), x, y)

CX = [200, 540, 880]

class FeedS(R.Scene):
    def __init__(s, tl):
        super().__init__(tl.t); s.bg = vbg('rainbow'); s.foods = ['carrot', 'bone', 'banana']; s.ia, s.iw = 1, 0
        s.ax, s.ay, s.ah = 560, 760, 600; s.mx, s.my = s.ax + .047 * s.ah, s.ay - .068 * s.ah
        tl.clip(sfx_rumble(.8, 1), at=tl.t, kind='sfx'); tl.clip(animal('dog', .7, .8), at=tl.t + .1, kind='sfx'); s.trum = tl.t
        tl.wait(.15); s.tq = tl.clip(V('short_hook'), 0)
        for j in range(3): tl.clip(sfx_pop(), at=s.tq + .2 + j * .12, vol=.5, kind='sfx')
        s.tcount = tl.t + .1
        for j in range(3): tl.clip(real('desk_bell', .35, .5), at=s.tcount + j * .55, kind='sfx')
        tl.t = s.tcount + 1.7
        s.ttry = tl.clip(V('try_carrot'), 0); s.tfly1 = tl.t; tl.clip(sfx_whoosh(.4, 2), at=tl.t, vol=.5, kind='sfx'); tl.wait(.5)
        s.tno = tl.t; tl.clip(sfx_buzz(), at=tl.t, vol=.6, kind='sfx'); tl.clip(real('boing', .4), at=tl.t + .1, kind='sfx'); tl.wait(.25)
        tl.clip(V('not_carrot'), .1); s.tback = s.tno + .8; tl.t = max(tl.t, s.tback + .45)
        s.tyes = tl.clip(V('yes_bone'), 0); s.tfly2 = s.tyes + .45; tl.clip(sfx_whoosh(.4, 4), at=s.tfly2, vol=.5, kind='sfx')
        s.teat = s.tfly2 + .55; tl.t = max(tl.t, s.teat)
        tl.clip(sfx_chomp(3), at=s.teat, kind='sfx'); tl.clip(real('correct_flourish', .55), at=s.teat + .1, kind='sfx')
        tl.clip(animal('dog', .8, 1.0), at=s.teat + .7, kind='sfx'); tl.clip(real('kids_woah', .4, 1.4, .4), at=s.teat + .3, kind='sfx')
        tl.wait(1.2)
        s.tword = tl.clip(V('bone_w'), .2); s.tsay = tl.clip(V('bone_say'), .6); tl.clip(real('applause_small', .4, 1.5, .4), at=tl.t, kind='sfx')
        tl.wait(.5); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg; eaten = T >= s.teat; learn = T >= s.tword
        shake = 10 * math.sin((T - s.tno) * 40) * (1 - (T - s.tno) / .8) if s.tno <= T < s.tno + .8 else 0
        wob = 5 * math.sin(T * 30) * max(0, 1 - (T - s.trum) / .8) if T < s.trum + .8 else 0
        happy = eaten and T < s.teat + 1.3
        ay = s.ay - (60 if learn else 0)
        spr = item('dog', s.ah); spr, off = alive(spr, T, amp=.02 if not happy else .04, speed=2 if not happy else 5)
        if shake: spr = rot(spr, shake, pivot_top=False)
        hop = 50 * abs(math.sin((T - s.teat) * 7)) if happy else 0
        blend(fr, spr, s.ax + wob, ay + off - hop)
        if T < s.tq + 1.0: blend(fr, bubble("I'm hungry!", 64), 760, 400 + 6 * math.sin(T * 7))
        if s.tno <= T < s.tno + 1.0: blend(fr, bubble('Yuck!', 80), 800, 420)
        if happy:
            blend(fr, bubble('Yum yum!', 72), 800, 410)
            for j in range(4):
                ph = (T - s.teat) * .9 + j / 4
                blend(fr, heart_spr(44 + 30 * (ph % 1)), 300 + j * 160, 520 - (ph % 1) * 180, 1 - ph % 1)
        if not learn:
            opened = T >= s.tyes
            for j, fk in enumerate(s.foods):
                bx, by = CX[j], 1330; sc = pop(T - s.tq, .2 + j * .12); ok = opened and j == s.ia; dim = opened and j != s.ia
                card = R.card_spr(310, 290, outline=(102, 187, 106) if ok else ((80, 80, 230) if (j == s.iw and s.tno <= T) else (255, 255, 255)))
                blend(fr, cv2.resize(card, None, fx=max(sc, .01), fy=max(sc, .01)), bx, by, .5 if dim else 1)
                fx, fy, fs = bx, by, 1.0
                if j == s.iw and s.tfly1 <= T < s.tback + .45:
                    u = ease((T - s.tfly1) / .45) if T < s.tback else 1 - ease((T - s.tback) / .45)
                    fx = lerp(bx, s.mx - 110, u); fy = lerp(by, s.my + 40, u) - 140 * math.sin(math.pi * u); fs = 1 - .25 * u
                if j == s.ia and T >= s.tfly2:
                    u = ease((T - s.tfly2) / .55); fx = lerp(bx, s.mx, u); fy = lerp(by, s.my, u) - 160 * math.sin(math.pi * u); fs = 1 - .85 * u
                    if u >= 1: continue
                f, off2 = alive(fitf(fk, 260 * max(sc, .01) * fs, 220 * max(sc, .01) * fs), T + j, amp=.02)
                blend(fr, f, fx, fy + off2, .45 if dim else 1)
                if ok and T < s.tfly2: blend(fr, check_spr(80), bx + 120, by - 120)
            if s.tno <= T < s.tno + 1.1: red_x(fr, CX[s.iw], 1330, 64, min(1, (T - s.tno) / .15))
            if s.tcount <= T < s.ttry:
                c = 3 - int((T - s.tcount) / .55)
                if c >= 1: bignum(fr, c, 900, 560)
        else:
            sc = pop(T - s.tword, 0, .45)
            f, off2 = alive(fitf('bone', 520 * max(sc, .01), 300 * max(sc, .01)), T, amp=.03); blend(fr, f, 540, 1420 + off2)
            ts = pop(T - s.tword + .1, 0); blend(fr, cv2.resize(word_spr('Bone', 200, 2), None, fx=max(ts, .01), fy=max(ts, .01)), 540, 1160)
            if T >= s.tsay: blend(fr, pill_spr('Say it with me!', 54, bg=(102, 187, 106, 245), fg=(255, 255, 255), pad=(30, 14)), 540, 1640)
        blend(fr, pillc('What does the dog eat?', (70, 45, 25), 64), 540, 220)
        lk = 'worried' if T < s.tcount else ('think2' if T < s.ttry else ('idea2' if T < s.tno else ('shock2' if T < s.tyes else ('cheer' if T < s.tword else 'excited'))))
        if not learn: lulo_draw(fr, t, lk, 170, 1690, 300)
        confetti(fr, T - s.teat, 7, s.ax); punch(fr, T - s.teat); punch(fr, T - s.tno, .025, .25)

class WhoS(R.Scene):
    def __init__(s, tl):
        super().__init__(tl.t); s.bg = vbg('forest'); s.opts = ['monkey_eat', 'bear_eat', 'panda_eat']; s.ia = 2
        tl.clip(sfx_whoosh(.4, 3), at=tl.t, vol=.5, kind='sfx'); s.tq = tl.clip(V('q_bamboo'), .2)
        for j in range(3): tl.clip(sfx_pop(), at=s.tq + .2 + j * .12, vol=.5, kind='sfx')
        s.tcount = tl.t + .1
        for j in range(3): tl.clip(real('desk_bell', .35, .5), at=s.tcount + j * .55, kind='sfx')
        tl.t = s.tcount + 1.7
        s.trev = tl.t; tl.clip(real('magic_dust', .8), at=tl.t, kind='sfx'); tl.clip(real('kids_woah', .5, 1.5, .4), at=tl.t + .15, kind='sfx')
        tl.wait(.15); tl.clip(V('panda_rev'), .3)
        s.tmunch = tl.t; tl.clip(sfx_chomp(4, .24, 7), at=tl.t, kind='sfx'); tl.clip(real('correct_flourish', .5), at=tl.t + .1, kind='sfx')
        tl.wait(1.1); s.tword = tl.clip(V('bamboo_w'), .2); s.tsay = tl.clip(V('bamboo_say'), .6)
        tl.clip(sfx_chomp(2, .24, 9), at=tl.t, vol=.7, kind='sfx'); tl.clip(real('high_cheer', .4, 1.5, .4), at=tl.t, kind='sfx'); tl.wait(.6); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg
        if T < s.tmunch:
            opened = T >= s.trev; sc0 = pop(t, 0, .4)
            f, off = alive(fitf('bamboo', 520 * max(sc0, .01), 420 * max(sc0, .01)), T, amp=.03); blend(fr, f, 540, 640 + off)
            for j, ak in enumerate(s.opts):
                bx, by = CX[j], 1280; sc = pop(T - s.tq, .2 + j * .12); ok = opened and j == s.ia
                card = R.card_spr(320, 340, outline=(102, 187, 106) if ok else (255, 255, 255))
                blend(fr, cv2.resize(card, None, fx=max(sc, .01), fy=max(sc, .01)), bx, by, .5 if opened and not ok else 1)
                spr = fitf(ak, 290 * max(sc, .01), 300 * max(sc, .01))
                if not ok: spr = silhouette(spr, (70, 45, 100))
                spr, off = alive(spr, T + j, amp=.03 if ok else .015); blend(fr, spr, bx, by + off, .4 if opened and not ok else 1)
                if ok: blend(fr, check_spr(90), bx + 120, by - 150)
            if s.tcount <= T < s.trev:
                c = 3 - int((T - s.tcount) / .55)
                if c >= 1: bignum(fr, c, 900, 430)
            lulo_draw(fr, t, 'think2' if T < s.trev else 'wow', 170, 1690, 300)
        else:
            learn = T >= s.tword; munch = T < s.tmunch + 1.1 or T >= s.tsay
            sq = .05 * abs(math.sin(T * 14)) if munch else 0
            spr, off = alive(sprite('F_panda_eat', 820 * (1 + sq)), T, amp=.02); blend(fr, spr, 540, 960 + off)
            if munch: blend(fr, bubble('Munch!', 76), 820, 470 + 6 * math.sin(T * 9))
            if learn:
                ts = pop(T - s.tword + .1, 0); blend(fr, cv2.resize(word_spr('Bamboo', 190, 5), None, fx=max(ts, .01), fy=max(ts, .01)), 540, 1480)
                if T >= s.tsay: blend(fr, pill_spr('Say it with me!', 54, bg=(102, 187, 106, 245), fg=(255, 255, 255), pad=(30, 14)), 540, 1660)
        blend(fr, pillc('Who eats bamboo?', (70, 45, 25), 64), 540, 220)
        confetti(fr, T - s.trev, 9, CX[s.ia]); punch(fr, T - s.trev)

class CtaS(R.Scene):
    FOODS = ['bone', 'milk', 'carrot', 'banana', 'grass', 'hay', 'cheese', 'worm', 'nuts', 'seeds', 'lettuce', 'bamboo', 'apple', 'honey', 'corn']
    def __init__(s, tl):
        super().__init__(tl.t); s.bg = vbg('meadow'); tl.clip(real('victory_whoop', .4), at=tl.t, kind='sfx'); s.tc = tl.clip(V('short_cta'), .2); tl.wait(.8); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg
        for j, k in enumerate(s.FOODS):
            x = 180 + (j % 4) * 240; y = 760 + (j // 4) * 230; sc = pop(t, .05 + j * .04)
            f, off = alive(fitf(k, 200 * max(sc, .01), 170 * max(sc, .01)), T + j, amp=.04, speed=3); blend(fr, f, x, y + off - abs(math.sin(T * 4 + j)) * 20)
        blend(fr, word_spr('Feed them all!', 120, 3), 540, 300)
        blend(fr, pillc('Full video on the channel!', (200, 40, 40), 62), 540, 520)
        lulo_draw(fr, t, 'party', 540, 1730, 340)

class _M: DAY = 28; MUSIC = 'farm'; MUSIC_VOL = 0.11
def build():
    for f in os.listdir('voice_eat'): R.VOICE[f[:-4]] = sf.read(f'voice_eat/{f}')[0].astype(np.float32)
    for f in os.listdir(f'{ROOT}/assets/farm_hd'): SPR['I_' + f[:-4]] = load_rgba(f'{ROOT}/assets/farm_hd/{f}')
    for f in os.listdir(f'{ROOT}/assets/food_hd'): SPR['F_' + f[:-4]] = load_rgba(f'{ROOT}/assets/food_hd/{f}')
    for d_ in ('lulo', 'lulo2'):
        for f in os.listdir(f'{ROOT}/assets/{d_}'): SPR['L_' + f[:-4]] = load_rgba(f'{ROOT}/assets/{d_}/{f}')
    tl = TL(); tl.scenes += [FeedS(tl)]; tl.scenes += [WhoS(tl)]; tl.scenes += [CtaS(tl)]; return tl

if __name__ == '__main__':
    out = sys.argv[1]; tl = build(); R.CUR_T = _M; R.W, R.H = SW, SH
    print('duration', round(tl.t, 1), [(type(x).__name__, round(x.t0, 1)) for x in tl.scenes], flush=True)
    if len(sys.argv) > 2 and sys.argv[2] == '--preview':
        R.render(tl, out, [float(x) for x in sys.argv[3].split(',')])
    else:
        R.mix(tl, out + '.wav', 31); R.render(tl, out)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.video.mp4', '-i', out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + '.mp4'], check=True)
        print('done')
