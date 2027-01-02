"""Vertical 3D Short 'Feed the Monster': 1080x1920.  python3 short_monster.py prev | full | comp (only words and sound again)"""
import sys, os, json, math, subprocess, numpy as np, cv2, soundfile as sf
import eat, fruit_story as FS, moon as M, animal_voices as AV, lib_tts as LT
from moon import *
AP = M.AP; R = AP.R; SR = R.SR; W, H = 1080, 1920; VD = 'voice_mshort'; os.makedirs(VD, exist_ok=True); real = FS.real if hasattr(FS, 'real') else real
def voice(k, r, x):
    f = f'{VD}/{k}.wav'
    if not os.path.exists(f):
        best = None
        for sp in ((.95, .9, 1.02) if r == 'a' else (1.0, .92, .86, 1.08) if r == 'k' else (.9, .96, 1.02)):
            a = AP.level_voice(AP.say(x, sp)) if r == 'a' else AP.kid(x, sp) if r == 'k' else AV.make(x, 'am_fenrir', 1.08, sp)
            h = AP.heard(a); best = best or (a, h)
            if FS.nm(h) == FS.nm(x): best = (a, h); break
        sf.write(f, best[0], SR); print('OK ' if FS.nm(best[1]) == FS.nm(x) else 'CHECK', k, x, '|', best[1], flush=True)
    return sf.read(f)[0].astype(np.float32)
FR = [('banana', 'Banana!', 'Yellow!', (40, 220, 255)), ('blueberry', 'Blueberry!', 'Blue!', (255, 140, 60)), ('strawberry', 'Strawberry!', 'Dots!', (110, 80, 255)), ('watermelon', 'Watermelon!', 'Stripes!', (80, 215, 90)), ('pineapple', 'Pineapple!', 'A crown!', (40, 190, 255)), ('salad', 'Fruit salad!', 'Rainbow!', None)]
tl = AP.TL(); tl.scenes.clear(); fx = lambda a, at, v=1: tl.clip(a, at=at, vol=v, kind='sfx'); LN = []
def ln(k, r, x, at): a = voice(k, r, x); tl.clip(a, at=at); LN.append((at, at + len(a) / SR, r, x, a)); return at + len(a) / SR
fx(eat.sfx_rumble(1.2) * .6, 0); e = ln('hungry', 'm', "I am so hungry!", .15); e = ln('feed', 'k', "Feed the monster!", e + .1); T = e + .15; F = []; way = [[0, -1.62, 2.0]]; mw = [[0, .45, .1]]; seq = [[0, 'surprised']]; mt = [[.15, LN[0][1]]]
for i, (k, w, c, _) in enumerate(FR):
    sd = 1 if i % 2 else -1; q = dict(k=k, t=round(T, 3)); fx(sfx_pop(), T, .9); a = ln(k, 'a', w, T + .12); d = max(T + .95, a + .1); q['d'] = round(d, 3); fx(sfx_whoosh(), d, .8); fx(FS.gulp(), d + .38); fx(FS.munch(), d + .46); cc = d + .42 + (.85 if i < 5 else 1.1); q['c'] = round(cc, 3); fx(real('magic_dust', .4, 1.3), cc); fx(real('high_cheer', .26, 1.3, .5), cc + .15, 1); b = ln(k + '_c', 'k', c, cc + .12); F.append(q); seq += [[round(T, 2), 'excited'], [round(d, 2), 'surprised'], [round(cc, 2), 'dance']]
    T = max(cc + 1.25, b + .35) + (.9 if i == 5 else 0)
    if i < 5: way.append([round(T - .25, 2), -1.62 * (1 if i % 2 else -1), 2.0]); mw.append([round(T - .25, 2), .45 * (1 if i % 2 else -1), .1])
bp = T; fx(FS.burp(), bp); wht = bp + .35; fx(real('sparkle', .35), wht); seq += [[round(bp, 2), 'surprised']]; way.append([round(bp + .5, 2), -1.62, 2.0]); mw.append([round(bp + .5, 2), .45, .1]); beg = wht + .85; e = ln('more', 'm', "I am still hungry!", beg + .05); mt.append([round(beg, 2), round(e, 2)]); DUR = e + .12; tl.t = DUR
env = np.zeros(int(DUR * 30) + 20)
for a, b, r, x, w in LN:
    if r == 'k':
        for i in range(int(len(w) / SR * 30)): env[int(a * 30) + i] = np.sqrt(np.mean(w[int(i * SR / 30):int((i + 1) * SR / 30)] ** 2))
env = np.convolve(np.clip(env / np.percentile(env[env > .01], 85), 0, 1), [.25, .5, .25], 'same')
A = dict(bg='meadow3', F=F, way=way, mw=mw, seq=seq, mtalk=mt, burp=round(bp, 2), white=round(wht, 2), beg=round(beg, 2))
class CT: MUSIC = 'happy'; MUSIC_VOL = .2
AP.E._M.MUSIC = 'happy'; AP.E._M.MUSIC_VOL = .2; R.CUR_T = CT
def overlay(fr, t):
    y = 285
    if t < F[0]['t']: w = fword_spr('FEED THE', 150, 3); blend(fr, w, 540, 190); w = fword_spr('MONSTER!', 190, 3); blend(fr, scl(w, 1 + .02 * math.sin(t * 9)), 540, 375); return
    if t >= beg: w = fword_spr('MORE!', 220, 3); blend(fr, scl(w, pop(t, beg, .3) * (1 + .02 * math.sin(t * 9))), 540, y); return
    if t >= bp: blend(fr, scl(fword_spr('BURP!', 220, 3), pop(t, bp, .25) * (1 + .04 * math.sin(t * 30))), 540, y); return
    i = max(j for j, q in enumerate(F) if t >= q['t']); q = F[i]
    fit = lambda s: s if s.shape[1] < 900 else scl(s, 900 / s.shape[1])
    if t < q['d'] + .3: blend(fr, scl(fit(fword_spr(FR[i][1].upper(), 165, 3)), pop(t, q['t'], .3)), 540, 195)
    elif t < q['c'] + .08: blend(fr, scl(fword_spr('???', 230, 3), pop(t, q['d'] + .3, .3) * (1 + .04 * math.sin(t * 12))), 540, y)
    else: blend(fr, scl(fit(FS.colword(FR[i][2].upper(), FR[i][3], 200)), pop(t, q['c'] + .08, .3) * (1 + .025 * math.sin(t * 10))), 540, y)
if __name__ == '__main__':
    md = sys.argv[1]; print('DUR', round(DUR, 2), F); n = int(DUR * 30); n2 = n // 2; J = dict(tex='tex_fr', w=W, h=H)
    jb = lambda a, b, nme: dict(kind='mShort', args=[dict(A, t0=a / 30)], env=[round(float(v), 2) for v in env[a:b + 5]], p3=1, dur=(b - a) / 30, out=f'ms/{nme}.mp4'); os.makedirs('three/ms', exist_ok=True)
    if md == 'prev':
        ts = [.1, 1.8, F[0]['t'] + .7, F[0]['d'] + .3, F[0]['c'] - .3, F[0]['c'] + .25, F[0]['c'] + .7, F[2]['c'] + .9, F[3]['c'] + 1.0, F[4]['c'] + .9, F[5]['t'] + .6, F[5]['c'] + 1.0, bp + .2, DUR - .1]
        j = jb(0, n, 'p'); j['prev'] = [round(x, 2) for x in ts]; json.dump(dict(J, jobs=[j]), open('three/ms.json', 'w')); subprocess.run('node cap3d.mjs ms.json', shell=True, cwd='three'); fs = []
        for i, x in enumerate(ts): fr = cv2.imread(f'three/prev/{i:02d}.jpg'); overlay(fr, x); fs.append(cv2.resize(fr, (432, 768), interpolation=cv2.INTER_AREA))
        cv2.imwrite('/tmp/ms.jpg', np.vstack([np.hstack(fs[:7]), np.hstack(fs[7:])]))
    if md in ('full', 'comp'):
        if md == 'full':
            json.dump(dict(J, jobs=[jb(0, n2, 'a'), jb(n2, n, 'b')]), open('three/ms.json', 'w')); ps = [subprocess.Popen('node cap3d.mjs ms.json', shell=True, cwd='three') for _ in range(2)]; [p.wait() for p in ps]
        R.mix(tl, 'out/ms.wav', 31); O = 'out/Short_Feed_The_Monster.mp4'; p = subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -i out/ms.wav -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -af loudnorm=I=-14:TP=-1.5:LRA=11 -movflags +faststart -shortest {O}', shell=True, stdin=subprocess.PIPE); k = 0
        for f in 'ab':
            c = cv2.VideoCapture(f'three/ms/{f}.mp4')
            while True:
                ok, fr = c.read()
                if not ok: break
                fr = fr.copy(); overlay(fr, k / 30); p.stdin.write(fr.tobytes()); k += 1
        p.stdin.close(); p.wait(); print('SHORT', k)
