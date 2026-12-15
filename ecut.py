import numpy as np, soundfile as sf, parselmouth
SR=24000
def track(s):
    F=parselmouth.Sound(s,SR).to_formant_burg(max_number_of_formants=5,maximum_formant=5500)
    return [(round(t,3),int(np.nan_to_num(F.get_value_at_time(1,t))),int(np.nan_to_num(F.get_value_at_time(2,t)))) for t in np.arange(0.01,0.2,0.015)]
E1=sf.read('cand_E1.wav')[0]; P1=sf.read('cand_P1.wav')[0]
print('E1',track(E1)); print('P1',track(P1))
