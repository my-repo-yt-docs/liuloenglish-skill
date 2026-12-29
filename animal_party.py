"""Monkey's Animal Party. python3 animal_party.py topics.animal_party out/name [--preview auto|t,t]"""
import sys, os, math, subprocess, importlib, numpy as np, cv2, soundfile as sf
import eggs as E, render as R, lib_instr as LI
from vehicles import *            # Sc (line/who), helpers from eggs
from farm import animal, farm_bg
from eat import sfx_rumble, sfx_chomp, sfx_buzz
from peek import rock_spr
from story2 import heart_spr
from farm import bubble
AX, AY = 975, 715
def friend(fr, k, T, x, y, h, hop=0, ang=0, balloon=None, phase=0):
    if balloon is not None:
        bx, by = x + h * .42 + 8 * math.sin(T * 2 + phase), y - h * .72 - hop + 6 * math.sin(T * 2.6 + phase); cv2.line(fr, (int(bx), int(by + 50)), (int(x + h * .30), int(y - hop)), (245, 245, 245), 3, cv2.LINE_AA)
        b = hue_shift(sprite('PT_balloon', h * .42), balloon) if balloon else sprite('PT_balloon', h * .42); blend(fr, b, bx, by)
    s, o = alive(item(k, h), T, .025, 2.4, phase); blend(fr, rot(s, ang, pivot_top=False) if ang else s, x, y + o - hop)
from party import hue_shift, call_bubble, badge
class AS(Sc):
    LX, LY, MX, MY = 225, 770, 1660, 800
    def people(s, fr, t, T, look, dance=False):
        l = s.who(T); a = bool(l and l[2] == 'a'); k = bool(l and l[2] == 'k'); j = abs(math.sin(T * 9))
        lulo_draw(fr, t, look, s.LX, s.LY - j * (14 if a or dance else 0), 370); friend(fr, 'monkey', T, s.MX, s.MY, 310, hop=j * (30 if k or dance else 0))
    def talk(s, fr, T, ya=510, yk=555):
        l = s.who(T)
        if not l or not l[4]: return
        a = l[2] == 'a'; b = speech_bubble(l[3], (38, 166, 154) if a else (255, 112, 67), 42, tail='left' if a else 'right'); hw = b.shape[1] / 2
        long = hw > 335; y = (ya if a else yk) if not long else 395                       # long lines go higher, clear of the animal
        blend(fr, scl(b, pop(T, l[0], .25)), max(hw + 15, s.LX + 90) if a else min(W - hw - 15, s.MX - 40), y)
class PCold(AS):
    def __init__(s, tl, T):
        super().__init__(tl); s.ks = [r['key'] for r in T.ROUNDS]; s.bg = farm_bg('meadow'); tl.clip(real('p_horn', .35), at=.1, kind='sfx'); s.t = [s.line(k, r, x, .3) for k, r, x in T.COLD]
        for x in s.t: tl.clip(real('rustle', .5), at=x + .4, kind='sfx')
        tl.wait(.35); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg
        for j, k in enumerate(s.ks[:3]):              # friends peeking out of the bushes
            x = 640 + j * 330; big = 1.25 if j == 2 else 1; up = 60 * (.5 + .5 * math.sin(T * 3 + j * 2)); a = item(k, 330 * big); y = 800 - 100 * big - up; cut = int(870 - (y - a.shape[0] / 2)); a = a.copy(); a[max(0, cut):, :, 3] = 0
            sil = a.copy()
            if j == 2: sil[..., :3] = (70, 40, 60)
            blend(fr, sil, x, y); blend(fr, rot(sprite('F_grass', 270 * big), 3 * math.sin(T * 12 + j), pivot_top=False), x, 850)
            if j == 2: blend(fr, text_spr('?', 150, color=(255, 214, 0), sw=12), x, 640 - up)
        s.people(fr, t, T, 'excited' if T < s.t[1] else 'cheer'); s.talk(fr, T, 480, 480); blend(fr, rot(fword_spr("MONKEY'S PARTY!", 135, 1), 1.5 * math.sin(T * 2), pivot_top=False), 960, 150)
class Friend(AS):
    def __init__(s, tl, r, i, n):
        super().__init__(tl); s.r, s.i, s.n = r, i, n; k = s.k = r['key']; L = r['lines']; q = lambda a, ro, gap, b=True: s.line(f'{k}_{a}', ro, L[a], gap, b); s.bg = farm_bg(r['bg']); fx = lambda a, at, v=1: tl.clip(a, at=at, vol=v, kind='sfx')
        s.rus = [tl.t + .2, tl.t + 1.6]; [fx(real('rustle', .7), x) for x in s.rus]; s.ta = q('ask', 'a', .5); snd = LI.level(animal(r['sound'], 1, 1.8)); s.sd = len(snd) / SR; s.th = tl.clip(snd, .25, kind='inst'); s.rus.append(s.th)
        s.tg = q('guess', 'k', .15); tl.wait(.4); c0 = tl.t; s.tn = [c0, c0 + 1, c0 + 2]; [tl.clip(V(f'vn{j+1}'), at=x) for j, x in enumerate(s.tn)]
        s.tb = tl.t = c0 + 3; tl.clip(V('boo'), at=s.tb); tl.t = s.tb + len(V('boo')) / SR; fx(sfx_pop(), s.tb, .7); fx(real('kids_woah', .4, 1.5, .4), s.tb + .3)
        s.tr = q('rev', 'a', .3); s.tc2 = tl.clip(snd, .05, kind='inst'); s.thl = q('hello', 'k', .05); s.ts = q('say', 'a', .6, False); fx(real('sparkle', .3), s.ts); s.trp = q('rep', 'k', .8, False); q('rep2', 'k', 1.0, False)
        s.thu = q('hungry', 'k', .9); fx(sfx_rumble(), s.thu + .2, .9); s.tw = q('wrong', 'k', .3); s.twx = tl.t + .1; fx(sfx_buzz(), s.twx, .5); s.tno = q('no', 'a', .5); s.tri = q('right', 'k', .5); s.tea = tl.t + .15; [fx(sfx_chomp(), s.tea + d, .9) for d in (0, .75)]
        tl.t = s.tea + 1.3; s.ty = q('yum', 'k', 0); fx(real(['applause_small', 'high_cheer', 'cheer_applause'][i % 3], .4, 1.8, .5), s.ty); s.tco = q('come', 'k', .4); fx(sfx_pop(), s.tco, .6); tl.wait(.7); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg; r = s.r; h = 500; calling = s.tc2 <= T < s.tc2 + s.sd or s.th <= T < s.th + s.sd; key = r['key']; ck = key + '_call' if calling and 'I_' + key + '_call' in SPR else key
        shake = sum(7 * math.sin((T - x) * 42) * (1 - (T - x) / .7) for x in s.rus if 0 <= T - x < .7)
        if T < s.tb:
            p = sprite(r['spot'], 400); py = 800; u = ease((T - s.ta) / .5); a = item(key, h); a = scl(a, min(1, .86 * p.shape[1] / a.shape[1])).copy(); top = 625 - 125 * u + 8 * math.sin(T * 6); y = top + a.shape[0] / 2; cut = int(930 - top)
            if cut < a.shape[0]: a[max(cut, 0):, :, 3] = 0
            a[..., :3] = (70, 40, 60); blend(fr, a, AX, y); blend(fr, rot(p, shake, pivot_top=False) if shake else p, AX, py)
            blend(fr, text_spr('?', 170, color=(255, 214, 0), sw=12), AX + 330, 470 + 10 * math.sin(T * 3), 1 if T < s.tn[0] and not calling else 0)
        else:
            e = T - s.tb; u = back(min(1, e / .45)); hop = 130 * math.sin(math.pi * min(1, e / .45)); sunburst(fr, e, AX, AY - 60)
            if e < .5: blend(fr, sprite(r['spot'], 400), AX, 800 + 300 * ease(e / .5), 1 - e / .5)
            ang = 0
            if s.twx <= T < s.twx + .9: ang = 9 * math.sin((T - s.twx) * 22) * (1 - (T - s.twx) / .9)             # "no, thank you"
            if s.thu <= T < s.tw: ang = 2.5 * math.sin(T * 26)
            if calling: hop += abs(math.sin(T * 10)) * 16
            if T >= s.ty: hop += abs(math.sin(T * 8)) * 26
            friend(fr, ck, T, AX, AY + 25 * u, h * (.85 + .15 * u), hop, ang, balloon=(s.i * 40) % 180 if T >= s.tco else None)
            confetti(fr, e, 50 + s.i, AX, 60); confetti(fr, T - s.ty, 70 + s.i, AX, 40)
            mx, my = AX + r['mouth'][0] * h, AY + 25 + r['mouth'][1] * h; hx, hy = s.MX - 235, s.MY + 45
            def carry(food, t0, t1, eat):
                g = sprite('F_' + food, 200); k0 = 215 / g.shape[1] if g.shape[1] > 215 else 1; g = scl(g, k0) if k0 < 1 else g
                if t0 <= T < t1: blend(fr, scl(g, pop(T, t0, .3)), hx, hy + 8 * math.sin(T * 6))
                elif t1 <= T < t1 + .45 and not eat: v = ease((T - t1) / .45); blend(fr, g, hx + (mx + 150 - hx) * v, hy + (my - hy) * v)
                elif t1 + .45 <= T < t1 + 1.0 and not eat: v = (T - t1 - .45) / .55; blend(fr, rot(g, 260 * v, pivot_top=False), mx + 150 + 500 * v, my - 420 * v + 700 * v * v, 1 - v * .7)   # bounces away
                elif eat and t1 <= T < t1 + 1.5: v = ease(min(1, (T - t1) / .4)); z = 1 if T < t1 + .4 else max(.02, 1 - (T - t1 - .4) / 1.05); blend(fr, scl(g, z), hx + (mx - hx) * v, hy + (my + 30 - hy) * v)
            carry(r['wrong'], s.tw, s.twx - .35, False); carry(r['food'], s.tri, s.tea - .1, True)
            if s.tea + .3 <= T < s.ty + 1.2:
                for j in range(5): ph = (T * .8 + j / 5) % 1; blend(fr, heart_spr(40 + 24 * ph), AX - 240 + j * 120, 470 - ph * 150, 1 - ph)
        look = 'excited' if T < s.th else 'think' if T < s.tn[0] else 'excited' if T < s.tb else 'wow' if T < s.thl else 'cheer' if T < s.thu else 'worried' if T < s.tw and 'L_worried' in SPR else 'shock2' if s.twx <= T < s.tno else 'hi' if T < s.tea else 'love' if T < s.tco and 'L_love' in SPR else 'thumbs_up'
        s.people(fr, t, T, look); s.talk(fr, T)
        if calling: t0 = s.tc2 if T >= s.tc2 else s.th; blend(fr, rot(scl(call_bubble(r['call'], NUMCOL[(s.i * 4) % 10], 125, s.i), back(min(1, (T - t0) / .3)) * (1 + .04 * math.sin(T * 14))), 3 * math.sin(T * 10), pivot_top=False), AX + 385, 370)
        cur = max([j for j, x in enumerate(s.tn) if T >= x], default=-1)
        if cur >= 0 and T < s.tb: blend(fr, scl(R.circle_spr(85, NUMCOL[cur * 3], str(cur + 1)), pop(T, s.tn[cur], .3)), AX, 200)
        if s.tb <= T < s.tb + 1.1: blend(fr, scl(fword_spr('PEEKABOO!', 150, 2), back(min(1, (T - s.tb) / .3))), AX, 180)
        if s.ts <= T < s.thu + .3: party_frame(fr, PFRAMES[(s.i * 2 + 1) % len(PFRAMES)], r['word'], 'blank', s.i, AX, 215, 640, pop(T, s.ts), 1 if T < s.thu else 1 - (T - s.thu) / .3)
        if s.tno <= T < s.ty + 1.3:
            c = badge(f"The {r['word'].lower()} eats {r['eats']}!", (46, 125, 50), 62, 'F_' + r['food']); blend(fr, scl(c, pop(T, s.tno, .3)), AX, 130)
        blend(fr, scl(badge(f'Friends {s.i + (T >= s.tco)}/{s.n}', (230, 81, 0), 44), 1 + .18 * max(0, 1 - abs(T - s.tco - .25) / .25)), 200, 72); zoom_punch(fr, T - s.tb, .05)
class Walk(AS):
    """the parade grows: Monkey leads, every friend found so far follows"""
    def __init__(s, tl, ks, bg, ln):
        super().__init__(tl); s.ks = ks; s.bg = farm_bg(bg); tl.clip(sfx_whoosh(), at=tl.t, vol=.4, kind='sfx'); s.tl_ = s.line(ln[0], ln[1], ln[2], .7); s.t1 = max(tl.t + .7, s.t0 + 4.2); tl.t = s.t1; s.d = s.t1 - s.t0
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg; u = t / s.d; x0 = 1150 - 950 * u; hop = lambda p: abs(math.sin(T * 7 + p)) * 26
        for j in reversed(range(len(s.ks))): friend(fr, s.ks[j], T, x0 + 660 + j * 380, 790, 330, hop(j + 1), 3 * math.sin(T * 7 + j), (j * 40) % 180, j)
        friend(fr, 'monkey', T, x0 + 320, 810, 300, hop(.5), 4 * math.sin(T * 7)); lulo_draw(fr, t, 'cheer', x0, 800 - hop(0), 340)
        l = s.who(T)
        if l: b = speech_bubble(l[3], (255, 112, 67), 50, tail='right'); blend(fr, scl(b, pop(T, l[0], .25)), min(max(x0 + 230, b.shape[1] / 2 + 15), W - b.shape[1] / 2 - 15), 500)
class PEnd(AS):
    def __init__(s, tl, T):
        super().__init__(tl); s.ks = [r['key'] for r in T.ROUNDS]; s.bg = farm_bg('party_room'); tl.clip(real('p_horn', .35), at=tl.t + .1, kind='sfx'); s.t = [s.line(*T.END[0], .4)]; tl.wait(.3); s.td = tl.t
        for j, r in enumerate(T.ROUNDS): tl.clip(LI.level(animal(r['sound'], 1, 1.1), .18), at=s.td + j * 1.15, kind='inst')
        tl.t = s.td + len(s.ks) * 1.15 + .3; s.t += [s.line(k, r, x, .5) for k, r, x in T.END[1:]]; tl.clip(real('cheer_applause', .4, 2.5, .6), at=s.t[1], kind='sfx'); tl.wait(1.3); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg; n = len(s.ks)
        for j, k in enumerate(s.ks):
            on = s.td + j * 1.15 <= T < s.td + (j + 1) * 1.15; friend(fr, k, T, 960 + (j - (n - 1) / 2) * 380, 700, 380 if not on else 420, abs(math.sin(T * 7 + j)) * (40 if on else 20), 4 * math.sin(T * 6 + j), (j * 40) % 180, j)
        blend(fr, sprite('PT_cake', 270), 960, 965); s.people(fr, t, T, 'party', dance=True); s.talk(fr, T, 480, 500)
        blend(fr, fword_spr('PARTY TIME!' if T < s.t[-1] else 'BYE-BYE!', 125, 3), 960, 190); confetti(fr, T - s.t0 - .2, 5, 960, 80); confetti(fr, T - s.t[1], 9, 960, 80)
def voices(T, vd='voice_party2'):
    os.makedirs(vd, exist_ok=True); A = [*T.COLD, *T.WALK, *T.END, ('boo', 'k', "Peekaboo!")]; ro = dict(guess='k', hello='k', rep='k', rep2='k', hungry='k', yum='k', wrong='k', right='k', come='k')
    for r in T.ROUNDS: A += [(f"{r['key']}_{a}", ro.get(a, 'a'), x) for a, x in r['lines'].items()]
    for j in range(3): R.VOICE[f'vn{j+1}'] = sf.read(f'voice_veh/vn{j+1}.wav')[0].astype(np.float32)
    for k, r, x in A:
        f = f'{vd}/{k}.wav'
        if not os.path.exists(f): a = level_voice(say(x, .92)) if r == 'a' else kid(x, .92 if len(x) < 14 else 1.0); sf.write(f, a, 24000); print(k, r, x, '|', heard(a), flush=True)
        R.VOICE[k] = sf.read(f)[0].astype(np.float32)
def build(T):
    os.environ['EGG_DEMO'] = '1'; E.build(importlib.import_module('topics.egg_story')); voices(T); load = lambda d, p: [SPR.__setitem__(p + f[:-4], load_rgba(f'assets/{d}/{f}')) for f in os.listdir('assets/' + d) if f.endswith('.png')]
    load('wild_hd', 'I_'); load('farm_hd', 'I_'); load('food_hd', 'F_'); load('party_hd', 'PT_'); SPR['I_monkey'] = SPR['I_monkey_call']; SPR['P_rock'] = rock_spr(); SPR['I_blank'] = np.zeros((40, 2, 4), np.uint8)
    tl = TL(); tl.scenes.append(PCold(tl, T)); n = len(T.ROUNDS); ks = [r['key'] for r in T.ROUNDS]
    for i, r in enumerate(T.ROUNDS):
        if i: tl.scenes.append(Walk(tl, ks[:i], ['', 'rainbow', 'forest', 'meadow'][i % 4 or 3], T.WALK[(i - 1) % len(T.WALK)]))
        tl.scenes.append(Friend(tl, r, i, n))
    tl.scenes.append(PEnd(tl, T)); return tl
HOUT = int(os.environ.get('OUT_H', 1440))        # demos: OUT_H=720 LULO_FPS=30
if __name__ == '__main__':
    T = importlib.import_module(sys.argv[1]); out = sys.argv[2]; tl = build(T); R.CUR_T = E._M; print('duration', round(tl.t, 1), [(type(x).__name__, round(x.t0, 1)) for x in tl.scenes])
    if len(sys.argv) > 3:
        ts = [float(x) for x in sys.argv[4].split(',')] if sys.argv[4] != 'auto' else [z for c in tl.scenes for z in ([c.tg + .6, c.tb + .6, c.thl + .7, c.ts + 1, c.tw + .7, c.tno + .8, c.tea + .5, c.tco + .7] if isinstance(c, Friend) else [c.t0 + 1.9] if isinstance(c, Walk) else [x + 1 for x in c.t])]
        R.render(tl, out, ts); sys.exit()
    R.mix(tl, out + '.wav', 31); R.render(tl, out)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.video.mp4', '-i', out + '.wav', '-vf', 'scale=-2:%d:flags=lanczos' % HOUT, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-maxrate', '7500k', '-bufsize', '15000k', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + f'_{HOUT}p.mp4'], check=True); print('ALLDONE')
