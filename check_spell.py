import sys; sys.path.insert(0,'.')
from lib_tts import *
import numpy as np, soundfile as sf, librosa
D=sys.argv[1] if len(sys.argv)>1 else 'letters_v2'
L={c:sf.read(f'{D}/{c}.wav')[0] for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
def spell(w,step=0.73):
    out=np.zeros(int((len(w)*step+0.6)*SR))
    for i,c in enumerate(w):
        a=L[c]; s=int(i*step*SR); out[s:s+len(a)]+=a
    return out
bad=0
for w in ['SATURN','ASTRONAUT','BREAD','EGG','CEREAL','GREEN','PIZZA','SPAGHETTI','SANDWICH','FRENCH','JUICE','QUICK','WAX','VERY','HOTDOG','MILK','FOX','JUMP','BOY','LAZY']:
    a=librosa.resample(spell(w).astype(np.float32),orig_sr=SR,target_sr=16000)
    s,_=W().transcribe(a,language='en',beam_size=5,initial_prompt="Let's spell it.")
    h=''.join(x.text for x in s); got=''.join(ch for ch in h.upper() if ch.isalpha())
    ok=got==w; bad+=not ok; print(w,'OK' if ok else 'XX',h)
print('bad',bad)
