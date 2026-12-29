"""Surprise Eggs - Vehicles (Lulo + little Monkey). python3 vehicles.py topics.vehicles_story out/name [--preview t,t]"""
import sys, os, math, subprocess, importlib, functools, numpy as np, cv2, soundfile as sf
import eggs as E, render as R, lib_instr as LI, lib_vehicle as LV
from eggs import *
from party import badge, call_bubble
from lib_tts import say, kid, level_voice, heard
EYV = 560                      # egg centre: it stands on the pavement (y ~ 780)
# ---------- drawn city street ----------
def make_city():
    S = np.zeros((H, W, 3), np.float32); yy = np.arange(H, dtype=np.float32)[:, None]; t = np.clip(yy / 640, 0, 1)
    S[:] = (np.array([250, 190, 90], np.float32) * (1 - t) + np.array([255, 240, 205], np.float32) * t)[:, None, :]
    im = np.clip(S, 0, 255).astype(np.uint8).copy(); A = cv2.LINE_AA; r = np.random.default_rng(5)
    cv2.circle(im, (1690, 150), 82, (120, 235, 255), -1, A); cv2.circle(im, (1690, 150), 64, (70, 215, 255), -1, A)
    far = [(240, 205, 175), (235, 195, 190), (245, 215, 185)]; x = -20; i = 0
    while x < W:
        w = int(r.integers(110, 190)); h = int(r.integers(170, 330)); cv2.rectangle(im, (x, 700 - h), (x + w, 700), far[i % 3], -1); x += w; i += 1
    cols = [(120, 140, 250), (110, 205, 255), (205, 190, 95), (180, 140, 235), (150, 210, 130), (235, 175, 110)]; x = -30; i = 0
    while x < W:
        w = int(r.integers(210, 290)); h = int(r.integers(190, 320)); c = cols[i % 6]; y0 = 720 - h; dk = tuple(int(v * .8) for v in c)
        cv2.rectangle(im, (x, y0), (x + w - 8, 720), c, -1); cv2.rectangle(im, (x - 8, y0 - 18), (x + w, y0 + 6), dk, -1)
        for wy in range(y0 + 32, 640, 74):
            for k in range(3):
                wx = x + 28 + k * (w - 70) // 3 + 6; cv2.rectangle(im, (wx, wy), (wx + 40, wy + 46), (255, 245, 215), -1); cv2.rectangle(im, (wx, wy), (wx + 40, wy + 46), dk, 4, A); cv2.line(im, (wx + 20, wy), (wx + 20, wy + 46), dk, 3)
        x += w; i += 1
    for tx in (90, 560, 1370, 1840):
        cv2.rectangle(im, (tx - 11, 610), (tx + 11, 722), (60, 95, 140), -1)
        for dx, dy, q in ((0, -40, 66), (-42, 0, 50), (42, 0, 50)): cv2.circle(im, (tx + dx, 590 + dy), q, (80, 165, 75), -1, A)
        for dx, dy, q in ((-12, -56, 34), (30, -14, 24)): cv2.circle(im, (tx + dx, 590 + dy), q, (110, 200, 110), -1, A)
    cv2.rectangle(im, (0, 716), (W, 745), (95, 190, 110), -1); cv2.rectangle(im, (0, 745), (W, 838), (205, 215, 225), -1)
    for x in range(-40, W + 200, 150): cv2.line(im, (x + 30, 745), (x, 838), (180, 190, 200), 3, A)
    cv2.rectangle(im, (0, 838), (W, 858), (150, 160, 172), -1); cv2.rectangle(im, (0, 858), (W, H), (98, 88, 84), -1)
    for x in range(-60, W, 260): cv2.fillPoly(im, [np.array([[x + 20, 955], [x + 160, 955], [x + 150, 975], [x + 10, 975]])], (235, 245, 250), A)
    return im
@functools.lru_cache(maxsize=None)
def cloud(k):
    c = np.zeros((190, 380, 4), np.uint8); c[..., :3] = 255
    for x, y, r in ((90, 120, 55), (160, 85, 72), (245, 100, 62), (305, 130, 42)): cv2.circle(c, (x, y), r, (255, 255, 255, 235), -1, cv2.LINE_AA)
    cv2.rectangle(c, (80, 115), (310, 173), (255, 255, 255, 235), -1); return scl(c, k)
# ---------- drawn vehicle egg: glossy shell, road band with tiny vehicles ----------
PAL = [((60, 60, 235), (60, 215, 255)), ((225, 130, 40), (70, 225, 255)), ((90, 185, 60), (90, 230, 255)), ((200, 70, 165), (120, 220, 255)), ((30, 150, 255), (255, 240, 200))]
@functools.lru_cache(maxsize=None)
def vegg(c):
    base, alt = PAL[c % len(PAL)]; h = EH; m = egg_mask(h * 2); w2 = m.shape[1]; S = np.zeros((h * 2, w2, 4), np.uint8); S[..., :3] = base; A = cv2.LINE_AA; H2 = h * 2
    for i in range(9): x = int(w2 * (i + .5) / 9); cv2.circle(S, (x, int(H2 * (.2 if i % 2 else .13))), 25, alt + (0,), -1, A)
    for x in range(0, w2 + 60, 96): cv2.circle(S, (x, int(H2 * .84)), 22, alt + (0,), -1, A)
    y0, y1 = int(H2 * .33), int(H2 * .68); cv2.rectangle(S, (0, y0 - 24), (w2, y1 + 24), alt + (0,), -1); cv2.rectangle(S, (0, y0), (w2, y1), (92, 80, 76, 0), -1)
    for x in range(-30, w2, 120): cv2.rectangle(S, (x, y1 - 48), (x + 66, y1 - 34), (240, 250, 255, 0), -1)
    S[..., 3] = 255; rgb = S[..., :3].copy()
    for j, k in enumerate(('car', 'bus')):
        v = item(k, 190); vh, vw = v.shape[:2]; x = int(w2 * (.28 if j == 0 else .73) - vw / 2); y = y0 + 22; xs = max(0, x); xe = min(w2, x + vw)
        al = v[:, xs - x:xe - x, 3:] / 255.; rgb[y:y + vh, xs:xe] = rgb[y:y + vh, xs:xe] * (1 - al) + v[:, xs - x:xe - x, :3] * al
    yy, xx = np.mgrid[0:H2, 0:w2].astype(np.float32); d = np.sqrt(((xx - w2 * .38) / (w2 * .62)) ** 2 + ((yy - H2 * .33) / (H2 * .66)) ** 2)
    f = np.clip(1.10 - .42 * d ** 2, .55, 1.1)[..., None]; rgb = np.clip(rgb * f, 0, 255)
    g = np.exp(-(((xx - w2 * .3) / (w2 * .09)) ** 2 + ((yy - H2 * .15) / (H2 * .07)) ** 2))[..., None] * .8; rgb = rgb * (1 - g) + 255 * g
    out = np.dstack([rgb.astype(np.uint8), m]); ed = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((15, 15), np.uint8)); q = (ed > 0) & (m > 0); out[q, :3] = (45, 30, 35)
    out = cv2.resize(out, (w2 // 2, h), interpolation=cv2.INTER_AREA); p = np.zeros((h + 20, w2 // 2 + 20, 4), np.uint8); p[10:-10, 10:-10] = out; return p
E.egg_spr = vegg               # egg_halves / egg_cracked now use this egg
def puffs(fr, T, x, y, seed=0):
    for i in range(6):
        ph = (T * 1.6 + i / 6) % 1; r = int(14 + 34 * ph); s = np.zeros((2 * r + 4, 2 * r + 4, 4), np.uint8); cv2.circle(s, (r + 2, r + 2), r, (240, 240, 240, 200), -1, cv2.LINE_AA)
        blend(fr, s, x + 230 * ph, y - 40 * ph + 12 * math.sin(i * 2.1), .7 * (1 - ph))
class Sc(R.Scene):
    """speech helper: line(id, role, text, gap) speaks a line, and says() draws bubbles + bouncing speakers"""
    def __init__(s, tl): super().__init__(tl.t); s.tl = tl; s.L = []
    def line(s, vid, role, txt, gap, bubble=True):
        t = s.tl.clip(V(vid), gap); s.L.append((t, t + len(V(vid)) / SR, role, txt, bubble)); return t
    def who(s, T): return next((l for l in s.L if l[0] <= T < l[1] + .15), None)
    def sky(s, fr, T): 
        fr[:] = E.STAGE
        for i, (y, k, v) in enumerate(((130, .9, 16), (250, .6, 24), (90, .5, 11))): blend(fr, cloud(k), (i * 760 + 260 + T * v) % 2400 - 220, y, .95)
    def cast(s, fr, t, T, look, monkey=True, party=False):
        l = s.who(T); a = l and l[2] == 'a'; k = l and l[2] == 'k'
        lulo_draw(fr, t, look, 300, 655 - (abs(math.sin(T * 9)) * 14 if a else 0) - (abs(math.sin(T * 6)) * 18 if party else 0), 400)
        if monkey:
            mk, off = alive(item('monkey', 310), T, amp=.03); blend(fr, mk, 1610, 690 + off - abs(math.sin(T * 9)) * (30 if k or party else 0))
        if l and l[4]:
            b = speech_bubble(l[3], (38, 166, 154) if a else (255, 112, 67), 46, tail='left' if a else 'right'); hw = b.shape[1] / 2
            if a: blend(fr, scl(b, pop(T, l[0], .25)), max(hw + 20, 400), 345)
            elif monkey: blend(fr, scl(b, pop(T, l[0], .25)), min(W - hw - 20, 1560), 420 if hw < 290 else 285)
class Cold(Sc):
    def __init__(s, tl, T):
        super().__init__(tl); tl.clip(real('p_horn', .35), at=tl.t + .1, kind='sfx'); s.t = [s.line(k, r, x, .3) for k, r, x in T.COLD]; tl.wait(.35); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; s.sky(fr, T)
        for j in range(3): blend(fr, rot(scl(vegg((1, 0, 2)[j]), (.72, .95, .72)[j]), 8 * math.sin(T * 6 + j * 2), pivot_top=False), 960 + (j - 1) * 235, 590 + (0 if j == 1 else 45) - abs(math.sin(T * 3 + j)) * 22)
        s.cast(fr, t, T, 'excited' if T < s.t[1] else 'cheer')
        blend(fr, rot(fword_spr('SURPRISE EGGS!', 135, 1), 1.5 * math.sin(T * 2), pivot_top=False), 960, 130)
        blend(fr, badge('Vehicles', (25, 118, 210), 56), 1690, 130)
        if T >= s.t[1]:                       # the wish: a thought picture of the fire truck passes on the road
            u = T - s.t[1]; x = 2300 - 620 * u
            if x > -400: v, o = alive(item('fire_truck', 225), T, .02, 6); blend(fr, v, x, 955 + o); puffs(fr, T, x + 170, 1035)
class VRound(Sc):
    def __init__(s, tl, r, i, n):
        super().__init__(tl); s.r, s.i, s.n = r, i, n; k = s.k = r['key']; L = r['lines']; q = lambda a, ro, gap, b=True: s.line(f'{k}_{a}', ro, L[a], gap, b)
        s.tin = tl.t + .05; tl.clip(sfx_whoosh(), at=s.tin, vol=.5, kind='sfx'); [tl.clip(real('e_boing1', .45 - b * .1), at=s.tin + .55 + b * .32, kind='sfx') for b in range(3)]
        tl.wait(.45); s.task = q('ask', 'a', .1); snd = LI.level(LV.sound(k)); s.hint = LI.muffled(LV.sound(k), times=1); s.th = tl.clip(s.hint, .2, kind='inst'); s.tg = q('guess', 'k', .1); tl.wait(.45)
        c0 = tl.t; s.tn = []
        for j in range(3): tl.clip(V(f'vn{j+1}'), at=c0 + j); s.tn.append(c0 + j); tl.clip(real('e_crack2', .35 + .1 * j, .5), at=c0 + j + .45, kind='sfx')
        s.tc = tl.t = c0 + 3; tl.clip(real('e_crack1', .6, 1.2), at=s.tc, kind='sfx'); tl.clip(sfx_pop(), at=s.tc + .25, vol=.6, kind='sfx'); tl.clip(real('sparkle', .3), at=s.tc + .4, kind='sfx')
        s.tr = q('rev', 'a', .5); s.ts0 = tl.clip(snd, .1, kind='inst'); s.sd = len(snd) / SR; s.tw = q('wow', 'k', .1); s.tsay = q('say', 'a', .7, False); s.trep = q('rep', 'k', .9, False); s.tgo = q('go', 'a', .8)
        lng = LI.level(LV.sound(k, True), .2); s.td = tl.t + .1; tl.clip(lng, at=s.td, kind='inst'); s.dd = 4.3; tl.t = s.td + s.dd * .42; s.trd = q('ride', 'k', 0); tl.t = max(tl.t, s.td + s.dd)
        s.te = q('end', 'a', .1); tl.clip(real(['high_cheer', 'applause_small', 'cheer_applause'][i % 3], .4, 1.8, .5), at=s.te, kind='sfx'); tl.wait(.5); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; s.sky(fr, T); y0 = EYV; riding = s.td <= T < s.td + s.dd
        if T < s.tc:
            u = min(1, max(0, (T - s.tin) / .55)); x = 2150 + (EX - 2150) * ease(u); ang = -360 * (1 - ease(u)); hop = abs(math.sin((T - s.tin) * 10)) * 60 * max(0, 1 - (T - s.tin) / .9)
            if s.th <= T < s.th + len(s.hint) / SR: ang = 7 * math.sin(T * 14)
            for a in s.tn:
                if 0 <= T - a - .45 < .3: ang = 10 * math.sin((T - a) * 40)
            blend(fr, rot(egg_cracked(s.r['egg'], sum(T >= a + .45 for a in s.tn) / 3), ang, pivot_top=False), x, y0 - hop); notes(fr, T, s.th, len(s.hint) / SR, EX, y0 - 120, s.i, n=7, size=48)
        else:
            e = T - s.tc; top, bot = egg_halves(s.r['egg']); u = back(min(1, max(0, (e - .15) / .5))); sunburst(fr, e - .2, EX, y0 - 60)
            if e > .15 and T < s.td:
                b = abs(math.sin(T * 12)) * 12 if s.ts0 <= T < s.ts0 + s.sd else 0; blend(fr, scl(item(s.k, 390), max(u, .02) * (1 + (.03 * math.sin(T * 9) if s.tsay <= T < s.tgo else 0))), EX, y0 + 40 - b)
            bo = min(1, max(0, (e - .6) / .6))
            if bo < 1: blend(fr, bot, EX, y0 + 60 * bo, 1 - bo)
            if e < 1.4: v = e / 1.4; blend(fr, rot(top, -200 * v, pivot_top=False), EX - 520 * v, y0 - 90 - 600 * v + 900 * v * v, 1 - v * .6)
            confetti(fr, e - .2, 50 + s.i, EX, 60)
        look = 'hi' if T < s.th else 'think' if T < s.tn[0] else 'excited' if T < s.tc else 'wow' if T < s.tsay else 'cheer' if T < s.td else 'party' if T < s.te else 'thumbs_up'
        s.cast(fr, t, T, look, monkey=not riding)
        cur = max([j for j, x in enumerate(s.tn) if T >= x], default=-1)
        if cur >= 0 and T < s.tc: blend(fr, scl(R.circle_spr(80, NUMCOL[cur * 3], str(cur + 1)), pop(T, s.tn[cur], .3)), EX, 215)
        if s.tc <= T < s.tc + .55: blend(fr, scl(fword_spr('CRACK!', 130, 2), back(min(1, (T - s.tc) / .3))), EX, 165)
        if s.tsay <= T < s.tgo + .3: party_frame(fr, PFRAMES[(s.i * 2 + 1) % len(PFRAMES)], s.r['word'], 'blank', s.i, EX, 205, 620, pop(T, s.tsay), 1 if T < s.tgo else 1 - (T - s.tgo) / .3)
        if riding:                            # Monkey rides across the whole screen
            u = (T - s.td) / s.dd; x = 2360 - 2800 * u; sky = s.r['kind'] == 'sky'; hh = 430; bob = abs(math.sin(T * 13)) * 9 if not sky else 26 * math.sin(T * 3); y = 330 if sky else 850
            sx, sy = dict(train=(-10, -205), airplane=(-40, -165), fire_truck=(-150, -255)).get(s.k, (0, -230)); mk = item('monkey', 230); 
            if not sky: puffs(fr, T, x + 310, 1035)
            car = item(s.k, hh); m2 = rot(mk, 6 * math.sin(T * 8), pivot_top=False); blend(fr, m2, x + sx, y + sy - bob); blend(fr, car, x, y - bob)
            l = s.who(T)
            if l and l[2] == 'k':
                b = speech_bubble(l[3], (255, 112, 67), 46, tail='left'); blend(fr, scl(b, pop(T, l[0], .25)), min(max(x + 330, b.shape[1] / 2 + 20), W - b.shape[1] / 2 - 20), 560 if sky else 400)
        blend(fr, badge(f'Egg {s.i + 1}/{s.n}', (230, 81, 0), 44), 165, 72); zoom_punch(fr, T - s.tc, .05)
class End(Sc):
    def __init__(s, tl, T):
        super().__init__(tl); s.ks = [r['key'] for r in T.ROUNDS]; s.t = [s.line(k, r, x, .4, False) for k, r, x in T.END]; tl.clip(real('cheer_applause', .4, 2.5, .6), at=s.t[1], kind='sfx'); tl.wait(1.5); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; s.sky(fr, T); n = len(s.ks); per = (s.t[1] - s.t[0]) / n
        for j, k in enumerate(s.ks):
            on = s.t[0] + j * per <= T < s.t[0] + (j + 1) * per; blend(fr, scl(item(k, 270), 1.12 if on else 1), (1040, 580, 1330)[(j + 1) % 3] if n == 3 else 400 + j * 200, (300 if k == 'airplane' else 900) - abs(math.sin(T * 7 + j)) * (28 if on or T > s.t[1] else 8))
        s.cast(fr, t, T, 'party', party=T > s.t[1])
        if T >= s.t[1]: blend(fr, fword_spr('SEE YOU!', 120, 2), 960, 560)
        confetti(fr, T - s.t[1], 9, 960, 80)
def voices(T):
    os.makedirs('voice_veh', exist_ok=True); A = [*T.COLD, *T.END, *[(f'vn{i+1}', 'k', w) for i, w in enumerate(("One!", "Two!", "Three!"))]]; ro = dict(guess='k', wow='k', rep='k', ride='k')
    for r in T.ROUNDS: A += [(f"{r['key']}_{a}", ro.get(a, 'a'), x) for a, x in r['lines'].items()]
    for k, r, x in A:
        f = f'voice_veh/{k}.wav'
        if not os.path.exists(f): a = level_voice(say(x, .92)) if r == 'a' else kid(x, .92 if len(x) < 14 else 1.0); sf.write(f, a, 24000); print(k, r, x, '|', heard(a), flush=True)
        R.VOICE[k] = sf.read(f)[0].astype(np.float32)
def build(T):
    voices(T); os.environ['EGG_DEMO'] = '1'; E.build(importlib.import_module('topics.egg_story')); E.STAGE = make_city(); SPR['I_monkey'] = load_rgba('assets/wild_hd/monkey_call.png'); SPR['I_blank'] = np.zeros((40, 2, 4), np.uint8)
    for f in os.listdir('assets/vehicle_hd'): SPR['I_' + f[:-4]] = load_rgba('assets/vehicle_hd/' + f)
    for fn in (egg_halves, egg_cracked, vegg): getattr(fn, 'cache_clear', lambda: 0)()
    tl = TL(); tl.scenes.append(Cold(tl, T)); [tl.scenes.append(VRound(tl, r, i, len(T.ROUNDS))) for i, r in enumerate(T.ROUNDS)]; tl.scenes.append(End(tl, T)); return tl
HOUT = int(os.environ.get('OUT_H', 1440))        # demos: OUT_H=720 LULO_FPS=30
if __name__ == '__main__':
    T = importlib.import_module(sys.argv[1]); out = sys.argv[2]; tl = build(T); R.CUR_T = E._M; print('duration', round(tl.t, 1), [(type(x).__name__, round(x.t0, 1)) for x in tl.scenes])
    x = tl.scenes[1]; print({k: round(v, 1) for k, v in vars(x).items() if isinstance(v, float)})
    if len(sys.argv) > 3:
        R.render(tl, out, [float(x) for x in sys.argv[4].split(',')]) if sys.argv[4] != 'auto' else R.render(tl, out, [z for c in tl.scenes for z in ([c.t0 + 1, c.t[1] + 1.2] if not isinstance(c, VRound) else [c.tg + .6, c.tn[1] + .6, c.tw + .5, c.tsay + 1, c.td + c.dd * .5])]); sys.exit()
    R.mix(tl, out + '.wav', 31); R.render(tl, out)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.video.mp4', '-i', out + '.wav', '-vf', 'scale=-2:%d:flags=lanczos' % HOUT, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-maxrate', '7500k', '-bufsize', '15000k', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + f'_{HOUT}p.mp4'], check=True); print('ALLDONE')
