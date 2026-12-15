import numpy as np, soundfile as sf, sys
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
L="ABCDEFGHIJKLMNOPQRSTUVWXYZ"
speed=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
def trim(a,sr,th=0.01):
    idx=np.where(np.abs(a)>th)[0]
    if len(idx)==0: return a
    s=max(0,idx[0]-int(.01*sr)); e=min(len(a),idx[-1]+int(.03*sr))
    return a[s:e]
for c in L:
    a,sr=k.create(f"{c}.",voice='af_heart',speed=speed,lang='en-us')
    a=trim(a,sr); sf.write(f'letters_gen/{c}.wav',a,sr)
    print(c,round(len(a)/sr,2))
