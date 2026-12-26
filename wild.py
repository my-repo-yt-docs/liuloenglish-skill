"""Wild Animals – guess-the-sound format (reuses farm2). LULO_FPS=60 python3 wild.py topics.wild_story out/name [--preview t,t]"""
import sys, os, math, subprocess, importlib
import numpy as np, cv2, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import blend, pop, word_spr, lulo_draw, TL, V, SPR, load_rgba, ROOT
import farm2 as F
from farm import animal, bubble, draw_animal

_orig_bg = F.farm_bg
def wild_bg(name='farm', bright=True): return _orig_bg({'farm': 'jungle'}.get(name, name), bright)
F.farm_bg = wild_bg   # the game stage in farm2 falls back to 'farm' – never reuse the farm background here

class ColdOpen(R.Scene):
    """frame 1 = thumbnail: lion roars right away"""
    def __init__(s, tl):
        super().__init__(tl.t); s.bg = wild_bg('jungle')
        tl.clip(animal('lion', 1.0, 2.0), at=tl.t + .05, kind='sfx'); s.tm = tl.t + .05
        tl.wait(1.3); s.l0 = tl.clip(V('cold0'), .25); s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.bg; T = t + s.t0; calling = s.tm <= T < s.tm + 1.8
        draw_animal(fr, 'lion', 640, 1180, 600, T, calling, t_call=s.tm)
        if calling: blend(fr, bubble('ROAR!', 120), 1600, 330 + 6 * math.sin(T * 9))
        lulo_draw(fr, t, 'shock2' if T < s.l0 else 'excited', 380, 650, 520)
        sc = pop(t, 0, .4); blend(fr, cv2.resize(word_spr('Guess the Sound!', 120, 3), None, fx=max(sc, .01), fy=max(sc, .01)), 960, 110)
        F.confetti(fr, T - s.tm - .6, 1, 1180); F.zoom_punch(fr, T - s.tm - .6)

def build(T):
    for f in os.listdir('voice_wild'): R.VOICE[f[:-4]] = sf.read(f'voice_wild/{f}')[0].astype(np.float32)
    for f in os.listdir(f'{ROOT}/assets/wild_hd'): SPR['I_' + f[:-4]] = load_rgba(f'{ROOT}/assets/wild_hd/{f}')
    if 'I_monkey' not in SPR: SPR['I_monkey'] = load_rgba(f'{ROOT}/assets/food_hd/monkey_eat.png')
    for d_ in ('lulo', 'lulo2'):
        for f in os.listdir(f'{ROOT}/assets/{d_}'): SPR['L_' + f[:-4]] = load_rgba(f'{ROOT}/assets/{d_}/{f}')
    tl = TL(); tl.chapters = [(0, 'Guess the sound!')]; n = len(T.WORDS)
    tl.scenes.append(ColdOpen(tl)); last = -1
    for i, wd in enumerate(T.WORDS):
        if wd[7] != last:
            last = wd[7]; tl.chapters.append((tl.t, T.LOCS[last][2])); tl.scenes.append(F.Travel(tl, last, T))
        elif i > 0: tl.scenes.append(F.Teaser(tl, T, i))
        tl.chapters.append((tl.t, wd[1])); tl.scenes.append(F.Animal(tl, T, i, n, T.WORDS))
    tl.chapters.append((tl.t, 'Say them all!')); tl.scenes.append(F.Review(tl, T))
    tl.chapters.append((tl.t, 'Bye bye!')); tl.scenes.append(F.Outro(tl, T))
    return tl

class _M: DAY = 29; MUSIC = 'none'; MUSIC_VOL = 0.12
if __name__ == '__main__':
    T = importlib.import_module(sys.argv[1]); out = sys.argv[2]; tl = build(T); R.CUR_T = _M
    print('duration', round(tl.t, 1)); [print(f'{int(c)//60}:{int(c)%60:02d} {nm}') for c, nm in tl.chapters]
    if len(sys.argv) > 3 and sys.argv[3] == '--preview':
        R.render(tl, out, [float(x) for x in sys.argv[4].split(',')])
    else:
        R.mix(tl, out + '.wav', 29); R.render(tl, out)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.video.mp4', '-i', out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + '_1080p.mp4'], check=True)
        print('done')
