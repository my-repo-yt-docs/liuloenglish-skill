"""Farm sample (new cold-open structure). python3 farm.py out/name [--preview t,t]"""
import sys, os, math, subprocess
import numpy as np, cv2, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import sprite, blend, pop, word_spr, pill_spr, text_spr, lulo_draw, TL, V, SPR, load_rgba, W, H, ROOT
from lib_audio import *
from story2 import rot, alive, real, silhouette, check_spr

def animal(name, vol=1.0, dur=None):
    a, sr = sf.read(f'{ROOT}/assets/sfx_animals/{name}.wav', dtype='float32')
    if a.ndim > 1: a = a.mean(1)
    if sr != SR: a = np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a).astype(np.float32)
    a = a / (np.abs(a).max() + 1e-9) * .75 * vol
    if dur: a = a[:int(dur * SR)]
    f = int(.12 * SR); a[-f:] *= np.linspace(1, 0, f); return a

def bubble(text, size=110, flip=False):
    sp = pill_spr(text, size, bg=(255, 255, 255, 250), fg=(40, 40, 230), pad=(46, 26))
    h, w = sp.shape[:2]; out = np.zeros((h + 50, w, 4), np.uint8); out[:h] = sp
    x = int(w * (.25 if not flip else .75)); pts = np.array([[x - 28, h - 4], [x + 28, h - 4], [x + (-40 if not flip else 40), h + 46]], np.int32)
    cv2.fillPoly(out, [pts], (255, 255, 255, 250), cv2.LINE_AA); return out

def farm_bg(name='farm', bright=True):
    b = cv2.resize(cv2.imread(f'{ROOT}/assets/bgs/{name}.jpg'), (W, H))
    if bright: b = cv2.convertScaleAbs(b, alpha=1.05, beta=8)
    return b

def item(k, h): return sprite('I_' + k, h)

def draw_animal(fr, k, h, x, y, T, calling=False, sway=True, t_call=None):
    """idle pose breathes; calling pose jumps a little and shows a speech bubble"""
    key = k + '_call' if calling and ('I_' + k + '_call') in SPR else k
    spr = item(key, h * (1.04 if calling else 1.0))
    if calling and t_call is not None:
        e = T - t_call; y -= 40 * math.sin(min(1, e / .35) * math.pi) if e < .35 else 0
    spr, off = alive(spr, T, amp=.02 if not calling else .035, speed=2.0 if not calling else 4.0)
    blend(fr, rot(spr, 3 * math.sin(T * 1.8), pivot_top=False) if sway else spr, x, y + off)

class ColdOpen(R.Scene):
    """frame 1 = the thumbnail: big cow + Lulo + GUESS THE SOUND, real MOO immediately"""
    def __init__(s, tl):
        super().__init__(tl.t); s.bg = farm_bg()
        tl.clip(animal('cow', 1.0, 1.6), at=tl.t + .05, kind='sfx'); s.tm = tl.t + .05
        tl.wait(1.1); s.l0 = tl.clip(V('cold0'), .25); s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.bg; T = t + s.t0
        calling = s.tm <= T < s.tm + 1.4
        draw_animal(fr, 'cow', 640, 1180, 600, T, calling, t_call=s.tm)
        if calling: blend(fr, bubble('MOO!', 120), 1600, 330 + 6 * math.sin(T * 9))
        lulo_draw(fr, t, 'wow' if T < s.l0 else 'excited', 380, 650, 520)
        sc = pop(t, 0, .4); blend(fr, cv2.resize(word_spr('Guess the Sound!', 120, 3), None, fx=max(sc, .01), fy=max(sc, .01)), 960, 110)

class FarmWord(R.Scene):
    def __init__(s, tl, k, w, others, idx, n):
        super().__init__(tl.t); s.k, s.w, s.others, s.idx, s.n = k, w, others, idx, n; s.bg = farm_bg('farm'); s.bg2 = farm_bg('meadow')
        # guess by real sound, silhouette wiggles on each sound
        s.snd = []
        s.snd.append(tl.t + .1); tl.clip(animal(k, 1.0, 1.5), at=tl.t + .1, kind='sfx'); tl.wait(.3)
        s.tq = tl.clip(V('listen'), .2)
        s.snd.append(tl.t); tl.clip(animal(k, .9, 1.5), at=tl.t, kind='sfx'); tl.wait(1.6)
        s.trev = tl.t; tl.clip(real('magic_dust', .8), at=tl.t, kind='sfx'); tl.clip(real('kids_woah', .5, 1.5, .4), at=tl.t + .15, kind='sfx')
        tl.wait(.25); s.trv = tl.clip(V(f'{k}_reveal'), .3); s.tw = tl.clip(V(f'{k}_w'), .5); s.tsay = tl.clip(V(f'{k}_say'), 1.2)
        # scene: the animal speaks
        s.tsc = tl.t; s.ts = tl.clip(V(f'{k}_s'), .1); s.tm1 = tl.t; tl.clip(animal(k, 1.0, 1.5), at=tl.t, kind='sfx'); tl.wait(1.6)
        s.ta = tl.clip(V(f'{k}_a'), .3)
        s.tturn = tl.clip(V('turn'), 0)
        for j in range(2): tl.clip(sfx_tick(), at=tl.t + .8 + j * .8, vol=.45, kind='sfx')
        tl.wait(2.2); s.tgood = tl.clip(V('good0'), .5); tl.clip(real('cheer_applause', .45, 2.0, .5), at=s.tgood, kind='sfx')
        # game
        s.tg = tl.t; s.tgq = tl.clip(V(f'{k}_q'), .2)
        for j in range(3): tl.clip(sfx_tick(), at=tl.t + .1 + j * .7, vol=.45, kind='sfx')
        tl.wait(2.2); s.topen = tl.t; tl.clip(real('correct_flourish', .6), at=tl.t, kind='sfx'); tl.clip(animal(k, .7, 1.2), at=tl.t + .25, kind='sfx')
        tl.wait(.3); tl.clip(V('here'), .2); s.tw3 = tl.clip(V(f'{k}_w'), .5)
        s.tcol = tl.t; tl.clip(sfx_whoosh(.4, 3), at=tl.t, vol=.5, kind='sfx'); tl.clip(real('sparkle', .7), at=tl.t + .7, kind='sfx'); tl.wait(1.4)
        s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; mx, my = 1150, 600
        found = s.idx + (1 if T >= s.tcol + .7 else 0)
        if T < s.tg: fr[:] = s.bg
        else: fr[:] = s.bg2
        if T < s.trev:
            hit = [d for d in s.snd if 0 <= T - d < 1.2]
            sil = silhouette(item(s.k, 600), (70, 45, 100))
            if hit:
                e = T - hit[-1]; sil = rot(sil, 6 * math.sin(e * 25) * (1 - e / 1.2), pivot_top=False)
                for r in range(3):
                    rr = int(140 + 200 * e + r * 60)
                    cv2.ellipse(fr, (mx + 230, my - 140), (rr, rr), 0, -60, 30, (60, 200, 255), 8, cv2.LINE_AA)
            blend(fr, sil, mx, my)
            blend(fr, text_spr('?', 230, color=(255, 152, 0), sw=14), mx + 420, my - 210 + 10 * math.sin(T * 3))
            blend(fr, pill_spr('Who says that?', 70, bg=(255, 255, 255, 240), fg=(230, 81, 0), pad=(42, 18)), 1060, 110)
            lulo_draw(fr, t, 'think2', 330, 690, 520)
        elif T < s.tsc:
            sc = pop(T - s.trev, 0, .45)
            draw_animal(fr, s.k, 640 * max(sc, .01), mx, my + 10, T)
            if T - s.trev < .7:
                for j in range(12):
                    a = j * .52; d = 220 + (T - s.trev) * 520
                    cv2.circle(fr, (int(mx + math.cos(a) * d), int(my + math.sin(a) * d)), 10, (80, 220, 255), -1, cv2.LINE_AA)
            if T >= s.tw - .1:
                ts = pop(T - s.tw + .1, 0); blend(fr, cv2.resize(word_spr(s.w, 190, s.idx), None, fx=max(ts, .01), fy=max(ts, .01)), mx, 140)
            if T >= s.tsay: blend(fr, pill_spr('Say it with me!', 52, bg=(102, 187, 106, 245), fg=(255, 255, 255), pad=(30, 14)), 330, 380)
            lulo_draw(fr, t, 'wow' if T < s.tw else ('excited' if T < s.tsay else 'cheer'), 330, 690, 520)
        elif T < s.tg:
            calling = (s.tm1 <= T < s.tm1 + 1.4) or (s.ta + .9 <= T < s.tturn)
            draw_animal(fr, s.k, 640, mx, my + 10, T, calling, t_call=s.tm1 if T < s.ta else s.ta + .9)
            if calling: blend(fr, bubble('MOO!' if s.k == 'cow' else 'OINK!', 110), mx + 380, 220 + 6 * math.sin(T * 9))
            if T < s.ta: cap = 'The cow says moo!'
            elif T < s.tturn: cap = 'Moo like a cow!'
            elif T < s.tgood: cap = 'Your turn! Moo!'
            else: cap = 'Great job!'
            blend(fr, pill_spr(cap, 66, bg=(255, 255, 255, 240), fg=(70, 45, 25), pad=(40, 18)), 1060, 110)
            lk = 'happy_flowers' if T < s.ta else ('cheer' if T < s.tturn else ('hi' if T < s.tgood else 'thumbs_up'))
            lulo_draw(fr, t, lk, 300 + (20 * math.sin(T * 9) if s.ta <= T < s.tturn else 0), 690, 540)
        elif T < s.tcol:
            opened = T >= s.topen; keys = [s.others[0], s.k, s.others[1]]
            blend(fr, pill_spr('Where is the cow?', 66, bg=(255, 255, 255, 240), fg=(230, 81, 0), pad=(40, 18)), 1060, 110)
            for j, bx in enumerate([560, 1010, 1460]):
                sc = pop(T - s.tg, .05 + j * .1); ok = opened and j == 1
                card = R.card_spr(400, 480, outline=(102, 187, 106) if ok else (255, 255, 255))
                blend(fr, cv2.resize(card, None, fx=max(sc, .01), fy=max(sc, .01)), bx, 610, 1 if (not opened or ok) else .5)
                spr = item(keys[j] + ('_call' if ok and ('I_' + keys[j] + '_call') in SPR else ''), 360 * max(sc, .01))
                spr, off = alive(spr, T + j, amp=.03 if ok else .015)
                blend(fr, spr, bx, 620 + off, 1 if (not opened or ok) else .4)
                if ok: blend(fr, check_spr(110), bx + 160, 400)
            lulo_draw(fr, t, 'think' if not opened else 'excited', 190, 830, 360)
        else:
            e = T - s.tcol; u = min(1, e / .7)
            x = 1010 + (1720 - 1010) * u; y = 620 + (62 - 620) * u - 200 * math.sin(math.pi * u)
            if u < 1: blend(fr, item(s.k, 380 * (1 - .8 * u)), x, y)
            blend(fr, word_spr(s.w, 200, s.idx), 1010, 430)
            lulo_draw(fr, t, 'party', 330, 690, 560)
        gs = pill_spr(f'Found {found}/{s.n}', 44, bg=(255, 241, 118, 245), fg=(170, 30, 30))
        if s.tcol + .7 <= T < s.tcol + 1.2: gs = cv2.resize(gs, None, fx=1.15, fy=1.15)
        blend(fr, gs, 1720, 62)

class Teaser(R.Scene):
    """cliff-hanger: next animal's sound + peek from behind the barn"""
    def __init__(s, tl, k, w):
        super().__init__(tl.t); s.k, s.w = k, w; s.bg = farm_bg('farm')
        tl.clip(animal(k, .9, 1.4), at=tl.t + .1, kind='sfx'); s.tt = tl.clip(V('teaser'), .3)
        tl.clip(animal(k, .9, 1.4), at=tl.t, kind='sfx'); tl.wait(1.2)
        s.trev = tl.t; tl.clip(real('magic_dust', .8), at=tl.t, kind='sfx'); s.trv = tl.clip(V(f'{k}_reveal'), .3); s.tw = tl.clip(V(f'{k}_w'), 1.0)
        s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.bg; T = t + s.t0
        if T < s.trev:
            peek = min(1, t / .8); x = W + 200 - peek * 520
            blend(fr, rot(item(s.k, 560), -14, pivot_top=False), x, 640)
            blend(fr, pill_spr('Who is next?', 70, bg=(255, 255, 255, 240), fg=(230, 81, 0), pad=(42, 18)), 960, 110)
            lulo_draw(fr, t, 'peek', 420, 690, 520)
        else:
            sc = pop(T - s.trev, 0, .45); draw_animal(fr, s.k, 620 * max(sc, .01), 1150, 610, T, T < s.trev + 1.4, t_call=s.trev)
            if T < s.trev + 1.4: blend(fr, bubble('OINK!', 110), 1530, 230)
            if T >= s.tw - .1: blend(fr, word_spr(s.w, 190, 1), 1150, 140)
            lulo_draw(fr, t, 'laugh', 360, 690, 540)

def build():
    for f in os.listdir('voice_farm'): R.VOICE[f[:-4]] = sf.read(f'voice_farm/{f}')[0].astype(np.float32)
    for f in os.listdir(f'{ROOT}/assets/farm_hd'): SPR['I_' + f[:-4]] = load_rgba(f'{ROOT}/assets/farm_hd/{f}')
    for d_ in ('lulo', 'lulo2'):
        for f in os.listdir(f'{ROOT}/assets/{d_}'): SPR['L_' + f[:-4]] = load_rgba(f'{ROOT}/assets/{d_}/{f}')
    tl = TL()
    tl.scenes.append(ColdOpen(tl))
    tl.scenes.append(FarmWord(tl, 'cow', 'Cow', ['pig', 'sheep'], 0, 15))
    tl.scenes.append(Teaser(tl, 'pig', 'Pig'))
    return tl

class _M: DAY = 26; MUSIC = ''; MUSIC_VOL = 0.10
if __name__ == '__main__':
    out = sys.argv[1]; tl = build(); R.CUR_T = _M
    print('duration', round(tl.t, 1), [(type(x).__name__, round(x.t0, 1)) for x in tl.scenes], flush=True)
    if len(sys.argv) > 2 and sys.argv[2] == '--preview':
        R.render(tl, out, [float(x) for x in sys.argv[3].split(',')])
    else:
        R.mix(tl, out + '.wav', 26); R.render(tl, out)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.video.mp4', '-i', out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + '_1080p.mp4'], check=True)
        print('done')
