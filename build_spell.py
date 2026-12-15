import numpy as np, soundfile as sf, subprocess, os
from kokoro_onnx import Kokoro
from PIL import Image, ImageDraw, ImageFont
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
SR=24000
def trim(a,th=0.01):
    idx=np.where(np.abs(a)>th)[0]; return a[max(0,idx[0]-240):idx[-1]+720]
def tts(t): a,_=k.create(t,voice='af_heart',speed=1.0,lang='en-us'); return trim(a)
L={c:sf.read(f'letters_gen/{c}.wav')[0] for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
W,H=1280,720
def frame(main,sub="",shown=None):
    im=Image.new('RGB',(W,H),(255,248,231)); d=ImageDraw.Draw(im)
    if shown is not None:  # spelling tiles
        word,n=shown; tw=min(130,int((W-100)/len(word)))
        x0=(W-tw*len(word))//2
        for i,c in enumerate(word):
            col=(255,183,77) if i<n else (230,230,230)
            d.rounded_rectangle([x0+i*tw+6,250,x0+(i+1)*tw-6,250+tw],18,fill=col)
            if i<n:
                f=ImageFont.truetype(F,int(tw*0.6)); d.text((x0+i*tw+tw/2,250+tw/2),c,font=f,fill=(60,40,20),anchor='mm')
    else:
        f=ImageFont.truetype(F,260 if len(main)<=2 else 150); d.text((W/2,H/2-20),main,font=f,fill=(60,40,20),anchor='mm')
    if sub: d.text((W/2,H-90),sub,font=ImageFont.truetype(F,48),fill=(120,90,60),anchor='mm')
    return im
audio=[]; events=[]; t=[0.0]
def add(a,img,gap):
    audio.append(a); audio.append(np.zeros(int(gap*SR))); events.append((img,len(a)/SR+gap))
os.makedirs('sp_frames',exist_ok=True)
# Part 1: A-Z, onset spacing ~0.9s for review
add(tts("Here are the letters."),frame("A – Z","Letter sounds"),0.6)
for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    a=L[c]; add(a,frame(c+c.lower(),f"Letter {c}"),max(0.3,0.9-len(a)/SR))
for n,lab in [("R1","R – 1"),("R2","R – 2"),("R3","R – 3")]:
    a=sf.read(f'cand_{n}.wav')[0]
    for _ in range(2): add(a,frame(lab,"Which R is best?"),0.7)
add(np.zeros(1),frame("Spelling test","Bread · Egg · Cereal · Pen · Green"),1.0)
# Part 2: words, brisk spelling (gap after letter so onsets ~0.72s)
for w in ["Bread","Egg","Cereal","Pen","Green"]:
    W_=w.upper()
    add(tts(w+"."),frame(w),0.5)
    add(tts("Let's spell it."),frame(w,"Let's spell it!",),0.35)
    for i,c in enumerate(W_):
        a=L[c]; g=0.55 if i==len(W_)-1 else max(0.28,0.72-len(a)/SR)
        add(a,frame(w,"",(W_,i+1)),g)
    add(tts(w+"!"),frame(w,"",(W_,len(W_))),0.9)
wav=np.concatenate(audio).astype(np.float32); wav=wav/np.max(np.abs(wav))*0.9
sf.write('spell.wav',wav,SR)
with open('sp_frames/list.txt','w') as fl:
    for i,(img,d) in enumerate(events):
        p=f'sp_frames/{i:03d}.jpg'; img.save(p,quality=92); fl.write(f"file '{i:03d}.jpg'\nduration {d:.3f}\n")
    fl.write(f"file '{len(events)-1:03d}.jpg'\n")
print('dur',len(wav)/SR)
