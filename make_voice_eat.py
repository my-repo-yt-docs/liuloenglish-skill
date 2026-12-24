import sys, os, numpy as np, soundfile as sf
sys.path.insert(0,'.'); from lib_tts import *
OUT='voice_eat'; os.makedirs(OUT,exist_ok=True)
L={'cold0':"Uh-oh! The animals are hungry! What do they eat?",
 'q_dog':"What does the dog eat?",'try_carrot':"Is it the carrot?",'notthis':"Oh no! Not the carrot!",'yes_bone':"The bone! Yes!",
 'bone_w':"Bone!",'bone_say':"Say it with me... bone!",'dog_s':"The dog eats a bone. Yum, yum!",'turn_yum':"Your turn! Say, yum, yum!",
 'next':"Who is hungry next?",'q_bamboo':"Who eats bamboo?",'panda_rev':"It's the panda!",
 'bamboo_w':"Bamboo!",'bamboo_say':"Say it with me... bamboo!",'panda_s':"The panda eats bamboo. Munch, munch!",
 'panda_a':"Let's munch like a panda! Munch, munch, munch!",'turn':"Now, your turn!",'good0':"Great job!",'good1':"Awesome!",
 'end':"Who eats honey? Let's find out next!"}
for k,t in (L.items() if len(sys.argv)<2 else [(x,L[x]) for x in sys.argv[1:]]):
    best=None
    for sp in (0.9,0.86,0.94):
        a=say(t,sp); h=heard(a); ok=' '.join(norm(h))==' '.join(norm(t))
        if best is None or ok: best=(a,h,ok)
        if ok: break
    sf.write(f'{OUT}/{k}.wav',best[0],SR); print('OK ' if best[2] else 'BAD',k,'|',best[1],flush=True)
