import sys; sys.path.insert(0,'.')
import render as R, numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFilter
W,H=1920,1080
# background: sky top + gingham picnic cloth bottom
im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im)
for y in range(H):
    t=y/H; d.line([(0,y),(W,y)],fill=(int(150+90*t),int(220+25*t),int(255-10*t)))
cloth=Image.new('RGBA',(W,280),(255,255,255,255)); cd=ImageDraw.Draw(cloth,'RGBA')
for x in range(0,W,56): cd.rectangle([x,0,x+28,280],fill=(229,57,53,150))
for y in range(0,280,56): cd.rectangle([0,y,W,y+28],fill=(229,57,53,150))
im.paste(cloth,(0,820),cloth); d.rectangle([0,812,W,826],fill=(255,255,255))
for (x,y,r) in [(560,110,80),(1800,560,90)]:  # soft clouds
    cl=Image.new('RGBA',(W,H),(0,0,0,0)); c2=ImageDraw.Draw(cl)
    for dx,dy,rr in [(0,0,r),(r*0.9,10,r*0.8),(-r*0.9,15,r*0.75)]: c2.ellipse([x+dx-rr,y+dy-rr,x+dx+rr,y+dy+rr],fill=(255,255,255,200))
    im.paste(cl.filter(ImageFilter.GaussianBlur(4)),(0,0),cl.filter(ImageFilter.GaussianBlur(4)))
fr=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
for k in ['burger','pizza','fries','hotdog','spaghetti','juice']: R.SPR['I_'+k]=R.load_rgba(f'assets/food2/{k}.png')
R.SPR['L_love']=R.load_rgba('assets/lulo/love.png')
def bb(k,h,x,y): sp=R.sprite('I_'+k,h); return sp,(x-sp.shape[1]/2,y-sp.shape[0]/2,x+sp.shape[1]/2,y+sp.shape[0]/2)
L=[('pizza',300,215,330),('fries',330,890,300),('burger',440,560,560),('hotdog',210,215,760),('spaghetti',220,905,780)]
boxes=[]
for k,h,x,y in L:
    sp,bx=bb(k,h,x,y); boxes.append((k,bx)); R.blend(fr,sp,x,y)
for i in range(len(boxes)):
    for j in range(i+1,len(boxes)):
        a1,b1=boxes[i][1],boxes[j][1]
        ov=max(0,min(a1[2],b1[2])-max(a1[0],b1[0]))*max(0,min(a1[3],b1[3])-max(a1[1],b1[1]))
        if ov>0: print('overlap',boxes[i][0],boxes[j][0],int(ov))
# sparkles
for (x,y,s) in [(560,250,30),(1100,140,26),(390,560,24),(1120,560,28)]:
    st=Image.new('RGBA',(s*2+4,s*2+4),(0,0,0,0)); sd=ImageDraw.Draw(st)
    sd.polygon([(s+2,2),(s+2+s*0.3,s+2-s*0.3),(2*s+2,s+2),(s+2+s*0.3,s+2+s*0.3),(s+2,2*s+2),(s+2-s*0.3,s+2+s*0.3),(2,s+2),(s+2-s*0.3,s+2-s*0.3)],fill=(255,235,59))
    R.blend(fr,R.pil2rgba(st),x,y)
R.blend(fr,R.sprite('L_love',430),1460,615)
# text top-right area above Lulo? -> put title at top right
t1=R.word_spr('YUMMY',190,0); t2=R.word_spr('FOOD!',190,4)
R.blend(fr,t1,1440,135); R.blend(fr,t2,1440,300)
out=cv2.resize(fr,(1280,720),interpolation=cv2.INTER_AREA)
cv2.imwrite('out/thumbnail_day22.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,95]); cv2.imwrite('out/thumbnail_day22.png',out)
