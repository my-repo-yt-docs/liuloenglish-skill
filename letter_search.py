import sys; sys.path.insert(0,'.')
from lib_tts import *
import numpy as np, soundfile as sf, librosa, parselmouth, json, itertools
ref,sr=sf.read('/home/claude/rebuild/ref2/ref_vocals.wav')
WIN={'S':[(24.55,24.92),(45.26,45.81)],'A':[(25.27,25.56),(44.60,44.86),(48.84,49.13)],'T':[(25.97,26.23),(45.99,46.25),(50.25,50.55)],
'U':[(26.64,26.92),(49.54,49.85)],'R':[(27.38,27.70),(46.66,47.03)],'N':[(28.14,28.49),(48.12,48.48)],'O':[(47.42,47.69)]}
def mf(x):
    m=librosa.feature.mfcc(y=x.astype(np.float32),sr=SR,n_mfcc=20,hop_length=240,n_fft=1024)[1:]
    return (m-m.mean(1,keepdims=True))
REFM={c:[mf(ref[int(a*sr):int(b*sr)]) for a,b in ws] for c,ws in WIN.items()}
def f0(x):
    p=parselmouth.Sound(x,SR).to_pitch(time_step=0.01,pitch_floor=110,pitch_ceiling=450).selected_array['frequency']; return p[p>0]
REFF={c:np.concatenate([f0(ref[int(a*sr):int(b*sr)]) for a,b in ws]) for c,ws in WIN.items()}
def dist(c,x):
    m=mf(x); ds=[]
    for r in REFM[c]:
        D,wp=librosa.sequence.dtw(X=m,Y=r,metric='euclidean'); ds.append(D[-1,-1]/len(wp))
    return min(ds)
def tight(a,th=0.02):
    env=np.convolve(np.abs(a),np.ones(240)/240,'same'); idx=np.where(env>th*env.max()/0.1*0.1)[0]
    thr=0.06*env.max(); idx=np.where(env>thr)[0]
    s=max(0,idx[0]-int(0.008*SR)); e=min(len(a),idx[-1]+int(0.03*SR)); y=a[s:e].copy()
    f=int(0.025*SR); y[-f:]*=np.linspace(1,0,f)**1.5; n=int(0.005*SR); y[:n]*=np.linspace(0,1,n); return y
heart=K().get_voice_style('af_heart')
def synth(text,sp,idx,ph=False):
    st=np.repeat(heart[idx:idx+1],510,axis=0) if idx is not None else 'af_heart'
    a=K().create(text,voice=st,speed=sp,lang='en-us',is_phonemes=ph)[0]; return tight(a)
PH={'S':'ˈɛs','A':'ˈeɪ','T':'tˈi','U':'jˈu','R':'ˈɑɹ','N':'ˈɛn','O':'ˈoʊ'}
res=[]
for cfg in itertools.product(['txt.','ph.','ph'],[None,8,15,25,40,70],[0.9,1.0,1.1]):
    mode,idx,sp=cfg; tot=0; feats=[]
    for c in WIN:
        t={'txt.':c+'.','ph.':PH[c]+'.','ph':PH[c]}[mode]
        x=synth(t,sp,idx,ph=mode!='txt.'); d=dist(c,x); tot+=d
        fx=f0(x); feats.append((c,round(len(x)/SR,2),int(np.median(fx)) if len(fx) else 0))
    res.append((tot,cfg,feats)); print(round(tot,1),cfg,feats,flush=True)
res.sort(key=lambda r:r[0]); print('BEST',res[:5])
print('REF f0',{c:int(np.median(v)) for c,v in REFF.items()})
