import numpy as np, soundfile as sf, parselmouth, inspect
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
SR=24000
def trim(a,th=0.004):
    idx=np.where(np.abs(a)>th)[0]; s=a[max(0,idx[0]-120):idx[-1]+int(.06*SR)].copy(); f=int(.03*SR); s[-f:]*=np.linspace(1,0,f); return s
def fm(s):
    snd=parselmouth.Sound(s,SR); F=snd.to_formant_burg(max_number_of_formants=5,maximum_formant=5500)
    d=snd.duration; out=[]
    for t in [0.03,0.07,d*0.5]:
        out.append((int(F.get_value_at_time(1,t) or 0),int(F.get_value_at_time(2,t) or 0)))
    return out
print('sig',inspect.signature(k.create))
C={}
C['E1']=trim(k.create('E.',voice='af_heart',speed=1.0,lang='en-us')[0])
for i,ph in enumerate(['ˈiː.','iː.','ˈi.','ˈiːː.']):
    try: C[f'P{i}']=trim(k.create(ph,voice='af_heart',speed=1.0,lang='en-us',is_phonemes=True)[0])
    except Exception as e: print(ph,e)
C['see']=trim(k.create('See.',voice='af_heart',speed=1.0,lang='en-us')[0])
C['B']=sf.read('letters_gen/B.wav')[0]; C['D']=sf.read('letters_gen/D.wav')[0]
for n,s in C.items():
    sf.write(f'cand_{n}.wav',s,SR); print(n,round(len(s)/SR,2),fm(s))
