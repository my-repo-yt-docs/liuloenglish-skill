"""Surprise Eggs – Musical Instruments. LULO_FPS=60 EGG_DEMO=2 python3 eggs.py topics.egg_story out/name [--preview t,t]"""
import sys, os, math, subprocess, importlib, functools
import numpy as np, cv2, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import sprite, blend, pop, pill_spr, text_spr, lulo_draw, TL, V, SPR, load_rgba, ROOT, W, H
from lib_audio import *
from story2 import rot, alive, real
from farm import item
from farm2 import confetti, sunburst, zoom_punch, pillc
from peek import ease, back
from party import fword_spr, party_frame, speech_bubble, scl, PFRAMES, NUMCOL
import lib_instr as LI

EGG_COL = {'red': (229, 57, 53), 'blue': (30, 136, 229), 'yellow': (253, 216, 53), 'green': (67, 160, 71),
           'purple': (142, 36, 170), 'pink': (236, 64, 122)}
DOT_COL = {'red': (255, 235, 59), 'blue': (255, 255, 255), 'yellow': (244, 81, 30), 'green': (255, 241, 118),
           'purple': (129, 212, 250), 'pink': (255, 255, 255)}

# ---------- stage background ----------
def make_stage():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - 960) / 900) ** 2 + ((yy - 470) / 620) ** 2)
    inner = np.array([110, 60, 160], np.float32); outer = np.array([45, 20, 70], np.float32)   # BGR purple backdrop
    t = np.clip(r, 0, 1)[..., None]; img = (inner * (1 - t) + outer * t)
    # wooden floor
    fl = yy > 780
    wood = np.array([60, 120, 190], np.float32) * (0.85 + 0.15 * np.sin(xx / 37 + yy / 90))[..., None]
    img[fl] = wood[fl]
    for k in range(-12, 13):                     # plank lines in perspective
        x0 = 960 + k * 60; x1 = 960 + k * 260
        cv2.line(img, (int(x0), 780), (int(x1), 1080), (40, 85, 140), 3, cv2.LINE_AA)
    cv2.line(img, (0, 780), (W, 780), (30, 60, 100), 6, cv2.LINE_AA)
    img = np.clip(img, 0, 255).astype(np.uint8)
    # spotlight cone + pool
    ov = img.copy(); cv2.fillPoly(ov, [np.array([[860, 0], [1060, 0], [1330, 840], [590, 840]])], (200, 230, 255))
    img = cv2.addWeighted(ov, .12, img, .88, 0)
    ov = img.copy(); cv2.ellipse(ov, (960, 835), (390, 70), 0, 0, 360, (210, 240, 255), -1, cv2.LINE_AA); img = cv2.addWeighted(ov, .35, img, .65, 0)
    # curtains
    for side in (0, 1):
        for i in range(7):
            x = (i * 52) if side == 0 else (W - 1 - i * 52)
            for y in range(0, 1080, 4):
                sw = 26 + 10 * math.sin(y / 120 + i)
                c = 0.55 + 0.45 * math.cos(i * 1.7)
                col = (int(30 * c), int(30 * c), int(200 * c + 40))
                cv2.line(img, (int(x - sw), y), (int(x + sw), y), col, 4)
    # valance with gold trim
    cv2.rectangle(img, (0, 0), (W, 70), (30, 30, 170), -1)
    for x in range(0, W, 80): cv2.ellipse(img, (x + 40, 70), (40, 26), 0, 0, 180, (30, 30, 170), -1, cv2.LINE_AA)
    for x in range(0, W, 80): cv2.ellipse(img, (x + 40, 70), (40, 26), 0, 0, 180, (40, 200, 250), 5, cv2.LINE_AA)
    cv2.line(img, (0, 70), (W, 70), (40, 200, 250), 6, cv2.LINE_AA)
    # little stage lights
    for x in range(140, W, 205): cv2.circle(img, (x, 22), 11, (180, 250, 255), -1, cv2.LINE_AA)
    return img
STAGE = None

# ---------- egg drawing ----------
EH = 440; EW = int(EH * .74)
def egg_mask(h=EH):
    w = int(h * .74); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    y = (yy - h * .5) / (h * .485); x = (xx - w / 2) / (w / 2)
    half = np.sqrt(np.clip(1 - y * y, 0, 1)) * (1 + .16 * y) / 1.16 * 1.05
    return (np.abs(x) <= half).astype(np.uint8) * 255

@functools.lru_cache(maxsize=None)
def egg_spr(hue):
    """the user's musical egg (assets/sfx_egg/egg_music.png), hue-shifted so every round looks different"""
    from party import hue_shift
    e = load_rgba(f'{ROOT}/assets/sfx_egg/egg_music.png'); k = EH / e.shape[0]
    e = cv2.resize(e, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    if hue: e = hue_shift(e, hue)
    pad = np.zeros((e.shape[0] + 20, e.shape[1] + 20, 4), np.uint8); pad[10:-10, 10:-10] = e
    return pad

def crack_path(w, h, seed=0):
    """zigzag across the egg at ~48% height"""
    rng = np.random.default_rng(seed); n = 9; ys = h * .47
    return [(int(i * w / (n - 1)), int(ys + (26 if i % 2 else -26) + rng.uniform(-8, 8))) for i in range(n)]

@functools.lru_cache(maxsize=None)
def egg_halves(col):
    e = egg_spr(col); h, w = e.shape[:2]; path = crack_path(w, h)
    poly_top = np.array([(0, 0), (w, 0)] + path[::-1], np.int32)
    mt = np.zeros((h, w), np.uint8); cv2.fillPoly(mt, [poly_top], 255)
    top = e.copy(); top[..., 3] = np.minimum(top[..., 3], mt); bot = e.copy(); bot[..., 3] = np.minimum(bot[..., 3], 255 - mt)
    for hv in (top, bot):    # jagged edge outline
        for a_, b_ in zip(path, path[1:]): cv2.line(hv, a_, b_, (60, 30, 40, 255), 6, cv2.LINE_AA)
        hv[..., 3] = np.where(hv[..., 3] > 0, hv[..., 3], 0)
    top[..., 3][mt == 0] = 0; bot[..., 3][mt > 0] = 0
    inside = cv2.dilate(e[..., 3], np.ones((3, 3), np.uint8))          # keep the jagged edge inside the egg outline
    for hv in (top, bot): hv[..., 3] = np.minimum(hv[..., 3], inside)
    return top, bot

def egg_cracked(col, frac):
    """the whole egg with the crack drawn partway"""
    e = egg_spr(col).copy(); h, w = e.shape[:2]; path = crack_path(w, h)
    if frac > 0:
        mid = len(path) // 2; k = int(round(frac * mid))
        seg = path[max(0, mid - k):min(len(path), mid + k + 1)]
        for a_, b_ in zip(seg, seg[1:]): cv2.line(e, a_, b_, (50, 25, 35, 255), 6, cv2.LINE_AA)
    return e

# ---------- music notes ----------
@functools.lru_cache(maxsize=None)
def note_spr(col, size=70, double=False):
    s = size; img = np.zeros((int(s * 1.5), int(s * 1.3), 4), np.uint8); c = tuple(col[::-1]) + (255,)
    def head(cx): cv2.ellipse(img, (cx, int(s * 1.2)), (int(s * .26), int(s * .19)), -25, 0, 360, c, -1, cv2.LINE_AA)
    x1 = int(s * .52); head(int(s * .3)); cv2.line(img, (x1, int(s * 1.18)), (x1, int(s * .2)), c, max(3, s // 12), cv2.LINE_AA)
    if double:
        x2 = int(s * 1.12); head(int(s * .9)); cv2.line(img, (x2, int(s * 1.18)), (x2, int(s * .2)), c, max(3, s // 12), cv2.LINE_AA)
        cv2.line(img, (x1, int(s * .22)), (x2, int(s * .22)), c, max(5, s // 7), cv2.LINE_AA)
    else:
        cv2.ellipse(img, (x1 + int(s * .2), int(s * .45)), (int(s * .2), int(s * .3)), 0, -90, 60, c, max(3, s // 10), cv2.LINE_AA)
    a = img[..., 3]; k = np.ones((7, 7), np.uint8); o = cv2.dilate(a, k)
    out = np.zeros_like(img); out[..., :3] = 255; out[..., 3] = o; m = a > 0; out[m] = img[m]
    return out

NCOLS = [(255, 82, 82), (255, 202, 40), (102, 187, 106), (66, 165, 245), (171, 71, 188), (255, 112, 67)]
def notes(fr, T, t0, dur, cx, cy, seed=0, n=8, spread=420, size=64):
    """music notes float up from (cx, cy) while an instrument plays"""
    e = T - t0
    if not 0 <= e < dur + 1.2: return
    rng = np.random.default_rng(seed)
    for i in range(n):
        st = i * dur / n; ph = (e - st) / 1.6
        if not 0 <= ph < 1: continue
        dx = rng.uniform(-1, 1) * spread * .5; x = cx + dx + 30 * math.sin(ph * 6 + i); y = cy - 360 * ph
        spr = note_spr(NCOLS[i % 6], size, i % 3 == 0); blend(fr, rot(spr, 15 * math.sin(ph * 5 + i)), x, y, min(1, (1 - ph) * 2.5))

# ---------- scenes ----------
EX, EY = 960, 590          # egg centre on stage
class Round(R.Scene):
    def __init__(s, tl, r, i, nxt=None):
        super().__init__(tl.t); s.r, s.k, s.i, s.nxt = r, r['key'], i, nxt; s.col = r['hue']
        s.tune = LI.level(LI.tune(s.k)); s.playsnd = LI.level(LI.play(s.k))
        s.tin = tl.t + .1; tl.clip(sfx_whoosh(), at=s.tin, vol=.5, kind='sfx')
        for b in range(3): tl.clip(real('e_boing1', .45 - b * .1), at=s.tin + .55 + b * .32, kind='sfx')
        tl.wait(.6); s.tsay_in = tl.clip(V(f'in{i % 3}'), .3)
        s.tlisten = tl.clip(V(f'listen{i % 3}'), .2)
        tl.wait(.3); s.hint = LI.muffled(LI.tune(s.k)); s.tmuf = tl.clip(s.hint, .5, kind='inst')     # the sound from inside the egg, twice (music stops)
        if i == 0: tl.clip(V('tap'), .5)
        s.tnums = []; c0 = tl.t
        for j in range(3):
            t = c0 + j * 1.0; tl.clip(V(f'n{j + 1}'), at=t); s.tnums.append(t)
            tl.clip(real('e_crack2', .35 + .1 * j, .5), at=t + .45, kind='sfx')
        tl.t = c0 + 3.0
        s.tcrack = tl.clip(V('crack'), .1); tl.clip(real('e_crack1', .6, 1.2), at=s.tcrack, kind='sfx'); tl.clip(sfx_pop(), at=s.tcrack + .25, vol=.6, kind='sfx')
        s.ttune = s.tcrack + .45; tl.clip(s.tune, at=s.ttune, kind='inst')
        tl.clip(real('sparkle', .3), at=s.ttune, kind='sfx')
        tl.t = s.ttune + len(s.tune) / SR * .75
        s.trev = tl.clip(V(f'{s.k}_rev'), .6)
        s.tword = tl.clip(V(f'{s.k}_w'), 1.1); tl.clip(real('sparkle', .3), at=s.tword, kind='sfx')
        s.tsay = tl.clip(V(f'{s.k}_say'), 1.2)
        s.tact = tl.clip(V(f'{s.k}_act'), .25)
        s.tplay = tl.t; tl.clip(s.playsnd, at=s.tplay, kind='inst'); tl.t = s.tplay + len(s.playsnd) / SR * .85
        s.tgood = tl.clip(V(f'good{i % 4}'), .2)
        tl.clip(real(['cheer_applause', 'high_cheer', 'applause_small', 'clap_rhythm'][i % 4], .4, 1.6, .5), at=s.tgood, kind='sfx')
        s.tnext = tl.t
        if nxt: tl.clip(real('e_boing2', .4), at=s.tnext + .2, kind='sfx')
        tl.wait(1.4); s.t1 = tl.t

    def draw(s, fr, t):
        T = t + s.t0; fr[:] = STAGE
        # egg: roll in, wobble while listening, crack grows with each count
        if T < s.tcrack:
            if T < s.tin + .9:
                u = min(1, (T - s.tin) / .55); x = 2150 + (EX - 2150) * ease(u); hop = abs(math.sin((T - s.tin) * 10)) * 60 * max(0, 1 - (T - s.tin) / .9)
                ang = -360 * (1 - ease(u)); y = EY - hop
            else:
                x, y = EX, EY; ang = 0
                if s.tmuf <= T < s.tnums[0]: ang = 7 * math.sin(T * 14)              # rattling: something inside!
                for j, tn in enumerate(s.tnums):
                    if 0 <= T - tn < .3: ang = 10 * math.sin((T - tn) * 40) * (1 - (T - tn) / .3)
            frac = sum(1 for tn in s.tnums if T >= tn + .45) / 3
            e = egg_cracked(s.col, frac); blend(fr, rot(e, ang, pivot_top=False), x, y)
            if s.tmuf <= T < s.tnums[0]: notes(fr, T, s.tmuf, len(s.hint) / SR, EX, EY - 120, s.i, n=8, size=48)
        else:
            e = T - s.tcrack; top, bot = egg_halves(s.col); hh = top.shape[0]
            # instrument rises out of the egg
            u = back(min(1, (e - .15) / .5)) if e > .15 else 0
            ih = 340 * max(u, 0.01); dance = 0
            if s.tplay <= T < s.tgood: dance = math.sin((T - s.tplay) * 9)
            if u > 0:
                spr = item(s.k, max(ih, 8)); iy = EY + 70 - 60 * min(u, 1.05) - abs(dance) * 20
                if s.ttune <= T < s.trev + .5 or s.tplay <= T < s.tgood: spr = scl(spr, 1 + .05 * math.sin(T * 16))
                blend(fr, rot(spr, 6 * dance, pivot_top=False), EX, iy)
            # shell halves
            bo = min(1, max(0, (e - .6) / .6))
            if bo < 1: blend(fr, bot, EX, EY + 60 * bo, 1 - bo)
            if e < 1.4:
                v = e / 1.4; blend(fr, rot(top, -200 * v, pivot_top=False), EX - 520 * v, EY - 90 - 600 * v + 900 * v * v, 1 - v * .6)
            sunburst(fr, e - .2, EX, EY - 100)
            notes(fr, T, s.ttune, len(s.tune) / SR, EX, EY - 60, 10 + s.i, n=8)
            notes(fr, T, s.tplay, len(s.playsnd) / SR, EX, EY - 60, 20 + s.i, n=10, spread=600)
            confetti(fr, e - .2, 50 + s.i, EX, 60)
        # counting numbers
        cur = max([j for j, x in enumerate(s.tnums) if T >= x], default=-1)
        if cur >= 0 and T < s.tcrack + .2:
            sc = pop(T, s.tnums[cur], .3); blend(fr, scl(R.circle_spr(70, NUMCOL[cur * 3], str(cur + 1)), sc), EX + 340, 330)
        if s.tcrack <= T < s.tcrack + .9:
            blend(fr, scl(fword_spr('CRACK!', 130, 2), back(min(1, (T - s.tcrack) / .3))), EX, 165)
        # word frame (user frame + icon + word)
        if s.tword <= T < s.tact + .3:
            ts = pop(T, s.tword); al = 1.0
            if T >= s.tact: al = 1 - (T - s.tact) / .3
            if s.tsay <= T < s.tact: ts *= 1 + .04 * math.sin(T * 9)
            party_frame(fr, PFRAMES[(s.i + 1) % len(PFRAMES)], s.r['word'], s.k, s.i, EX, 205, 620, ts, al)
        # pills
        if s.tsay <= T < s.tact: blend(fr, pill_spr('Say it with me!', 52, bg=(102, 187, 106, 245), fg=(255, 255, 255), pad=(30, 14)), EX, 1030)
        if s.tact <= T < s.tgood: blend(fr, pillc(s.r['pill'], (46, 125, 50), 56), EX, 1030)
        if s.tgood <= T < s.tnext + .1: blend(fr, pillc(['Great job!', 'Awesome!', 'Well done!', 'Super!'][s.i % 4], (200, 40, 40), 56), EX, 1030)
        # open loop: the next egg peeks in from the right
        if s.nxt and T >= s.tnext:
            u = ease((T - s.tnext) / .5); e2 = egg_spr(s.nxt)
            blend(fr, rot(scl(e2, .6), 12 * math.sin(T * 9), pivot_top=False), 2050 - 300 * u, 760)
            blend(fr, text_spr('?', 140, color=(255, 214, 0), sw=12), 1640, 470 + 10 * math.sin(T * 3), u)
        # Lulo
        if T < s.tlisten: lk = 'hi'
        elif T < s.tnums[0]: lk = 'think'
        elif T < s.tcrack: lk = 'excited'
        elif T < s.trev: lk = 'wow'
        elif T < s.tact: lk = 'cheer'
        elif T < s.tgood: lk = 'party'
        else: lk = 'thumbs_up'
        lx = 290 + (20 * math.sin(T * 10) if s.tplay <= T < s.tgood else 0)
        lulo_draw(fr, t, lk, lx, 720, 430)
        if s.tlisten <= T < s.tnums[0] - .1:
            bs = speech_bubble('Listen!', (66, 165, 245), 60, tail='left'); blend(fr, bs, 520, 360 + 5 * math.sin(T * 5))
        blend(fr, pill_spr(f'Egg {s.i + 1}/15', 44, bg=(255, 241, 118, 245), fg=(170, 30, 30)), 160, 120)
        zoom_punch(fr, T - s.tcrack, .05)

class ColdOpen(R.Scene):
    """frame 1 = thumbnail-like: three eggs on the stage, big SURPRISE EGGS! title"""
    def __init__(s, tl, cols):
        super().__init__(tl.t); s.cols = cols
        tl.clip(real('p_horn', .35), at=tl.t + .1, kind='sfx')
        s.l0 = tl.clip(V('cold0'), .4); s.l1 = tl.clip(V('cold1'), .4); s.l2 = tl.clip(V('tease'), .4); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = STAGE
        for j, c in enumerate(s.cols[:3]):
            x = 960 + (j - 1) * 330; ang = 8 * math.sin(T * 6 + j * 2)
            blend(fr, rot(scl(egg_spr(c), .82 if j != 1 else 1.0), ang, pivot_top=False), x, 610 + (0 if j == 1 else 40) - abs(math.sin(T * 3 + j)) * 25)
        blend(fr, rot(fword_spr('SURPRISE EGGS!', 140, 1), 2 * math.sin(T * 2), pivot_top=False), 960, 180)
        notes(fr, T, s.t0, 6, 960, 520, 3, n=8, spread=900)
        lulo_draw(fr, t, 'excited', 260, 730, 420)
        blend(fr, pillc('Musical Instruments', (142, 36, 170), 60), 1500, 1015)

class QuizIntro(R.Scene):
    def __init__(s, tl):
        super().__init__(tl.t); tl.clip(sfx_whoosh(), at=tl.t, vol=.5, kind='sfx'); s.l = tl.clip(V('quiz0'), .5); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = STAGE
        blend(fr, scl(fword_spr('GUESS THE SOUND!', 130, 3), back(min(1, t / .4))), 960, 250)
        blend(fr, rot(egg_spr(0), 8 * math.sin(T * 7), pivot_top=False), 960, 620)
        lulo_draw(fr, t, 'think', 290, 720, 430)

class QuizRound(R.Scene):
    """the egg plays a sound (music off) -> count 1, 2, 3 -> pop! the instrument -> its name"""
    def __init__(s, tl, key, word, i, hue):
        super().__init__(tl.t); s.k, s.word, s.i, s.hue = key, word, i, hue
        s.hint = LI.muffled(LI.tune(key), times=1); s.tune = LI.level(LI.tune(key))
        tl.clip(real('e_boing1', .4), at=tl.t + .1, kind='sfx'); tl.wait(.5)
        s.th = tl.clip(s.hint, .3, kind='inst')
        s.tnums = []; c0 = tl.t
        for j in range(3):
            t = c0 + j * 1.0; tl.clip(V(f'n{j + 1}'), at=t); s.tnums.append(t)
        tl.t = c0 + 3.0; s.tpop = tl.t; tl.clip(sfx_pop(), at=s.tpop, vol=.7, kind='sfx'); tl.clip(real('sparkle', .3), at=s.tpop, kind='sfx')
        s.tw = tl.clip(V(f'{key}_w'), .4); s.ttune = tl.t; tl.clip(s.tune, at=s.ttune, kind='inst'); tl.t += len(s.tune) / SR * .6
        tl.wait(.3); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = STAGE
        if T < s.tpop:
            ang = 8 * math.sin(T * 14) if T >= s.th else 0
            blend(fr, rot(egg_spr(s.hue), ang, pivot_top=False), EX, EY)
            notes(fr, T, s.th, len(s.hint) / SR, EX, EY - 120, 30 + s.i, n=6, size=46)
            cur = max([j for j, x in enumerate(s.tnums) if T >= x], default=-1)
            if cur >= 0: blend(fr, scl(R.circle_spr(70, NUMCOL[cur * 3], str(cur + 1)), pop(T, s.tnums[cur], .3)), EX + 340, 330)
        else:
            e = T - s.tpop; u = back(min(1, e / .4))
            sunburst(fr, e, EX, EY - 40); confetti(fr, e, 80 + s.i, EX, 50)
            blend(fr, scl(item(s.k, 340), max(u, .02)), EX, EY + 10)
            if T >= s.tw: blend(fr, scl(fword_spr(s.word, 140, s.i), back(min(1, (T - s.tw) / .3))), EX, 180)
            notes(fr, T, s.ttune, len(s.tune) / SR, EX, EY - 60, 50 + s.i, n=6)
        lulo_draw(fr, t, 'think' if T < s.tpop else 'wow', 290, 720, 430)
        blend(fr, pill_spr(f'Guess {s.i + 1}/15', 44, bg=(129, 212, 250, 245), fg=(20, 60, 120)), 190, 120)

class Finale(R.Scene):
    """all the instruments found play together"""
    def __init__(s, tl, rounds):
        super().__init__(tl.t); s.keys = [r['key'] for r in rounds]
        mix = None
        for k in s.keys:
            p = LI.play(k); mix = p if mix is None else (np.pad(mix, (0, max(0, len(p) - len(mix)))) + np.pad(p, (0, max(0, len(mix) - len(p)))))
        mix = mix / (np.max(np.abs(mix)) + 1e-9) * .9
        s.tintro = tl.clip(V('band0'), .3)
        s.tband = tl.t + .2; tl.clip(mix, at=s.tband, kind='inst'); tl.wait(.2 + len(mix) / SR * .85)
        s.tend = tl.clip(V('end0'), .3); tl.clip(real('cheer_applause', .45, 2.5, .6), at=s.tend, kind='sfx'); tl.wait(1.2); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = STAGE; n = len(s.keys)
        for j, k in enumerate(s.keys):
            if n <= 3: x = 960 + (j - (n - 1) / 2) * 380; y = 600; hh = 300
            elif n <= 6: x = 640 + (j % 3) * 480; y = 430 if j < 3 else 690; hh = 230   # two rows of three
            else: x = 640 + (j % 5) * 265; y = 300 + (j // 5) * 235; hh = 175            # three rows of five
            bob = abs(math.sin(T * 6 + j)) * 30
            blend(fr, rot(item(k, hh), 5 * math.sin(T * 5 + j), pivot_top=False), x, y - bob)
        notes(fr, T, s.tband, 4, 1120, 520, 77, n=16, spread=1200)
        lulo_draw(fr, t, 'party', 260, 730, 400)
        if T >= s.tend: blend(fr, pillc('See you next time!', (46, 125, 50), 60), 1120, 1010)
        confetti(fr, T - s.tend, 9, 960, 80)

def build(T):
    global STAGE
    STAGE = make_stage()
    rounds = T.ROUNDS
    if os.environ.get('EGG_DEMO'): rounds = rounds[:int(os.environ['EGG_DEMO'])]
    for vd in ('voice_egg', 'voice_peek'):
        for f in os.listdir(vd):
            if f.endswith('.wav') and f[:-4] not in R.VOICE: R.VOICE[f[:-4]] = sf.read(f'{vd}/{f}')[0].astype(np.float32)
    for f in os.listdir(f'{ROOT}/assets/instr_hd'): SPR['I_' + f[:-4]] = load_rgba(f'{ROOT}/assets/instr_hd/{f}')
    for kf in PFRAMES: SPR['FR_' + kf] = load_rgba(f'{ROOT}/assets/frames/{kf}.png')
    for d_ in ('lulo', 'lulo2'):
        for f in os.listdir(f'{ROOT}/assets/{d_}'): SPR['L_' + f[:-4]] = load_rgba(f'{ROOT}/assets/{d_}/{f}')
    tl = TL(); tl.chapters = [(0, 'Surprise Eggs!')]
    tl.scenes.append(ColdOpen(tl, [r['hue'] for r in T.ROUNDS]))
    for i, r in enumerate(rounds):
        nxt = rounds[i + 1]['hue'] if i + 1 < len(rounds) else None
        tl.chapters.append((tl.t, r['word'])); tl.scenes.append(Round(tl, r, i, nxt))
    if not os.environ.get('EGG_DEMO'):
        words = {r['key']: r['word'] for r in T.ROUNDS}; hues = {r['key']: r['hue'] for r in T.ROUNDS}
        tl.chapters.append((tl.t, 'Guess the sound!')); tl.scenes.append(QuizIntro(tl))
        for i, k in enumerate(T.QUIZ): tl.scenes.append(QuizRound(tl, k, words[k], i, (hues[k] + 30) % 180))
    tl.chapters.append((tl.t, 'Music show!')); tl.scenes.append(Finale(tl, rounds))
    return tl

class _M: DAY = 31; MUSIC = 'party'; MUSIC_VOL = 0.30
if __name__ == '__main__':
    T = importlib.import_module(sys.argv[1]); out = sys.argv[2]; tl = build(T); R.CUR_T = _M
    print('duration', round(tl.t, 1)); [print(f'{int(c)//60}:{int(c)%60:02d} {nm}') for c, nm in tl.chapters]
    if len(sys.argv) > 3 and sys.argv[3] == '--preview':
        R.render(tl, out, [float(x) for x in sys.argv[4].split(',')])
    else:
        R.mix(tl, out + '.wav', 31); R.render(tl, out)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.video.mp4', '-i', out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + '_1080p.mp4'], check=True)
        print('done')
