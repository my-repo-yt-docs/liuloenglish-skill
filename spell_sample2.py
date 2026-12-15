import sys; sys.path.insert(0,'.')
from lib_tts import *
import numpy as np, soundfile as sf, subprocess, os
from PIL import Image, ImageDraw, ImageFont
L={c:sf.read(f'letters_v3/{c}.wav')[0] for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
ref,_=sf.read('/home/claude/rebuild/ref2/ref.wav')
spell_line=sf.read('voice22b/spell.wav')[0]
z=lambda s: np.zeros(int(s*SR))
def spell(w,step=0.73):
    out=z(len(w)*step+0.4)
    for i,c in enumerate(w):
        if c==' ': continue
        a=L[c]; s=int(i*step*SR); out[s:s+len(a)]+=a
    return out
parts=[];labels=[]
def add(lbl,a): labels.append((sum(len(p) for p in parts)/SR,lbl)); parts.append(a); parts.append(z(1.0))
def onsets(word,ons,t0,t1):
    out=z(t1-t0)
    for c,o in zip(word,ons):
        a=L[c]; s=int((o-t0)*SR); out[s:s+len(a)]+=a
    return out
add('1 — Video mẫu: SATURN',ref[int(24.4*SR):int(28.9*SR)])
add('2 — Bản mới: SATURN',onsets('SATURN',[24.55,25.27,25.97,26.64,27.38,28.14],24.4,28.9))
add('3 — Video mẫu: ASTRONAUT',ref[int(44.5*SR):int(50.9*SR)])
add('4 — Bản mới: ASTRONAUT',onsets('ASTRONAUT',[44.60,45.26,45.99,46.66,47.42,48.12,48.84,49.54,50.25],44.5,50.9))
az=np.concatenate([spell(c,0.9) for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"])
add('5 — Bản mới: A → Z',az)
for w,wd in [('BREAD','Bread'),('CEREAL','Cereal'),('FRENCH FRIES','French fries')]:
    add(f'6 — {wd}',np.concatenate([spell_line,z(0.45),spell(w),z(0.1),say(wd+'!',0.88)]))
wav=np.concatenate(parts); wav=wav/np.max(np.abs(wav))*0.9; sf.write('out/spell_sample2.wav',wav,SR)
F=ImageFont.truetype('fonts/Fredoka.ttf',84); F.set_variation_by_name('Bold')
os.makedirs('out/ss',exist_ok=True); lst=open('out/ss/l.txt','w')
for i,(t,l) in enumerate(labels):
    im=Image.new('RGB',(1280,720),(255,248,231)); ImageDraw.Draw(im).text((640,360),l,font=F,fill=(70,45,25),anchor='mm'); im.save(f'out/ss/{i}.jpg')
    nxt=labels[i+1][0] if i+1<len(labels) else len(wav)/SR; lst.write(f"file '{i}.jpg'\nduration {nxt-t:.3f}\n")
lst.write(f"file '{len(labels)-1}.jpg'\n"); lst.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','out/ss/l.txt','-i','out/spell_sample2.wav','-vf','fps=30,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','22','-c:a','aac','-b:a','160k','-shortest','out/Danh_van_giong_ban_cu.mp4'],check=True)
print(len(wav)/SR)
