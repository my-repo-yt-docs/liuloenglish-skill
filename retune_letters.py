import numpy as np, soundfile as sf, parselmouth, json
from parselmouth.praat import call
SR=24000
REF=json.load(open('ref_letter_contours.json'))
def dur_of(x):
    env=np.convolve(np.abs(x),np.ones(240)/240,'same'); idx=np.where(env>0.12*env.max())[0]; return (idx[-1]-idx[0])/SR
def retune(c,x):
    tgt=REF.get(c,REF['_mean']); cont=np.array(tgt['contour'])
    snd=parselmouth.Sound(x,SR)
    p=snd.to_pitch(time_step=0.01,pitch_floor=110,pitch_ceiling=450); f=p.selected_array['frequency']; tt=p.xs(); v=f>0
    d0=dur_of(x)
    dt=tgt['dur'] if c in REF else float(np.clip(d0,0.26,0.36))
    fac=float(np.clip(dt/d0,0.7,1.3))
    man=call(snd,"To Manipulation",0.01,100,450)
    if v.sum()>=3:
        t0,t1=tt[v][0],tt[v][-1]
        pt=call(man,"Extract pitch tier"); call(pt,"Remove points between",0,snd.duration)
        for g,fv in zip(np.linspace(t0,t1,len(cont)),cont): call(pt,"Add point",float(g),float(fv))
        call([pt,man],"Replace pitch tier")
    dtier=call(man,"Extract duration tier"); call(dtier,"Add point",0.0,fac); call([dtier,man],"Replace duration tier")
    out=call(man,"Get resynthesis (overlap-add)")
    y=out.values[0].astype(np.float32)
    y*=np.sqrt(np.mean(x**2))/max(1e-6,np.sqrt(np.mean(y**2)))
    n=int(0.006*SR); y[:n]*=np.linspace(0,1,n); f_=int(0.02*SR); y[-f_:]*=np.linspace(1,0,f_)
    return y,d0,dur_of(y)
for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    x,_=sf.read(f'letters_v2/{c}.wav'); y,d0,d1=retune(c,x.astype(np.float64))
    sf.write(f'letters_v3/{c}.wav',y,SR)
    p=parselmouth.Sound(y,SR).to_pitch(time_step=0.01,pitch_floor=110,pitch_ceiling=450).selected_array['frequency']; p=p[p>0]
    print(c,'%.2f->%.2f'%(d0,d1),(int(p[0]),int(np.median(p)),int(p[-1])) if len(p) else None)
