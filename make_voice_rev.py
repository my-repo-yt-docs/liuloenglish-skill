import sys, os, json, importlib, difflib
sys.path.insert(0,'.'); from lib_tts import *
import soundfile as sf
T=importlib.import_module('topics.review1'); OUT=T.VOICE_DIR; os.makedirs(OUT,exist_ok=True)
def say_carrier(w,sp):
    a=K().create(f"Yummy, yummy... {w}!",voice='af_heart',speed=sp,lang='en-us')[0]; r=runs(a)
    gaps=[(r[i+1][0]-r[i][1],i) for i in range(len(r)-1)]; g,i=max(gaps); return trim(a[max(0,r[i+1][0]-150):])
lines={}
for sd,iname,items in T.SETS:
    lines[f'intro_{sd}']=(f"Let's review {iname}!",0.9)
    for k,w in items:
        lines[f'{sd}.{k}_w']=(w+'!',0.88); lines[f'{sd}.{k}_say']=(f"Say it with me... {w.lower() if w not in ('UFO','T-Rex') else w}!",0.9)
        lines[f'{sd}.{k}_where']=(f"Where is the {w.lower() if w not in ('UFO','T-Rex') else w}?",0.9)
G={'hook0':"Hi friends! It's me, Lulo!",'hook1':"Today, we will review lots and lots of words!",'hook2':"Are you ready? Let's go!",
 'game1':"Game time! Listen and find!",'abc':"Is it A, B, or C?",'its_a':"It's A!",'its_b':"It's B!",'its_c':"It's C!",'yay':"Yay! Great job!",
 'guess':"What is it?",'bye':"Wow! You learned so many words today! Great job! See you next time. Bye bye!"}
for k,v in G.items(): lines[k]=(v,0.9)
def ok(t,h):
    a=' '.join(norm(t)); b=' '.join(norm(h)); return a==b or difflib.SequenceMatcher(None,a,b).ratio()>0.86
rep={}
for key,(text,sp0) in lines.items():
    if os.path.exists(f'{OUT}/{key}.wav'): continue
    best=None
    for j,sp in enumerate([sp0,sp0-0.04,sp0+0.04]):
        a=say(text,sp) if not (key.endswith('_w') and j==2) else say_carrier(text.rstrip('!'),sp0)
        h=heard(a)
        if best is None: best=(a,h)
        if ok(text,h): best=(a,h); break
    sf.write(f'{OUT}/{key}.wav',best[0],SR); good=ok(text,best[1]); rep[key]=(text,best[1],good)
    print('OK ' if good else 'BAD',key,'|',text,'|',best[1],flush=True)
json.dump(rep,open(f'{OUT}/report.json','w'),indent=1)
