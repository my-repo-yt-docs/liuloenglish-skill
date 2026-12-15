import numpy as np, soundfile as sf, librosa
from faster_whisper import WhisperModel
m=WhisperModel('small.en',device='cpu',compute_type='int8')
for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    a,sr=sf.read(f'letters_gen/{c}.wav'); a=librosa.resample(a.astype(np.float32),orig_sr=sr,target_sr=16000)
    a=np.concatenate([np.zeros(8000,np.float32),a,np.zeros(8000,np.float32)])
    segs,_=m.transcribe(a,language='en',beam_size=5,initial_prompt="Spelling letters:")
    print(c,'->',''.join(s.text for s in segs).strip())
