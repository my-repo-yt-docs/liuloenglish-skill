import numpy as np, soundfile as sf, librosa, parselmouth
from faster_whisper import WhisperModel
SR=24000
L={c:sf.read(f'letters_gen/{c}.wav')[0] for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
ref=np.mean([np.sqrt(np.mean(L[c]**2)) for c in 'BDPTVZ'])
E1=sf.read('cand_E1.wav')[0]
m=WhisperModel('small.en',device='cpu',compute_type='int8')
def seq(e,word):
    out=[]
    for c in word:
        a=e if c=='E' else L[c]; out+=[a,np.zeros(int(max(.28,.72-len(a)/SR)*SR))]
    return np.concatenate(out)
for t in [0.045,0.055,0.065,0.075]:
    x=E1[int(t*SR):].copy(); n=int(.012*SR); x[:n]*=np.linspace(0,1,n)**1.5; x*=ref/np.sqrt(np.mean(x**2))
    F=parselmouth.Sound(x,SR).to_formant_burg(max_number_of_formants=5,maximum_formant=5500)
    on=[int(np.nan_to_num(F.get_value_at_time(2,u))) for u in (0.015,0.03,0.045)]
    r=[]
    for w in ['DEF','EGG','BREAD','CEREAL','PEN']:
        a=librosa.resample(seq(x,w).astype(np.float32),orig_sr=SR,target_sr=16000)
        s,_=m.transcribe(a,language='en',beam_size=5,initial_prompt="Let's spell it."); r.append(''.join(y.text for y in s).strip())
    sf.write(f'opt_cut{int(t*1000)}.wav',x,SR); print('cut',t,'F2on',on,r)
