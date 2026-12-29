"""Two-role demo: Lulo (adult voice) + little Monkey (kid voice) open one egg. python3 duo_demo.py out/name [--preview t,t]"""
import sys, os, math, subprocess, importlib, numpy as np, soundfile as sf
import eggs as E, render as R, lib_instr as LI
from eggs import *
from lib_tts import say, kid, level_voice, heard
LINES = [('l1', 'a', "Look, Monkey! A surprise egg!"), ('k1', 'k', "Wow! I love surprise eggs!"), ('l2', 'a', "Listen! Something is inside!"),
         ('k2', 'k', "I hear boom, boom, boom!"), ('l3', 'a', "Let's count together!"), ('kn1', 'k', "One!"), ('kn2', 'k', "Two!"), ('kn3', 'k', "Three!"),
         ('l4', 'a', "It's a drum!"), ('k4', 'k', "Yay! I found a drum!"), ('l5', 'a', "Say it with me... drum!"), ('k5', 'k', "Drum!"),
         ('l6', 'a', "Let's play the drum!"), ('k6', 'k', "Boom, boom, boom!"), ('l7', 'a', "Great job, everyone!")]
TX = {k: t for k, _, t in LINES}
def voices():
    os.makedirs('voice_duo', exist_ok=True)
    for k, r, t in LINES:
        f = f'voice_duo/{k}.wav'
        if not os.path.exists(f):
            a = level_voice(say(t, .92)) if r == 'a' else kid(t); sf.write(f, a, 24000); print(k, r, t, '|', heard(a), round(len(a) / 24000, 2), flush=True)
        R.VOICE[k] = sf.read(f)[0].astype(np.float32)
class Duo(R.Scene):
    def __init__(s, tl):
        super().__init__(tl.t); s.t = {}; c = lambda k, g: s.t.__setitem__(k, tl.clip(V(k), g))
        tl.clip(sfx_whoosh(), at=.1, vol=.5, kind='sfx'); tl.clip(real('e_boing1', .4), at=.6, kind='sfx'); tl.wait(.5)
        c('l1', .35); c('k1', .4); c('l2', .3); s.hint = LI.muffled(LI.tune('drum'), times=1); s.th = tl.clip(s.hint, .3, kind='inst')
        c('k2', .4); c('l3', .4); s.n = []; c0 = tl.t
        for j in range(3):
            tl.clip(V(f'kn{j + 1}'), at=c0 + j); s.n.append(c0 + j); tl.clip(real('e_crack2', .4, .5), at=c0 + j + .45, kind='sfx')
        s.tc = tl.t = c0 + 3; tl.clip(real('e_crack1', .6, 1.2), at=s.tc, kind='sfx'); tl.clip(sfx_pop(), at=s.tc + .25, vol=.6, kind='sfx')
        s.tune = LI.level(LI.tune('drum')); s.tt = s.tc + .45; tl.clip(s.tune, at=s.tt, kind='inst'); tl.t = s.tt + len(s.tune) / SR * .8
        c('l4', .4); c('k4', .6); c('l5', .7); c('k5', .9); c('l6', .3); s.play = LI.level(LI.play('drum')); c('k6', .1)
        s.tp = tl.clip(s.play, .1, kind='inst'); c('l7', .2); tl.clip(real('high_cheer', .4, 1.8, .5), at=s.t['l7'], kind='sfx'); tl.wait(1.4); s.t1 = tl.t
    def talking(s, T): return next((k for k, t in s.t.items() if t <= T < t + len(R.VOICE[k]) / SR), None) or next((f'kn{j+1}' for j, t in enumerate(s.n) if t <= T < t + .6), None)
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = E.STAGE; who = s.talking(T); tt = s.t
        if T < s.tc:
            u = ease(min(1, max(0, (T - .1) / .55))); x = 2150 + (EX - 2150) * u; ang = -360 * (1 - u)
            if s.th <= T < s.n[0]: ang = 6 * math.sin(T * 14) * (T < s.th + len(s.hint) / SR)
            for tn in s.n:
                if 0 <= T - tn - .45 < .3: ang = 10 * math.sin((T - tn) * 40)
            blend(fr, rot(egg_cracked(0, sum(T >= tn + .45 for tn in s.n) / 3), ang, pivot_top=False), x, EY); notes(fr, T, s.th, len(s.hint) / SR, EX, EY - 120, 3, n=7, size=48)
        else:
            e = T - s.tc; top, bot = egg_halves(0); u = back(min(1, max(0, (e - .15) / .5))); sunburst(fr, e - .2, EX, EY - 100)
            dn = math.sin((T - s.tp) * 9) if s.tp <= T < tt['l7'] else 0
            if e > .15: blend(fr, rot(item('drum', max(340 * u, 8)), 6 * dn, pivot_top=False), EX, EY + 10 - abs(dn) * 20)
            bo = min(1, max(0, (e - .6) / .6))
            if bo < 1: blend(fr, bot, EX, EY + 60 * bo, 1 - bo)
            if e < 1.4: v = e / 1.4; blend(fr, rot(top, -200 * v, pivot_top=False), EX - 520 * v, EY - 90 - 600 * v + 900 * v * v, 1 - v * .6)
            notes(fr, T, s.tt, len(s.tune) / SR, EX, EY - 60, 10, n=8); notes(fr, T, s.tp, len(s.play) / SR, EX, EY - 60, 20, n=10, spread=600); confetti(fr, e - .2, 50, EX, 60); confetti(fr, T - tt['l7'], 51, EX, 60)
        for j, tn in enumerate(s.n):
            if tn <= T < tn + .95: blend(fr, scl(R.circle_spr(80, NUMCOL[j * 3], str(j + 1)), pop(T, tn, .3)), EX, 210)
        if tt['l5'] <= T < tt['l6']: party_frame(fr, 'wood_sign', 'Drum', 'drum', 0, EX, 215, 620, pop(T, tt['l5']), 1.0)
        # speakers: whoever talks bounces and is slightly bigger
        kt = bool(who and who[0] == 'k'); lt = bool(who and who[0] == 'l'); dance = s.tp <= T < tt['l7']
        lk = 'thumbs_up' if T >= tt['l7'] else 'party' if dance else 'wow' if s.tc <= T < tt['k4'] else 'think' if tt['l2'] <= T < tt['k2'] else 'excited' if lt else 'cheer'
        lulo_draw(fr, t, lk, 300 + (18 * math.sin(T * 10) if dance else 0), 720 - (abs(math.sin(T * 9)) * 14 if lt else 0), 430)
        mk, off = alive(item('monkey', 330), T, amp=.03); hop = abs(math.sin(T * 9)) * (30 if kt or dance else 0); blend(fr, mk, 1600, 770 + off - hop)
        if kt:
            k = next(k for k in (who,)); st = tt.get(k, s.n[int(k[2]) - 1] if k.startswith('kn') else 0)
            if not k.startswith('kn'): bs = speech_bubble(TX[k], (255, 112, 67), 50); blend(fr, scl(bs, pop(T, st, .25)), 1530, 440)
        elif lt and who not in ('l5',): bs = speech_bubble(TX[who], (38, 166, 154), 50, tail='left'); blend(fr, scl(bs, pop(T, tt[who], .25)), 430, 370)
        zoom_punch(fr, T - s.tc, .04)
if __name__ == '__main__':
    voices(); os.environ['EGG_DEMO'] = '1'; E.build(importlib.import_module('topics.egg_story')); SPR['I_monkey'] = load_rgba('assets/wild_hd/monkey_call.png')
    tl = TL(); tl.chapters = []; tl.scenes.append(Duo(tl)); R.CUR_T = E._M; out = sys.argv[1]; print('duration', round(tl.t, 1), {k: round(v, 1) for k, v in tl.scenes[0].t.items()}, tl.scenes[0].tc)
    if len(sys.argv) > 2: R.render(tl, out, [float(x) for x in sys.argv[3].split(',')]); sys.exit()
    R.mix(tl, out + '.wav', 31); R.render(tl, out)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.video.mp4', '-i', out + '.wav', '-vf', 'scale=2560:1440:flags=lanczos', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-maxrate', '7500k', '-bufsize', '15000k', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + '_1440p.mp4'], check=True); print('ALLDONE')
