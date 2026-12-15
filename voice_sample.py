import sys; sys.path.insert(0,'.')
from lib_tts import *
from lib_audio import sfx_tick, sfx_ding, music
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
k=K(); SRr=24000
heart=k.get_voice_style('af_heart'); bella=k.get_voice_style('af_bella')
blend=(0.6*heart+0.4*bella).astype(np.float32)
def gen(text,voice,sp):
    a=k.create(text,voice=voice,speed=sp,lang='en-us')[0]; return trim(a)
def gword(w,voice,sp):
    a=k.create(f"Okay. {w}",voice=voice,speed=sp,lang='en-us')[0]; r=runs(a)
    gaps=[(r[i+1][0]-r[i][1],i) for i in range(len(r)-1)]; g,i=max(gaps); return trim(a[max(0,r[i+1][0]-200):])
L={c:sf.read(f'letters_gen/{c}.wav')[0] for c in 'PIZA'}
def segment(opt):
    if opt=='A':
        v,lines,ws='af_heart',[('w','Pizza.',1.0),('say','Say it with me, pizza!',1.0),('spell',"Let's spell it!",1.0),('w2','Pizza.',1.0),('s','I love pizza!',1.0),('a','Pull the cheesy pizza. Stretch!',1.0),('turn','Your turn!',1.0),('good','Great job!',1.0)],1
    else:
        v='af_heart' if opt=='B' else blend
        lines=[('w','Pizza!',0.88),('say','Say it with me... pizza!',0.9),('spell',"Now, let's spell it!",0.92),('w2','Pizza!',0.88),('s','Mmm... I love pizza!',0.9),('a','Pull the cheesy pizza... stretch!',0.9),('turn','Now, your turn!',0.9),('good','Great job!',0.92)]
    out=[]; seg={}
    for key,txt,sp in lines:
        a=gword(txt.rstrip('!.'),v,sp) if key in('w','w2') and opt=='A' else gen(txt,v,sp)
        seg[key]=a; print(opt,key,'|',heard(a))
    z=lambda s: np.zeros(int(s*SRr))
    if opt=='A':
        parts=[seg['w'],z(.75),seg['say'],z(.7),seg['spell'],z(.45)]
        for c in 'PIZZA': parts+=[L[c],z(max(0.36,0.85-len(L[c])/SRr))]
        parts+=[z(.3),seg['w2'],z(.8),seg['s'],z(.7),seg['a'],z(.4),seg['turn'],z(2.3)]
    else:
        parts=[seg['w'],z(.9),seg['say'],z(.9),seg['spell'],z(.55)]
        for c in 'PIZZA': parts+=[L[c],z(max(0.4,0.9-len(L[c])/SRr))]
        parts+=[z(.35),seg['w2'],z(1.0),seg['s'],z(.9),seg['a'],z(1.0),seg['turn'],z(3.2),seg['good'],z(0.8)]
    return np.concatenate(parts).astype(np.float32)
audio=[]; marks=[]
F=ImageFont.truetype('fonts/Fredoka.ttf',90); F.set_variation_by_name('Bold')
desc={'A':'A - Hien tai','B':'B - Mem hon, nhan nha','C':'C - Mem + giong am hon'}
desc={'A':'A — Bản hiện tại','B':'B — Chậm, nhấn nhá hơn','C':'C — Như B + giọng ấm hơn'}
for opt in 'ABC':
    s=segment(opt); marks.append((sum(len(x) for x in audio)/SRr,opt)); audio+= [s,np.zeros(int(1.2*SRr))]
wav=np.concatenate(audio); m=music(len(wav)/SRr+1,seed=22)[:len(wav)]
wav=wav/np.max(np.abs(wav))*0.9+m*0.06; sf.write('out/voice_sample.wav',wav,SRr)
import subprocess, os
os.makedirs('out/vs',exist_ok=True); lst=open('out/vs/l.txt','w')
for i,(t,opt) in enumerate(marks):
    im=Image.new('RGB',(1280,720),(255,248,231)); d=ImageDraw.Draw(im); d.text((640,330),desc[opt],font=F,fill=(70,45,25),anchor='mm')
    d.text((640,470),'Pizza: say · spell · sentence · your turn',font=ImageFont.truetype('fonts/Fredoka.ttf',44),fill=(150,110,70),anchor='mm')
    im.save(f'out/vs/{i}.jpg'); nxt=marks[i+1][0] if i+1<len(marks) else len(wav)/SRr
    lst.write(f"file '{i}.jpg'\nduration {nxt-t:.3f}\n")
lst.write(f"file '{len(marks)-1}.jpg'\n"); lst.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','out/vs/l.txt','-i','out/voice_sample.wav','-vf','fps=30,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','22','-c:a','aac','-b:a','160k','-shortest','out/Mau_giong_doc_ABC.mp4'],check=True)
print(marks)
