import sys, json, os, importlib, numpy as np, soundfile as sf
sys.path.insert(0,'.'); from lib_tts import *
T=importlib.import_module('topics.day24')
OUT=sys.argv[1] if len(sys.argv)>1 else 'voice24'
os.makedirs(OUT,exist_ok=True)
ALT={'hotdog':['Hot dog','hotdog'],'fries':['French fries'],'cereal':['Cereal','Sereal']}
OK_SYN={'mrs':['mrs claus','missus claus','misses claus','mrs. claus'],'santa':['santa','santa hat'],'t_shirt':['t shirt','tshirt','tee shirt'],'pajamas':['pajamas','pyjamas'],'hotdog':['hot dog','hotdog','hot dogs'],'fries':['french fries','french fry'],'cereal':['cereal','serial'],'noodles':['noodles','noodle']}
lines={}
for k,w,sent,act in T.WORDS:
    lines[f'{k}_w']=('LINE',w+'!',0.88); lines[f'{k}_say']=('LINE',f"Say it with me... {w if w[0].isupper() and k in ('santa','mrs_claus') else w.lower()}!",0.9)
    lines[f'{k}_s']=('LINE',sent,0.9); lines[f'{k}_a']=('LINE',act.replace('. ','... '),0.9)
    lines[f'{k}_where']=('LINE',(f"Where are the {w.lower()}?" if k in getattr(T,'PLURALS',()) else f"Where is the {w.lower()}?"),0.9)
for i,h in enumerate(T.HOOK): lines[f'hook{i}']=('LINE',h,0.9)
G={'spell':"Now, let's spell it!",'turn':"Now, your turn!",'good0':"Great job!",'good1':"Well done!",'good2':"Awesome!",'good3':"Super!",'found':"Found it!",'yay':"Yay! Great job!",'abc':"Is it A, B, or C?",
 'game1':"Game time! Listen and find!",'its_a':"It's A!",'its_b':"It's B!",'its_c':"It's C!",
 'review':"Let's review all the Christmas words! Say it fast!",'bye':"Merry Christmas, friends! Thank you for playing. See you next time. Bye bye!",
 'hi':"Hi friends! I'm Lulo!",'guess':"What is it?",'gift_open':"You found them all! Here is a present for you!",'next':"Next one!",'wow':"Wow!"}
for k,v in G.items(): lines[k]=('LINE',v,0.92 if k in('spell','good0','good1','good2','good3') else 0.9)
rep={}
for key,(kind,text,sp0) in lines.items():
    ok=False
    for sp in [sp0,sp0-0.04,sp0+0.04]:
        a=say(text,sp)
        h=heard(a); hn=' '.join(norm(h)); tn=' '.join(norm(text))
        base=key.split('_')[0]
        good = hn==tn or hn in OK_SYN.get(base,[]) or hn.replace('mmm ','')==tn.replace('mmm ','')
        if not good and kind=='LINE':
            # allow homophones inside lines for synonyms
            for syn in OK_SYN.get(base,[]): 
                if hn==tn.replace(T_w,syn) if (T_w:=dict((k,w.lower()) for k,w,_,_ in T.WORDS).get(base)) else False: good=True
        if good: ok=True; break
    sf.write(f'{OUT}/{key}.wav',a,SR); rep[key]=(text,h,ok,sp)
    print(('OK ' if ok else 'BAD'),key,'|',text,'|',h,flush=True)
json.dump(rep,open(f'{OUT}/report.json','w'),indent=1)
