"""Monkey's Animal Party. python3 animal_party.py topics.animal_party out/name [--preview auto|t,t]"""
import sys, os, math, subprocess, importlib, numpy as np, cv2, soundfile as sf
import eggs as E, render as R, lib_instr as LI
from vehicles import *            # Sc (line/who), helpers from eggs
from farm import animal, farm_bg
from eat import sfx_rumble, sfx_chomp, sfx_buzz
import lib_vehicle as LVE
from peek import rock_spr, log_spr, water_spr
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
        super().__init__(tl); ks = [r['key'] for r in T.ROUNDS]; s.ks = [ks[0], ks[1], ks[-1]]; s.bg = farm_bg('rainbow' if len(ks) > 3 else 'meadow'); tl.clip(real('p_horn', .35), at=.1, kind='sfx'); s.t = [s.line(k, r, x, .3) for k, r, x in T.COLD]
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
def asound(r, d, rms=.24):
    x = animal(r['sound'], 1, d) if r['sound'] else (np.concatenate([real('e_boing1', .8, .5)] * 3) if r['key'] == 'rabbit' else real('giggle_duo', .8, 1.5))
    return LI.level(x, rms)
SPH = {'P_log': 320, 'P_water': 330, 'F_bamboo': 520}
INF = 1e9
class Friend(AS):
    def __init__(s, tl, r, i, n):
        super().__init__(tl); s.r, s.i, s.n = r, i, n; k = s.k = r['key']; L = r['lines']; q = lambda a, ro, gap, b=True: s.line(f'{k}_{a}', ro, L[a], gap, b); s.bg = farm_bg(r['bg']); fx = lambda a, at, v=1: tl.clip(a, at=at, vol=v, kind='sfx')
        f = s.fast = r.get('fast', 0); z = lambda a, b: b if f else a
        if f == 1: s.quick(tl, r, q, fx)
        else: s.intro(tl, r, q, fx, z)
        s.rest(tl, r, q, fx, z, i, k)
    def quick(s, tl, r, q, fx):
        """first friend: found about 3 s after the scene starts, no counting"""
        s.rus = [tl.t + .05]; fx(real('rustle', .7), s.rus[0]); s.ta = q('ask', 'a', .1); snd = s.snd = asound(r, 1.8); s.sd = len(snd) / SR; h = snd[:int(1.1 * SR)].copy(); h[-1200:] *= np.linspace(1, 0, 1200); s.th = tl.clip(h, .02, kind='inst'); s.rus.append(s.th); s.tb = tl.t = s.th + 1.12; s.tg = s.tb; s.tn = [s.tb] * 3
        tl.clip(V('boo'), at=s.tb); tl.t = s.tb + len(V('boo')) / SR; fx(sfx_pop(), s.tb, .7); fx(real('kids_woah', .4, 1.5, .4), s.tb + .3)
    def intro(s, tl, r, q, fx, z):
        s.rus = [tl.t + .2, tl.t + 1.6]; [fx(real('rustle', .7), x) for x in s.rus]; s.ta = q('ask', 'a', z(.5, .15)); snd = s.snd = asound(r, 1.8); s.sd = len(snd) / SR; s.th = tl.clip(snd, .25, kind='inst'); s.rus.append(s.th)
        s.tg = q('guess', 'k', z(.15, .05)); tl.wait(z(.4, .1)); c0 = tl.t; s.tn = [c0, c0 + 1, c0 + 2]; [tl.clip(V(f'vn{j+1}'), at=x) for j, x in enumerate(s.tn)]
        s.tb = tl.t = c0 + 3; tl.clip(V('boo'), at=s.tb); tl.t = s.tb + len(V('boo')) / SR; fx(sfx_pop(), s.tb, .7); fx(real('kids_woah', .4, 1.5, .4), s.tb + .3)
    def rest(s, tl, r, q, fx, z, i, k):
        snd = s.snd; s.tr = q('rev', 'a', z(.3, .1)); s.tc2 = tl.clip(snd, .05, kind='inst'); s.thl = q('hello', 'k', .05); s.ts = q('say', 'a', z(.6, .3), False); fx(real('sparkle', .3), s.ts); s.trp = q('rep', 'k', z(.8, .45), False); s.fast == 1 or q('rep2', 'k', z(1.0, .5), False)
        s.game = r.get('game', 'feed'); s.tact = s.tbig = s.tlow = s.tsoft = INF; s.ad = 0
        if s.game == 'feed':
            s.thu = q('hungry', 'k', z(.9, .5)); fx(sfx_rumble(), s.thu + .2, .9); s.tw = q('wrong', 'k', z(.3, .15)); s.twx = tl.t + .1; fx(sfx_buzz(), s.twx, .5); s.tno = q('no', 'a', z(.5, .35)); s.tri = q('right', 'k', z(.5, .25)); s.tea = tl.t + .15; [fx(sfx_chomp(), s.tea + d, .9) for d in (0, .75)]
            tl.t = s.tea + 1.3; s.ty = q('yum', 'k', 0); fx(real(['applause_small', 'high_cheer', 'cheer_applause'][i % 3], .4, 1.8, .5), s.ty)
        else:
            s.tw = s.twx = s.tno = s.tri = s.tea = INF
            if s.game == 'act':
                s.thu = q('act', 'a', z(.8, .5), False); s.tact = q('do', 'k', .5); a2 = asound(r, 1.6, .2); s.tcall3 = tl.clip(a2, .1, kind='inst'); s.ad = tl.t + .5 - s.tact; s.tact2 = q('do', 'k', .7); s.ad = tl.t + .3 - s.tact
            else:
                s.thu = q('loud', 'a', .8, False); s.tbig = q('big', 'k', .4, False); fx(real('boing', .3), s.tbig); s.tsoft = q('soft', 'a', .7, False); s.tlow = q('low', 'k', .4, False); fx(real('twinkle', .2), s.tlow)
            g = (i // 2) % 4; s.ty = s.line(f'fg{g}', 'a', T_GOOD[g], .4); fx(real(['applause_small', 'high_cheer', 'cheer_applause'][i % 3], .4, 1.8, .5), s.ty)
        s.tco = q('come', 'k', z(.4, .2)); fx(sfx_pop(), s.tco, .6); tl.wait(z(.7, .4)); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg; r = s.r; h = 500; calling = (s.tact < INF and s.tcall3 <= T < s.tcall3 + 1.6) or s.tc2 <= T < s.tc2 + s.sd or s.th <= T < min(s.th + s.sd, s.tb); key = r['key']; ck = key + '_call' if calling and 'I_' + key + '_call' in SPR else key
        shake = sum(7 * math.sin((T - x) * 42) * (1 - (T - x) / .7) for x in s.rus if 0 <= T - x < .7)
        if T < s.tb:
            ph = SPH.get(r['spot'], 400); p = sprite(r['spot'], ph); py = 1000 - ph / 2; pt = 1000 - ph; wet = r['spot'] == 'P_water'; u = ease((T - s.ta) / .5); a = item(key, h); a = scl(a, min(1, .86 * p.shape[1] / a.shape[1])).copy(); top = pt + (95 if wet else 25) - (190 if key == 'giraffe' else 185 if key in ('duck', 'goose') else 125) * u + 8 * math.sin(T * 6); y = top + a.shape[0] / 2; cut = int((py + 10 if wet else 930) - top)
            if cut < a.shape[0]: a[max(cut, 0):, :, 3] = 0
            a[..., :3] = (70, 40, 60); blend(fr, a, AX, y); blend(fr, rot(p, shake, pivot_top=False) if shake else p, AX, py)
            blend(fr, text_spr('?', 170, color=(255, 214, 0), sw=12), AX + 330, 470 + 10 * math.sin(T * 3), 1 if T < s.tg and not calling else 0)
        else:
            e = T - s.tb; u = back(min(1, e / .45)); hop = 130 * math.sin(math.pi * min(1, e / .45)); sunburst(fr, e, AX, AY - 60)
            if e < .5: blend(fr, sprite(r['spot'], SPH.get(r['spot'], 400)), AX, 1000 - SPH.get(r['spot'], 400) / 2 + 300 * ease(e / .5), 1 - e / .5)
            ang = 0
            if s.twx <= T < s.twx + .9: ang = 9 * math.sin((T - s.twx) * 22) * (1 - (T - s.twx) / .9)             # "no, thank you"
            if s.thu <= T < s.tw: ang = 2.5 * math.sin(T * 26)
            if calling: hop += abs(math.sin(T * 10)) * 16
            if T >= s.ty: hop += abs(math.sin(T * 8)) * 26
            acting = s.tact <= T < s.tact + s.ad; mv = r.get('move')
            if acting and mv == 'hop': hop += abs(math.sin((T - s.tact) * 6)) * 120
            if acting and mv == 'wiggle': ang = 14 * math.sin(T * 9)
            if acting and mv == 'shake': ang = 5 * math.sin(T * 24)
            if acting and mv == 'stretch': h = h * (1 + .13 * abs(math.sin((T - s.tact) * 2.6)))
            if s.tbig <= T < s.tsoft: h = h * (1.10 + .02 * math.sin(T * 30))
            elif s.tsoft <= T < s.ty: h = h * .82
            friend(fr, ck, T, AX, AY + 25 * u - (h - 500) / 2 * (T >= s.thu), h * (.85 + .15 * u), hop, ang, balloon=(s.i * 40) % 180 if T >= s.tco else None)
            confetti(fr, e, 50 + s.i, AX, 60); confetti(fr, T - s.ty, 70 + s.i, AX, 40)
            mx, my = AX + r['mouth'][0] * h, AY + 25 + r['mouth'][1] * h; hx, hy = s.MX - 235, s.MY + 45
            def carry(food, t0, t1, eat):
                g = sprite('F_' + food, 200); k0 = 215 / g.shape[1] if g.shape[1] > 215 else 1; g = scl(g, k0) if k0 < 1 else g
                if t0 <= T < t1: blend(fr, scl(g, pop(T, t0, .3)), hx, hy + 8 * math.sin(T * 6))
                elif t1 <= T < t1 + .45 and not eat: v = ease((T - t1) / .45); blend(fr, g, hx + (mx + 150 - hx) * v, hy + (my - hy) * v)
                elif t1 + .45 <= T < t1 + 1.0 and not eat: v = (T - t1 - .45) / .55; blend(fr, rot(g, 260 * v, pivot_top=False), mx + 150 + 500 * v, my - 420 * v + 700 * v * v, 1 - v * .7)   # bounces away
                elif eat and t1 <= T < t1 + 1.5: v = ease(min(1, (T - t1) / .4)); z = 1 if T < t1 + .4 else max(.02, 1 - (T - t1 - .4) / 1.05); blend(fr, scl(g, z), hx + (mx - hx) * v, hy + (my + 30 - hy) * v)
            if s.game == 'feed': carry(r['wrong'], s.tw, s.twx - .35, False); carry(r['food'], s.tri, s.tea - .1, True)
            if s.tea + .3 <= T < s.ty + 1.2:
                for j in range(5): ph = (T * .8 + j / 5) % 1; blend(fr, heart_spr(40 + 24 * ph), AX - 240 + j * 120, 470 - ph * 150, 1 - ph)
        look = 'party' if s.tact <= T < s.ty else 'shy' if s.tsoft <= T < s.ty else 'shock2' if s.tbig <= T < s.tsoft else 'excited' if T < s.th else 'think' if T < s.tn[0] else 'excited' if T < s.tb else 'wow' if T < s.thl else 'cheer' if T < s.thu else 'worried' if T < s.tw and 'L_worried' in SPR else 'shock2' if s.twx <= T < s.tno else 'hi' if T < s.tea else 'love' if T < s.tco and 'L_love' in SPR else 'thumbs_up'
        s.people(fr, t, T, look, dance=s.tact <= T < s.tact + s.ad); s.talk(fr, T)
        if calling: t0 = s.tcall3 if s.tact < INF and T >= s.tcall3 else s.tc2 if T >= s.tc2 else s.th; blend(fr, rot(scl(call_bubble(r['call'], NUMCOL[(s.i * 4) % 10], min(125, 1150 // len(r['call'])), s.i), back(min(1, (T - t0) / .3)) * (1 + .04 * math.sin(T * 14))), 3 * math.sin(T * 10), pivot_top=False), min(AX + 385, W - 20 - call_bubble(r['call'], NUMCOL[(s.i * 4) % 10], min(125, 1150 // len(r['call'])), s.i).shape[1] / 2 * 1.08), 370)
        cur = max([j for j, x in enumerate(s.tn) if T >= x], default=-1)
        if cur >= 0 and T < s.tb: blend(fr, scl(R.circle_spr(85, NUMCOL[cur * 3], str(cur + 1)), pop(T, s.tn[cur], .3)), AX, 200)
        if s.tb <= T < s.tb + 1.1: blend(fr, scl(fword_spr('PEEKABOO!', 150, 2), back(min(1, (T - s.tb) / .3))), AX, 180)
        if s.ts <= T < s.thu + .3: party_frame(fr, 'wood_sign' if s.fast == 2 else PFRAMES[(s.i * 2 + 1) % len(PFRAMES)], r['word'], 'blank', s.i, AX, 215, 640, pop(T, s.ts), 1 if T < s.thu else 1 - (T - s.thu) / .3)
        if s.game == 'act' and s.thu <= T < s.ty + 1: blend(fr, scl(badge(r['pill'], (123, 31, 162), 66), pop(T, s.thu, .3)), AX, 130)
        if s.game == 'loud':
            if s.thu <= T < s.tsoft: blend(fr, scl(badge('Say it LOUD!', (211, 47, 47), 66), pop(T, s.thu, .3)), AX, 85)
            if s.tbig <= T < s.tsoft: blend(fr, scl(fword_spr(r['word'].upper() + '!', 170, s.i), pop(T, s.tbig, .25) * (1 + .04 * math.sin(T * 30))), AX, 245)
            if s.tsoft <= T < s.ty: blend(fr, scl(badge('Shh... whisper!', (92, 107, 192), 60), pop(T, s.tsoft, .3)), AX, 85)
            if s.tlow <= T < s.ty: blend(fr, fword_spr(r['word'].lower(), 80, s.i), AX, 230)
        if s.tno <= T < s.ty + 1.3:
            c = badge(f"The {r['word'].lower()} eats {r['eats']}!", (46, 125, 50), 62, 'F_' + r['food']); blend(fr, scl(c, pop(T, s.tno, .3)), AX, 130)
        blend(fr, scl(badge(f'Friends {s.i + (T >= s.tco)}/{s.n}', (230, 81, 0), 44), 1 + .18 * max(0, 1 - abs(T - s.tco - .25) / .25)), 200, 72); zoom_punch(fr, T - s.tb, .05)
class Walk(AS):
    """the parade grows: Monkey leads, every friend found so far follows"""
    def __init__(s, tl, ks, bg, ln):
        super().__init__(tl); s.ks = ks[::-1][:5]; s.nk = len(ks); s.bg = farm_bg(bg); tl.clip(sfx_whoosh(), at=tl.t, vol=.4, kind='sfx'); s.tl_ = s.line(ln[0], ln[1], ln[2], .7); s.t1 = max(tl.t + .7, s.t0 + 4.2); tl.t = s.t1; s.d = s.t1 - s.t0
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg; u = t / s.d; x0 = 1150 - 950 * u; hop = lambda p: abs(math.sin(T * 7 + p)) * 26
        for j in reversed(range(len(s.ks))): friend(fr, s.ks[j], T, x0 + 660 + j * 380, 790, 330, hop(j + 1), 3 * math.sin(T * 7 + j), ((s.nk - 1 - j) * 40) % 180, j)
        friend(fr, 'monkey', T, x0 + 320, 810, 300, hop(.5), 4 * math.sin(T * 7)); lulo_draw(fr, t, 'cheer', x0, 800 - hop(0), 340)
        l = s.who(T)
        if l: b = speech_bubble(l[3], (255, 112, 67), 50, tail='right'); blend(fr, scl(b, pop(T, l[0], .25)), min(max(x0 + 230, b.shape[1] / 2 + 15), W - b.shape[1] / 2 - 15), 500)
class Roll(AS):
    """review: the seven newest friends pop up one by one while Monkey says their names"""
    def __init__(s, tl, rs, bg, ln):
        super().__init__(tl); s.rs = rs; s.bg = farm_bg(bg); tl.clip(real('p_horn', .3), at=tl.t + .05, kind='sfx'); s.tt = s.line(ln[0], 'k', ln[1], .3); tl.wait(.3); s.ts = []
        for r in rs: s.ts.append(tl.clip(V(r['key'] + '_rep'), .1)); tl.clip(sfx_pop(), at=s.ts[-1], vol=.5, kind='sfx'); tl.t = max(tl.t, s.ts[-1] + 1.15)
        s.tg = s.line('fg0', 'a', T_GOOD[0], .1); tl.clip(real('cheer_applause', .4, 2, .5), at=s.tg, kind='sfx'); tl.wait(.6); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg; blend(fr, fword_spr('HELLO, FRIENDS!', 110, 4), 960, 95); cur = max([j for j, x in enumerate(s.ts) if T >= x], default=-1)
        for j, r in enumerate(s.rs):
            if T < s.ts[j]: continue
            row = j >= 4; x = (510 + (j - 4) * 450) if row else (285 + j * 450); y = 690 if row else 330; on = j == cur and T < s.ts[j] + 1.1; z = pop(T, s.ts[j], .3); h = 265 * (1.1 if on else 1)
            a = item(r['key'], max(8, h * z)); blend(fr, a, x, y - (abs(math.sin(T * 9)) * 22 if on or T > s.tg else 0)); blend(fr, scl(badge(r['word'], [(211, 47, 47), (46, 125, 50), (57, 73, 171), (230, 81, 0), (0, 121, 107), (25, 118, 210), (173, 20, 87)][j], 46), z), x, y + 172)
        s.LX, s.MX = 130, 1790; s.LY = s.MY = 900; l = s.who(T); j = abs(math.sin(T * 9)); lulo_draw(fr, t, 'cheer', 135, 905 - (j * 12 if l and l[2] == 'a' else 0), 270); friend(fr, 'monkey', T, 1780, 915, 240, hop=j * 24 if (cur >= 0 and T < s.tg) or (l and l[2] == 'k') else 0)
        if l and T < s.ts[0]: b = speech_bubble(l[3], (255, 112, 67), 50); blend(fr, scl(b, pop(T, l[0], .25)), W - b.shape[1] / 2 - 20, 730)
        confetti(fr, T - s.tg, 21, 960, 80)
class BigEnd(AS):
    def __init__(s, tl, T):
        super().__init__(tl); s.ks = [r['key'] for r in T.ROUNDS]; s.bg = farm_bg('party_room'); s.L_ = T.END; tl.clip(real('p_horn', .35), at=tl.t + .1, kind='sfx'); s.t = [s.line(*T.END[0], .5)]; tl.clip(real('cheer_applause', .4, 2.5, .6), at=tl.t, kind='sfx'); tl.wait(.4); s.td = tl.t; s.sn = []
        for r in [T.ROUNDS[j] for j in (0, 1, 2, 6, 14, 27)]: s.sn.append((tl.t, r['key'])); tl.clip(asound(r, 1.0, .17), at=tl.t, kind='inst'); tl.t += .95
        tl.wait(.3); s.t.append(s.line(*T.END[1], .2)); s.dance = tl.t; s.dn = 8.0; tl.wait(s.dn); s.t += [s.line(k, r, x, .3) for k, r, x in T.END[2:]]; tl.clip(real('high_cheer', .4, 2.5, .6), at=s.t[-1], kind='sfx'); tl.wait(1.6); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg; on = next((k for a, k in s.sn if a <= T < a + .95), None)
        for j, k in enumerate(s.ks):
            n0 = 10 if j < 10 else 9; row = 0 if j < 10 else 1 if j < 19 else 2; q = j if row == 0 else (j - 10) % 9; x = 960 + (q - (n0 - 1) / 2) * 188; y = (345, 515, 685)[row]; big = k == on
            friend(fr, k, T, x, y, (205, 215, 225)[row] * (1.25 if big else 1), abs(math.sin(T * 6.6 + j * .7)) * (34 if big or s.dance <= T else 14), 5 * math.sin(T * 6 + j), None, j)
        blend(fr, sprite('PT_cake', 260), 960, 955); s.LX, s.MX, s.LY, s.MY = 205, 1700, 875, 885; s.people(fr, t, T, 'party', dance=True); l = s.who(T)
        if l: a = l[2] == 'a'; b = speech_bubble(l[3], (38, 166, 154) if a else (255, 112, 67), 46, tail='left' if a else 'right'); hw = b.shape[1] / 2; blend(fr, scl(b, pop(T, l[0], .25)), max(hw + 15, 330) if a else min(W - hw - 15, 1570), 665 if hw < 330 else 660)
        blend(fr, fword_spr('PARTY TIME!' if T < s.t[-1] else 'BYE-BYE!', 125, 3), 960, 125)
        for q, c in enumerate((s.t0 + .2, s.td, s.dance, s.dance + 2, s.t[-1])): confetti(fr, T - c, 5 + q, 960, 80)
T_GOOD = ["Great job, Monkey!"] * 4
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
HI = None       # the last 3D picture at full size (render_master puts it back under the 2D drawing: no upscaling)
class Clip3D:
    """frames (30 fps) and character head positions of a three.js scene rendered by three/cap3d.mjs"""
    def __init__(s, f): s.f = f; s.cap = None; s.i = -1; s.img = None; s.pos = None
    def at(s, t):
        import json
        if s.cap is None: s.cap = cv2.VideoCapture(s.f); s.n = int(s.cap.get(7)); s.pos = json.load(open(s.f + '.json'))
        i = min(max(0, int(t * 30 + 1e-6)), s.n - 1)
        if i != s.i:
            if i < s.i or i > s.i + 40: s.cap.set(cv2.CAP_PROP_POS_FRAMES, i); s.i = i - 1
            while s.i < i: ok, im = s.cap.read(); assert ok, s.f; s.i += 1
            s.hi = im if im.shape[1] > W else None; s.img = im if im.shape[1] == W else cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA if im.shape[1] > W else cv2.INTER_CUBIC)
        global HI; HI = (s.hi, s.img)
        return s.img, s.pos[i]
def bub3(s, fr, T, pos):
    """2D speech bubble over the speaker's head in the 3D picture"""
    l = s.who(T)
    if not l or (not l[4] and hasattr(s, 'rel')): return
    a = l[2] == getattr(s, 'host', 'a')
    if getattr(s, 'l3', 0) and not a:                                   # the child at home answers: text at the bottom
        blend(fr, scl(badge(l[3], (233, 30, 99) if getattr(s, 'host', 'a') == 'a' else (57, 73, 171), 58), pop(T, l[0], .25)), 960, 1000); return
    x, y = pos[0 if a else 1]; x *= W; y = y * H + getattr(s, 'bdy', 0); b = speech_bubble(l[3], (38, 166, 154) if a else (255, 112, 67), 40 if isinstance(s, PCold) else 50, tail='left' if a else 'right'); hw, hh = b.shape[1] / 2, b.shape[0] / 2
    off = hw * .44; mr = W - 15
    if getattr(s, 'avoid', 0) and not a and abs(pos[0][1] * H - (y - 60)) < 230 and pos[0][0] * W > x: mr = pos[0][0] * W - 150
    blend(fr, scl(b, pop(T, l[0], .25)), min(max(x + (off if a else -off), hw + 15), mr - hw), 350 if isinstance(s, PCold) else max(y - hh + 6, hh + 20))
JOBS = []; DIR3 = 'three/party_hd/'
def job(kind, args, dur, name): f = f'{DIR3}{name}.mp4'; JOBS.append(dict(kind=kind, args=args, dur=round(dur + .3, 2), out='party/' + name + '.mp4')); return Clip3D(f)
class PCold3(PCold):
    def __init__(s, tl, T): super().__init__(tl, T); s.c = job('cold', [s.ks, 0], s.t1 - s.t0, 'cold')
    def draw(s, fr, t): im, p = s.c.at(t); fr[:] = im; bub3(s, fr, t + s.t0, p)
class PTease(AS):
    """0-3 s: the big party itself (footage of the carousel) + the goal of the video"""
    def __init__(s, tl, T):
        super().__init__(tl); s.c = Clip3D(DIR3 + 'tease.mp4'); tl.clip(real('p_horn', .35), at=.02, kind='sfx'); tl.clip(real('high_cheer', .4, 2.5, .5), at=.05, kind='sfx'); tl.t = .3; s.line(*T.TEASE, 0, False); tl.t = max(tl.t + .15, 3.0); s.t1 = tl.t
    def draw(s, fr, t):
        i = int((t + 2.6) * 30); c = s.c
        if c.cap is None: c.cap = cv2.VideoCapture(c.f)
        if i != c.i:
            if i != c.i + 1: c.cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            ok, im = c.cap.read(); assert ok; c.i = i; c.img = im[270:1350, 240:2160].copy()          # rendered at 2400x1350, close-up without upscaling
        fr[:] = c.img; blend(fr, scl(fword_spr("MONKEY'S PARTY!", 125, 3), min(1, .8 + t) * (1 + .02 * math.sin(t * 13))), 960, 120)
        blend(fr, scl(badge('Find 28 friends!', (211, 47, 47), 72), pop(t, .7, .3)), 1560, 985)
class Walk3(Walk):
    def __init__(s, tl, ks, bg, ln, i, q):
        super().__init__(tl, ks, bg, ln); kind = ('train', 'balloon', 'boat')[q % 3]; new = ks[::-1][:3]; args = [['monkey_call'] + new, q % 4] + ([False] if kind == 'train' else []); s.c = job(kind, args, s.d, f'w{i:02d}')
        if kind == 'train': tl.clip(LI.level(LVE.chug(18), .05), at=s.t0 + .1, kind='sfx'); tl.clip(LI.level(LVE.whistle(.6), .10), at=s.t0 + .1, kind='sfx')
        elif kind == 'boat': tl.clip(real('splash', .35), at=s.t0 + .1, kind='sfx')
        else: tl.clip(sfx_whoosh(.9), at=s.t0 + .2, vol=.4, kind='sfx')
    def draw(s, fr, t): im, p = s.c.at(t); fr[:] = im; bub3(s, fr, t + s.t0, p)
class BigEnd3(BigEnd):
    def __init__(s, tl, T): super().__init__(tl, T); s.c = job('carousel', [s.ks], s.dn, 'carousel')
    def draw(s, fr, t):
        T = t + s.t0; u = T - s.dance
        if 0 <= u < s.dn:
            im, _ = s.c.at(u)
            if u < .25 or u > s.dn - .25: super().draw(fr, t); a = min(1, u / .25, (s.dn - u) / .25); cv2.addWeighted(im, a, fr, 1 - a, 0, dst=fr)
            else: fr[:] = im
            blend(fr, scl(fword_spr('PARTY TIME!', 125, 3), 1 + .03 * math.sin(T * 13)), 960, 120)
        else: super().draw(fr, t)
def voices(T, vd='voice_party2'):
    os.makedirs(vd, exist_ok=True); A = [*T.COLD, *([T.TEASE] if hasattr(T, 'TEASE') else []), *getattr(T, 'WALK', []), *T.END, ('boo', 'k', "Peekaboo!")]; A += [*getattr(T, 'GOOD', [])]; A += [*T.WALKS.values(), *[(k, 'k', x) for k, x in T.ROLL.values()]] if hasattr(T, 'WALKS') else []; ro = dict(do='k', big='k', low='k', guess='k', hello='k', rep='k', rep2='k', hungry='k', yum='k', wrong='k', right='k', come='k')
    for r in T.ROUNDS: A += [(f"{r['key']}_{a}", ro.get(a, 'a'), x) for a, x in r['lines'].items()]
    for j in range(3): R.VOICE[f'vn{j+1}'] = sf.read(f'voice_veh/vn{j+1}.wav')[0].astype(np.float32)
    for k, r, x in A:
        f = f'{vd}/{k}.wav'
        if not os.path.exists(f) and k.endswith(('_rep', '_big', '_low')):      # single words: try readings until the word is heard correctly
            w = x.rstrip('!.').split('!')[0].split(',')[0]; an = 'An' if w[0] in 'AEIOUaeiou' else 'A'; nz = lambda z: ''.join(c for c in z.lower() if c.isalpha()); best = None
            for tx, sp in [(x, .92), (x, .82), (x, 1.0)] + [(z, q) for z in ((f'{an} {w}!',) if k.endswith('_rep') else (f'{an} {w}! {an} {w}!', f'{w}, {w}!', f'{an} {w}!')) for q in (.92, .85, 1.0)]:
                
                try: a = kid(tx, sp)
                except IndexError: continue                    # the model returned silence
                hh = heard(a); best = a if best is None else best
                if nz(hh) == nz(tx): best = a; print('OK ', k, tx, sp, flush=True); break
            else: print('CHECK', k, x, '|', hh, flush=True)
            sf.write(f, best * (.42 if k.endswith('_low') else 1), 24000)
        if not os.path.exists(f): a = level_voice(say(x, .92)) if r == 'a' else kid(x, .92 if len(x) < 14 else 1.0); sf.write(f, a * (.42 if k.endswith('_low') else 1), 24000); hh = heard(a); nm = lambda z: ''.join(c for c in z.lower() if c.isalpha()); print('OK ' if nm(hh) == nm(x) else 'CHECK', k, r, x, '|', hh, flush=True)
        R.VOICE[k] = sf.read(f)[0].astype(np.float32)
def build_full(T):
    T_GOOD[:] = [x[2] for x in T.GOOD]; tl = TL(); JOBS.clear(); q3 = 0; tl.scenes.append((PTease if hasattr(T, 'TEASE') else PCold3)(tl, T)); n = len(T.ROUNDS); ks = [r['key'] for r in T.ROUNDS]; tl.chapters = [(0, "Monkey's Party")]; cyc = ['rainbow', 'forest', 'meadow', 'beach', 'fence', 'jungle', 'farm']; last = 'rainbow'; c = 0
    for i, r in enumerate(T.ROUNDS):
        if i:
            while cyc[c % 7] in (last, r['bg']): c += 1
            b = cyc[c % 7]; c += 1
            if i in T.ROLL: tl.chapters.append((tl.t, 'Hello, friends!')); tl.scenes.append(Roll(tl, T.ROUNDS[i - 7:i], {7: 'beach', 14: 'fence', 21: 'rainbow'}[i], T.ROLL[i]))
            elif i % 2: tl.scenes.append(Walk3(tl, ks[:i], b, T.WALKS[i], i, q3)); q3 += 1
            else: tl.scenes.append(Walk(tl, ks[:i], b, T.WALKS[i]))
        tl.chapters.append((tl.t, r['word'])); tl.scenes.append(Friend(tl, r, i, n)); last = r['bg']
    tl.chapters.append((tl.t, 'Party time!')); tl.scenes.append(BigEnd3(tl, T)); return tl
def build(T):
    os.environ['EGG_DEMO'] = '1'; E.build(importlib.import_module('topics.egg_story')); voices(T); load = lambda d, p: [SPR.__setitem__(p + f[:-4], load_rgba(f'assets/{d}/{f}')) for f in os.listdir('assets/' + d) if f.endswith('.png')]
    load('wild_hd', 'I_'); load('farm_hd', 'I_'); load('food_hd', 'F_'); load('party_hd', 'PT_'); load('lulo_hd', 'L_'); SPR['I_monkey'] = SPR['I_monkey_call']; SPR['I_duck'] = SPR['I_duck_call']; SPR['I_cat'] = SPR['F_cat_eat']; SPR['P_rock'] = rock_spr(); SPR['P_log'] = log_spr(); SPR['P_water'] = water_spr(); SPR['I_blank'] = np.zeros((40, 2, 4), np.uint8)
    if hasattr(T, 'WALKS'): return build_full(T)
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
