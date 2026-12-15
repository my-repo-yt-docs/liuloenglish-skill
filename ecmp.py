import numpy as np, soundfile as sf, parselmouth
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
SR=24000
def trim(a,th=0.004):
    idx=np.where(np.abs(a)>th)[0]; s=a[max(0,idx[0]-120):idx[-1]+int(.06*SR)].copy(); f=int(.03*SR); s[-f:]*=np.linspace(1,0,f); return s
def stats(s,t0,t1):
    snd=parselmouth.Sound(s,SR); F=snd.to_formant_burg(max_number_of_formants=5,maximum_formant=5500)
    P=snd.to_pitch(); ts=np.arange(t0,t1,0.01)
    f1=np.nanmedian([F.get_value_at_time(1,t) for t in ts]); f2=np.nanmedian([F.get_value_at_time(2,t) for t in ts])
    pf=[P.get_value_at_time(t) for t in ts]; return int(f1),int(f2),int(np.nanmedian(pf)) if not np.all(np.isnan(pf)) else 0
def onset(s): return stats(s,0.02,0.07)
C={}
for c in 'BDPTVZ': C[c]=sf.read(f'letters_gen/{c}.wav')[0]
for n,t in [('E1','E.'),('X1','ˈiː.'),('P1','iː.'),('P5','ˌiː.'),('P6','jˈiː.'),('P7','ʔˈiː.')]:
    try: C[n]=trim(k.create(t,voice='af_heart',speed=1.0,lang='en-us',is_phonemes=(n!='E1'))[0])
    except Exception as e: print(n,e)
for n,s in C.items():
    d=len(s)/SR
    print(n,round(d,2),'vowel F1/F2/f0',stats(s,d*0.35,d*0.7),'onset',onset(s))
    sf.write(f'cand_{n}.wav',s,SR)
