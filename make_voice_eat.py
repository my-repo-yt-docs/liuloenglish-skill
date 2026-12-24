"""voices for What Does It Eat? (full). python3 make_voice_eat.py [keys...]"""
import sys, os, numpy as np, soundfile as sf
sys.path.insert(0, '.'); from lib_tts import *
from topics.eat_story import ROUNDS
OUT = 'voice_eat'; os.makedirs(OUT, exist_ok=True)
L = {'cold0': "Uh-oh! The animals are hungry! What do they eat?", 'next': "Who is hungry next?", 'turn': "Now, your turn!",
     'good0': "Great job!", 'good1': "Awesome!", 'good2': "Well done!", 'good3': "Super!",
     'review': "You fed all the animals! Let's say all the foods!", 'end0': "Thank you for playing with Lulo!", 'end1': "Bye bye, friends! See you next time!"}
def the(f): return f"the {f}"
for r in ROUNDS:
    if r[0] == 'F':
        _, k, w, ans, wrong, d2, sent, turn = r
        L[f'q_{k}'] = f"What does the {w.lower()} eat?"
        L[f'try_{wrong}'] = f"Is it {the(wrong)}?"; L[f'not_{wrong}'] = f"Oh no! Not {the(wrong)}!"
        L[f'yes_{ans}'] = f"The {ans}! Yes!"; L[f'{k}_s'] = sent; L[f'{k}_turn'] = turn
    else:
        _, k, w, ans, opts, q, sent, act, bub, so = r
        a = k.split('_')[0]
        L[f'q_{ans}'] = q; L[f'{a}_rev'] = f"It's the {w.lower()}!"; L[f'{a}_s'] = sent; L[f'{a}_a'] = act
    L[f'{ans}_w'] = ans.title() + '!'; L[f'{ans}_say'] = f"Say it with me... {ans}!"
todo = [k for k in (sys.argv[1:] or L) if sys.argv[1:] or not os.path.exists(f'{OUT}/{k}.wav')]
for k in todo:
    t = L[k]; best = None
    for sp in (0.9, 0.86, 0.94):
        a = say(t, sp); h = heard(a); ok = ' '.join(norm(h)) == ' '.join(norm(t))
        if best is None or ok: best = (a, h, ok)
        if ok: break
    sf.write(f'{OUT}/{k}.wav', best[0], SR); print('OK ' if best[2] else 'BAD', k, '|', t, '|', best[1], flush=True)
