"""voices for Peekaboo Jungle. python3 make_voice_peek.py [keys...]"""
import sys, os, soundfile as sf
sys.path.insert(0, '.'); from lib_tts import *
from topics.peek_story import ROUNDS
OUT = 'voice_peek'; os.makedirs(OUT, exist_ok=True)
L = {'cold0': "Peekaboo! Who is hiding in the jungle?", 'hide': "Shh! Someone is hiding!",
     'ready': "One, two, three...", 'boo': "Peekaboo!", 'turn': "Your turn! Cover your eyes...", 'turn_boo': "Peekaboo!",
     'good0': "Great job!", 'good1': "Awesome!", 'good2': "Well done!", 'good3': "Super!", 'next': "Shh! Someone else is hiding!",
     'end0': "Thank you for playing peekaboo with Lulo!", 'end1': "See you next time! Bye bye!",
     'review': f"We found all {len(ROUNDS)} animals! Let's say them all!"}
for r in ROUNDS:
    k, w, spot, clue, extra = r['key'], r['word'], r['spot'], r['clue'], r.get('extra')
    L[f'{k}_clue'] = clue.replace(' Who is it?', ''); L[f"{k}_rev"] = f"It's {'an' if w[0] in 'AEIOU' else 'a'} {w.lower()}!"; L[f'{k}_w'] = w + '!'
    L[f'{k}_say'] = f"Say it with me... {w.lower()}!"; L[f'{k}_chant'] = f"Peekaboo, {w.lower()}! I see you, {w.lower()}!"
    L[f'{k}_triple'] = f"{w}! {w}! {w}!"; L[f'{k}_boo'] = f"Peekaboo, {w.lower()}!"; L[f'{k}_bye'] = f"Bye bye, {w.lower()}!"
    if extra: L[f'{k}_extra'] = extra
todo = [k for k in (sys.argv[1:] or L) if sys.argv[1:] or not os.path.exists(f'{OUT}/{k}.wav')]
for k in todo:
    t = L[k]; best = None
    for sp in (0.9, 0.86, 0.94):
        a = say(t, sp); h = heard(a); ok = ' '.join(norm(h)).replace('peek a boo', 'peekaboo') == ' '.join(norm(t)).replace('peek a boo', 'peekaboo')
        if best is None or ok: best = (a, h, ok)
        if ok: break
    sf.write(f'{OUT}/{k}.wav', best[0], SR); print('OK ' if best[2] else 'BAD', k, '|', t, '|', best[1], flush=True)
