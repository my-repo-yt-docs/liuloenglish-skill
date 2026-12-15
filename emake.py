import numpy as np, soundfile as sf, librosa
from faster_whisper import WhisperModel
SR=24000
def from_(s,t,fi=0.015):
    x=s[int(t*SR):].copy(); n=int(fi*SR); x[:n]*=np.linspace(0,1,n)**1.5; return x
L={c:sf.read(f'letters_gen/{c}.wav')[0] for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
ref=np.mean([np.sqrt(np.mean(L[c]**2)) for c in 'BDPTVZ'])
opts={'E-1':from_(sf.read('cand_E1.wav')[0],0.055),'E-2':from_(L['B'],0.085),'E-3':from_(L['T'],0.105)}
for n,x in opts.items():
    x*=ref/np.sqrt(np.mean(x**2)); opts[n]=x; sf.write(f'opt_{n}.wav',x,SR); print(n,round(len(x)/SR,2))
m=WhisperModel('small.en',device='cpu',compute_type='int8')
def seq(e,word):
    out=[]
    for c in word:
        a=e if c=='E' else L[c]; out+=[a,np.zeros(int(max(.28,.72-len(a)/SR)*SR))]
    return np.concatenate(out)
for n,e in opts.items():
    r=[]
    for w in ['DEF','EGG','BREAD','CEREAL']:
        a=librosa.resample(seq(e,w).astype(np.float32),orig_sr=SR,target_sr=16000)
        s,_=m.transcribe(a,language='en',beam_size=5,initial_prompt="Let's spell it."); r.append(''.join(x.text for x in s).strip())
    print(n,r)
