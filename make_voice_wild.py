"""voices for Wild Animals (guess-the-sound format). python3 make_voice_wild.py [keys...]"""
import sys, os, soundfile as sf
sys.path.insert(0, '.'); from lib_tts import *
from topics.wild_story import WORDS, LOCS
OUT = 'voice_wild'; os.makedirs(OUT, exist_ok=True)
L = {'cold0': "Who says roar? Let's find out!", 'listen': "Listen! Who says that?", 'here': "Here it is!",
     'next': "Who's next? Listen!", 'nextshadow': "Who's next? Look!", 'shadowq': "Whose shadow is this?", 'peekq': "Who is hiding in the grass?",
     'turn': "Now, your turn!", 'good0': "Great job!", 'good1': "Awesome!", 'good2': "Well done!", 'good3': "Super!",
     'review': f"We found {len(WORDS)} wild animals! Let's say them all!", 'end0': "Thank you for exploring the wild with me!",
     'end1': "See you next time! Bye bye!", 'count': "One, two, three!"}
for i, l in enumerate(LOCS): L[f'loc{i}'] = l[3]
Q = {'where': "Where is the {w}? Point to it!", 'missing': "Look carefully! Who is missing?", 'shadowgame': "Which shadow is the {w}?", 'count': "Let's count!"}
for k, w, stext, sent, act, guess, game, li, src in WORDS:
    L[f'{k}_q'] = Q[game].format(w=w.lower()); L[f'{k}_reveal'] = f"It's a {w.lower()}!"
    L[f'{k}_w'] = w + '!'; L[f'{k}_say'] = f"Say it with me... {w.lower()}!"; L[f'{k}_s'] = sent; L[f'{k}_a'] = act
todo = [k for k in (sys.argv[1:] or L) if sys.argv[1:] or not os.path.exists(f'{OUT}/{k}.wav')]
for k in todo:
    t = L[k]; best = None
    for sp in (0.9, 0.86, 0.94):
        a = say(t, sp); h = heard(a); ok = ' '.join(norm(h)) == ' '.join(norm(t))
        if best is None or ok: best = (a, h, ok)
        if ok: break
    sf.write(f'{OUT}/{k}.wav', best[0], SR); print('OK ' if best[2] else 'BAD', k, '|', t, '|', best[1], flush=True)
