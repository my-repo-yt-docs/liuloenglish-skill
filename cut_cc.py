import numpy as np, cv2, sys
from PIL import Image, ImageFilter
def cut_cc(path,rows,names,outdir,scale=2.0,sharp=(2.2,70,2),minseed=3000,join=45,split_tall=False):
    a=np.array(Image.open(path).convert('RGBA')); m=(a[...,3]>40).astype(np.uint8)
    n0,lab0,st0,_=cv2.connectedComponentsWithStats(m)
    for i in range(1,n0):
        x,y,w,h,ar=st0[i]
        if split_tall and h>380:  # two items touching vertically: cut at narrowest row in the middle band
            sub=(lab0[y:y+h,x:x+w]==i).sum(1); lo,hi=int(h*0.3),int(h*0.7); cr=y+lo+int(np.argmin(sub[lo:hi]))
            m[cr,x:x+w]=0; m[cr+1,x:x+w]=0
    n,lab,st,cen=cv2.connectedComponentsWithStats(m)
    seeds=[i for i in range(1,n) if st[i,4]>=minseed]
    owner={s:s for s in seeds}
    # dilate each seed mask to absorb small parts
    for i in range(1,n):
        if i in owner or st[i,4]<15: continue
        x,y,w,h=st[i,:4]; best=None;bd=1e9
        for s in seeds:
            sx,sy,sw,sh=st[s,:4]
            dx=max(sx-(x+w),x-(sx+sw),0); dy=max(sy-(y+h),y-(sy+sh),0); d=max(dx,dy)
            if d<bd: bd,best=d,s
        if bd<=join: owner[i]=best
    groups={}
    for i,s in owner.items(): groups.setdefault(s,[]).append(i)
    objs=[]
    for s,ids in groups.items():
        mm=np.isin(lab,ids); ys,xs=np.where(mm); objs.append((ys.mean(),xs.mean(),mm,ys.min(),ys.max(),xs.min(),xs.max()))
    objs.sort(key=lambda o:o[0]); per=len(objs)//rows
    print('objects',len(objs))
    rowsl=[sorted(objs[r*per:(r+1)*per],key=lambda o:o[1]) for r in range(rows)]
    k=0
    for r in rowsl:
        for o in r:
            _,_,mm,y0,y1,x0,x1=o
            c=a[y0:y1+1,x0:x1+1].copy(); c[...,3]=np.where(mm[y0:y1+1,x0:x1+1],c[...,3],0)
            c=np.pad(c,((8,8),(8,8),(0,0))); im=Image.fromarray(c)
            if scale!=1: im=im.resize((int(im.width*scale),int(im.height*scale)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(*sharp))
            im.save(f'{outdir}/{names[k]}.png'); k+=1
if __name__=='__main__':
    food=['bread','egg','rice','noodles','soup','salad','cheese','milk','juice','pancake','cereal','chicken','fish','sausage','pizza','burger','hotdog','sandwich','fries','spaghetti']
    cut_cc('/mnt/user-data/uploads/6cc6b5ff-image.png',4,food,'assets/food2')
    from PIL import Image
    ims=[Image.open(f'assets/food2/{n}.png') for n in food]
    c=Image.new('RGB',(5*300,4*280),(255,240,220))
    for i,im in enumerate(ims):
        im.thumbnail((280,260)); c.paste(im,((i%5)*300+10,(i//5)*280+10),im)
    c.save('food_check.jpg')
