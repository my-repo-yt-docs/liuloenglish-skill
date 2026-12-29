import sys;sys.path.insert(0,'/home/claude/liulo')
from eggs import *
import lib_vehicle as LV, lib_instr as LI
from lib_tts import say,kid,level_voice,heard
from farm import animal
D=8.4;n=int(D*SR);v=np.zeros(n,np.float32);f=v.copy();q=v.copy()
def put(b,a,t,g=1.): i=int(t*SR);j=min(n,i+len(a));b[i:j]+=(np.asarray(a[:j-i])*g).astype(np.float32)
for t,r,x in ((.5,'a',"Hi, friends! All aboard!"),(6.3,'k',"Choo choo! Let's go to the party!")):
    a=level_voice(say(x,.95)) if r=='a' else kid(x); print(t,x,'|',heard(a),round(len(a)/SR,2)); put(v,a,t)
for i,k in enumerate(('monkey','cow','lion','elephant')): put(q,LI.level(animal(k,1,.8),.15),2.8+i*.85)
put(q,LI.level(LV.chug(40),.05),0);put(q,LI.level(LV.whistle(.7),.12),2.15);put(f,real('high_cheer',.3,1.8,.5),6.4)
v*=.9/abs(v).max();e=np.convolve(np.abs(v),np.ones(int(.15*SR))/(.15*SR),'same');d=np.convolve(np.where(e>.02,.6,1.),np.ones(int(.2*SR))/(.2*SR),'same')
o=np.tanh((v+f*.7+q+party_music(D+.5)[:n]*.3*d)*1.05)*.95;o[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR));sf.write('three/demo_train.wav',o,SR)
