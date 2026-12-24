import sys; sys.path.insert(0,'.')
import render as R, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
W,H=1920,1080
bg=Image.open('assets/bgs/rainbow.jpg').convert('RGB')
s=max(W/bg.width,H/bg.height); bg=bg.resize((int(bg.width*s)+1,int(bg.height*s)+1),Image.LANCZOS)
bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width-W)//2+W,(bg.height-H)//2+H))
bg=ImageEnhance.Color(bg).enhance(1.25); bg=ImageEnhance.Brightness(bg).enhance(1.05); bg=bg.filter(ImageFilter.GaussianBlur(1.2))
can=bg.convert('RGBA')
def sticker(path,h,rot=0,ow=16):
    im=Image.open(path).convert('RGBA'); s=h/im.height; im=im.resize((int(im.width*s),int(h)),Image.LANCZOS)
    pad=ow+30; big=Image.new('RGBA',(im.width+2*pad,im.height+2*pad),(0,0,0,0)); big.alpha_composite(im,(pad,pad))
    a=np.array(big.split()[3]); k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*ow+1,2*ow+1)); out=cv2.dilate((a>60).astype(np.uint8)*255,k)
    out=cv2.GaussianBlur(out,(0,0),1.2)
    white=Image.new('RGBA',big.size,(255,255,255,0)); white.putalpha(Image.fromarray(out))
    sh=Image.new('RGBA',big.size,(0,0,0,0)); sh.putalpha(Image.fromarray((cv2.GaussianBlur(out,(0,0),10)*0.45).astype(np.uint8)))
    res=Image.new('RGBA',(big.width+20,big.height+24),(0,0,0,0)); res.alpha_composite(sh,(14,20)); res.alpha_composite(white,(0,0)); res.alpha_composite(big,(0,0))
    return res.rotate(rot,expand=True,resample=Image.BICUBIC)
def put(im,cx,cy): can.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2))); return (cx-im.width/2,cy-im.height/2,cx+im.width/2,cy+im.height/2)
F='fonts/Fredoka.ttf'
def title(txt,size,cx,cy):
    f=ImageFont.truetype(F,size); f.set_variation_by_name('Bold')
    cols=[(255,82,82),(255,171,0),(76,175,80),(41,182,246),(171,71,188),(255,64,129)]
    ws=[f.getlength(c) for c in txt]; tw=sum(ws)+60
    lay=Image.new('RGBA',(int(tw)+80,size+120),(0,0,0,0)); d=ImageDraw.Draw(lay); x=40
    for i,c in enumerate(txt):
        y=40+(-10 if i%2 else 8)
        d.text((x,y),c,font=f,fill=(255,255,255),stroke_width=26,stroke_fill=(255,255,255))
        x+=ws[i]
    x=40
    for i,c in enumerate(txt):
        y=40+(-10 if i%2 else 8)
        d.text((x,y),c,font=f,fill=cols[i%len(cols)],stroke_width=11,stroke_fill=(48,38,92)); x+=ws[i]
    sh=Image.new('RGBA',lay.size,(0,0,0,0)); sh.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v:int(v*0.4)))
    can.alpha_composite(sh,(int(cx-lay.width/2)+8,int(cy-lay.height/2)+12)); can.alpha_composite(lay,(int(cx-lay.width/2),int(cy-lay.height/2)))
# hero
bx=[]
bx.append(('dog',put(sticker('assets/farm_hd/dog.png',560,-3),1130,640)))
bx.append(('bone',put(sticker('assets/food_hd/bone.png',190,-12),1690,250)))
bx.append(('carrot',put(sticker('assets/food_hd/carrot.png',210,8),1720,560)))
bx.append(('panda',put(sticker('assets/food_hd/panda_eat.png',330,5),1650,880)))
bx.append(('lulo',put(sticker('assets/lulo2/idea2.png',400,-4),330,760)))
title('WHAT DOES',130,560,150)
title('IT EAT?',150,560,315)
f=ImageFont.truetype(F,230); f.set_variation_by_name('Bold'); d0=ImageDraw.Draw(can)
d0.text((1360,330),'?',font=f,fill=(255,152,0),stroke_width=14,stroke_fill=(255,255,255),anchor='mm')
# sparkles
d=ImageDraw.Draw(can)
for (x,y,s_) in [(760,420,34),(1340,140,30),(120,420,24),(780,960,26)]:
    d.polygon([(x,y-s_),(x+s_*0.3,y-s_*0.3),(x+s_,y),(x+s_*0.3,y+s_*0.3),(x,y+s_),(x-s_*0.3,y+s_*0.3),(x-s_,y),(x-s_*0.3,y-s_*0.3)],fill=(255,235,59),outline=(255,255,255),width=4)
for i in range(len(bx)):
    for j in range(i+1,len(bx)):
        a,b=bx[i][1],bx[j][1]; ov=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
        if ov: print('bbox overlap',bx[i][0],bx[j][0],int(ov))
for n,b in bx: print(n,[int(v) for v in b])
out=can.convert('RGB').resize((1280,720),Image.LANCZOS); out=out.filter(ImageFilter.UnsharpMask(1.2,60,2))
out.save('out/thumbnail_eat.png'); out.save('out/thumbnail_eat.jpg',quality=95)
