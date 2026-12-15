import numpy as np, soundfile as sf, librosa
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
m=WhisperModel('small.en',device='cpu',compute_type='int8')
SR=24000
def trim(a,th=0.01):
    idx=np.where(np.abs(a)>th)[0]; return a[max(0,idx[0]-240):idx[-1]+720]
L={c:sf.read(f'letters_gen/{c}.wav')[0] for c in "BRAD"}
cands={'E.':trim(k.create('E.',voice='af_heart',speed=1.0,lang='en-us')[0])}
for sp in [0.85,0.9]:
    cands[f'E sp{sp}']=trim(k.create('E.',voice='af_heart',speed=sp,lang='en-us')[0])
cands['Eee!']=trim(k.create('Eee!',voice='af_heart',speed=1.0,lang='en-us')[0])
for name,e in cands.items():
    seq=[]
    for c in "BREAD":
        a=e if c=='E' else L[c]; seq+= [a,np.zeros(int(max(.28,.72-len(a)/SR)*SR))]
    w=np.concatenate(seq).astype(np.float32); w=librosa.resample(w,orig_sr=SR,target_sr=16000)
    r=[]
    for p in [None,"Let's spell it."]:
        s,_=m.transcribe(w,language='en',beam_size=5,initial_prompt=p); r.append(' '.join(x.text for x in s).strip())
    print(name,round(len(e)/SR,2),r); sf.write(f'cand_{name.replace(" ","_")}.wav',e,SR)
