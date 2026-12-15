import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
SR=24000
def trim_soft(a,th=0.003,tail=0.09):
    idx=np.where(np.abs(a)>th)[0]; e=min(len(a),idx[-1]+int(tail*SR)); out=a[max(0,idx[0]-240):e].copy()
    f=int(0.03*SR); out[-f:]*=np.linspace(1,0,f); return out
def last(text,th=0.012):
    a=k.create(text,voice='af_heart',speed=1.0,lang='en-us')[0]
    env=np.convolve(np.abs(a),np.ones(480)/480,'same')>th
    runs=[];st=None
    for i,v in enumerate(env):
        if v and st is None: st=i
        if (not v) and st is not None:
            if i-st>0.08*SR: runs.append((st,i))
            st=None
    if st is not None: runs.append((st,len(a)))
    st,en=runs[-1]; seg=a[max(0,st-240):]
    return trim_soft(seg)
R1=trim_soft(k.create('R.',voice='af_heart',speed=1.0,lang='en-us')[0])
R2=trim_soft(k.create('R.',voice='af_heart',speed=0.9,lang='en-us')[0])
R3=last('The letter R.')
for n,a in [('R1',R1),('R2',R2),('R3',R3)]:
    sf.write(f'cand_{n}.wav',a,SR); print(n,round(len(a)/SR,2))
E=last('The letter E.'); sf.write('cand_Eletter.wav',E,SR); print('E',round(len(E)/SR,2))
