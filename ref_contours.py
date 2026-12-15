import numpy as np, soundfile as sf, parselmouth, json
a,sr=sf.read('/home/claude/rebuild/ref2/ref.wav')
W_={'S':[(24.55,24.92),(45.26,45.81),(6.24,6.61)],'A':[(25.27,25.56),(44.60,44.86),(48.84,49.13)],'T':[(25.97,26.23),(45.99,46.25),(50.25,50.55)],
'U':[(26.64,26.92),(49.54,49.85),(6.97,7.24)],'R':[(27.38,27.70),(46.66,47.03)],'N':[(28.14,28.49),(48.12,48.48),(7.71,8.06)],'O':[(47.42,47.69)]}
out={}
for c,ws in W_.items():
    cs=[];ds=[]
    for t0,t1 in ws:
        x=a[int(t0*sr):int(t1*sr)]; d=t1-t0
        p=parselmouth.Sound(x,sr).to_pitch(time_step=0.01,pitch_floor=110,pitch_ceiling=400)
        f=p.selected_array['frequency']; tt=p.xs(); v=f>0
        if v.sum()<4: continue
        tv=tt[v]; fv=f[v]; tn=(tv-tv[0])/(tv[-1]-tv[0]+1e-9)   # normalize over voiced span
        grid=np.linspace(0,1,9); cs.append(np.interp(grid,tn,fv)); ds.append(d)
    out[c]={'contour':np.median(cs,0).round(1).tolist(),'dur':float(np.mean(ds))}
    print(c,'dur %.2f'%np.mean(ds),np.median(cs,0).astype(int))
allc=np.array([v['contour'] for v in out.values()]); print('mean',np.median(allc,0).astype(int))
out['_mean']={'contour':np.median(allc,0).round(1).tolist(),'dur':float(np.mean([v['dur'] for v in out.values()]))}
json.dump(out,open('ref_letter_contours.json','w'),indent=1)
