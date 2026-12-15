import sys, torch, numpy as np, soundfile as sf, librosa
from demucs.states import load_model
from demucs.apply import apply_model
m=load_model('models/demucs/04573f0d-f3cf25b2.th'); m.eval()
src,dst=sys.argv[1],sys.argv[2]
a,sr=librosa.load(src,sr=m.samplerate,mono=False)
if a.ndim==1: a=np.stack([a,a])
x=torch.tensor(a)[None]
ref=x.mean(1); x=(x-ref.mean())/ref.std()
with torch.no_grad(): out=apply_model(m,x,shifts=1,split=True,overlap=0.25,progress=False)[0]
out=out*ref.std()+ref.mean()
voc=out[m.sources.index('vocals')].mean(0).numpy()
voc=librosa.resample(voc,orig_sr=m.samplerate,target_sr=24000)
sf.write(dst,voc,24000); print(m.sources, len(voc)/24000)
