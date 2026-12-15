import numpy as np, soundfile as sf, parselmouth
SR=24000
def tr(s,step=0.01,tmax=0.15):
    snd=parselmouth.Sound(s,SR); F=snd.to_formant_burg(max_number_of_formants=5,maximum_formant=5500)
    rms=[np.sqrt(np.mean(s[int(t*SR):int((t+step)*SR)]**2)) for t in np.arange(0,tmax,step)]
    return [(round(t,2),int(np.nan_to_num(F.get_value_at_time(1,t))),int(np.nan_to_num(F.get_value_at_time(2,t))),round(float(r),3)) for t,r in zip(np.arange(0,tmax,step),rms)]
for n in ['B','T','Z','E1']:
    s=sf.read(f'letters_gen/{n}.wav' if len(n)==1 else f'cand_{n}.wav')[0]; print(n,tr(s))
