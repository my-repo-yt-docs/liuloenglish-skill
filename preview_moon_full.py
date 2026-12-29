import sys;exec(open('moon_full_tl.py').read())
import numpy as np,cv2
fr=np.zeros((X.H,X.W,3),np.uint8);o=[]
for t in map(float,sys.argv[2].split(',')):
    sc=next(s for s in tl.scenes if s.t0<=t<s.t1);sc.draw(fr,t-sc.t0);o.append(cv2.resize(fr,(640,360)))
while len(o)%3:o.append(o[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)]))
