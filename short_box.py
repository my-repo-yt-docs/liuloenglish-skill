"""Vertical 3D Short 'Who's in the box?' (sound guessing, New Year's Eve ending). short_box.py prev t,t | full"""
import sys, os, json, subprocess, numpy as np, cv2, soundfile as sf, importlib
import moon as M; from moon import *
AP = M.AP; R = AP.R; SR = R.SR; VD = 'voice_box'; os.makedirs(VD, exist_ok=True)
VO = [('guess', 'a', "Guess who is in the box!"), ('duck', 'k', "It's a duck!"), ('next', 'a', "Listen! Another one!"), ('horse', 'k', "It's a horse!"), ('last', 'a', "One more! Listen!"), ('me', 'k', "Surprise! It's me, Monkey!"), ('ny', 'k', "Happy New Year!"), ('party', 'a', "Come to Monkey's party!")]
nm = lambda z: ''.join(c for c in z.lower() if c.isalpha()); D = {}
for k, r, x in VO:
    f = f'{VD}/{k}.wav'
    if not os.path.exists(f):
        best = None
        for sp in ((.95,) if r == 'a' else (1.0, .92, .85, 1.08)):
            a = AP.level_voice(AP.say(x, sp)) if r == 'a' else AP.kid(x, sp); h = AP.heard(a); best = best or (a, h)
            if nm(h) == nm(x): best = (a, h); break
        sf.write(f, best[0], 24000); print('OK ' if nm(best[1]) == nm(x) else 'CHECK', k, x, '|', best[1])
    D[k] = sf.read(f)[0].astype(np.float32)
CNT = [sf.read(f'voice_veh/vn{j}.wav')[0].astype(np.float32) for j in (3, 2, 1)]
rd = {r['key']: r for r in importlib.import_module('topics.animal_party_full').ROUNDS}
mk, sr0 = sf.read('assets/sfx_animals/monkey.wav'); mk = mk if mk.ndim == 1 else mk.mean(1); mk = np.interp(np.arange(0, len(mk) / sr0, 1 / SR), np.arange(len(mk)) / sr0, mk).astype(np.float32); a0 = int(np.argmax(np.abs(mk) > .15 * np.abs(mk).max())); mk = mk[a0:a0 + int(1.5 * SR)]; mk[-2000:] *= np.linspace(1, 0, min(2000, len(mk)))[:len(mk[-2000:])]
SND = dict(duck=AP.asound(rd['duck'], 1.4), horse=AP.asound(rd['horse'], 1.6), monkey_call=LI.level(mk, .16))
tl = AP.TL(); fx = lambda a, at, v=1: tl.clip(a, at=at, vol=v, kind='sfx'); say_ = lambda k, at: (tl.clip(D[k], at=at), at + len(D[k]) / SR)[1]; snd = lambda k, at: (tl.clip(SND[k], at=at, kind='inst'), [at, at + len(SND[k]) / SR])[1]
def openbox(p): fx(real('e_crack1', .5, 1.2), p - .05); fx(sfx_pop(), p, 1); fx(real('kids_woah', .35, 1.5, .4), p + .15); fx(real('sparkle', .3), p + .1); fx(sfx_whoosh(), p, .5)
RD = []; s1 = snd('duck', .15); e = say_('guess', s1[1]); s2 = snd('duck', e); p = s2[1] + .15; openbox(p); e = say_('duck', p + .35); c = snd('duck', e); go = c[1]
RD.append(dict(key='duck', t0=0, snd=[s1, s2], pop=p, calls=[c], go=go, h=3.35, s=1.9)); fx(sfx_whoosh(), go, .5); C0 = []
t = go + .35; fx(sfx_pop(), t + .28, .7)
for k, vo, lab, h, sm in (('horse', 'next', 'horse', 3.4, 2.1), ('monkey_call', 'last', 'me', 3.5, 2)):
    e = say_(vo, t + .1); s1 = snd(k, max(e, t + .4)); c0 = s1[1] + .1; C0.append(c0)
    for j in range(3): tl.clip(CNT[j], at=c0 + j); fx(sfx_tick(), c0 + j, .8)
    p = c0 + 3.0; openbox(p); e = say_(lab, p + .3)
    if k == 'horse': c = snd(k, e); go = c[1]; fx(sfx_whoosh(), go, .5); RD.append(dict(key=k, t0=t, snd=[s1], pop=p, calls=[c], go=go, h=h, s=sm)); t = go + .35; fx(sfx_pop(), t + .28, .7)
    else: RD.append(dict(key=k, t0=t, snd=[s1], pop=p, calls=[[p, p + 1.2]], go=999, h=h, s=sm))
FW = e + .05; ny = e + .1; [fx(real('firework', .4) if False else sfx_pop(), FW + .42 * j, .5) for j in range(6)]; fx(real('cheer_applause', .35, 2.6, .5), ny); fx(real('p_horn', .35), ny); e = say_('ny', ny); tp = e + .15; e = say_('party', tp); tl.t = e + .6; DUR = tl.t
Eg = dict(rd=RD, fw=FW); W_, H_ = 1080, 1920; R.W, R.H = W_, H_; print('dur', round(DUR, 2), [(r['key'], round(r['t0'], 2), round(r['pop'], 2)) for r in RD], 'C0', C0, 'FW', FW)
TI = [fword_spr("WHO'S IN", 165, 1), fword_spr('THE BOX?', 165, 4)]; NY = [fword_spr('HAPPY', 175, 2), fword_spr('NEW YEAR!', 175, 5)]
QM = scl(text_spr('?', 260, color=(255, 214, 0), sw=22), .8); QM = AP.cv2.copyMakeBorder(QM, 14, 14, 14, 14, 0, value=(0, 0, 0, 0)); _a = cv2.dilate(QM[..., 3], np.ones((3, 3), np.uint8), iterations=7); _k = QM[..., 3:] / 255.; QM = np.dstack([(np.array([102, 24, 60]) * (1 - _k) + QM[..., :3] * _k).astype(np.uint8), _a])
SAY = dict(duck=('QUACK!', (255, 160, 0), 'Duck'), horse=('NEIGH!', (141, 85, 36), 'Horse'), monkey_call=('OOH OOH!', (121, 85, 72), 'Monkey'))
def over(fr, t):
    B = lambda s, x, y, t0, d=.3: blend(fr, scl(s, pop(t, t0, d)) if t < t0 + d else s, x, y)
    if t < FW:
        for j, s in enumerate(TI): blend(fr, s, 540, 250 + 150 * j)
    else:
        for j, s in enumerate(NY): B(s, 540, 260 + 165 * j, ny + .12 * j)
        if t >= tp: B(badge("Come to Monkey's party!", (211, 47, 47), 70), 540, 1610, tp)
    for q, r in enumerate(RD):
        w, col, nmx = SAY[r['key']]
        for a in [*r['snd'], *(r['calls'] if q < 2 else [])]:
            if a[0] <= t < a[1]: s = AP.call_bubble(w, col, 140 if len(w) < 7 else 118, 1, -1); blend(fr, scl(s, pop(t, a[0], .2)), min(805, 1062 - s.shape[1] / 2), 545 if t > r['pop'] else 640)
        lab = r['pop'] + .3
        if r['t0'] + (.3 if q else 0) <= t < r['pop']: on = any(a[0] <= t < a[1] for a in r['snd']); blend(fr, QM, 540, 1085 - (abs(math.sin(t * 13)) * 26 if on else 0))
        if lab <= t < (r['go'] if q < 2 else FW) and not any(a[0] <= t < a[1] for a in (r['calls'] if q < 2 else [])): B(badge(nmx, (57, 73, 171), 92), 540, 1095, lab)
        if q and C0[q - 1] <= t < r['pop']: n = min(2, int(t - C0[q - 1])); B(fword_spr(str(3 - n), 300, 2 - n), 540, 640, C0[q - 1] + n, .2)
if __name__ == '__main__':
    J = dict(kind='boxGame', args=[Eg], out='short/box.mp4', dur=DUR); cap = lambda j: (json.dump(dict(tex='tex_box', w=W_, h=H_, jobs=[j]), open('three/s4.json', 'w')), subprocess.run('rm -f prev/*; node cap3d.mjs s4.json', shell=True, cwd='three', check=True))
    if sys.argv[1] == 'prev':
        ts = [float(x) for x in sys.argv[2].split(',')]; cap(dict(J, prev=ts)); o = []
        for i, t in enumerate(ts): im = cv2.imread(f'three/prev/{i:02d}.jpg'); over(im, t); o.append(cv2.resize(im, (324, 576), interpolation=cv2.INTER_AREA))
        while len(o) % 6: o.append(o[0] * 0)
        cv2.imwrite('scratch/fix/s.jpg', np.vstack([np.hstack(o[i:i + 6]) for i in range(0, len(o), 6)])); sys.exit()
    if sys.argv[1] == 'full': cap(J)
    class CT: MUSIC = 'party'; MUSIC_VOL = .3
    R.CUR_T = CT; R.mix(tl, 'out/short_box.wav', 31); c = cv2.VideoCapture('three/short/box.mp4'); O = 'out/Short_Whos_In_The_Box.mp4'
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-', '-i', 'out/short_box.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-shortest', '-movflags', '+faststart', O], stdin=subprocess.PIPE); i = 0
    while True:
        ok, im = c.read()
        if not ok: break
        over(im, i / 30); pr.stdin.write(im.tobytes()); i += 1
    pr.stdin.close(); assert pr.wait() == 0; print('DONE', i)
