import numpy as np, soundfile as sf, librosa
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
m=WhisperModel('small.en',device='cpu',compute_type='int8')
SR=24000
def segs(a,th=0.012):
    env=np.convolve(np.abs(a),np.ones(480)/480,'same')>th
    out=[];st=None
    for i,v in enumerate(env):
        if v and st is None: st=i
        if (not v) and st is not None:
            if i-st>0.08*SR: out.append((st,i))
            st=None
    if st is not None: out.append((st,len(a)))
    return out
L={c:sf.read(f'letters_gen/{c}.wav')[0] for c in "BRADGP"}
def last(text):
    a=k.create(text,voice='af_heart',speed=1.0,lang='en-us')[0]; s=segs(a); st,en=s[-1]
    return a[max(0,st-240):min(len(a),en+720)]
cands={'letter E':last('The letter E.'),'D, E.':last('D, E.'),'R, E.':last('R, E.'),'E E':last('E, E.')}
def test(e,word):
    seq=[]
    for c in word:
        a=e if c=='E' else L[c]; seq+=[a,np.zeros(int(max(.28,.72-len(a)/SR)*SR))]
    w=librosa.resample(np.concatenate(seq).astype(np.float32),orig_sr=SR,target_sr=16000)
    s,_=m.transcribe(w,language='en',beam_size=5,initial_prompt="Let's spell it."); return ' '.join(x.text for x in s).strip()
for n,e in cands.items():
    print(n,round(len(e)/SR,2),test(e,"BREAD"),test(e,"EGG"),test(e,"PEG")); sf.write(f'cand_{n.replace(" ","_").replace(",","")}.wav',e,SR)
