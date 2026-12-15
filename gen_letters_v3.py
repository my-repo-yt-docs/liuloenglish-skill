import sys; sys.path.insert(0,'.')
exec(open('gen_letters_v2.py').read().split('rep={}')[0])
HOM={'A':['a','eh'],'B':['b','be','bee'],'C':['c','see','sea'],'D':['d','dee'],'E':['e'],'F':['f'],'G':['g','gee'],'H':['h'],'I':['i','eye'],'J':['j','jay'],'K':['k','kay','okay'],'L':['l','el'],'M':['m','em'],'N':['n','en'],'O':['o','oh'],'P':['p','pee'],'Q':['q','queue','cue'],'R':['r','are','ar'],'S':['s','es'],'T':['t','tea','tee'],'U':['u','you'],'V':['v','vee'],'W':['w','double you'],'X':['x','ex'],'Y':['y','why'],'Z':['z','zee']}
import librosa
def iso(x):
    b=librosa.resample(x.astype(np.float32),orig_sr=SR,target_sr=16000); b=np.concatenate([np.zeros(6000,np.float32),b,np.zeros(8000,np.float32)])
    s,_=W().transcribe(b,language='en',beam_size=5,initial_prompt="Spell it: B, R, E, A, D."); return ' '.join(norm(''.join(y.text for y in s)))
only=sys.argv[1] if len(sys.argv)>1 else "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
for c in only:
    best=None
    for nb in (sys.argv[2].split(',') if len(sys.argv)>2 else ['M','D','B','P','K','T']):
        if nb==c: continue
        try: y=mid_letter(c,nb=nb)
        except Exception: y=None
        if y is None: continue
        env=np.convolve(np.abs(y),np.ones(240)/240,'same'); idx=np.where(env>0.12*env.max())[0]; d=(idx[-1]-idx[0])/SR
        if not (0.2<=d<=(0.55 if c=='W' else 0.45)): continue
        h=iso(y)
        if best is None: best=(y,nb,h)
        if h in HOM[c]: best=(y,nb,h); break
    sf.write(f'letters_v2/{c}.wav',best[0],SR); print(c,best[1],best[2],best[2] in HOM[c],flush=True)
