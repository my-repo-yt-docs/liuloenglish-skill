"""extra voices for the varied Peekaboo rounds: loud/whisper, animal self-intro, movement lines"""
import sys, os, numpy as np, soundfile as sf
sys.path.insert(0, '.'); from lib_tts import *
from topics.peek_story import ROUNDS, ACT
OUT = 'voice_peek'
def gen(k, t, voice='af_heart', speed=.9, shift=1.0):
    best = None
    for sp in (speed, speed - .04, speed + .04):
        a = trim(K().create(t, voice=voice, speed=sp, lang='en-us')[0])
        if shift != 1.0:   # pitch up by resampling (also a bit faster: a cartoon voice)
            x = np.arange(0, len(a) - 1, shift); a = np.interp(x, np.arange(len(a)), a).astype(np.float32)
        h = heard(a); ok = ' '.join(norm(h)) == ' '.join(norm(t))
        if best is None or ok: best = (a, h, ok)
        if ok: break
    sf.write(f'{OUT}/{k}.wav', best[0], SR); print('OK ' if best[2] else 'BAD', k, '|', t, '|', best[1], flush=True)
keys = sys.argv[1:]
def want(k): return (not keys and not os.path.exists(f'{OUT}/{k}.wav')) or k in keys
if want('say_loud'): gen('say_loud', "Say it loud!")
if want('whisper'): gen('whisper', "Now, whisper...")
for r in ROUNDS:
    k, w = r['key'], r['word']
    if want(f'{k}_act'): gen(f'{k}_act', ACT[k])
    if want(f'{k}_self'): gen(f'{k}_self', f"Hi! I'm {'an' if w[0] in 'AEIOU' else 'a'} {w.lower()}!", voice='am_puck', speed=.95, shift=1.18)
    # loud and whisper versions of the clean single word
    a, sr = sf.read(f'{OUT}/{k}_w.wav'); a = a.astype(np.float32)
    sf.write(f'{OUT}/{k}_loud.wav', np.clip(a * 1.25, -1, 1), sr)
    hp = a - np.convolve(a, np.ones(9) / 9, 'same')          # thin, breathy whisper
    sf.write(f'{OUT}/{k}_whisp.wav', (hp * 1.4 + a * .18).astype(np.float32), sr)
