import numpy as np, soundfile as sf, librosa
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
m=WhisperModel('small.en',device='cpu',compute_type='int8')
def trim(a,sr,th=0.01):
    idx=np.where(np.abs(a)>th)[0]; return a[max(0,idx[0]-240):idx[-1]+720]
for i,t in enumerate(["Ee.","E!","ee","[E](/ˈi/).","Eee."]):
    try: a,sr=k.create(t,voice='af_heart',speed=1.0,lang='en-us')
    except Exception as e: print(t,e); continue
    a=trim(a,sr); sf.write(f'E_{i}.wav',a,sr)
    b=librosa.resample(a.astype(np.float32),orig_sr=sr,target_sr=16000); b=np.concatenate([np.zeros(8000,np.float32),b,np.zeros(8000,np.float32)])
    segs,_=m.transcribe(b,language='en',beam_size=5,initial_prompt="Spelling letters:")
    print(i,t,round(len(a)/sr,2),'->',''.join(s.text for s in segs).strip())
