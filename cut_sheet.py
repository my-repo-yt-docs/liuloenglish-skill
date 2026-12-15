import numpy as np, cv2, sys, time
from PIL import Image, ImageFilter
def cut(path, cols, rows, names, outdir, sr=None, minsz=None):
    a=np.array(Image.open(path).convert('RGBA')); H,W=a.shape[:2]
    al=a[...,3]>40
    def best(prof,nom,rad):
        lo,hi=max(1,nom-rad),min(len(prof)-1,nom+rad); return lo+int(np.argmin(prof[lo:hi]))
    cp=al.sum(0); rp=al.sum(1)
    xs=[0]+[best(cp,int(W*i/cols),W//(cols*3)) for i in range(1,cols)]+[W]
    ys=[0]+[best(rp,int(H*j/rows),H//(rows*3)) for j in range(1,rows)]+[H]
    k=0
    for j in range(rows):
        for i in range(cols):
            c=a[ys[j]:ys[j+1],xs[i]:xs[i+1]].copy(); m=(c[...,3]>40).astype(np.uint8)
            n,lab,st,_=cv2.connectedComponentsWithStats(m)
            if n>1:
                big=1+np.argmax(st[1:,4]); keep=np.zeros_like(m)
                for q in range(1,n):
                    if st[q,4]>st[big,4]*0.004: keep[lab==q]=1
                c[...,3]=np.where(keep>0,c[...,3],0)
            yy,xx=np.where(c[...,3]>20); c=c[yy.min():yy.max()+1,xx.min():xx.max()+1]
            c=np.pad(c,((8,8),(8,8),(0,0)))
            im=Image.fromarray(c)
            if sr is not None:
                rgb=cv2.cvtColor(c[...,:3],cv2.COLOR_RGB2BGR); up=sr.upsample(rgb)
                al4=cv2.resize(c[...,3],(up.shape[1],up.shape[0]),interpolation=cv2.INTER_CUBIC)
                im=Image.fromarray(np.dstack([cv2.cvtColor(up,cv2.COLOR_BGR2RGB),al4]))
                im=im.filter(ImageFilter.UnsharpMask(2.2,70,2))
            im.save(f'{outdir}/{names[k]}.png'); print(names[k],im.size,flush=True); k+=1
if __name__=='__main__':
    sr=cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel('models/EDSR_x2.pb'); sr.setModel('edsr',2)
    food=['bread','egg','rice','noodles','soup','salad','cheese','milk','juice','pancake','cereal','chicken','fish','sausage','pizza','burger','hotdog','sandwich','fries','spaghetti']
    t=time.time(); cut('/mnt/user-data/uploads/6cc6b5ff-image.png',5,4,food,'assets/food',sr); print('food',time.time()-t)
    ex=['wow','wink','shock','think','love','cry','angry','shy','sleep','read','idea','party']
    cut('/mnt/user-data/uploads/af8b1b69-Graduation_Owl_Expression_Sticker_Sheet.png',4,3,ex,'assets/lulo',sr)
    cut('/mnt/user-data/uploads/e1d3019f-Glossy_Lulo_Graduation_Sticker_Sheet.png',2,2,['pose1','pose2','pose3','pose4'],'assets/lulo',sr)
