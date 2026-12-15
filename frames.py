"""Code-drawn word-scene frames (rebuilt Dec 15): tv, stage, whiteboard, notebook, woodframe, tablet."""
from PIL import Image, ImageDraw, ImageFilter
import math
W,H=1920,1080
X0,Y0,X1,Y1=470,110,1450,975
INNER=(255,253,246,240)
def shadow(d,box,r): d.rounded_rectangle([box[0]+8,box[1]+16,box[2]+8,box[3]+16],r,fill=(0,0,0,55))
def tv(ov,d):
    shadow(d,(X0-40,Y0-30,X1+40,Y1+30),70)
    d.line([(860,Y0-30),(760,20)],fill=(90,90,110),width=12); d.line([(1060,Y0-30),(1160,20)],fill=(90,90,110),width=12)
    d.ellipse([742,4,778,40],fill=(239,83,80)); d.ellipse([1142,4,1178,40],fill=(66,165,245))
    d.rounded_rectangle([X0-40,Y0-30,X1+40,Y1+30],70,fill=(255,138,101),outline=(255,255,255),width=10)
    for x in (X0+60,X1-60): d.rounded_rectangle([x-50,Y1+25,x+50,Y1+75],20,fill=(141,110,99))
    d.rounded_rectangle([X0+5,Y0+15,X1-5,Y1-15],50,fill=INNER,outline=(121,85,72),width=8)
def stage(ov,d):
    shadow(d,(X0,Y0,X1,Y1),40)
    d.rounded_rectangle([X0,Y0,X1,Y1],40,fill=INNER,outline=(255,213,79),width=10)
    red,dk=(229,57,53),(183,28,28)
    for side in (0,1):
        pts=[]
        for i in range(60):
            y=Y0+i*(560/59); w=150-115*math.sin(min(1,i/59)*math.pi/2)
            pts.append((X0+w if side==0 else X1-w,y))
        poly=[(X0 if side==0 else X1,Y0)]+pts+[(X0 if side==0 else X1,Y0+600)]
        d.polygon(poly,fill=red)
        for k in range(3):
            xx=(X0+18+k*22) if side==0 else (X1-18-k*22); d.line([(xx,Y0+10),(xx,Y0+420-k*60)],fill=dk,width=5)
        tx=X0+28 if side==0 else X1-28; d.ellipse([tx-22,Y0+560,tx+22,Y0+604],fill=(255,202,40),outline=(255,255,255),width=4)
    for i in range(9):
        cx=X0+i*(X1-X0)/8; d.pieslice([cx-70,Y0-75,cx+70,Y0+15],0,180,fill=red,outline=dk,width=4)
    d.rectangle([X0-20,Y0-85,X1+20,Y0-25],fill=red,outline=dk,width=4)
    d.rectangle([X0-30,Y1-12,X1+30,Y1+40],fill=(141,110,99),outline=(255,255,255),width=6)
def whiteboard(ov,d):
    shadow(d,(X0-25,Y0-25,X1+25,Y1+25),24)
    d.rounded_rectangle([X0-25,Y0-25,X1+25,Y1+25],24,fill=(176,190,197),outline=(255,255,255),width=6)
    d.rectangle([X0,Y0,X1,Y1],fill=(255,255,255,245))
    d.rounded_rectangle([X0+120,Y1+10,X1-120,Y1+48],12,fill=(144,164,174))
    for i,c in enumerate([(239,83,80),(66,165,245),(102,187,106)]): d.rounded_rectangle([X1-330+i*80,Y1+2,X1-270+i*80,Y1+22],8,fill=c)
    for (x,y) in [(X0+40,Y0+40),(X1-40,Y0+40)]: d.ellipse([x-16,y-16,x+16,y+16],fill=(255,202,40),outline=(255,255,255),width=4)
def notebook(ov,d):
    shadow(d,(X0,Y0,X1,Y1),30)
    d.rounded_rectangle([X0,Y0,X1,Y1],30,fill=(255,250,225,248),outline=(255,255,255),width=6)
    for y in range(Y0+90,Y1-20,55): d.line([(X0+20,y),(X1-20,y)],fill=(144,202,249,140),width=3)
    d.line([(X0+95,Y0+10),(X0+95,Y1-10)],fill=(239,154,154,200),width=4)
    for i in range(12):
        x=X0+60+i*((X1-X0-120)/11); d.ellipse([x-14,Y0-12,x+14,Y0+16],fill=(255,255,255),outline=(120,120,140),width=5)
        d.arc([x-18,Y0-40,x+18,Y0+10],180,360,fill=(120,120,140),width=7)
    d.polygon([(X1-80,Y1),(X1,Y1-80),(X1,Y1)],fill=(255,224,130))
def woodframe(ov,d):
    shadow(d,(X0-45,Y0-45,X1+45,Y1+45),20)
    d.rounded_rectangle([X0-45,Y0-45,X1+45,Y1+45],20,fill=(161,110,70),outline=(255,255,255),width=6)
    d.rounded_rectangle([X0-28,Y0-28,X1+28,Y1+28],14,fill=(205,150,95))
    for k in range(0,X1-X0+60,46): d.line([(X0-28+k,Y0-28),(X0-28+k+20,Y0-10)],fill=(181,128,78),width=4)
    d.rectangle([X0-8,Y0-8,X1+8,Y1+8],fill=(240,230,210))
    d.rectangle([X0+10,Y0+10,X1-10,Y1-10],fill=INNER)
    for (x,y) in [(X0-28,Y0-28),(X1+28,Y0-28),(X0-28,Y1+28),(X1+28,Y1+28)]: d.ellipse([x-22,y-22,x+22,y+22],fill=(255,202,40),outline=(255,255,255),width=4)
def tablet(ov,d):
    shadow(d,(X0-50,Y0-40,X1+50,Y1+40),80)
    d.rounded_rectangle([X0-50,Y0-40,X1+50,Y1+40],80,fill=(126,87,194),outline=(255,255,255),width=10)
    d.rounded_rectangle([X0-25,Y0-18,X1+25,Y1+18],50,fill=(40,40,60))
    d.rounded_rectangle([X0-5,Y0+2,X1+5,Y1-2],36,fill=INNER)
    d.ellipse([X1+12,(Y0+Y1)//2-14,X1+40,(Y0+Y1)//2+14],fill=(255,255,255))
    for i,c in enumerate([(239,83,80),(255,202,40),(102,187,106)]): d.ellipse([X0+30+i*34,Y0+22,X0+52+i*34,Y0+44],fill=c)
KINDS={'tv':tv,'stage':stage,'whiteboard':whiteboard,'notebook':notebook,'woodframe':woodframe,'tablet':tablet}
def frame_overlay(kind):
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov,'RGBA'); KINDS[kind](ov,d); return ov

# ---- user-supplied frame images (assets/frames) ----
import os
ROOTF=os.path.dirname(os.path.abspath(__file__))
IMG_FRAMES={  # name: safe content rect inside the 1536x1024 image
 'notebook_pencil':(345,205,1295,855),
 'book_open':(215,215,1290,870),
 'sticky_pink':(435,285,1265,895),
 'tv_red':(365,335,1115,860),
 'cloud_sky':(235,305,1325,855),
 'wood_sign':(265,275,1300,830),
 'chalkboard':(355,265,1335,825),
}
DARK={'chalkboard'}
def get_frame(kind):
    """returns overlay(1920x1080 RGBA), content box, lulo (x,y,h), hud ('split' or 'left')"""
    if kind in KINDS:
        return frame_overlay(kind),(X0,Y0,X1,Y1),(255,790,360),'split'
    im=Image.open(f'{ROOTF}/assets/frames/{kind}.png').convert('RGBA')
    s=min(1560/im.width,1075/im.height); im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    cx,cy=1140,545; ox,oy=int(cx-im.width/2),int(cy-im.height/2)
    ov=Image.new('RGBA',(W,H),(0,0,0,0))
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*0.3)))
    ov.alpha_composite(sh,(ox+8,oy+14)); ov.alpha_composite(im,(ox,oy))
    r=IMG_FRAMES[kind]; cb=(ox+r[0]*s,oy+r[1]*s,ox+r[2]*s,oy+r[3]*s)
    return ov,cb,(190,840,300),('left_dark' if kind in DARK else 'left')
ALL_FRAMES=list(KINDS)+list(IMG_FRAMES)

# ---- more code-drawn frames (Dec 15) ----
def _ss(fn):
    """draw at 2x then downscale for smooth edges"""
    def wrap(ov,d):
        big=Image.new('RGBA',(W*2,H*2),(0,0,0,0)); bd=ImageDraw.Draw(big,'RGBA'); fn(big,bd,2)
        ov.alpha_composite(big.resize((W,H),Image.LANCZOS))
    return wrap
def star(d,cx,cy,r,fill,k=1,outline=(255,255,255),w=6):
    pts=[]
    for i in range(10):
        a=-math.pi/2+i*math.pi/5; rr=r if i%2==0 else r*0.48
        pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
    d.polygon([(x*k,y*k) for x,y in pts],fill=fill,outline=outline,width=w*k)
def heart(d,cx,cy,s,fill,k=1):
    cx,cy,s=cx*k,cy*k,s*k
    d.ellipse([cx-s,cy-s*0.7,cx,cy+s*0.3],fill=fill); d.ellipse([cx,cy-s*0.7,cx+s,cy+s*0.3],fill=fill)
    d.polygon([(cx-s*0.97,cy-0.05*s),(cx+s*0.97,cy-0.05*s),(cx,cy+s*1.05)],fill=fill)
def flower(d,cx,cy,r,petal,k=1):
    for i in range(5):
        a=i*2*math.pi/5; px,py=cx+r*0.9*math.cos(a),cy+r*0.9*math.sin(a)
        d.ellipse([(px-r*0.6)*k,(py-r*0.6)*k,(px+r*0.6)*k,(py+r*0.6)*k],fill=petal,outline=(255,255,255),width=3*k)
    d.ellipse([(cx-r*0.45)*k,(cy-r*0.45)*k,(cx+r*0.45)*k,(cy+r*0.45)*k],fill=(255,202,40))
@_ss
def window(ov,d,k):
    B=lambda *v:[x*k for x in v]
    d.rounded_rectangle(B(X0-50,Y0-40,X1+50,Y1+20),40*k,fill=(255,255,255),outline=(141,110,99),width=10*k)
    d.rounded_rectangle(B(X0-25,Y0-15,X1+25,Y1-5),28*k,fill=(255,253,246))
    for side in (0,1):  # curtains
        x=X0-25 if side==0 else X1-95
        d.rounded_rectangle(B(x,Y0-15,x+120,Y0+420),30*k,fill=(244,143,177))
        for j in range(3): d.line(B(x+25+j*35,Y0,x+25+j*35,Y0+400),fill=(236,64,122),width=5*k)
    d.rounded_rectangle(B(X0-60,Y0-60,X1+60,Y0-15),20*k,fill=(255,167,38),outline=(255,255,255),width=6*k)
    d.rounded_rectangle(B(X0-40,Y1+5,X1+40,Y1+75),18*k,fill=(161,110,70),outline=(255,255,255),width=6*k)  # flower box
    for i,c in enumerate([(239,83,80),(255,202,40),(171,71,188),(66,165,245),(239,83,80),(255,167,38),(236,64,122)]):
        fx=X0+30+i*((X1-X0-60)/6); d.ellipse(B(fx-30,Y1-25,fx+30,Y1+20),fill=(102,187,106)); flower(d,fx,Y1-20,24,c,k)
@_ss
def photo(ov,d,k):
    B=lambda *v:[x*k for x in v]
    d.rounded_rectangle(B(X0-30+10,Y0-20+16,X1+30+10,Y1+60+16),16*k,fill=(0,0,0,50))
    d.rounded_rectangle(B(X0-30,Y0-20,X1+30,Y1+60),16*k,fill=(255,255,255),outline=(230,230,230),width=4*k)
    d.rectangle(B(X0,Y0+5,X1,Y1-5),fill=(255,250,235))
    for (x,y,ang,c) in [(X0+20,Y0-10,-35,(129,212,250)),(X1-20,Y0-10,35,(255,171,145))]:
        tape=Image.new('RGBA',(220*k,60*k),(0,0,0,0)); td=ImageDraw.Draw(tape); td.rectangle([0,0,220*k,60*k],fill=c+(220,))
        for s in range(0,220,30): td.line([(s*k,0),(s*k+20*k,60*k)],fill=(255,255,255,120),width=6*k)
        tape=tape.rotate(ang,expand=True,resample=Image.BICUBIC); ov.alpha_composite(tape,(int(x*k-tape.width/2),int(y*k-tape.height/2)))
    heart(d,X1-40,Y1+30,22,(239,83,80),k); star(d,X0+40,Y1+30,24,(255,202,40),k,w=3)
@_ss
def candy(ov,d,k):
    B=lambda *v:[x*k for x in v]
    bx=(X0-45,Y0-45,X1+45,Y1+45)
    d.rounded_rectangle(B(bx[0]+8,bx[1]+16,bx[2]+8,bx[3]+16),70*k,fill=(0,0,0,50))
    d.rounded_rectangle(B(*bx),70*k,fill=(255,255,255))
    stripe=Image.new('RGBA',(W*k,H*k),(0,0,0,0)); sd=ImageDraw.Draw(stripe)
    for s in range(-H,W,60): sd.polygon([(s*k,0),((s+30)*k,0),((s+30+H)*k,H*k),((s+H)*k,H*k)],fill=(239,83,80))
    m=Image.new('L',(W*k,H*k),0); md=ImageDraw.Draw(m); md.rounded_rectangle(B(*bx),70*k,fill=255); md.rounded_rectangle(B(X0-5,Y0-5,X1+5,Y1+5),50*k,fill=0)
    ov.paste(stripe,(0,0),Image.composite(stripe.split()[3],Image.new('L',m.size,0),m))
    d.rounded_rectangle(B(X0-5,Y0-5,X1+5,Y1+5),50*k,fill=(255,248,252),outline=(255,255,255),width=8*k)
    for (x,y,c) in [(X0-45,Y0-45,(171,71,188)),(X1+45,Y0-45,(66,165,245)),(X0-45,Y1+45,(102,187,106)),(X1+45,Y1+45,(255,167,38))]:
        d.line(B(x,y,x+(40 if x<W/2 else -40),y+(90 if y<H/2 else -90)),fill=(255,255,255),width=12*k)
        d.ellipse(B(x-45,y-45,x+45,y+45),fill=c,outline=(255,255,255),width=6*k)
        d.arc(B(x-28,y-28,x+28,y+28),0,270,fill=(255,255,255),width=7*k)
@_ss
def bubble(ov,d,k):
    B=lambda *v:[x*k for x in v]
    d.rounded_rectangle(B(X0-20+8,Y0-10+16,X1+20+8,Y1-30+16),90*k,fill=(0,0,0,45))
    d.polygon(B(X0+60,Y1-60,X0-60,Y1+70,X0+200,Y1-60),fill=(255,255,255),outline=(129,212,250),width=10*k)
    d.rounded_rectangle(B(X0-20,Y0-10,X1+20,Y1-30),90*k,fill=(255,255,255),outline=(129,212,250),width=10*k)
    d.polygon(B(X0+70,Y1-48,X0-40,Y1+55,X0+190,Y1-48),fill=(255,255,255))
    d.rounded_rectangle(B(X0+8,Y0+18,X1-8,Y1-58),70*k,fill=(255,253,246))
    for i,(x,y) in enumerate([(X1-10,Y0+10),(X1+40,Y0+90),(X0+10,Y0+10)]):
        (heart if i!=2 else (lambda d_,a,b,s,f,k_: star(d_,a,b,s,(255,202,40),k_)))(d,x,y,30 if i!=1 else 20,(239,83,80) if i==0 else (244,143,177),k)
KINDS.update({'window':window,'photo':photo,'candy':candy,'bubble':bubble})
ALL_FRAMES=list(KINDS)+list(IMG_FRAMES)

OUT=(80,50,30)
def big_star(d,cx,cy,r,fill,k):
    pts=[]
    for i in range(10):
        a=-math.pi/2+i*math.pi/5; rr=r if i%2==0 else r*0.5; pts.append(((cx+rr*math.cos(a))*k,(cy+rr*math.sin(a))*k))
    d.polygon(pts,fill=fill,outline=OUT,width=6*k)
    d.ellipse([(cx-r*0.35)*k,(cy-r*0.45)*k,(cx-r*0.1)*k,(cy-r*0.2)*k],fill=(255,255,255,170))
def big_heart(d,cx,cy,s,fill,k):
    heart(d,cx,cy,s+5,OUT,k); heart(d,cx,cy,s,fill,k)
    d.ellipse([(cx-s*0.7)*k,(cy-s*0.45)*k,(cx-s*0.4)*k,(cy-s*0.15)*k],fill=(255,255,255,170))
def big_flower(d,cx,cy,r,petal,k):
    for i in range(5):
        a=i*2*math.pi/5-math.pi/2; px,py=cx+r*0.85*math.cos(a),cy+r*0.85*math.sin(a)
        d.ellipse([(px-r*0.62)*k,(py-r*0.62)*k,(px+r*0.62)*k,(py+r*0.62)*k],fill=petal,outline=OUT,width=5*k)
    d.ellipse([(cx-r*0.48)*k,(cy-r*0.48)*k,(cx+r*0.48)*k,(cy+r*0.48)*k],fill=(255,213,79),outline=OUT,width=5*k)
def sparks(d,cx,cy,k,ang=-135):
    for j in (-25,0,25):
        a=math.radians(ang+j); x1,y1=cx+95*math.cos(a),cy+95*math.sin(a); x2,y2=cx+140*math.cos(a),cy+140*math.sin(a)
        d.line([(x1*k,y1*k),(x2*k,y2*k)],fill=OUT,width=16*k); d.line([(x1*k,y1*k),(x2*k,y2*k)],fill=(255,213,40),width=9*k)
def decorate(fn,items):
    def wrap(ov,d,k):
        fn.__wrapped__(ov,d,k) if hasattr(fn,'__wrapped__') else None
        for it in items: it(d,k)
    return wrap
_base={'window':window,'photo':photo,'candy':candy,'bubble':bubble}
def _deco(name,items):
    base=_base[name]
    def f(ov,d):
        base(ov,d)
        big=Image.new('RGBA',(W*2,H*2),(0,0,0,0)); bd=ImageDraw.Draw(big,'RGBA')
        for it in items: it(bd,2)
        ov.alpha_composite(big.resize((W,H),Image.LANCZOS))
    KINDS[name]=f
_deco('window',[lambda d,k:big_star(d,X1+30,Y0-40,83,(255,213,40),k),lambda d,k:sparks(d,X1+30,Y0-40,k,-45),lambda d,k:big_heart(d,X0-30,Y0+500,52,(240,98,146),k)])
_deco('photo',[lambda d,k:big_star(d,X0-20,Y1+30,94,(255,213,40),k),lambda d,k:big_heart(d,X1+10,Y1+20,67,(239,83,80),k),lambda d,k:big_flower(d,X1+40,Y0+300,57,(129,212,250),k),lambda d,k:sparks(d,X0-20,Y1+30,k,-150)])
_deco('candy',[lambda d,k:big_star(d,(X0+X1)/2,Y0-55,78,(255,213,40),k),lambda d,k:big_heart(d,X1+40,(Y0+Y1)/2,54,(240,98,146),k),lambda d,k:big_flower(d,X0-40,(Y0+Y1)/2,52,(186,104,200),k)])
_deco('bubble',[lambda d,k:big_star(d,X0+10,Y0-10,86,(255,213,40),k),lambda d,k:sparks(d,X0+10,Y0-10,k,-135),lambda d,k:big_heart(d,X1+10,Y0+10,62,(239,83,80),k),lambda d,k:big_heart(d,X1+55,Y0+110,39,(244,143,177),k),lambda d,k:big_flower(d,X1+20,Y1-60,59,(129,212,250),k)])
