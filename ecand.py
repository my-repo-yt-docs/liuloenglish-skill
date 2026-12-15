import numpy as np, soundfile as sf, librosa
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
SR=24000
def runs(a,th=0.012):
    env=np.convolve(np.abs(a),np.ones(480)/480,'same')>th
    out=[];st=None
    for i,v in enumerate(env):
        if v and st is None: st=i
        if (not v) and st is not None:
            if i-st>0.08*SR: out.append((st,i))
            st=None
    if st is not None: out.append((st,len(a)))
    return out
def cut(a,st,en):
    s=a[max(0,st-120):min(len(a),en+int(.09*SR))].copy(); f=int(.03*SR); s[-f:]*=np.linspace(1,0,f); s[:120]*=np.linspace(0,1,120); return s
def gen(t,sp=1.0): return k.create(t,voice='af_heart',speed=sp,lang='en-us')[0]
c={}
a=gen('E.'); r=runs(a); c['E1']=cut(a,*r[0])
a=gen('Okay. E.'); r=runs(a); c['E2']=cut(a,*r[-1])
a=gen('B. D. E.'); r=runs(a); c['E3']=cut(a,*r[-1])
a=gen('E. E. E.'); r=runs(a); c['E4']=cut(a,*r[1])
for n,s in c.items():
    sf.write(f'cand_{n}.wav',s,SR)
    # F2 estimate via LPC at onset vs middle
    def f2(x):
        x=x*np.hamming(len(x)); A=librosa.lpc(librosa.resample(x,orig_sr=SR,target_sr=10000).astype(float),order=12)
        rts=[z for z in np.roots(A) if np.imag(z)>0]; fr=sorted(np.angle(rts)*10000/(2*np.pi)); fr=[f for f in fr if f>200]; return [int(f) for f in fr[:3]]
    n0=int(.04*SR)
    print(n,round(len(s)/SR,2),'onset',f2(s[200:200+n0]),'mid',f2(s[len(s)//2-n0//2:len(s)//2+n0//2]))
