import numpy as np, soundfile as sf, os, re, json, librosa
from kokoro_onnx import Kokoro
SR=24000
_k=None
def K():
    global _k
    if _k is None: _k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
    return _k
def runs(a,th=0.012):
    env=np.convolve(np.abs(a),np.ones(480)/480,'same')>th
    out=[];st=None
    for i,v in enumerate(env):
        if v and st is None: st=i
        if (not v) and st is not None:
            out.append((st,i)); st=None
    if st is not None: out.append((st,len(a)))
    return out
def trim(a,th=0.004):
    idx=np.where(np.abs(a)>th)[0]; s=a[max(0,idx[0]-200):idx[-1]+int(.06*SR)].copy(); f=int(.025*SR); s[-f:]*=np.linspace(1,0,f); return s
def say(text,speed=1.0):
    return trim(K().create(text,voice='af_heart',speed=speed,lang='en-us')[0])
def say_word(w,speed=1.0):
    a=K().create(f"Okay. {w}.",voice='af_heart',speed=speed,lang='en-us')[0]
    r=runs(a); # find the largest silence gap and take after it
    gaps=[(r[i+1][0]-r[i][1],i) for i in range(len(r)-1)]
    g,i=max(gaps); st=r[i+1][0]
    s=a[max(0,st-200):].copy(); return trim(s)
_w=None
def W():
    global _w
    if _w is None:
        from faster_whisper import WhisperModel; _w=WhisperModel('small.en',device='cpu',compute_type='int8')
    return _w
def norm(t): return re.sub(r'[^a-z0-9 ]','',t.lower().replace('-',' ')).split()
def heard(a):
    b=librosa.resample(a.astype(np.float32),orig_sr=SR,target_sr=16000); b=np.concatenate([np.zeros(4000,np.float32),b,np.zeros(8000,np.float32)])
    s,_=W().transcribe(b,language='en',beam_size=5); return ''.join(x.text for x in s).strip()
