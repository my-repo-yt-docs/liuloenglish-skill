import sys; sys.path.insert(0,'.')
from lib_tts import *
import numpy as np, soundfile as sf, parselmouth
def f0c(x):
    p=parselmouth.Sound(x,SR).to_pitch(time_step=0.02,pitch_floor=100,pitch_ceiling=500); v=p.selected_array['frequency']; v=v[v>0]
    return (int(v[0]),int(np.median(v)),int(v[-1])) if len(v) else None
def mid_letter(c,sp=1.0,nb='K'):
    a=K().create(f"{nb}... {c}... {nb}.",voice='af_heart',speed=sp,lang='en-us')[0]
    env=np.convolve(np.abs(a),np.ones(240)/240,"same")<0.006
    gaps=[];st=None
    for i,v in enumerate(env):
        if v and st is None: st=i
        if (not v) and st is not None: gaps.append((st,i)); st=None
    inner=[g for g in gaps if g[0]>0.03*SR and g[1]<len(a)-0.03*SR]
    two=sorted(sorted(inner,key=lambda g:g[1]-g[0])[-2:])
    if len(two)<2: return None
    s_,e_=two[0][1],two[1][0]
    x=a[max(0,s_-int(0.004*SR)):min(len(a),e_+int(0.012*SR))].copy()
    f=int(0.02*SR); x[-f:]*=np.linspace(1,0,f); n=int(0.006*SR); x[:n]*=np.linspace(0,1,n)
    return x
rep={}
for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    x=None
    for nb in ['K','M','D','B','P']:
        if nb==c: continue
        y=mid_letter(c,nb=nb)
        if y is None: continue
        env=np.convolve(np.abs(y),np.ones(240)/240,'same'); idx=np.where(env>0.12*env.max())[0]; d=(idx[-1]-idx[0])/SR
        if 0.2<=d<=(0.55 if c=='W' else 0.45): x=y; break
    sf.write(f'letters_v2/{c}.wav',x,SR)
    env=np.convolve(np.abs(x),np.ones(240)/240,'same'); idx=np.where(env>0.12*env.max())[0]
    print(c,'dur %.2f'%((idx[-1]-idx[0])/SR),f0c(x),flush=True)
