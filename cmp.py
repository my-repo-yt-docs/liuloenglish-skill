import numpy as np, soundfile as sf, librosa
a,sr=sf.read('/home/claude/rebuild/sample.wav')
seg=a[int(24.4*sr):int(28.8*sr)]
# envelope
env=np.convolve(np.abs(seg),np.ones(240)/240,'same')
on=env>0.01*np.max(np.abs(a))/0.5
# find runs
runs=[];st=None
for i,v in enumerate(on):
    if v and st is None: st=i
    if not v and st is not None:
        if i-st>0.06*sr: runs.append((24.4+st/sr,(i-st)/sr))
        st=None
print('sample SATURN runs',[(round(x,2),round(d,2)) for x,d in runs])
print('sample peak',np.max(np.abs(a)), 'rms letters', np.sqrt(np.mean(seg**2)))
for c in 'SATURN':
    g,sr2=sf.read(f'letters_gen/{c}.wav'); print(c,round(len(g)/sr2,2),'rms',round(float(np.sqrt(np.mean(g**2))),3), 'f0', np.nanmedian(librosa.pyin(g,fmin=120,fmax=450,sr=sr2)[0]))
for i,(x,d) in enumerate(runs[:6]):
    s=seg[int((x-24.4)*sr):int((x-24.4+d)*sr)]
    print('samp',i,round(d,2),'f0',np.nanmedian(librosa.pyin(s,fmin=120,fmax=450,sr=sr)[0]))
