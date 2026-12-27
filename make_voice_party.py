"""voices for the New Year party video. python3 make_voice_party.py [demo] [keys...]"""
import sys, os, numpy as np, soundfile as sf
sys.path.insert(0, '.'); from lib_tts import *
from topics.party_story import ROUNDS, NUMS
OUT = 'voice_party'; os.makedirs(OUT, exist_ok=True)
args = sys.argv[1:]; demo = 'demo' in args; keys = [a for a in args if a != 'demo']
if demo: ROUNDS = ROUNDS[:2]
def want(k): return (not keys and not os.path.exists(f'{OUT}/{k}.wav')) or k in keys

def gen(k, t, voice='af_heart', speed=.9, shift=1.0, check=None):
    best = None
    for sp in (speed, speed - .04, speed + .04, speed - .08):
        a = trim(K().create(t, voice=voice, speed=sp, lang='en-us')[0])
        if shift != 1.0:
            x = np.arange(0, len(a) - 1, shift); a = np.interp(x, np.arange(len(a)), a).astype(np.float32)
        h = heard(a); ok = ' '.join(norm(h)) == ' '.join(norm(check or t))
        if best is None or ok: best = (a, h, ok)
        if ok: break
    sf.write(f'{OUT}/{k}.wav', best[0], SR); print('OK ' if best[2] else 'BAD', k, '|', t, '|', best[1], flush=True)

def word(k, w, speed=.9):
    """single word cut from a carrier ("Okay. Word!"), checked inside a short carrier"""
    best = None
    for sp in (speed, speed - .05, speed + .05):
        a = K().create(f"Okay. {w}!", voice='af_heart', speed=sp, lang='en-us')[0]
        r = runs(a); gaps = [(r[i + 1][0] - r[i][1], i) for i in range(len(r) - 1)]
        if not gaps: continue
        g, i = max(gaps); s = trim(a[max(0, r[i + 1][0] - 200):])
        h = heard(np.concatenate([say('This is'), np.zeros(int(.25 * SR), np.float32), s]))
        ok = norm(h)[-len(norm(w)):] == norm(w)
        if best is None or ok: best = (s, h, ok)
        if ok: break
    sf.write(f'{OUT}/{k}.wav', best[0], SR); print('OK ' if best[2] else 'BAD', k, '|', w, '|', best[1], flush=True)

for i, n in enumerate(NUMS):
    if want(f'n{i + 1}'): word(f'n{i + 1}', n.capitalize(), .95)
L = {'cold0': "It's almost New Year! Let's get ready for a big party!",
     'cold1': "Our friends are bringing party things. Let's count them!",
     'mid0': "Oh! The room looks beautiful! It's almost midnight.",
     'mid1': "Let's count down together!",
     'hny': "Happy New Year!",
     'end0': "Happy New Year, friends! See you next time!",
     'next': "Ding dong! Someone is at the door!"}
for k, t in L.items():
    if want(k): gen(k, t)
for r in ROUNDS:
    k, n, w = r['key'], r['n'], r['word']; nw = NUMS[n - 1].capitalize()
    if want(f'{k}_arr'): gen(f'{k}_arr', f"Ding dong! Here comes {r['name']}!")
    if want(f'{k}_self'): gen(f'{k}_self', r['self'], voice='am_puck', speed=.95, shift=1.18)
    if want(f"{k}_cnt"): gen(f"{k}_cnt", "Wow, a big cake! Let's count!" if n == 1 else f"Let's count the {w.lower()}!")
    if want(f'{k}_tot'): gen(f'{k}_tot', "Four! Lots of confetti!" if k == 'confetti' else f"{nw} {w.lower()}!")
    if want(f'{k}_w'): word(f'{k}_w', w)
    if want(f'{k}_say'): gen(f'{k}_say', f"Say it with me... {w.lower()}!")
    if want(f'{k}_deco'): gen(f'{k}_deco', r['deco'])
    if want(f'{k}_act'): gen(f'{k}_act', r['act'])
