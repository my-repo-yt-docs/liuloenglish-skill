"""Peekaboo Jungle – animals hide behind a bush / rock / bamboo and pop out. LULO_FPS=60 python3 peek.py topics.peek_story out/name [--preview t,t]"""
import sys, os, math, subprocess, importlib
import numpy as np, cv2, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import sprite, blend, pop, word_spr, pill_spr, text_spr, lulo_draw, TL, V, SPR, load_rgba, ROOT, W, H
from lib_audio import *
from story2 import rot, alive, real, silhouette, heart_spr
from farm import animal, bubble, farm_bg, item
from farm2 import confetti, sunburst, zoom_punch, pillc

def ease(u): u = max(0., min(1., u)); return u * u * (3 - 2 * u)
def back(u):  # overshoot ease-out
    u = max(0., min(1., u)); c = 1.70158; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2

def rock_spr(w=680, h=440):
    """cartoon boulder: grey blob, dark outline, highlight, moss"""
    S = 2; img = np.zeros((h * S, w * S, 4), np.uint8)
    pts = []
    for i in range(36):
        a = 2 * math.pi * i / 36; r = 1 + .06 * math.sin(3 * a) + .04 * math.sin(5 * a + 1)
        x = w * S / 2 + math.cos(a) * w * S * .46 * r; y = h * S * .58 - math.sin(a) * h * S * .52 * r
        pts.append((x, min(y, h * S * .97)))
    pts = np.array(pts, np.int32)
    cv2.fillPoly(img, [pts], (128, 132, 138, 255), cv2.LINE_AA)
    sh = img.copy(); cv2.fillPoly(sh, [(pts * [1, 1] + [0, int(h * S * .18)]).astype(np.int32)], (98, 102, 108, 255), cv2.LINE_AA)
    m = img[..., 3:] > 0; img[..., :3] = np.where(m & (sh[..., 3:] > 0), (img[..., :3] * .55 + sh[..., :3] * .45).astype(np.uint8), img[..., :3])
    cv2.ellipse(img, (int(w * S * .36), int(h * S * .32)), (int(w * S * .14), int(h * S * .07)), -15, 0, 360, (190, 194, 200, 255), -1, cv2.LINE_AA)
    for cx, cy, r in [(.28, .18, .09), (.4, .13, .1), (.52, .16, .08), (.62, .2, .07)]:
        cv2.circle(img, (int(w * S * cx), int(h * S * cy)), int(w * S * r * .6), (60, 160, 80, 255), -1, cv2.LINE_AA)
    g = np.linspace(1.12, .72, h * S)[:, None, None]; img[..., :3] = np.clip(img[..., :3] * g, 0, 255).astype(np.uint8)
    cv2.polylines(img, [pts], True, (40, 45, 55, 255), 9, cv2.LINE_AA)
    return cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)

from frames import IMG_FRAMES
FRAME_ORDER = ['notebook_pencil', 'book_open', 'sticky_pink', 'tv_red', 'cloud_sky', 'wood_sign', 'chalkboard']
def framed_word(fr, kind, word, ci, cx, cy, fw=660, sc=1.0):
    """one of the user's frame images, small, with the word fitted in its safe box"""
    if sc <= .01: return
    f = SPR['FR_' + kind]; k = fw * sc / f.shape[1]; fs = cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    blend(fr, fs, cx, cy)
    x0, y0, x1, y1 = IMG_FRAMES[kind]; bw, bh = (x1 - x0) * k, (y1 - y0) * k
    bx = cx - fs.shape[1] / 2 + (x0 + x1) / 2 * k; byy = cy - fs.shape[0] / 2 + (y0 + y1) / 2 * k
    ws = word_spr(word, 170, ci); z = min(bw * .88 / ws.shape[1], bh * .8 / ws.shape[0]); ws = cv2.resize(ws, None, fx=z, fy=z, interpolation=cv2.INTER_AREA)
    blend(fr, ws, bx, byy)

DECO = {'jungle': ['D_butterfly', 'D_dragonfly', 'D_toucan', 'D_bee'], 'jungle2': ['D_butterfly', 'D_hummingbird', 'D_ladybug', 'D_toucan'],
        'meadow': ['D_butterfly', 'D_ladybug', 'D_sparrow', 'D_bee'], 'lotus': ['D_dragonfly', 'D_kingfisher', 'D_butterfly'],
        'night': ['D_firefly', 'D_moth', 'D_firefly']}
def ambient(fr, bgname, T, seed=0):
    """little icons from the earlier topic sheets fluttering across the scene"""
    for j, key in enumerate(DECO.get(bgname, DECO['jungle'])[:3]):
        rng = np.random.default_rng(seed * 7 + j); per = rng.uniform(9, 14); ph = ((T + rng.uniform(0, per)) % per) / per
        d = 1 if j % 2 == 0 else -1; x = (-150 + ph * (W + 300)) if d > 0 else (W + 150 - ph * (W + 300))
        y = rng.uniform(120, 520) + 45 * math.sin(T * rng.uniform(2, 3.5) + j) + 18 * math.sin(T * 9 + j)
        h = rng.uniform(85, 115) * (1 + .08 * math.sin(T * 14 + j))     # wing flap
        spr = sprite(key, h)
        if d < 0: spr = spr[:, ::-1]
        blend(fr, rot(spr, 10 * math.sin(T * 3 + j), pivot_top=False), x, y)

PROP_H = {'bush': 430, 'rock': 430, 'bamboo': 560, 'hay': 400, 'log': 300, 'water': 300}
def prop(kind, h=None):
    h = h or PROP_H[kind]
    if kind in ('rock', 'log', 'water'): return sprite('P_' + kind, h)
    return sprite({'bush': 'F_grass', 'bamboo': 'F_bamboo', 'hay': 'F_hay'}[kind], h)

def log_spr(w=760, h=300):
    S = 2; W_, H_ = w * S, h * S; img = np.zeros((H_, W_, 4), np.uint8)
    top, bot, x0, x1 = int(H_ * .18), int(H_ * .9), int(W_ * .08), int(W_ * .86)
    cv2.rectangle(img, (x0, top), (x1, bot), (40, 85, 140, 255), -1)
    cv2.ellipse(img, (x0, (top + bot) // 2), (int(W_ * .07), (bot - top) // 2), 0, 90, 270, (40, 85, 140, 255), -1, cv2.LINE_AA)
    for i in range(7):   # bark lines
        y = top + (bot - top) * (i + .5) / 7; cv2.line(img, (x0 + 30, int(y)), (x1 - 40, int(y + 6 * math.sin(i))), (25, 60, 105, 255), 7, cv2.LINE_AA)
    g = np.linspace(1.25, .8, H_)[:, None, None]; img[..., :3] = np.clip(img[..., :3] * g, 0, 255).astype(np.uint8)
    cx, cy, rx, ry = x1, (top + bot) // 2, int(W_ * .08), (bot - top) // 2
    cv2.ellipse(img, (cx, cy), (rx, ry), 0, 0, 360, (120, 185, 230, 255), -1, cv2.LINE_AA)
    for k in (.75, .5, .25): cv2.ellipse(img, (cx, cy), (int(rx * k), int(ry * k)), 0, 0, 360, (70, 130, 185, 255), 6, cv2.LINE_AA)
    cv2.ellipse(img, (cx, cy), (rx, ry), 0, 0, 360, (20, 40, 70, 255), 10, cv2.LINE_AA)
    cnt = np.array([[x0, top], [x1, top], [x1, bot], [x0, bot]], np.int32)
    cv2.line(img, (x0, top), (x1, top), (20, 40, 70, 255), 10, cv2.LINE_AA); cv2.line(img, (x0, bot), (x1, bot), (20, 40, 70, 255), 10, cv2.LINE_AA)
    cv2.ellipse(img, (x0, cy), (int(W_ * .07), ry), 0, 90, 270, (20, 40, 70, 255), 10, cv2.LINE_AA)
    for lx in (.3, .55): cv2.circle(img, (int(W_ * lx), top + 8), 26, (60, 165, 90, 255), -1, cv2.LINE_AA)
    return cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)

def water_spr(w=900, h=300):
    S = 2; W_, H_ = w * S, h * S; img = np.zeros((H_, W_, 4), np.uint8)
    c = (W_ // 2, int(H_ * .55)); ax = (int(W_ * .48), int(H_ * .42))
    cv2.ellipse(img, c, ax, 0, 0, 360, (225, 175, 80, 255), -1, cv2.LINE_AA)
    cv2.ellipse(img, (c[0], c[1] + 20), (ax[0] - 40, ax[1] - 30), 0, 0, 360, (240, 150, 40, 255), -1, cv2.LINE_AA)
    for k, yy in ((.7, -.1), (.45, .15), (.85, .3)):
        cv2.ellipse(img, (c[0] + int((k - .6) * W_ * .3), c[1] + int(yy * ax[1])), (int(ax[0] * k * .5), 10), 0, 200, 340, (255, 235, 200, 255), 6, cv2.LINE_AA)
    for px, py in ((.18, .62), (.8, .5), (.72, .8)):
        cv2.ellipse(img, (int(W_ * px), int(H_ * py)), (70, 36), 0, 25, 340, (80, 170, 70, 255), -1, cv2.LINE_AA)
    cv2.ellipse(img, c, ax, 0, 0, 360, (150, 110, 40, 255), 10, cv2.LINE_AA)
    return cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)

def shake_rot(spr, T, t0, dur=.6, amp=6):
    e = T - t0
    if 0 <= e < dur: return rot(spr, amp * math.sin(e * 45) * (1 - e / dur), pivot_top=False)
    return spr

class Round(R.Scene):
    PX, PY = 1180, 800      # prop centre
    def __init__(s, tl, r, n, tot, first=False):
        super().__init__(tl.t); s.r, s.k, s.n, s.tot = r, r['key'], n, tot; s.bg = farm_bg(r['bg'])
        s.ah = 560 if s.k != 'giraffe' else 640
        tl.clip(real('rustle', .7), at=tl.t + .1, kind='sfx'); s.trust = tl.t + .1
        if first: tl.clip(V('hide'), .3)
        else: tl.wait(.6)
        s.tpeek = tl.t; tl.clip(real('rustle', .6), at=tl.t, kind='sfx'); tl.clip(real('blink_squeak', .5), at=tl.t + .25, kind='sfx')
        tl.wait(.5); tl.clip(V(f"{s.k}_clue"), 0)
        s.tready = tl.clip(V('ready'), .3); rd = len(R.VOICE['ready']) / SR
        s.tnums = [s.tready + rd * f for f in (.35, .58, .8)]
        for x in s.tnums: tl.clip(sfx_tick(), at=x, vol=.5, kind='sfx')
        tl.wait(.15)
        s.tboo = tl.clip(V('boo'), 0) - 0.0
        tl.clip(real('pop_cork', .6) if 'pop_cork' in os.listdir(f'{ROOT}/assets/sfx_real') else sfx_pop(), at=s.tboo, kind='sfx')
        tl.clip(real('kids_woah', .5, 1.5, .4), at=s.tboo + .25, kind='sfx')
        if r['spot'] == 'water': tl.clip(real('splash', .8), at=s.tboo + .05, kind='sfx')
        if r['sound']: tl.clip(animal(r['sound'], .9, 1.6), at=s.tboo + .45, kind='sfx'); s.tcall = s.tboo + .45
        else: tl.clip(real('giggle_duo', .5), at=s.tboo + .45, kind='sfx'); s.tcall = s.tboo + .45
        tl.wait(1.0)
        s.trev = tl.clip(V(f"{s.k}_rev"), .3)
        s.textra = tl.clip(V(f"{s.k}_extra"), .4) if r.get('extra') else None
        if s.textra: tl.clip(real('giggle_duo', .4), at=tl.t - .2, kind='sfx')
        s.tword = tl.clip(V(f"{s.k}_w"), 1.1); tl.clip(real('sparkle', .35), at=s.tword, kind='sfx')
        s.tsay = tl.clip(V(f"{s.k}_say"), 1.3)
        s.mini = r.get('mini', 'loud'); s.tl1 = s.tl2 = s.tself = None
        if s.mini == 'loud':
            s.tml1 = tl.clip(V('say_loud'), 1.2); s.tl1 = tl.clip(V(f"{s.k}_loud"), .25); tl.clip(real('boing', .35), at=s.tl1, kind='sfx')
            s.tml2 = tl.clip(V('whisper'), 1.1); s.tl2 = tl.clip(V(f"{s.k}_whisp"), .3); tl.clip(real('twinkle', .25), at=s.tl2, kind='sfx')
        else:
            s.tself = tl.clip(V(f"{s.k}_self"), 1.2); tl.clip(real('blink_squeak', .35), at=s.tself - .1, kind='sfx')
        s.tchant = tl.clip(V(f"{s.k}_act"), 1.2)          # movement line
        s.tact_call = tl.t + .05
        if r['sound']: tl.clip(animal(r['sound'], .8, 1.4), at=s.tact_call, kind='sfx')
        else: tl.clip(real('giggle_duo', .4), at=s.tact_call, kind='sfx')
        tl.wait(1.3)
        s.ttriple = s.tl1 or s.tself
        s.tturn = tl.clip(V('turn'), .6); tl.wait(1.2)
        s.tboo2 = tl.clip(V(f"{s.k}_boo"), 0); tl.clip(sfx_pop(), at=s.tboo2, vol=.6, kind='sfx')
        s.tgood = tl.clip(V(f'good{n % 4}'), .5)
        tl.clip(real(['cheer_applause', 'applause_small', 'high_cheer', 'clap_rhythm'][n % 4], .45, 2.0, .5), at=s.tgood, kind='sfx')
        s.tbye = 1e9; tl.wait(.6); s.t1 = tl.t

    def animal_pos(s, T):
        """returns (sprite key, x, y, in_front, scale) for the animal at time T"""
        k, pk = s.k, s.r['peek']
        if T < s.tpeek: return None
        if T < s.tboo:   # peeking from behind the prop
            u = ease((T - s.tpeek) / .5); wig = 6 * math.sin(T * 6)
            if pk == 'top': d = s.r.get('depth', 150); return (k, s.PX, s.PY + d - 150 * u + wig, False, 1.0)
            if pk == 'side': return (k, s.PX + 130 + 70 * u + wig, s.PY - 40, False, 1.0)
            return (k, s.PX + wig, s.PY - 90 - 40 * u, False, 1.0)       # tall: head over the bamboo
        e = T - s.tboo; u = back(e / .45)
        call = (s.tcall <= T < s.tcall + 1.5) or (s.tact_call <= T < s.tact_call + 1.3)
        key = k + '_call' if call and ('I_' + k + '_call') in SPR else k
        x = s.PX + 40 * u; y = s.PY - 100 - 120 * math.sin(math.pi * min(1, e / .45)) + 30 * u
        if T >= s.tword: x = s.PX - 250 * ease((T - s.tword) / .5)
        return (key, x, y, True, 1.0 + .06 * (call and e < .6))

    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg; ambient(fr, s.r['bg'], T, s.n)
        learn = T >= s.tword; pk = s.r['peek']
        ps = pop(T - s.t0, 0, .4)
        pr = prop(s.r['spot']); pr = cv2.resize(pr, None, fx=max(ps, .01), fy=max(ps, .01))
        for t0 in (s.trust, s.tpeek, s.tboo): pr = shake_rot(pr, T, t0)
        ap = s.animal_pos(T)
        prop_alpha = 1.0 if T < s.tboo else max(.0, 1 - (T - s.tboo) / .35)
        prop_y = s.PY + (0 if T < s.tboo else 260 * ease((T - s.tboo) / .35))
        if ap and not ap[3]:
            spr, off = alive(item(ap[0], s.ah * ap[4]), T, amp=.02)
            cut = int(prop_y + PROP_H[s.r['spot']] * (-.05 if s.r['spot'] == 'water' else .40) - (ap[2] + off - spr.shape[0] / 2))   # hide everything below the prop's base
            if 0 < cut < spr.shape[0]: spr = spr.copy(); spr[cut:, :, 3] = 0
            blend(fr, spr, ap[1], ap[2] + off)
        if prop_alpha > 0: blend(fr, pr, s.PX, prop_y, prop_alpha)
        if ap and ap[3]:
            spr, off = alive(item(ap[0], s.ah * ap[4]), T, amp=.03, speed=3 if T < s.tword else 2)
            blend(fr, spr, ap[1], ap[2] + off)
            by = 230 if T < s.tword else 560          # below the word card once it is on screen
            if s.tcall <= T < s.tcall + 1.4 or s.tact_call <= T < s.tact_call + 1.3: blend(fr, bubble(s.r['bubble'], 90), ap[1] + 330, by + 6 * math.sin(T * 9))
            if s.tself and s.tself <= T < s.tself + 1.8: blend(fr, bubble(f"I'm {'an' if s.r['word'][0] in 'AEIOU' else 'a'} {s.r['word'].lower()}!", 76), ap[1] + 340, by + 6 * math.sin(T * 7))
        # Peekaboo burst
        if s.tboo <= T < s.tboo + 1.2:
            sc = back((T - s.tboo) / .3); a = 1 - max(0, (T - s.tboo - .8) / .4)
            blend(fr, cv2.resize(word_spr('Peekaboo!', 150, s.n + 2), None, fx=max(sc, .01), fy=max(sc, .01)), 960, 170, a)
        if s.tready <= T < s.tboo:
            for j, x in enumerate(s.tnums):
                if T >= x:
                    sc = pop(T - x, 0, .25); blend(fr, cv2.resize(R.circle_spr(70, [(239, 83, 80), (255, 167, 38), (102, 187, 106)][j], str(j + 1)), None, fx=max(sc, .01), fy=max(sc, .01)), 720 + j * 240, 180)
        if T < s.tready:
            q = 'Who is hiding?'
            blend(fr, pillc(q), 960, 80)
            blend(fr, text_spr('?', 170, color=(255, 152, 0), sw=12), s.PX + 360, 330 + 10 * math.sin(T * 3))
        if learn:
            ts = pop(T - s.tword, 0)
            if s.tl1 and s.tl1 <= T < s.tml2: ts *= 1.13 + .03 * math.sin(T * 30)
            elif s.tl2 and s.tml2 <= T < s.tchant: ts *= .72
            framed_word(fr, FRAME_ORDER[s.n % len(FRAME_ORDER)], s.r['word'], s.n, 1470, 250, 680, ts)
            if s.tsay <= T < (s.ttriple or s.tchant): blend(fr, pill_spr('Say it with me!', 52, bg=(102, 187, 106, 245), fg=(255, 255, 255), pad=(30, 14)), 1180, 980)
            w = s.r['word']
            if s.tl1 and s.tml1 <= T < s.tml2: blend(fr, pillc('Say it LOUD!', (200, 40, 40), 70), 1180, 980)
            if s.tl2 and s.tml2 <= T < s.tchant: blend(fr, pillc('Shh... whisper...', (90, 70, 160), 54), 1180, 980)
            if s.tchant <= T < s.tturn: blend(fr, pillc(ACT[s.k].split('!')[0] + '!', (46, 125, 50), 62), 1180, 980)
            if s.tturn <= T < s.tgood: blend(fr, pillc('Your turn! Cover your eyes...' if T < s.tboo2 else f'Peekaboo, {w.lower()}!', (46, 125, 50), 64), 1180, 980)
            if s.tgood <= T < s.tbye: blend(fr, pillc(['Great job!', 'Awesome!', 'Well done!', 'Super!'][s.n % 4], (200, 40, 40), 64), 1180, 980)
            if s.tbye <= T: blend(fr, pillc(f'Bye bye, {w.lower()}!', (46, 125, 50), 64), 1180, 980)
            if s.tboo2 <= T < s.tboo2 + 1.5:
                for j in range(5):
                    ph = (T - s.tboo2) * .9 + j / 5; blend(fr, heart_spr(44 + 30 * (ph % 1)), 1050 + j * 120, 700 - (ph % 1) * 200, 1 - ph % 1)
        # Lulo
        if T < s.tpeek: lk = 'peek'
        elif T < s.tready: lk = 'think2'
        elif T < s.tboo: lk = 'excited'
        elif T < s.trev: lk = 'shock2'
        elif s.textra and T < s.tword: lk = 'laugh'
        elif T < (s.ttriple or s.tchant): lk = 'cheer'
        elif s.tl2 and s.tml2 <= T < s.tchant: lk = 'shy'
        elif T < s.tchant: lk = 'excited'
        elif T < s.tturn: lk = 'hi'
        elif T < s.tboo2: lk = 'shy'
        elif T < s.tgood: lk = 'wow'
        elif T < s.tbye: lk = 'thumbs_up'
        else: lk = 'hi'
        lx = 300 + (22 * math.sin(T * 12) if s.tchant <= T < s.tturn else 0)
        lulo_draw(fr, t, lk, lx, 680, 480)
        confetti(fr, T - s.tboo - .5, 40 + s.n, s.PX); confetti(fr, T - s.tgood, 60 + s.n, 400, 50)
        sunburst(fr, T - s.tboo, s.PX, s.PY - 150)
        zoom_punch(fr, T - s.tboo, .05)
        gs = pill_spr(f'Found {s.n + (1 if T >= s.tboo + .5 else 0)}/{s.tot}', 44, bg=(255, 241, 118, 245), fg=(170, 30, 30)); blend(fr, gs, 170 if learn else 1720, 62)

class ColdOpen(R.Scene):
    """frame 1 = thumbnail: lion peeking over the bush, big title"""
    def __init__(s, tl, r):
        super().__init__(tl.t); s.bg = farm_bg('jungle'); s.r = r
        tl.clip(real('rustle', .8), at=tl.t, kind='sfx'); tl.clip(animal('lion', .8, 1.6), at=tl.t + .4, kind='sfx')
        s.l0 = tl.clip(V('cold0'), .9); tl.wait(.3); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg
        up = 30 * math.sin(T * 2.2)
        spr, off = alive(item('lion_call' if .4 <= T < 1.8 else 'lion', 560), T, amp=.02); blend(fr, spr, 1180, 690 + up)
        pr = shake_rot(prop('bush', 470), T, 0, .9); blend(fr, pr, 1180, 860)
        sc = 1.0; blend(fr, cv2.resize(word_spr('Peekaboo!', 160, 3), None, fx=max(sc, .01), fy=max(sc, .01)), 960, 120)
        blend(fr, text_spr('?', 200, color=(255, 152, 0), sw=14), 1600, 420 + 10 * math.sin(T * 3))
        lulo_draw(fr, t, 'peek' if T < s.l0 else 'excited', 360, 680, 500)

class Teaser(R.Scene):
    def __init__(s, tl, r, n, tot):
        super().__init__(tl.t); s.r, s.n, s.tot = r, n, tot; s.bg = farm_bg(r['bg'])
        tl.clip(real('rustle', .7), at=tl.t + .1, kind='sfx'); s.tt = tl.clip(V('next'), .4); tl.wait(.2); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg; ambient(fr, s.r['bg'], T, s.n + 50)
        pr = shake_rot(prop(s.r['spot']), T, s.t0 + .1, 1.2, 8); blend(fr, pr, Round.PX, Round.PY, min(1, t / .3))
        blend(fr, pillc('Shh! Someone is hiding!'), 960, 80)
        blend(fr, text_spr('?', 170, color=(255, 152, 0), sw=12), Round.PX + 360, 330 + 10 * math.sin(T * 3))
        lulo_draw(fr, t, 'peek', 300, 680, 480)

class Review(R.Scene):
    def __init__(s, tl, T):
        super().__init__(tl.t); s.bg = farm_bg('jungle'); s.T = T
        tl.clip(real('victory_whoop', .4), at=tl.t, kind='sfx'); s.tr = tl.clip(V('review'), .4); s.ts = []
        for r in T.ROUNDS: s.ts.append(tl.t); tl.clip(real('sparkle', .3), at=tl.t, kind='sfx'); tl.clip(V(f"{r['key']}_w"), .7)
        s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg; cur = max([i for i, x in enumerate(s.ts) if T >= x], default=-1)
        if cur >= 0:
            r = s.T.ROUNDS[cur]; sc = pop(T - s.ts[cur], 0)
            spr, off = alive(item(r['key'], 560 * max(sc, .01)), T, amp=.03); blend(fr, spr, 1150, 620 + off)
            blend(fr, word_spr(r['word'], 170, cur), 1150, 160)
            for j in range(cur): blend(fr, item(s.T.ROUNDS[j]['key'], 105), 80 + j * 118, 1010)
        else: blend(fr, pillc("Let's say them all!", (46, 125, 50), 80), 1100, 300)
        lulo_draw(fr, t, 'cheer' if cur >= 0 else 'excited', 300, 650, 460)

class Outro(R.Scene):
    def __init__(s, tl, T):
        super().__init__(tl.t); s.bg = farm_bg('jungle2'); s.T = T
        tl.clip(real('applause_small', .45), at=tl.t, kind='sfx'); s.e0 = tl.clip(V('end0'), .4); s.e1 = tl.clip(V('end1'), 1.2); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg
        for j, r in enumerate(s.T.ROUNDS):
            x = 170 + (j % 8) * 225; y = 560 + (j // 8) * 300; sc = pop(t, .05 + j * .06)
            spr, off = alive(item(r['key'], 230 * max(sc, .01)), T + j, amp=.04, speed=3); blend(fr, spr, x, y + off - abs(math.sin(T * 4 + j)) * 25)
        lulo_draw(fr, t, 'party', 960, 260, 300)
        blend(fr, pillc('Thank you!' if T < s.e1 else 'Bye bye!', (200, 40, 40), 84), 960, 70)

ACT = {}
def build(T):
    ACT.update(T.ACT)
    if os.environ.get('PEEK_DEMO'): T.ROUNDS = T.ROUNDS[:int(os.environ['PEEK_DEMO'])]
    for f in os.listdir('voice_peek'):
        if f.endswith('.wav'): R.VOICE[f[:-4]] = sf.read(f'voice_peek/{f}')[0].astype(np.float32)
    for f in os.listdir(f'{ROOT}/assets/wild_hd'): SPR['I_' + f[:-4]] = load_rgba(f'{ROOT}/assets/wild_hd/{f}')
    for f in ('grass', 'bamboo'): SPR['F_' + f] = load_rgba(f'{ROOT}/assets/food_hd/{f}.png')
    for kf in FRAME_ORDER: SPR['FR_' + kf] = load_rgba(f'{ROOT}/assets/frames/{kf}.png')
    for grp in ('insects', 'birds'):
        for f in os.listdir(f'{ROOT}/assets/review/{grp}'):
            if f.endswith('.png'): SPR['D_' + f[:-4]] = load_rgba(f'{ROOT}/assets/review/{grp}/{f}')
    SPR['P_rock'] = rock_spr(); SPR['P_log'] = log_spr(); SPR['P_water'] = water_spr()
    SPR['F_hay'] = load_rgba(f'{ROOT}/assets/food_hd/hay.png')
    if 'I_monkey' not in SPR: SPR['I_monkey'] = load_rgba(f'{ROOT}/assets/food_hd/monkey_eat.png')
    for d_ in ('lulo', 'lulo2'):
        for f in os.listdir(f'{ROOT}/assets/{d_}'): SPR['L_' + f[:-4]] = load_rgba(f'{ROOT}/assets/{d_}/{f}')
    tl = TL(); tl.chapters = [(0, 'Peekaboo!')]; n = len(T.ROUNDS)
    tl.scenes.append(ColdOpen(tl, T.ROUNDS[0]))
    for i, r in enumerate(T.ROUNDS):
        if i > 0: tl.scenes.append(Teaser(tl, r, i, n))
        tl.chapters.append((tl.t, r['word'])); tl.scenes.append(Round(tl, r, i, n, first=(i == 0)))
    tl.chapters.append((tl.t, 'Say them all!')); tl.scenes.append(Review(tl, T))
    tl.chapters.append((tl.t, 'Bye bye!')); tl.scenes.append(Outro(tl, T))
    return tl

class _M: DAY = 29; MUSIC = 'none'; MUSIC_VOL = 0.12
if __name__ == '__main__':
    T = importlib.import_module(sys.argv[1]); out = sys.argv[2]; tl = build(T); R.CUR_T = _M
    print('duration', round(tl.t, 1)); [print(f'{int(c)//60}:{int(c)%60:02d} {nm}') for c, nm in tl.chapters]
    if len(sys.argv) > 3 and sys.argv[3] == '--preview':
        R.render(tl, out, [float(x) for x in sys.argv[4].split(',')])
    else:
        R.mix(tl, out + '.wav', 29); R.render(tl, out)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.video.mp4', '-i', out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + '_1080p.mp4'], check=True)
        print('done')
