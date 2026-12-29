import sys,os;sys.path.insert(0,'/home/claude/liulo')
from eggs import *
import lib_vehicle as LV, lib_instr as LI
from lib_tts import say,kid,level_voice,heard
from farm import animal
D=17.0;n=int(D*SR);v=np.zeros(n,np.float32);f=v.copy();q=v.copy()
def put(b,a,t,g=1.): i=int(t*SR);j=min(n,i+len(a));b[i:j]+=(np.asarray(a[:j-i])*g).astype(np.float32)
for t,r,x in ((1.35,'k',"Crack, crack, crack!"),(3.4,'k',"Wow! It's a red car!"),(5.8,'a',"Here comes the animal train!"),(8.7,'k',"Choo choo! Hello, animals!"),(12.7,'a',"Hello, friends!"),(14.6,'k',"Hello, Lulo!")):
    a=level_voice(say(x,.95)) if r=='a' else kid(x); print(t,x,'|',heard(a),round(len(a)/SR,2)); put(v,a,t)
for t,g in ((.42,.6),(.8,.35),(1.0,.2)): put(f,real('e_boing1',g),t)
for i in range(3): put(f,real('e_crack2',.4,.5),1.6+i*.42)
put(f,real('e_crack1',.6,1.2),2.95);put(f,sfx_pop(),3.05,.7);put(f,real('kids_woah',.3,1.5,.4),3.2);put(f,sfx_whoosh(),5.5,.4)
put(q,LI.level(LV.whistle(.9),.14),7.5);put(q,LI.level(LV.chug(20),.07),6.0);put(q,LI.level(LV.chug(10),.07),9.9)
for i in range(6): put(f,sfx_pop(),12.1+i*.13,.4)
put(f,real('high_cheer',.35,2,.5),15.3)
v*=.9/abs(v).max();e=np.convolve(np.abs(v),np.ones(int(.15*SR))/(.15*SR),'same');d=np.convolve(np.where(e>.02,.6,1.),np.ones(int(.2*SR))/(.2*SR),'same')
m=party_music(D+.5)[:n];o=np.tanh((v+f*.7+q+m*.3*d)*1.05)*.95;o[-int(.6*SR):]*=np.linspace(1,0,int(.6*SR));sf.write('three/audio.wav',o,SR)
