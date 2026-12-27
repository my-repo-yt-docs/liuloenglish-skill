"""voices for Surprise Eggs. python3 make_voice_egg.py [demo] [keys...]"""
import sys, os, numpy as np, soundfile as sf
sys.path.insert(0, '.')
src = open('make_voice_party.py').read().split('for i, n in enumerate')[0]
src = src.replace("OUT = 'voice_party'", "OUT = 'voice_egg'").replace("from topics.party_story import ROUNDS, NUMS", "from topics.egg_story import ROUNDS")
exec(src)
L = {'cold0': "Surprise eggs! There is a fun surprise in every egg!",
     'cold1': "Listen to the sounds and crack them open with me!",
     'listen0': "Listen! Something is inside!", 'listen1': "Shh! I hear a sound!", 'listen2': "Listen! Something is making music!",
     'tap': "Let's tap the egg!", 'crack': "Crack!",
     'tease': "At the end, all the instruments play together!",
     'end0': "Yay! What a fun music show! See you next time!"}
for k, t in L.items():
    if want(k): gen(k, t)
for r in ROUNDS:
    k, w = r['key'], r['word']
    art = 'an' if w[0] in 'AEIOU' else 'a'
    if want(f'{k}_in'): gen(f'{k}_in', f"Here comes {art} {r['egg']} egg!".replace('an egg', 'an egg'))
    if want(f'{k}_rev'): gen(f'{k}_rev', f"Wow! It's {art} {w.lower()}!")
    if want(f'{k}_w'): word(f'{k}_w', w)
    if want(f'{k}_say'): gen(f'{k}_say', f"Say it with me... {w.lower()}!")
    if want(f'{k}_act'): gen(f'{k}_act', r['act'])
