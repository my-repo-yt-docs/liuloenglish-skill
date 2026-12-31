"""Vertical 3D Short 'Freeze Dance with Lulo' - full 3D Lulo. short_dance.py prev [t,t] | full | comp"""
import sys, os, json, subprocess, numpy as np, cv2, soundfile as sf
import moon as M; from moon import *
import lib_audio
AP = M.AP; R = AP.R; SR = R.SR; VD = 'voice_dance'; os.makedirs(VD, exist_ok=True); BT = 60 / 126
VO = [('copy', 'a', "Copy me! Let's dance!"), ('jump', 'a', "Jump!"), ('jump2', 'k', "Jump, jump, jump!"), ('flap', 'a', "Flap your wings!"), ('flap2', 'k', "I can fly!"), ('freeze', 'a', "Freeze!"), ('spin', 'a', "Spin around!"), ('spin2', 'k', "Round and round!"), ('dance', 'a', "Now dance!"), ('dance2', 'k', "This is so fun!"), ('great', 'a', "Great job!"), ('ny', 'k', "Happy New Year!")]
nm = lambda z: ''.join(c for c in z.lower() if c.isalpha()); D = {}
for k, r, x in VO:
    f = f'{VD}/{k}.wav'
    if not os.path.exists(f):
        best = None
        for sp in ((.95, .88, 1.02) if r == 'a' else (1.0, .92, .85, 1.08)):
            a = AP.level_voice(AP.say(x, sp)) if r == 'a' else AP.kid(x, sp); h = AP.heard(a); best = best or (a, h)
            if nm(h) == nm(x): best = (a, h); break
        sf.write(f, best[0], 24000); print('OK ' if nm(best[1]) == nm(x) else 'CHECK', k, x, '|', best[1])
    D[k] = sf.read(f)[0].astype(np.float32)
SEQ = []; b = 0
for a, n in (('intro', 5), ('jump', 7), ('freeze', 4), ('flap', 7), ('spin', 6), ('freeze', 4), ('dance', 8), ('end', 7)): SEQ.append(dict(a=a, t=b * BT, d=n * BT)); b += n
DUR = b * BT; FIN = SEQ[-1]['t']; tl = AP.TL(); fx = lambda a, at, v=1: tl.clip(a, at=at, vol=v, kind='sfx'); vs = []
def v(k, at, lip=True):
    tl.clip(D[k], at=at)
    if lip: vs.append((at, D[k]))
    return at + len(D[k]) / SR
for q in SEQ:
    t = q['t']; a = q['a']
    if a == 'intro': v('copy', t + .15)
    if a == 'jump': e = v('jump', t + .02); v('jump2', max(e + .15, t + 2 * BT), False); [fx(real('e_boing1', .45), t + (j + .2) * BT) for j in range(0, 7, 1)]
    if a == 'flap': e = v('flap', t + .02); v('flap2', e + .35, False); [fx(sfx_whoosh(), t + j * BT / 1, .3) for j in range(7)]
    if a == 'spin': e = v('spin', t + .02); v('spin2', e + .25, False); [fx(sfx_whoosh(), t + 3 * j * BT + .15, .7) for j in range(2)]
    if a == 'dance': e = v('dance', t + .02); v('dance2', e + .5, False)
    if a == 'freeze': v('freeze', t); fx(real('sparkle', .35), t + .02); fx(sfx_pop(), t, .8); [fx(sfx_tick(), t + (j + 1) * BT, .55) for j in range(3)]
    if a == 'end': e = v('great', t + .05); v('ny', e + .2, False); fx(real('p_horn', .35), t); fx(real('cheer_applause', .35, 3, .5), t)
tl.t = DUR; env = np.zeros(int(DUR * 30) + 3)
for at, a in vs:
    for i in range(int(len(a) / SR * 30)): env[min(len(env) - 1, int(at * 30) + i)] = np.sqrt(np.mean(a[int(i * SR / 30):int((i + 1) * SR / 30)] ** 2))
env = np.convolve(np.clip(env / np.percentile(env[env > .01], 85), 0, 1), [.25, .5, .25], 'same'); FZ = [(q['t'], q['t'] + q['d']) for q in SEQ if q['a'] == 'freeze']; mv = np.cumsum([0 if any(a <= i / 30 < z for a, z in FZ) else 1 / 30 for i in range(len(env))])
Eg = dict(seq=SEQ, env=[round(float(x), 3) for x in env], mv=[round(float(x), 3) for x in mv], fin=FIN, blinks=[1.6, SEQ[1]['t'] + 1.2, SEQ[3]['t'] + 2.2, SEQ[4]['t'] + 1.6, SEQ[6]['t'] + .4]); W_, H_ = 1080, 1920; R.W, R.H = W_, H_
print('dur', round(DUR, 2), [(q['a'], round(q['t'], 2)) for q in SEQ])
WD = dict(jump=('JUMP!', 1), flap=('FLAP!', 3), spin=('SPIN!', 5), dance=('DANCE!', 2)); SP = {k: fword_spr(w, 250 if len(w) < 6 else 215, c) for k, (w, c) in WD.items()}; T1 = [fword_spr('FREEZE DANCE', 128, 1), fword_spr('WITH LULO!', 128, 4)]; NY = [fword_spr('HAPPY', 175, 2), fword_spr('NEW YEAR!', 175, 5)]
def ice(txt, h):
    s = text_spr(txt, h, color=(255, 255, 255), sw=1); s = cv2.copyMakeBorder(s, 40, 40, 40, 40, 0, value=(0, 0, 0, 0)); a = cv2.dilate(s[..., 3], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))); k = s[..., 3:] / 255.; o = np.dstack([(np.array([215, 90, 20]) * (1 - k) + s[..., :3] * k).astype(np.uint8), a]); return o
ICE = ice('FREEZE!', 230)
def over(fr, t):
    q = [x for x in SEQ if x['t'] <= t][-1]; e = t - q['t']; a = q['a']; bp = 1 + .05 * max(0, 1 - (t / BT % 1) * 2.5)
    if a == 'intro': [blend(fr, scl(s, min(1, .8 + t * 1.5) * bp), 540, 270 + 140 * j) for j, s in enumerate(T1)]
    elif a == 'end': [blend(fr, scl(s, pop(t, q['t'] + .1 * j, .3) * bp), 540, 270 + 165 * j) for j, s in enumerate(NY)]
    elif a == 'freeze':
        g = min(1, e / .15) * .34; m = np.clip((np.hypot((X_ - 540) / 620, (Y_ - 960) / 1050) - .62) * 2.0, 0, 1)[..., None] * g * 2; fr[:] = np.clip(fr * (1 - m) + np.array([255, 235, 200.]) * m, 0, 255).astype(np.uint8); blend(fr, scl(ICE, min(1, 930 / ICE.shape[1]) * pop(t, q['t'], .22)), 540, 330)
    else: s = SP[a]; blend(fr, scl(s, pop(t, q['t'], .22) * bp), 540, 320)
Y_, X_ = np.mgrid[0:H_, 0:W_].astype(np.float32)
if __name__ == '__main__':
    J = dict(kind='luloDance', args=[Eg], out='short/dance.mp4', dur=DUR); cap = lambda j: (json.dump(dict(tex='tex_box', w=W_, h=H_, jobs=[j]), open('three/s6.json', 'w')), subprocess.run('rm -f prev/*; node cap3d.mjs s6.json', shell=True, cwd='three', check=True))
    if sys.argv[1] == 'prev':
        g = lambda i, x: SEQ[i]['t'] + x; ts = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [.4, 1.6, g(1, .1), g(1, .3), g(2, .3), g(2, 1.3), g(3, .55), g(3, .67), g(4, .4), g(4, .8), g(4, 1.2), g(5, .5), g(6, .5), g(6, 1.5), g(6, 2.2), g(7, .7), g(7, 1.5), g(7, 2.6)]
        cap(dict(J, prev=ts)); o = []
        for i, t in enumerate(ts): im = cv2.imread(f'three/prev/{i:02d}.jpg'); over(im, t); o.append(cv2.resize(im, (324, 576), interpolation=cv2.INTER_AREA))
        while len(o) % 6: o.append(o[0] * 0)
        cv2.imwrite('scratch/fix/s.jpg', np.vstack([np.hstack(o[i:i + 6]) for i in range(0, len(o), 6)])); sys.exit()
    if sys.argv[1] == 'full': cap(J)
    class CT: MUSIC = 'party'; MUSIC_VOL = 0
    R.CUR_T = CT; R.mix(tl, 'out/dance_v.wav', 31); x, sr = sf.read('out/dance_v.wav'); x = x if x.ndim > 1 else np.stack([x, x], 1); m = np.asarray(lib_audio.party_music(DUR + 1), np.float64); m = m if m.ndim > 1 else np.stack([m, m], 1); m = m[:int(DUR * sr)]; m = np.pad(m, ((0, max(0, len(x) - len(m))), (0, 0)))[:len(x)]; g = np.ones(len(x)); T_ = np.arange(len(x)) / sr
    for a, z in FZ: g[(T_ >= a) & (T_ < z)] = 0
    k = int(.02 * sr); g = np.convolve(g, np.ones(k) / k, 'same'); vv = np.zeros(len(x)); 
    for a in tl.__dict__.get('clips', []): pass
    m = m / np.abs(m).max() * .42; x = x + m * g[:, None]; x = x / max(1, np.abs(x).max() / .97); sf.write('out/dance.wav', x, sr)
    c = cv2.VideoCapture('three/short/dance.mp4'); i = 0; O = 'out/Short_Freeze_Dance_Lulo.mp4'
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-', '-i', 'out/dance.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-shortest', '-movflags', '+faststart', O], stdin=subprocess.PIPE)
    while True:
        ok, im = c.read()
        if not ok: break
        over(im, i / 30); pr.stdin.write(im.tobytes()); i += 1
    pr.stdin.close(); assert pr.wait() == 0; print('DONE', i)
