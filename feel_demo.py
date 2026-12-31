"""Demo: all of the user's backgrounds and word frames in 3D + 12 feelings of the 3D Lulo. feel_demo.py prev | full | comp"""
import sys, os, json, subprocess, numpy as np, cv2, soundfile as sf
import moon as M; from moon import *
AP = M.AP; R = AP.R; SR = R.SR; VD = 'voice_feel'; os.makedirs(VD, exist_ok=True); os.makedirs('three/feel', exist_ok=True)
L = [('beach3', 'tv', 'COOL', 'cool', "I'm so cool!"), ('dream3', 'cloud', 'SLEEPY', 'sleepy', "Good night. I'm sleepy."), ('farm3', 'wood', 'HAPPY', 'happy', "Yay! I'm happy!"), ('bedroom3', 'note', 'SAD', 'sad', "Oh no! I'm sad."), ('jungle2', 'tv', 'ANGRY', 'angry', "I'm angry!"), ('forest3', 'chalk', 'SURPRISED', 'surprised', "Wow! I'm surprised!"), ('fence3', 'sticky', 'LOVE', 'love', "I love you!"), ('lotus3', 'sticky', 'SHY', 'shy', "I'm a little shy."), ('meadow3', 'book', 'DIZZY', 'dizzy', "I'm very dizzy."), ('study3', 'book', 'THINKING', 'thinking', "I'm thinking. I have an idea!"), ('party3', 'cloud', 'EXCITED', 'excited', "I'm so excited!"), ('rainbow', 'wood', 'PROUD', 'proud', "I'm proud of you!")]
nm = lambda z: ''.join(c for c in z.lower() if c.isalpha())
def voice(k, r, x):
    f = f'{VD}/{k}.wav'
    if not os.path.exists(f):
        best = None
        for sp in ((.95, .88, 1.02) if r == 'a' else (1.0, .92, .85, 1.08)):
            a = AP.level_voice(AP.say(x, sp)) if r == 'a' else AP.kid(x, sp); h = AP.heard(a); best = best or (a, h)
            if nm(h) == nm(x): best = (a, h); break
        sf.write(f, best[0], 24000); print('OK ' if nm(best[1]) == nm(x) else 'CHECK', x, '|', best[1])
    return sf.read(f)[0].astype(np.float32)
SFX = dict(cool='sparkle', sleepy=None, happy='kids_woah', sad=None, angry=None, surprised='e_boing1', love='sparkle', shy=None, dizzy='e_boing1', thinking='sparkle', excited='p_horn', proud='sparkle')
tl = AP.TL(); fx = lambda a, at, v=1: tl.clip(a, at=at, vol=v, kind='sfx'); JOBS = []; T0 = []; t = 0
for bg, fr, w, k, x in L:
    a = voice(k, 'a', x); b = voice(k + '_k', 'k', 'So shy!' if k == 'shy' else w.capitalize() + '!'); at = .75 if k != 'thinking' else .95; kt = at + len(a) / SR + .3; d = max(3.6, kt + len(b) / SR + .65)
    tl.clip(a, at=t + at); tl.clip(b, at=t + kt); fx(sfx_whoosh(), t + .02, .45); fx(sfx_pop(), t + 1.0, .6)
    if SFX[k]: fx(real(SFX[k], .3), t + (2.7 if k == 'thinking' else 1.05))
    env = np.zeros(int(d * 30) + 3)
    for i in range(int(len(a) / SR * 30)): env[int(at * 30) + i] = np.sqrt(np.mean(a[int(i * SR / 30):int((i + 1) * SR / 30)] ** 2))
    env = np.convolve(np.clip(env / np.percentile(env[env > .01], 85), 0, 1), [.25, .5, .25], 'same')
    JOBS.append(dict(kind='feel', args=[dict(bg=bg, frame=fr, word=w, feel=k, ft=.9, kt=kt, env=[round(float(q), 3) for q in env])], dur=round(d, 2), out=f'feel/{k}.mp4')); T0.append((t, d)); t += d
tl.t = t; print('dur', t)
if __name__ == '__main__':
    md = sys.argv[1]; J = dict(tex='tex_lulo', w=1920, h=1080, ss=1.25)
    if md == 'prev':
        for j, tt in zip(JOBS, [[2.4]] * 12): j['prev'] = tt
        json.dump(dict(J, jobs=JOBS), open('three/fl.json', 'w')); subprocess.run('rm -f prev/*; node cap3d.mjs fl.json', shell=True, cwd='three'); sys.exit()
    if md == 'full': json.dump(dict(J, jobs=JOBS), open('three/fl.json', 'w')); subprocess.run('node cap3d.mjs fl.json', shell=True, cwd='three', check=True)
    class CT: MUSIC = 'road'; MUSIC_VOL = .22
    R.CUR_T = CT; R.mix(tl, 'out/feel.wav', 31); inp = []; fl = []
    for i, j in enumerate(JOBS): inp += ['-i', 'three/' + j['out']]; n = round((T0[i][0] + T0[i][1]) * 30) - round(T0[i][0] * 30); fl.append(f'[{i}:v]trim=end_frame={n},setpts=PTS-STARTPTS[v{i}]')
    subprocess.run(['ffmpeg', '-y', '-v', 'error'] + inp + ['-i', 'out/feel.wav', '-filter_complex', ';'.join(fl) + ';' + ''.join(f'[v{i}]' for i in range(len(JOBS))) + f'concat=n={len(JOBS)}:v=1[v]', '-map', '[v]', '-map', f'{len(JOBS)}:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', '30', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out/Demo_Lulo_Bieu_Cam_3D.mp4'], check=True); print('DONE')
