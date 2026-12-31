"""Acting demo of the 3D Lulo. lulo_demo.py prev t,t | full"""
import sys, os, json, subprocess, numpy as np, cv2, soundfile as sf
import moon as M; from moon import *
AP = M.AP; R = AP.R; SR = R.SR; VD = 'voice_lulo3d'; os.makedirs(VD, exist_ok=True)
VO = [('hi', "Hi! I'm Lulo! Look at me! Now I'm in 3D!"), ('wave', "I can wave hello!"), ('flap', "I can flap my wings and fly!"), ('jump', "And I can jump and spin!"), ('end', "Let's learn English together!")]; D = {}
for k, x in VO:
    f = f'{VD}/{k}.wav'
    if not os.path.exists(f): a = AP.level_voice(AP.say(x, .97)); sf.write(f, a, 24000); print(k, x, '|', AP.heard(a))
    D[k] = sf.read(f)[0].astype(np.float32)
tl = AP.TL(); fx = lambda a, at, v=1: tl.clip(a, at=at, vol=v, kind='sfx'); vs = []
def v(k, at): tl.clip(D[k], at=at); vs.append((at, D[k])); return at + len(D[k]) / SR
e = v('hi', .5); solo = e + .15; fx(sfx_whoosh(), solo, .6); fx(real('e_boing1', .4), solo + .35); fx(real('e_boing1', .4), solo + .75); look = solo + .95; wave = look + 2.1; v('wave', wave + .1); fx(sfx_pop(), wave, .5); flap = wave + 2.15; v('flap', flap + .1); [fx(sfx_whoosh(), flap + .3 * j, .35) for j in range(7)]; fx(real('e_boing1', .4), flap + 2.25)
jt = flap + 2.75; e = v('jump', jt - .1); jump = max(jt + .75, e - .5); fx(sfx_whoosh(), jump + .34, .8); fx(real('e_boing1', .6), jump + 1.14); fx(real('sparkle', .3), jump + .5); cheer = jump + 1.75; fx(real('p_horn', .35), cheer); fx(real('kids_woah', .4, 1.5, .4), cheer); e = v('end', cheer + .2); tl.t = e + .9; DUR = tl.t
env = np.zeros(int(DUR * 30) + 2)
for at, a in vs:
    for i in range(int(len(a) / SR * 30)): env[int(at * 30) + i] = np.sqrt(np.mean(a[int(i * SR / 30):int((i + 1) * SR / 30)] ** 2))
env = np.convolve(np.clip(env / (np.percentile(env[env > .01], 85)), 0, 1), [.25, .5, .25], 'same')
Eg = dict(place='park', env=[round(float(x), 3) for x in env], k=dict(solo=solo, look=look, wave=wave, flap=flap, jump=jump, cheer=cheer, zoom=look - .1), blinks=[1.1, 2.9, look + 1.0, look + 1.25, wave + 1.2, flap + 2.45, jump - .3]); print('dur', DUR, Eg['k'])
def over(fr, t):
    if t < solo:
        for s, x in ((badge('2D', (211, 47, 47), 84), 960 - 460), (badge('3D', (46, 125, 50), 84), 960 + 460)): blend(fr, scl(s, pop(t, .15, .3)), x, 110)
    elif t > cheer: blend(fr, scl(fword_spr("I'M LULO!", 170, 2), pop(t, cheer, .3)), 960, 130)
if __name__ == '__main__':
    J = dict(kind='luloAct', args=[Eg], out='short/lulo.mp4', dur=DUR); cap = lambda j: (json.dump(dict(tex='tex_box', w=1920, h=1080, jobs=[j]), open('three/s5.json', 'w')), subprocess.run('rm -f prev/*; node cap3d.mjs s5.json', shell=True, cwd='three', check=True))
    if sys.argv[1] == 'prev':
        ts = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [1.5, solo + .5, look + .5, look + 1.5, wave + .7, wave + 1.1, flap + .9, flap + 1.05, jump + .25, jump + .6, jump + .8, jump + 1.0, jump + 1.22, cheer + .5, cheer + 1.2]
        cap(dict(J, prev=ts)); o = []
        for i, t in enumerate(ts): im = cv2.imread(f'three/prev/{i:02d}.jpg'); over(im, t); o.append(cv2.resize(im, (640, 360), interpolation=cv2.INTER_AREA))
        while len(o) % 3: o.append(o[0] * 0)
        cv2.imwrite('scratch/fix/s.jpg', np.vstack([np.hstack(o[i:i + 3]) for i in range(0, len(o), 3)])); sys.exit()
    if sys.argv[1] == 'full': cap(J)
    class CT: MUSIC = 'party'; MUSIC_VOL = .22
    R.CUR_T = CT; R.mix(tl, 'out/lulo.wav', 31); c = cv2.VideoCapture('three/short/lulo.mp4'); i = 0
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '30', '-i', '-', '-i', 'out/lulo.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-shortest', '-movflags', '+faststart', 'out/Demo_Lulo_3D.mp4'], stdin=subprocess.PIPE)
    while True:
        ok, im = c.read()
        if not ok: break
        over(im, i / 30); pr.stdin.write(im.tobytes()); i += 1
    pr.stdin.close(); assert pr.wait() == 0; print('DONE', i)
